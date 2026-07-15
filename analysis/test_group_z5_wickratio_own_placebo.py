"""
Nhom Z5 (2026-07-07) - Mduc dung dung: khong duoc ap dung pattern nhu cong thuc ma khong
hieu co che. Ra soat lai: wick_ratio_down (Nhom S, "Confirmed micro-edge that") CHUA BAO
GIO duoc placebo-test DUNG CACH voi CHINH baseline 5-bar window cua no - chi moi lam cross-
timeframe replication (H1 vs M15) va decluster, KHONG lam placebo long-ngau-nhien cho dung
window nay. Manh moi dang ngo: o Nhom Z1, placebo long ngau nhien VOI CUNG 5-bar window
(n=2773, dung cho RSI<30) da cho R gop +0.0317R p=0.018 - CAO HON CA wick_ratio_down tu bao
cao (+0.0152R, n=11000) - chua tung doi chieu truc tiep cung n.

PRE-REGISTERED: placebo long NGAU NHIEN, CHINH XAC n=11000 (khop dung mau wick_ratio_down),
CHINH XAC 5-bar window (khong doi gi khac), so voi bao cao goc cua wick_ratio_down.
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
    q_thresh = np.nanquantile(wick_ratio_down[valid_range], 1 - QUINTILE)
    idx_signal = np.where(valid_range & ~np.isnan(wick_ratio_down) & (wick_ratio_down >= q_thresh))[0]

    def simulate(entry_bar, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if l[j] <= sl_price:
                return -1.0
        return (c[window_end] - entry_price) / sl_dist

    def eval_idx(indices, label):
        Rs, sl_dists = [], []
        for i in indices:
            if atr[i] <= 0 or np.isnan(atr[i]):
                continue
            r = simulate(i, atr[i])
            if r is not None:
                Rs.append(r)
                sl_dists.append(SL_MULT * atr[i])
        Rs = np.array(Rs)
        sl_dists = np.array(sl_dists)
        p_gross = permutation_p_mean(Rs)
        Rs_net = Rs - COST_STANDARD / sl_dists
        p_net = permutation_p_mean(Rs_net)
        flag_g = " <-- p<0.05" if p_gross < 0.05 else ""
        print(f"--- {label} ---")
        print(f"  n={len(Rs)}  R gop TB={Rs.mean():+.4f}R  win={100*(Rs>0).mean():.1f}%  p={p_gross:.4f}{flag_g}")
        print(f"  R rong (Standard $0.24)={Rs_net.mean():+.4f}R  p={p_net:.4f}")
        print()
        return Rs

    print(f"wick_ratio_down: n={len(idx_signal)}\n")
    Rs_signal = eval_idx(idx_signal, "wick_ratio_down THAT (quintile 80%, 5-bar)")

    # Placebo: random, DUNG n=len(idx_signal), CUNG 5-bar window, KHONG dieu kien wick
    rng = np.random.default_rng(RANDOM_SEED)
    valid_idx = np.where((atr > 0) & ~np.isnan(atr))[0]
    valid_idx = valid_idx[valid_idx + REVERSAL_WINDOW + 1 < n]
    rand_idx = rng.choice(valid_idx, size=len(idx_signal), replace=False)
    Rs_placebo = eval_idx(rand_idx, f"PLACEBO long ngau nhien (n khop CHINH XAC={len(rand_idx)}, cung 5-bar)")

    # Them: lap lai placebo voi 5 seed khac de xem co on dinh khong (1 seed co the may man)
    print("=== Placebo lap lai voi 5 seed khac (kiem tra khong phai may ngau nhien 1 lan) ===")
    for seed2 in [1, 2, 3, 4, 5]:
        rng2 = np.random.default_rng(seed2)
        rand_idx2 = rng2.choice(valid_idx, size=len(idx_signal), replace=False)
        Rs2 = []
        for i in rand_idx2:
            r = simulate(i, atr[i])
            if r is not None:
                Rs2.append(r)
        Rs2 = np.array(Rs2)
        print(f"  seed={seed2}: n={len(Rs2)}  R gop TB={Rs2.mean():+.4f}R")

if __name__ == "__main__":
    main()
