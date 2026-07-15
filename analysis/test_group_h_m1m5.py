"""Nhom H tren M1/M5 - lap lai dung phuong phap da dung o H1 (test_group_h_continuation_placebo.py),
placebo chuan G1 (muc gia ngau nhien qua dung pipeline broken_at), khong doi cach lam.

GIOI HAN DA BIET (nhac lai tu phase3b_step1_results.md): M1 chi ~3.4 thang (1 regime),
M5 ~16.9 thang (1 khoang lien tuc) - ket qua o day la SO BO.

Chay: python test_group_h_m1m5.py > results_group_h_m1m5.txt
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ATR_PERIOD = 14
N_LIST = [1, 3, 5, 10, 20]
N_RANDOM_LEVELS = 15000
RANDOM_SEED = 42


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def mfe_normalized(break_bar, direction, Nn, high, low, close, atr, n):
    window_end = min(break_bar + Nn + 1, n)
    if window_end <= break_bar + 1 or atr[break_bar] <= 0 or np.isnan(atr[break_bar]):
        return None
    if direction == "high":
        mfe = high[break_bar + 1: window_end].max() - close[break_bar]
    else:
        mfe = close[break_bar] - low[break_bar + 1: window_end].min()
    return mfe / atr[break_bar]


def run_one(freq, label):
    df = pd.read_csv(DATA_DIR / f"xauusd_{freq}.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.sort_values("time").reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    tick_volume = df["tick_volume"].values
    spread = df["spread"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    median_volume = np.median(tick_volume)
    price_min, price_max = close.min(), close.max()

    print(f"\n\n{'#'*90}\n# KHUNG {label} - {df['time'].min()} -> {df['time'].max()} ({n} bar) "
          f"- median tick_volume={median_volume:.1f}\n{'#'*90}")

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]
    print(f"So swing high: {len(sh_idx)}, swing low: {len(sl_idx)}")

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n and tick_volume[b] >= median_volume:
                breaks.append((b, direction))
        return breaks

    real_events = collect_breaks(sh_idx, high[sh_idx], "high") + collect_breaks(sl_idx, low[sl_idx], "low")
    print(f"So swing break volume CAO (REAL): {len(real_events)}")

    rng = np.random.default_rng(RANDOM_SEED)
    entrance_indices = rng.integers(0, max(n - 50, 1), size=N_RANDOM_LEVELS)
    placebo_events = []
    for idx in entrance_indices:
        ref_price = float(rng.uniform(price_min, price_max))
        direction = rng.choice(["high", "low"])
        b = broken_at(idx, ref_price, direction, close)
        if b < n and tick_volume[b] >= median_volume:
            placebo_events.append((b, direction))
    print(f"So muc gia ngau nhien bi pha + volume cao (PLACEBO): {len(placebo_events)}")

    section(f"[{label}] MFE chuan hoa ATR: swing that (REAL) vs muc gia ngau nhien (PLACEBO)")
    for Nn in N_LIST:
        real_vals = np.array([v for (b, d) in real_events if (v := mfe_normalized(b, d, Nn, high, low, close, atr, n)) is not None])
        placebo_vals = np.array([v for (b, d) in placebo_events if (v := mfe_normalized(b, d, Nn, high, low, close, atr, n)) is not None])
        if len(real_vals) < 10 or len(placebo_vals) < 10:
            print(f"N={Nn}: KHONG DU DU LIEU")
            continue
        u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
        t_stat, t_p = stats.ttest_ind(real_vals, placebo_vals, equal_var=False, alternative="greater")
        print(f"\nN={Nn}: REAL n={len(real_vals)}, mean={real_vals.mean():.4f} ATR | "
              f"PLACEBO n={len(placebo_vals)}, mean={placebo_vals.mean():.4f} ATR | "
              f"chenh lech={real_vals.mean()-placebo_vals.mean():+.4f} ATR")
        print(f"       Mann-Whitney p={u_p:.3e}   Welch t-test p={t_p:.3e}")

    # so sanh ATR trung binh vs spread trung binh (chi phi thuc te) - GIONG cach da lam o H1
    section(f"[{label}] Doi chieu chi phi: ATR(14) trung binh vs spread trung binh (field 'spread', so unique de danh gia do tin cay)")
    print(f"ATR(14) trung binh toan mau: {np.nanmean(atr):.4f}")
    print(f"Spread trung binh (point): {spread.mean():.2f}, so unique values: {len(np.unique(spread))} "
          f"(nhieu unique = du lieu bien thien that, dang tin hon)")


def main():
    for freq, label in [("m5", "M5"), ("m1", "M1")]:
        run_one(freq, label)


if __name__ == "__main__":
    main()
