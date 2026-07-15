"""Kiem tra decluster CHO CA 3 KHUNG (H1/M5/M1), CA 2 metric (MFE va realized-exit) -
vi phat hien overlap nghiem trong (median gap=1 bar) khong chi rieng M1, ma CA H1/M5 cung
vay. Day la buoc quyet dinh cuoi cung truoc khi ket luan Nhom H co con gi song sot khong.

Chay: python test_group_h_declustered_all.py > results_group_h_declustered_all.txt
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
N_RANDOM_LEVELS = 15000
RANDOM_SEED = 42
LIVE_SPREAD_DOLLAR = 0.24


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


def realized_return_normalized(break_bar, direction, Nn, close, atr, n):
    exit_bar = break_bar + Nn
    if exit_bar >= n or atr[break_bar] <= 0 or np.isnan(atr[break_bar]):
        return None
    if direction == "high":
        r = close[exit_bar] - close[break_bar]
    else:
        r = close[break_bar] - close[exit_bar]
    return r / atr[break_bar]


def decluster(events, min_gap):
    events_sorted = sorted(events, key=lambda x: x[0])
    kept = []
    last_bar = -10**9
    for b, d in events_sorted:
        if b - last_bar >= min_gap:
            kept.append((b, d))
            last_bar = b
    return kept


def run_one(fname, label, cutoff, N_LIST):
    df = pd.read_csv(DATA_DIR / fname, parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    if cutoff:
        df = df[df["time"] >= pd.Timestamp(cutoff, tz="UTC")]
    df = df.sort_values("time").reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    tick_volume = df["tick_volume"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    atr_mean = np.nanmean(atr)
    median_volume = np.median(tick_volume)
    price_min, price_max = close.min(), close.max()

    print(f"\n{'#'*90}\n# {label} - ATR TB=${atr_mean:.4f}\n{'#'*90}")

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n and tick_volume[b] >= median_volume:
                breaks.append((b, direction))
        return breaks

    real_events_all = collect_breaks(sh_idx, high[sh_idx], "high") + collect_breaks(sl_idx, low[sl_idx], "low")

    rng = np.random.default_rng(RANDOM_SEED)
    entrance_indices = rng.integers(0, max(n - 50, 1), size=N_RANDOM_LEVELS)
    placebo_events_all = []
    for idx in entrance_indices:
        ref_price = float(rng.uniform(price_min, price_max))
        direction = rng.choice(["high", "low"])
        b = broken_at(idx, ref_price, direction, close)
        if b < n and tick_volume[b] >= median_volume:
            placebo_events_all.append((b, direction))

    for Nn in N_LIST:
        real_dc = decluster(real_events_all, Nn)
        placebo_dc = decluster(placebo_events_all, Nn)

        real_mfe = np.array([v for (b, d) in real_dc if (v := mfe_normalized(b, d, Nn, high, low, close, atr, n)) is not None])
        placebo_mfe = np.array([v for (b, d) in placebo_dc if (v := mfe_normalized(b, d, Nn, high, low, close, atr, n)) is not None])
        real_re = np.array([v for (b, d) in real_dc if (v := realized_return_normalized(b, d, Nn, close, atr, n)) is not None])
        placebo_re = np.array([v for (b, d) in placebo_dc if (v := realized_return_normalized(b, d, Nn, close, atr, n)) is not None])

        print(f"\n--- N={Nn} (decluster gap>={Nn}): REAL n={len(real_dc)} (tu {len(real_events_all)}), "
              f"PLACEBO n={len(placebo_dc)} (tu {len(placebo_events_all)}) ---")

        if len(real_mfe) >= 10 and len(placebo_mfe) >= 10:
            _, p_mfe = stats.mannwhitneyu(real_mfe, placebo_mfe, alternative="greater")
            edge = (real_mfe.mean() - placebo_mfe.mean()) * atr_mean
            print(f"  MFE:           edge=${edge:+.4f}  p={p_mfe:.4f}  {'EDGE>SPREAD' if edge>LIVE_SPREAD_DOLLAR else 'khong du spread'}")
        else:
            print("  MFE: khong du du lieu")

        if len(real_re) >= 10 and len(placebo_re) >= 10:
            _, p_re = stats.mannwhitneyu(real_re, placebo_re, alternative="greater")
            edge = (real_re.mean() - placebo_re.mean()) * atr_mean
            print(f"  Realized-exit: edge=${edge:+.4f}  p={p_re:.4f}  {'EDGE>SPREAD' if edge>LIVE_SPREAD_DOLLAR else 'khong du spread'}")
        else:
            print("  Realized-exit: khong du du lieu")


def main():
    run_one("xauusd_h1.csv", "H1", "2017-02-27", [1, 3])
    run_one("xauusd_m5.csv", "M5", None, [1, 3])
    run_one("xauusd_m1.csv", "M1", None, [3, 5, 10, 20])


if __name__ == "__main__":
    main()
