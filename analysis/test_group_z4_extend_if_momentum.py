"""
Nhom Z4 (2026-07-07) - Ma hoa dung y Mduc: khong phai TP cung 2R/3R, ma la "tiep tuc theo
doi, giu lenh huong toi 2-3R NEU da con tot, cat neu da yeu di" - bien "theo doi" thanh 1
quy tac VIET RA DUOC thay vi cam tinh thuan tuy.

Quy tac "extend-if-momentum" (dinh nghia TRUOC):
- Baseline: SL=2xATR, checkpoint dau tien tai bar 5 (dung nhu S1).
- Tai bar 5, NEU chua bi SL VA dang lai (unrealized R > 0): kiem tra da - neu close hien
  tai > close cach 2 bar truoc (con dang tang), TIEP TUC giu, kiem tra lai o bar tiep theo
  (tung bar mot), toi da 15 bar tong cong (theo dung khuyen nghi Mesfin, gioi han rui ro
  mo). Thoat NGAY neu da yeu (close khong cao hon 2 bar truoc) hoac SL bi cham.
- NEU tai bar 5 dang lo hoac chua co lai: thoat dung nhu baseline (khong extend).

BAT BUOC placebo (bai hoc Nhom Y): ap dung DUNG quy tac extend nay cho long NGAU NHIEN
(khong dieu kien wick_ratio) - neu placebo cung "tot len" tuong tu, day chi la drift dai
han cua gold duoc cau hinh lai, khong phai gia tri that cua "theo doi da".
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(".") / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
BASE_WINDOW = 5
MAX_WINDOW = 15
COST_STANDARD = 0.24
QUINTILE = 0.20
RANDOM_SEED = 42
N_PERMUTATION = 2000
N_RANDOM_SAMPLE = 11000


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

    def simulate_extend(entry_bar, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        base_end = min(entry_bar + BASE_WINDOW, n - 1)

        # buoc 1: kiem tra SL trong cua so goc 5 bar
        for j in range(entry_bar + 1, base_end + 1):
            if l[j] <= sl_price:
                return -1.0

        unrealized_R = (c[base_end] - entry_price) / sl_dist
        if unrealized_R <= 0:
            return unrealized_R  # dung nhu baseline, khong extend khi khong lai

        # buoc 2: extend tung bar, kiem tra da (close hien tai > close 2 bar truoc)
        j = base_end
        max_end = min(entry_bar + MAX_WINDOW, n - 1)
        while j < max_end:
            j_next = j + 1
            if l[j_next] <= sl_price:
                return -1.0
            if c[j_next] <= c[j_next - 2]:  # da yeu di -> thoat ngay tai gia dong bar nay
                return (c[j_next] - entry_price) / sl_dist
            j = j_next
        return (c[max_end] - entry_price) / sl_dist  # het han muc 15 bar

    idx_all = np.where(valid_range & ~np.isnan(wick_ratio_down) & (wick_ratio_down >= q_thresh))[0]
    idx_all = idx_all[idx_all + MAX_WINDOW + 1 < n]

    def eval_rule(indices, label, simulate_fn):
        Rs, sl_dists = [], []
        for i in indices:
            r = simulate_fn(i, atr[i])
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
        print(f"--- {label} ---")
        print(f"  n={len(Rs)}  R gop TB={Rs.mean():+.4f}R  win={100*(Rs>0).mean():.1f}%  p={p_gross:.4f}{flag_g}")
        print(f"  R rong (Standard $0.24)={Rs_net.mean():+.4f}R  p={p_net:.4f}{flag_n}")
        print()

    print(f"So event: n={len(idx_all)}\n")
    eval_rule(idx_all, "wick_ratio_down + extend-if-momentum (toi da 15 bar)", simulate_extend)

    print("=== PLACEBO bat buoc: long NGAU NHIEN, CUNG quy tac extend ===")
    rng = np.random.default_rng(RANDOM_SEED)
    valid_idx = np.where((atr > 0) & ~np.isnan(atr))[0]
    valid_idx = valid_idx[valid_idx + MAX_WINDOW + 1 < n]
    rand_idx = rng.choice(valid_idx, size=min(N_RANDOM_SAMPLE, len(valid_idx)), replace=False)
    eval_rule(rand_idx, f"PLACEBO long ngau nhien (n khop={len(rand_idx)}) + extend-if-momentum", simulate_extend)

if __name__ == "__main__":
    main()
