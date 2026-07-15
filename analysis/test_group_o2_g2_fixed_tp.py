"""
Nhom O2 (2026-07-05) - Thiet ke lai exit rule cua G2-PnL (Nhom O da chan doan: van de la
CAU TRUC exit rule, khong phai entry filter - xem hypotheses_to_test.md Nhom O).

G2-PnL GOC (test_group_g2_pnl_strategy.py): entry = fade tai close bar pha (volume thap
< median), SL=2xATR(14), CHOT LOI ngay khi dao chieu XAC NHAN (close quay lai trong muc) HOAC
het 5 bar - dong cung. Van de: thang nhieu lan/nho (chot qua som ngay khi vua xac nhan dao
chieu) trong khi thua it lan/LON (cham SL day du 2xATR) - bat doi xung risk/reward am thau
ky vong du win rate dung huong (60% Wyckoff).

PRE-REGISTERED (dinh nghia TRUOC khi chay, nhu da neu trong quyet dinh decision_log.md
[2026-07-05] Nhom O): GIU NGUYEN entry (fade tai close, volume thap < median) va SL=2xATR.
THAY exit rule "chot khi dao chieu xac nhan" bang TP CO DINH = k*ATR(14) tai bar pha, test
CA 3 k truoc khi chon (khong chon k dep nhat sau khi thay ket qua): k in {1.0, 1.5, 2.0}.
Neu ca SL va TP cung bi cham trong CUNG 1 bar H1 (hiem, nhung co the xay ra) - quy uoc: uu
tien kiem tra SL TRUOC (gia dinh bat loi hon cho trader, nhat quan voi thu tu code cu G2-PnL
da kiem tra SL truoc dao chieu-xac-nhan trong moi bar) - day la 1 gia dinh CAN NEU RO, khong
phai gia tri tuyet doi (dung tick that moi biet chinh xac thu tu, nhung day chi la buoc loc
so bo H1, chua toi muc do can verify tick nhu cac strategy da qua EA/demo).
Neu ca 2 deu KHONG cham trong 5 bar (giu nguyen REVERSAL_WINDOW=5 cua ban goc de so sanh
cong bang) - dong cung tai close bar thu 5.
Bao cao ca 3 k, khong chi chon 1.
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
REVERSAL_WINDOW = 5
ATR_PERIOD = 14
SL_MULT = 2.0
TP_MULTS = [1.0, 1.5, 2.0]
LIVE_SPREAD_DOLLAR = 0.24
RANDOM_SEED = 42
N_PERMUTATION = 20000


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def permutation_p(pnls, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    pnls = np.array(pnls)
    real_sum = pnls.sum()
    abs_vals = np.abs(pnls)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(pnls)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    tick_volume = df["tick_volume"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    median_volume = np.median(tick_volume)

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n:
                breaks.append((i, p, b, direction))
        return breaks

    sh_breaks = collect_breaks(sh_idx, high[sh_idx], "high")
    sl_breaks = collect_breaks(sl_idx, low[sl_idx], "low")
    all_breaks = sh_breaks + sl_breaks
    print(f"Tong so su kien pha: {len(all_breaks)}  |  median tick_volume: {median_volume:.1f}")

    def simulate_fixed_tp(break_bar, direction, atr_val, tp_mult):
        if break_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        fade_dir = -1 if direction == "high" else 1  # short neu pha len, long neu pha xuong
        entry_price = close[break_bar]
        sl_dist = SL_MULT * atr_val
        tp_dist = tp_mult * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        tp_price = entry_price + fade_dir * tp_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        for j in range(break_bar + 1, window_end + 1):
            sl_hit = (low[j] <= sl_price) if fade_dir == 1 else (high[j] >= sl_price)
            tp_hit = (high[j] >= tp_price) if fade_dir == 1 else (low[j] <= tp_price)
            if sl_hit:  # uu tien kiem tra SL truoc (quy uoc da neu, gia dinh bat loi hon)
                return sl_price - entry_price if fade_dir == 1 else entry_price - sl_price
            if tp_hit:
                return tp_price - entry_price if fade_dir == 1 else entry_price - tp_price
        exit_price = close[window_end]
        return (exit_price - entry_price) * fade_dir

    # thu thap 1 lan volume/atr cho moi break, roi ap dung ca 3 TP mult
    base_records = []
    for i, p, b, direction in all_breaks:
        vol = tick_volume[b]
        if b + 1 >= n or atr[b] <= 0 or np.isnan(atr[b]):
            continue
        base_records.append((vol, b, direction, atr[b]))

    low_vol_records = [r for r in base_records if r[0] < median_volume]
    print(f"Tap volume THAP (G2 goc): n={len(low_vol_records)}")
    print()

    for tp_mult in TP_MULTS:
        pnls = []
        for vol, b, direction, atr_val in low_vol_records:
            pnl = simulate_fixed_tp(b, direction, atr_val, tp_mult)
            if pnl is not None:
                pnls.append(pnl)
        net = np.array(pnls) - LIVE_SPREAD_DOLLAR
        p_perm = permutation_p(net)
        rr_label = f"TP={tp_mult}xATR (SL=2xATR, R:R=1:{2.0/tp_mult:.2f})"
        print(f"--- {rr_label}: n={len(net)} ---")
        print(f"  PnL rong TB=${net.mean():+.4f}, median=${np.median(net):+.4f}, "
              f"win={100*(net>0).mean():.1f}%, permutation p(>0)={p_perm:.4f}")
        print()

    print("=" * 90)
    print("Doi chieu voi ban goc (chot khi dao chieu xac nhan, decision_log Nhom G2 mo rong):")
    print("  PnL rong TB=$-0.337, win=60.3%, permutation p=1.0000 (Rejected)")
    print("=" * 90)


if __name__ == "__main__":
    main()
