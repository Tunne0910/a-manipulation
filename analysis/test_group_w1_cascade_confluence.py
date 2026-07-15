"""
Nhom W1 (2026-07-06) - Test PHE PHAN cua Mduc: "cac chien luoc test rieng le tung vung,
chua ket hop nhu ICT/SMC hay lam". Phan biet 2 dang ket hop DA THU (O1: AND-filter 2 dieu
kien G2+E4; P1/R1: ML ensemble - flat feature, khong phai tang lop) voi 1 dang CHUA THU:
CASCADE tuan tu (nhu ICT/SMC that: khung thoi gian -> trigger -> huong vao lenh), CHI dung
domain DA CONFIRMED THAT (khong dung E4/round-number vi chi "effect nho", tranh lap lai
sai lam O1 la ghep 1 cai manh voi 1 cai yeu).

PRE-REGISTERED (dinh nghia TRUOC khi chay - khong do tim ngung sau khi thay ket qua):
- Layer 1 (KHI - A1/A3, Confirmed): chi xet bar trong khung London-NY overlap (12h-16h GMT,
  dung dung khung da xac nhan bien dong/thanh khoan cao hon trong spread_verification_report.md).
- Layer 2 (TRIGGER - E3, Confirmed "volume spike DAN TRUOC bien dong 1-3 ky"): chi xet bar
  ma trong 3 bar truoc do co it nhat 1 bar thuoc quintile tick_volume cao nhat (top 20%,
  dung rolling 100-bar de tranh look-ahead dai han).
- Layer 3 (HUONG - wick_ratio_down, Confirmed la micro-edge that o Nhom S/U): dung dung
  nguong quintile top 20% cua wick_ratio_down NHU CU (khong tune lai).
- Gia thuyet: tap con (Layer1 AND Layer2 AND Layer3) co R gop LON HON va p nho hon ban
  khong dieu kien (wick_ratio_down don le, H1: +0.0152R, p=0.0215).
- Tieu chi thanh cong: R gop tap con > R gop khong dieu kien VA p<0.05 tren tap con VA
  n du lon (>=30) de khong roi vao bay N nho nhu paper Mesfin da canh bao.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(".") / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
QUINTILE = 0.20
VOL_ROLLING = 100
N_PERMUTATION = 2000
RANDOM_SEED = 42
COST_SCENARIOS = {"Standard (Observed, $0.24)": 0.24}

def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1); prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values

def permutation_p_mean(vals, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    vals = np.array(vals)
    real_sum = vals.sum(); abs_vals = np.abs(vals)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(vals)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()

def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    vol = df["tick_volume"].values
    hour = df["time"].dt.hour.values
    n = len(df)
    atr = compute_atr(h, l, c, ATR_PERIOD)
    total_range = h - l
    valid_range = total_range > 1e-9
    upper_wick = h - np.maximum(o, c)
    lower_wick = np.minimum(o, c) - l
    wick_down = np.where(valid_range, lower_wick / np.where(valid_range, total_range, 1), np.nan)

    # Layer 1: London-NY overlap 12h-16h GMT (dung bang da co trong spread_verification_report.md)
    layer1 = (hour >= 12) & (hour < 16)

    # Layer 2: volume spike trong 3 bar truoc (E3) - quintile top 20% cua tick_volume, rolling 100-bar
    vol_rank_roll = pd.Series(vol).rolling(VOL_ROLLING).apply(
        lambda x: (x[-1] >= np.quantile(x, 0.8)), raw=True).fillna(0).astype(bool).values
    layer2 = np.zeros(n, dtype=bool)
    for k in [1, 2, 3]:
        layer2 |= np.roll(vol_rank_roll, k)
    layer2[:VOL_ROLLING + 3] = False

    # Layer 3: wick_ratio_down quintile top 20% (giu nguyen nguong nhu S1/U1)
    q_down_thresh = np.nanquantile(wick_down[valid_range], 1 - QUINTILE)
    layer3 = valid_range & ~np.isnan(wick_down) & (wick_down >= q_down_thresh) & (atr > 0) & ~np.isnan(atr)

    def simulate_fade_R(entry_bar, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None, None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if l[j] <= sl_price:
                return -1.0, sl_dist
        exit_price = c[window_end]
        return (exit_price - entry_price) / sl_dist, sl_dist

    def eval_subset(mask, label):
        idx = np.where(mask)[0]
        Rs, sls = [], []
        next_allowed = 0
        for i in idx:
            if i < next_allowed:
                continue
            r, sl = simulate_fade_R(i, atr[i])
            if r is not None:
                Rs.append(r); sls.append(sl)
                next_allowed = i + REVERSAL_WINDOW + 1
        Rs = np.array(Rs); sls = np.array(sls)
        if len(Rs) < 5:
            print(f"{label}: n={len(Rs)} qua it de ket luan")
            return
        p_gross = permutation_p_mean(Rs)
        print(f"{label}: n(sau decluster)={len(Rs)}  R gop={Rs.mean():+.4f}R  win={100*(Rs>0).mean():.1f}%  p(gop>0)={p_gross:.4f}")
        for name, cost in COST_SCENARIOS.items():
            Rn = Rs - cost / sls
            pn = permutation_p_mean(Rn)
            print(f"    R rong [{name}]={Rn.mean():+.4f}R  p(rong>0)={pn:.4f}")

    print("=== So sanh: wick_ratio_down don le vs cascade (Layer1 AND Layer2 AND Layer3) ===\n")
    eval_subset(layer3, "wick_ratio_down DON LE (khong dieu kien them, doi chieu voi Nhom S)")
    print()
    eval_subset(layer3 & layer1, "wick_ratio_down + Layer1 (London-NY overlap)")
    print()
    eval_subset(layer3 & layer2, "wick_ratio_down + Layer2 (sau volume spike E3)")
    print()
    eval_subset(layer3 & layer1 & layer2, "CASCADE DAY DU: wick_ratio_down + overlap + sau volume spike")

if __name__ == "__main__":
    main()
