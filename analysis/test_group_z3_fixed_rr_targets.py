"""
Nhom Z3 (2026-07-07) - Mduc hoi: co the lam ty le R:R ~1:2 hoac 1:3 khong? Truoc day
Nhom Q (G2-as-strategy, item 3-5) da thu TP co dinh nhung CHI o muc 1,0x-2,0x ATR voi
SL=2xATR - tuc R:R toi da 1:1, CHUA TUNG thu TP LON HON SL (1:2/1:3 that). Day la cau hoi
moi, test truoc khi tra loi.

PRE-REGISTERED: giu nguyen entry wick_ratio_down (quintile 80%, logic S1), SL=2xATR (dinh
nghia 1R nhu cu, de so sanh cong bang). Test TP co dinh tai 1R, 2R, 3R - thoat khi TP HOAC
SL cham truoc, HET 5 BAR (KHONG doi cua so - tranh mo lai van de "gia dai han tang" da hoc
o Nhom Y) thi thoat tai gia dong cua bar cuoi (dung nhu baseline).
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
RR_TARGETS = [1.0, 2.0, 3.0]  # R:R = 1:1, 1:2, 1:3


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
    idx_all = np.where(valid_range & ~np.isnan(wick_ratio_down) & (wick_ratio_down >= q_thresh))[0]

    def simulate_fixed_rr(entry_bar, atr_val, rr_mult):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        tp_price = entry_price + rr_mult * sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            hit_sl = l[j] <= sl_price
            hit_tp = h[j] >= tp_price
            if hit_sl and hit_tp:
                return -1.0  # gia dinh xau nhat trong cung 1 bar (giu dung tinh than than trong)
            if hit_sl:
                return -1.0
            if hit_tp:
                return rr_mult
        # het cua so, chua cham TP/SL -> thoat tai gia dong cua bar cuoi (dung baseline)
        return (c[window_end] - entry_price) / sl_dist

    print(f"So event: n={len(idx_all)}, cua so co dinh {REVERSAL_WINDOW} bar (khong doi, tranh drift)\n")
    for rr in RR_TARGETS:
        Rs, sl_dists = [], []
        for i in idx_all:
            r = simulate_fixed_rr(i, atr[i], rr)
            if r is not None:
                Rs.append(r)
                sl_dists.append(SL_MULT * atr[i])
        Rs = np.array(Rs)
        sl_dists = np.array(sl_dists)
        p_gross = permutation_p_mean(Rs)
        Rs_net = Rs - COST_STANDARD / sl_dists
        p_net = permutation_p_mean(Rs_net)
        flag_g = " <-- p<0.05" if p_gross < 0.05 else ""
        flag_n = " <-- p<0.05" if p_net < 0.05 else ""
        print(f"--- TP=SLx{rr:.0f} (R:R = 1:{rr:.0f}) ---")
        print(f"  n={len(Rs)}  R gop TB={Rs.mean():+.4f}R  win={100*(Rs>0).mean():.1f}%  p={p_gross:.4f}{flag_g}")
        print(f"  R rong (Standard $0.24)={Rs_net.mean():+.4f}R  p={p_net:.4f}{flag_n}")
        print()

if __name__ == "__main__":
    main()
