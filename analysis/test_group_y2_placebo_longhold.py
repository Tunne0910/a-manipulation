"""
Nhom Y2 (2026-07-07) - BAT BUOC truoc khi bao cao Y1 la "phat hien that": ket qua Y1 (R
tang manh theo do dai giu lenh, window=20 -> R gop +0.093R, R rong +0.060R) trung UNG VOI
mot loi da biet trong du an (G1): 1 tin hieu trong co ve dac thu co the chi la 1 domain da
Confirmed (o day: XAUUSD tang gia dai han manh, dac biet 2022-2026) mac ao khac. Gia thiet
canh bao: neu CHI CAN long bat ky luc nao va giu cang lau cang lai (do trend chung), thi
"tin hieu" wick_ratio_down khong dac thu gi ca.

PRE-REGISTERED: placebo = long NGAU NHIEN tai n vi tri bat ky (khong dieu kien wick_ratio),
lay so luong THAT (n=11000, giong het Y1) qua permutation ngau nhien vi tri (seed co dinh de
tai lap), roi ap dung CHINH XAC cung ham entry/exit/window nhu Y1. So sanh R gop/rong cua
random long voi wick_ratio_down long o CUNG windows.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
WINDOWS = [5, 10, 12, 15, 20]
COST_STANDARD = 0.24
RANDOM_SEED = 42
N_PERMUTATION = 2000
N_RANDOM_SAMPLE = 11000  # khop chinh xac n cua Y1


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

    valid_entry = (atr > 0) & ~np.isnan(atr)
    valid_idx = np.where(valid_entry)[0]
    valid_idx = valid_idx[valid_idx + 21 < n]  # du cho window=20

    rng = np.random.default_rng(RANDOM_SEED)
    random_positions = rng.choice(valid_idx, size=N_RANDOM_SAMPLE, replace=False)

    def simulate_long_R(entry_bar, atr_val, window):
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        window_end = min(entry_bar + window, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if l[j] <= sl_price:
                return -1.0, sl_dist
        exit_price = c[window_end]
        return (exit_price - entry_price) / sl_dist, sl_dist

    print(f"=== PLACEBO: long NGAU NHIEN (n={N_RANDOM_SAMPLE}, khong dieu kien wick_ratio) ===\n")
    for window in WINDOWS:
        Rs_gross, sl_dists = [], []
        for i in random_positions:
            r, sl_dist = simulate_long_R(i, atr[i], window)
            Rs_gross.append(r)
            sl_dists.append(sl_dist)
        Rs_gross = np.array(Rs_gross)
        sl_dists = np.array(sl_dists)
        p_gross = permutation_p_mean(Rs_gross)
        Rs_net = Rs_gross - COST_STANDARD / sl_dists
        p_net = permutation_p_mean(Rs_net)
        flag_g = " <-- p<0.05" if p_gross < 0.05 else ""
        flag_n = " <-- p<0.05" if p_net < 0.05 else ""
        print(f"--- window={window} bar: n={len(Rs_gross)} ---")
        print(f"  R gop TB (PLACEBO)={Rs_gross.mean():+.4f}R  win={100*(Rs_gross>0).mean():.1f}%  p={p_gross:.4f}{flag_g}")
        print(f"  R rong TB (PLACEBO, Standard $0.24)={Rs_net.mean():+.4f}R  win={100*(Rs_net>0).mean():.1f}%  p={p_net:.4f}{flag_n}")
        print()


if __name__ == "__main__":
    main()
