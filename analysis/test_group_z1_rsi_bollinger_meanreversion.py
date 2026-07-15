"""
Nhom Z1 (2026-07-07) - Khoang trong lon nhat con lai theo research_trading_methods_landscape.md:
mean-reversion RSI/Bollinger Band CHUA tung test truc tiep tren XAUUSD H1 cua du an (moi
thu khac deu da co dau vet trong catalog). F3 (tu tuong quan dau return H1) da goi y huong
DAO CHIEU nhe co the ton tai - day la co hoi kiem tra dung cong cu pho bien nay co bat
duoc cung hieu ung hay khong.

PRE-REGISTERED (dinh nghia TRUOC khi chay, giu nguyen tham so chuan pho bien nhat, KHONG
tu y toi uu - dung RSI(14) 70/30 va Bollinger(20,2) nhu da neu trong tai lieu landscape):
- RSI1: RSI(14) > 70 -> ky vong short (fade); RSI(14) < 30 -> ky vong long (fade)
- BB1: Bollinger(20, 2std) - gia dong cua CHAM/VUOT dai tren -> short; cham/vuot dai duoi -> long
- Entry tai close bar tin hieu, SL=2xATR (chuan hoa R, giong moi test truoc), thoat khi dao
  chieu xac nhan hoac het 5 bar (dung method luan S1/U1/W1/X1 de nhat quan)
- Bao cao R GOP truoc, R RONG (Standard $0.24) sau - tach 2 cau hoi
- BAT BUOC: so sanh voi placebo (long/short ngau nhien CUNG huong, CUNG n) truoc khi tin
  bat ky ket qua dep nao - bai hoc Nhom Y
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(".") / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
COST_STANDARD = 0.24
RSI_PERIOD = 14
RSI_OB, RSI_OS = 70, 30
BB_PERIOD = 20
BB_STD = 2.0
RANDOM_SEED = 42
N_PERMUTATION = 2000


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def compute_rsi(close, period):
    delta = np.diff(close, prepend=close[0])
    gain = np.where(delta > 0, delta, 0.0)
    loss = np.where(delta < 0, -delta, 0.0)
    avg_gain = pd.Series(gain).ewm(alpha=1/period, adjust=False).mean().values
    avg_loss = pd.Series(loss).ewm(alpha=1/period, adjust=False).mean().values
    rs = avg_gain / np.where(avg_loss == 0, 1e-9, avg_loss)
    rsi = 100 - (100 / (1 + rs))
    return rsi


def compute_bollinger(close, period, n_std):
    ma = pd.Series(close).rolling(period).mean().values
    sd = pd.Series(close).rolling(period).std().values
    upper = ma + n_std * sd
    lower = ma - n_std * sd
    return upper, lower, ma


def permutation_p_mean(vals, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    vals = np.array(vals)
    if len(vals) < 5:
        return np.nan
    real_sum = vals.sum()
    abs_vals = np.abs(vals)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(vals)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    n = len(df)
    atr = compute_atr(h, l, c, ATR_PERIOD)
    rsi = compute_rsi(c, RSI_PERIOD)
    bb_upper, bb_lower, bb_ma = compute_bollinger(c, BB_PERIOD, BB_STD)

    def simulate_R(entry_bar, direction, atr_val):
        """direction=+1 (long fade) hoac -1 (short fade)."""
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - direction * sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if direction == 1:
                if l[j] <= sl_price:
                    return -1.0
            else:
                if h[j] >= sl_price:
                    return -1.0
        exit_price = c[window_end]
        return (exit_price - entry_price) * direction / sl_dist

    def eval_signal(mask, direction, label):
        idx = np.where(mask)[0]
        Rs = []
        sl_dists = []
        for i in idx:
            if atr[i] <= 0 or np.isnan(atr[i]):
                continue
            r = simulate_R(i, direction, atr[i])
            if r is not None:
                Rs.append(r)
                sl_dists.append(SL_MULT * atr[i])
        Rs = np.array(Rs)
        sl_dists = np.array(sl_dists)
        if len(Rs) < 5:
            print(f"{label}: n={len(Rs)} qua it")
            return None, None
        p_gross = permutation_p_mean(Rs)
        Rs_net = Rs - COST_STANDARD / sl_dists
        p_net = permutation_p_mean(Rs_net)
        flag_g = " <-- p<0.05" if p_gross < 0.05 else ""
        flag_n = " <-- p<0.05" if p_net < 0.05 else ""
        print(f"{label}: n={len(Rs)}  R gop={Rs.mean():+.4f}R win={100*(Rs>0).mean():.1f}% p={p_gross:.4f}{flag_g}")
        print(f"  R rong (Standard $0.24)={Rs_net.mean():+.4f}R p={p_net:.4f}{flag_n}")
        return Rs, len(Rs)

    print("=== RSI(14) 70/30 mean-reversion ===")
    rsi_short_mask = rsi > RSI_OB
    rsi_long_mask = rsi < RSI_OS
    eval_signal(rsi_short_mask, -1, "RSI>70 -> short (fade)")
    eval_signal(rsi_long_mask, 1, "RSI<30 -> long (fade)")

    print("\n=== Bollinger(20,2std) mean-reversion ===")
    bb_short_mask = c > bb_upper
    bb_long_mask = c < bb_lower
    eval_signal(bb_short_mask, -1, "Close>BB_upper -> short (fade)")
    eval_signal(bb_long_mask, 1, "Close<BB_lower -> long (fade)")

    print("\n=== PLACEBO bat buoc: random cung n, cung huong ===")
    rng = np.random.default_rng(RANDOM_SEED)
    valid_all = np.where((atr > 0) & ~np.isnan(atr))[0]
    valid_all = valid_all[valid_all + REVERSAL_WINDOW + 1 < n]

    for label, real_mask, direction in [
        ("RSI>70 short", rsi_short_mask, -1),
        ("RSI<30 long", rsi_long_mask, 1),
        ("BB short", bb_short_mask, -1),
        ("BB long", bb_long_mask, 1),
    ]:
        n_real = int(((atr > 0) & ~np.isnan(atr) & real_mask).sum())
        if n_real < 5:
            continue
        rand_idx = rng.choice(valid_all, size=min(n_real, len(valid_all)), replace=False)
        rand_mask = np.zeros(n, dtype=bool)
        rand_mask[rand_idx] = True
        eval_signal(rand_mask, direction, f"  PLACEBO cho [{label}] (n khop={n_real})")


if __name__ == "__main__":
    main()
