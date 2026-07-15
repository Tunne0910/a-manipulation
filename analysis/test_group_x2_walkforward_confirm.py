"""
Nhom X2 (2026-07-06) - Kiem tra ky luat walk-forward cho phat hien Nhom X1 (wick_ratio_down
manh hon trong regime bien dong CAO, p=0.012 in-sample). Sau nhieu lan cat du lieu trong
phien nay (O1/P1/R1/W1/X1), rui ro "garden of forking paths" da tang len - CAN mot kiem
tra out-of-sample THAT (khong chi in-sample) truoc khi coi day la phat hien dang tin.

PRE-REGISTERED: chia H1 THEO THOI GIAN (khong random) - train 2017-2021 (dinh nghia
tercile threshold TREN TAP TRAIN), test 2022-2026 (ap dung DUNG threshold da hoc tu train,
KHONG tinh lai tren test) - dung walk-forward, khong overlap voi cach chia da dung o Nhom X1
(X1 dung toan bo mau tinh percentile 1 lan, khong phai walk-forward that).
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

DATA_DIR = Path(".") / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SPLIT = pd.Timestamp("2022-01-01", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
QUINTILE = 0.20
REGIME_ROLLING = 200
N_PERMUTATION = 2000
RANDOM_SEED = 42

def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1); prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values

def permutation_p_mean(vals, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    vals = np.array(vals)
    if len(vals) < 5:
        return np.nan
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
    time_arr = df["time"].values
    n = len(df)
    atr = compute_atr(h, l, c, ATR_PERIOD)
    atr_roll_median = pd.Series(atr).rolling(REGIME_ROLLING).median().shift(1).values
    regime_ratio = atr / atr_roll_median

    total_range = h - l
    valid_range = total_range > 1e-9
    lower_wick = np.minimum(o, c) - l
    wick_down = np.where(valid_range, lower_wick / np.where(valid_range, total_range, 1), np.nan)

    train_mask = time_arr < np.datetime64(SPLIT)
    test_mask = ~train_mask

    # Nguong HOC TU TRAIN, ap dung nguyen cho test (khong tinh lai tren test)
    q_wick_train = np.nanquantile(wick_down[valid_range & train_mask], 1 - QUINTILE)
    valid_regime_train = ~np.isnan(regime_ratio) & (atr_roll_median > 0) & train_mask
    q66_regime_train = np.nanquantile(regime_ratio[valid_regime_train], 2/3)

    print(f"Train: {train_mask.sum()} bar (2017-2021)  |  Test: {test_mask.sum()} bar (2022-2026)")
    print(f"Nguong hoc tu TRAIN: wick_ratio_down quintile>={q_wick_train:.4f}  regime_ratio tercile-cao>={q66_regime_train:.4f}\n")

    def simulate_fade(entry_bar, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if l[j] <= sl_price: return -1.0
        exit_price = c[window_end]
        return (exit_price - entry_price) / sl_dist

    def eval_mask(mask, label):
        idx = np.where(mask)[0]
        Rs = []
        for b in idx:
            if not valid_range[b] or np.isnan(wick_down[b]) or atr[b] <= 0 or np.isnan(atr[b]):
                continue
            r = simulate_fade(b, atr[b])
            if r is not None:
                Rs.append(r)
        Rs = np.array(Rs)
        if len(Rs) < 5:
            print(f"{label}: n={len(Rs)} qua it"); return
        p = permutation_p_mean(Rs)
        flag = " <-- p<0.05" if p < 0.05 else ""
        print(f"{label}: n={len(Rs)}  R gop TB={Rs.mean():+.4f}R  win={100*(Rs>0).mean():.1f}%  p={p:.4f}{flag}")

    wick_cond = valid_range & ~np.isnan(wick_down) & (wick_down >= q_wick_train)
    regime_cond = ~np.isnan(regime_ratio) & (regime_ratio >= q66_regime_train)

    print("=== TRAIN (2017-2021, chi de doi chieu - KHONG dung lam bang chung) ===")
    eval_mask(train_mask & wick_cond, "  wick_ratio_down don le (train)")
    eval_mask(train_mask & wick_cond & regime_cond, "  wick_ratio_down + regime cao (train)")

    print("\n=== TEST THAT SU (2022-2026, out-of-sample, nguong da hoc tu train) ===")
    eval_mask(test_mask & wick_cond, "  wick_ratio_down don le (test)")
    eval_mask(test_mask & wick_cond & regime_cond, "  wick_ratio_down + regime cao (test)")

if __name__ == "__main__":
    main()
