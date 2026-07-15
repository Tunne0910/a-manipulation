"""
Nhom Y1 (2026-07-07) - Mduc chi ra dung: ket luan "chua du manh ghep" ma dung tim tiep la
mau thuan logic. Sua lai: "search closed" truoc day chi dung tren cac gia dinh da thu
(REVERSAL_WINDOW=5 bar co dinh cho MOI test tu S/U/W/X), CHUA thu 1 huong duoc chinh
paper doc lap Mesfin (2026, arXiv:2605.04004) chi ra ro: trong toan bo 14 signal family
OHLCV ho test, 2 "positive control" DUY NHAT hoat dong dung la nhung cai dung REGIME
CLASSIFICATION + THOI GIAN GIU LENH DAI HON (12-15 bar / 60-75 phut), khac han 1-6 bar ma
da so retail/du an nay dang dung. Day la 1 domain-lens that (con nguoi: quy mo thoi gian
tac nhan) chua duoc thu, khong phai lap lai test cu.

PRE-REGISTERED: giu NGUYEN logic wick_ratio_down tu test_group_s1 (quintile 80%, SL=2xATR,
entry tai close), CHI thay REVERSAL_WINDOW tu 5 -> {10, 12, 15, 20} (dai theo dung khuyen
nghi Mesfin, khong search tu do). Bao cao R gop + R rong (Standard $0.24) cho MOI window,
KHONG chi chon window "dep nhat" - trinh bay toan bo hinh dang.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
WINDOWS = [5, 10, 12, 15, 20]  # 5 = baseline da biet, con lai theo Mesfin
COST_STANDARD = 0.24
QUINTILE = 0.20
RANDOM_SEED = 42
N_PERMUTATION = 2000


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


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
    total_range = h - l
    valid_range = total_range > 1e-9
    lower_wick = np.minimum(o, c) - l
    wick_ratio_down = np.where(valid_range, lower_wick / np.where(valid_range, total_range, 1), np.nan)

    q_down_thresh = np.nanquantile(wick_ratio_down[valid_range], 1 - QUINTILE)
    print(f"Nguong quintile: wick_ratio_down >= {q_down_thresh:.4f}\n")

    def simulate_fade_R(entry_bar, atr_val, window):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None, None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        window_end = min(entry_bar + window, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if l[j] <= sl_price:
                return -1.0, sl_dist
        exit_price = c[window_end]
        return (exit_price - entry_price) / sl_dist, sl_dist

    print("=== wick_ratio_down (long, fade quintile 80%) - R theo do dai giu lenh ===\n")
    for window in WINDOWS:
        Rs_gross, sl_dists = [], []
        for i in range(n):
            if not valid_range[i] or np.isnan(wick_ratio_down[i]) or atr[i] <= 0 or np.isnan(atr[i]):
                continue
            if wick_ratio_down[i] < q_down_thresh:
                continue
            r, sl_dist = simulate_fade_R(i, atr[i], window)
            if r is not None:
                Rs_gross.append(r)
                sl_dists.append(sl_dist)
        Rs_gross = np.array(Rs_gross)
        sl_dists = np.array(sl_dists)
        p_gross = permutation_p_mean(Rs_gross)
        Rs_net = Rs_gross - COST_STANDARD / sl_dists
        p_net = permutation_p_mean(Rs_net)
        tag = " (baseline cu)" if window == 5 else ""
        flag_g = " <-- p<0.05" if p_gross < 0.05 else ""
        flag_n = " <-- p<0.05" if p_net < 0.05 else ""
        print(f"--- window={window} bar{tag}: n={len(Rs_gross)} ---")
        print(f"  R gop TB={Rs_gross.mean():+.4f}R  win={100*(Rs_gross>0).mean():.1f}%  p={p_gross:.4f}{flag_g}")
        print(f"  R rong TB (Standard $0.24)={Rs_net.mean():+.4f}R  win={100*(Rs_net>0).mean():.1f}%  p={p_net:.4f}{flag_n}")
        print()


if __name__ == "__main__":
    main()
