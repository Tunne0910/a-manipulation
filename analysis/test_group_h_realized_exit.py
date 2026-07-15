"""Nhom H - kiem tra bang "realized exit" (dong lenh tai close[break+N], KHONG phai MFE
best-case trong cua so) thay vi MFE - vi MFE do overstate loi thuc te co the thu duoc (can
lenh limit dung dinh gia dinh MFE de chot, khong phai luon fill duoc). Day la buoc quyet
dinh truoc khi tin Nhom H la edge thuc te capturable, khong chi la "co khong gian thuan loi
hon" trong cua so.

Dung LAI CHINH XAC pipeline broken_at + placebo random-price-level (G1-style) da dung o
test_group_h_continuation_placebo.py va test_group_h_m1m5.py - CHI doi metric MFE -> realized
return tai dong bar N (gia dong tai close[break_bar+N] - close[break_bar], huong tuong ung).

Chay: python test_group_h_realized_exit.py > results_group_h_realized_exit.txt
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
POINT = 0.001  # da xac nhan doc lap: XAUUSDm digits=3, point=0.001
LIVE_SPREAD_DOLLAR = 0.24  # da xac nhan doc lap qua tick data + Claude Code report


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def realized_return_normalized(break_bar, direction, Nn, close, atr, n):
    exit_bar = break_bar + Nn
    if exit_bar >= n or atr[break_bar] <= 0 or np.isnan(atr[break_bar]):
        return None
    if direction == "high":
        r = close[exit_bar] - close[break_bar]
    else:
        r = close[break_bar] - close[exit_bar]
    return r / atr[break_bar]


def run_one(freq, label, cutoff=None):
    fname = f"xauusd_{freq}.csv" if freq != "h1" else "xauusd_h1.csv"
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
    median_volume = np.median(tick_volume)
    price_min, price_max = close.min(), close.max()
    atr_mean = np.nanmean(atr)

    print(f"\n\n{'#'*90}\n# KHUNG {label} - {df['time'].min()} -> {df['time'].max()} ({n} bar) "
          f"- ATR(14) trung binh=${atr_mean:.4f}\n{'#'*90}")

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

    real_events = collect_breaks(sh_idx, high[sh_idx], "high") + collect_breaks(sl_idx, low[sl_idx], "low")

    rng = np.random.default_rng(RANDOM_SEED)
    entrance_indices = rng.integers(0, max(n - 50, 1), size=N_RANDOM_LEVELS)
    placebo_events = []
    for idx in entrance_indices:
        ref_price = float(rng.uniform(price_min, price_max))
        direction = rng.choice(["high", "low"])
        b = broken_at(idx, ref_price, direction, close)
        if b < n and tick_volume[b] >= median_volume:
            placebo_events.append((b, direction))

    section(f"[{label}] Realized return (dong tai bar N, KHONG phai MFE): thuc (REAL) vs ngau nhien (PLACEBO)")
    for Nn in N_LIST:
        real_vals = np.array([v for (b, d) in real_events if (v := realized_return_normalized(b, d, Nn, close, atr, n)) is not None])
        placebo_vals = np.array([v for (b, d) in placebo_events if (v := realized_return_normalized(b, d, Nn, close, atr, n)) is not None])
        if len(real_vals) < 10 or len(placebo_vals) < 10:
            print(f"N={Nn}: KHONG DU DU LIEU")
            continue
        u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
        t_stat, t_p = stats.ttest_ind(real_vals, placebo_vals, equal_var=False, alternative="greater")
        edge_atr = real_vals.mean() - placebo_vals.mean()
        edge_dollar = edge_atr * atr_mean
        ratio = edge_dollar / LIVE_SPREAD_DOLLAR if LIVE_SPREAD_DOLLAR else float("nan")
        verdict = "EDGE > SPREAD (thuc) THUC SU" if edge_dollar > LIVE_SPREAD_DOLLAR else "spread > edge -> KHONG lai"
        print(f"\nN={Nn}: REAL n={len(real_vals)}, mean={real_vals.mean():+.4f} ATR | "
              f"PLACEBO n={len(placebo_vals)}, mean={placebo_vals.mean():+.4f} ATR | "
              f"chenh lech={edge_atr:+.4f} ATR = ${edge_dollar:+.4f}")
        print(f"       Mann-Whitney p={u_p:.3e}   Welch t-test p={t_p:.3e}")
        print(f"       So voi spread that ${LIVE_SPREAD_DOLLAR}: ratio={ratio:+.2f}x -> {verdict}")


def main():
    run_one("h1", "H1", cutoff="2017-02-27")
    run_one("m5", "M5")
    run_one("m1", "M1")


if __name__ == "__main__":
    main()
