"""Nhom I mo rong - test I2 (bien dong mo rong) + I3/I5 (straddle + SL=2xATR) tren 3 loai
tin moi: Jobless Claims (hang tuan), PPI, Retail Sales - dung LAI CHINH XAC phuong phap da
dung cho NFP/CPI/FOMC (test_news_volatility_expansion.py, test_news_straddle_with_sl.py),
khong doi dinh nghia. Muc dich: kiem tra domain co generalize sang cac tin khac khong, va
neu co, tang dang ke tan suat giao dich/thang.

Chay: python test_news_extended_events.py > results_news_extended_events.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
ATR_PERIOD = 14
LIVE_SPREAD_DOLLAR = 0.24
RANDOM_SEED = 42
N_PLACEBO = 3000

EVENT_FILES = {
    "jobless_claims": ("jobless_claims_release_dates.csv", (8, 30)),
    "ppi": ("ppi_release_dates.csv", (8, 30)),
    "retail_sales": ("retail_sales_release_dates.csv", (8, 30)),
}


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def load_event_bars(df_time, fname, hour, minute):
    sorted_times = df_time.values
    dts = pd.read_csv(DATA_DIR / fname, parse_dates=["date"])
    event_bars = []
    for d in dts["date"]:
        local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=ET)
        utc_dt = local_dt.tz_convert(UTC)
        bar_start = utc_dt.floor("h")
        idx = np.searchsorted(sorted_times, np.datetime64(bar_start.tz_localize(None)))
        if 0 <= idx < len(sorted_times):
            event_bars.append(idx)
    return sorted(set(event_bars))


def straddle_with_sl(b, K, N, sl_mult, high, low, close, atr, n):
    if b < 1 or b + K + N >= n or atr[b] <= 0 or np.isnan(atr[b]):
        return None
    pre_high = high[b - 1]
    pre_low = low[b - 1]
    entry_bar = None
    direction = None
    entry_price = None
    for j in range(b, b + K):
        bh = high[j] >= pre_high
        bl = low[j] <= pre_low
        if bh and bl:
            return None
        if bh:
            entry_bar, direction, entry_price = j, 1, pre_high
            break
        if bl:
            entry_bar, direction, entry_price = j, -1, pre_low
            break
    if entry_bar is None:
        return None
    sl_dist = sl_mult * atr[b]
    sl_price = entry_price - direction * sl_dist
    exit_bar_max = entry_bar + N
    if exit_bar_max >= n:
        return None
    for j in range(entry_bar, exit_bar_max + 1):
        if direction == 1:
            if low[j] <= sl_price:
                return sl_price - entry_price
        else:
            if high[j] >= sl_price:
                return entry_price - sl_price
    return (close[exit_bar_max] - entry_price) * direction


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= pd.Timestamp("2017-02-27", tz="UTC")].sort_values("time").reset_index(drop=True)
    df["time_naive"] = df["time"].dt.tz_localize(None)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    atr_mean = np.nanmean(atr)

    rng = np.random.default_rng(RANDOM_SEED)
    placebo_idx = rng.integers(1, n, size=N_PLACEBO)

    for label, (fname, (hh, mm)) in EVENT_FILES.items():
        event_idx = load_event_bars(df["time_naive"], fname, hh, mm)
        gaps = np.diff(np.array(event_idx)) if len(event_idx) > 1 else np.array([999])
        print(f"\n{'#'*90}\n# {label} — n su kien trong mau H1={len(event_idx)}, gap median={np.median(gaps):.0f} bar "
              f"(so voi cua so N toi da du dinh dung, kiem tra overlap)\n{'#'*90}")

        # I2: bien dong mo rong
        for K in [1, 2, 3]:
            def compute_range(idx_list):
                vals = []
                for b in idx_list:
                    b_end = b + K
                    if b_end >= n or b < 0 or atr[b] <= 0 or np.isnan(atr[b]):
                        continue
                    r = high[b:b_end + 1].max() - low[b:b_end + 1].min()
                    vals.append(r / atr[b])
                return np.array(vals)
            real_vals = compute_range(event_idx)
            placebo_vals = compute_range(list(placebo_idx))
            if len(real_vals) < 10:
                continue
            u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
            print(f"  [I2] K={K}: REAL range/ATR mean={real_vals.mean():.3f} vs PLACEBO={placebo_vals.mean():.3f} "
                  f"(boi so {real_vals.mean()/placebo_vals.mean():.2f}x), p={u_p:.3e}")

        # I3+I5: straddle + SL=2xATR
        for K, Nn in [(1, 1), (2, 10)]:
            vals = np.array([v for b in event_idx if (v := straddle_with_sl(b, K, Nn, 2.0, high, low, close, atr, n)) is not None])
            if len(vals) < 10:
                print(f"  [I3+SL] K={K},N={Nn}: KHONG DU DU LIEU (n={len(vals)})")
                continue
            net = vals - LIVE_SPREAD_DOLLAR
            placebo_vals2 = np.array([v for b in placebo_idx if (v := straddle_with_sl(b, K, Nn, 2.0, high, low, close, atr, n)) is not None])
            u_stat, u_p = stats.mannwhitneyu(vals, placebo_vals2, alternative="greater") if len(placebo_vals2) >= 10 else (None, float("nan"))
            print(f"  [I3+SL=2xATR] K={K},N={Nn}: n={len(vals)}, PnL rong TB=${net.mean():+.3f}, median=${np.median(net):+.3f}, "
                  f"win rate={100*(net>0).mean():.1f}%, min=${net.min():.2f}, p={u_p:.3e}")


if __name__ == "__main__":
    main()
