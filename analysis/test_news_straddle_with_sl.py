"""Nhom I - buoc quyet dinh: them stop-loss (ATR-based) cho straddle breakout (I3), vi
backtest goc KHONG co SL - lenh te nhat quan sat duoc la -$97.69 (137 lenh, H1) - rui ro
duoi khong gioi han, khong chap nhan duoc voi von $200. Test lai edge SAU KHI co SL, xem
con giu duoc bao nhieu (ky vong giam vi 1 so lenh thang tiem nang se bi cat som truoc khi
dao chieu ve dung huong), va quan trong hon: gioi han duoc duoi mat toi da.

SL = entry_price -+ SL_ATR_MULT * atr[b] (b = bar su kien, ATR TRUOC luc vao lenh, khong
nhin truoc). Kiem tra trong tung bar tu entry_bar+1 den entry_bar+N: neu gia cham SL truoc,
dong lenh tai SL (lo co dinh); neu khong, dong tai close[entry_bar+N] nhu cu.

Chay: python test_news_straddle_with_sl.py > results_news_straddle_with_sl.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
RELEASE_TIME_ET = {"nfp": (8, 30), "cpi": (8, 30), "fomc": (14, 0)}
ATR_PERIOD = 14
LIVE_SPREAD_DOLLAR = 0.24
SL_ATR_MULTS = [1.0, 1.5, 2.0, 3.0, 99.0]  # 99.0 = khong SL (doi chieu voi ban goc)


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def load_event_bars(df_time, freq_minutes):
    sorted_times = df_time.values
    event_bars = []
    for name in ["nfp", "cpi", "fomc"]:
        fname = "fomc_dates.csv" if name == "fomc" else f"{name}_release_dates.csv"
        dts = pd.read_csv(DATA_DIR / fname, parse_dates=["date"])
        hour, minute = RELEASE_TIME_ET[name]
        for d in dts["date"]:
            local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=ET)
            utc_dt = local_dt.tz_convert(UTC)
            bar_start = utc_dt.floor(f"{freq_minutes}min" if freq_minutes < 60 else "h")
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
    # kiem tra tung bar SAU entry_bar, xem co cham SL truoc khi het N bar khong
    # (dung high/low trong bar do de kiem tra cham, gia dinh gia co the cham
    # SL trong bar bat ky truoc khi dong o bar entry_bar+N)
    for j in range(entry_bar, exit_bar_max + 1):
        if direction == 1:
            if low[j] <= sl_price:
                return sl_price - entry_price  # lo co dinh dung SL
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

    event_idx = load_event_bars(df["time_naive"], 60)
    print(f"H1: n bar={n}, ATR TB=${atr_mean:.4f}, so su kien={len(event_idx)}")

    for K, Nn in [(1, 1), (2, 10)]:
        print(f"\n{'#'*80}\nK={K}, N={Nn}\n{'#'*80}")
        for sl_mult in SL_ATR_MULTS:
            vals = np.array([v for b in event_idx if (v := straddle_with_sl(b, K, Nn, sl_mult, high, low, close, atr, n)) is not None])
            net = vals - LIVE_SPREAD_DOLLAR
            label = "KHONG SL (doi chieu)" if sl_mult >= 99 else f"SL={sl_mult}x ATR (${sl_mult*atr_mean:.2f})"
            print(f"\n{label}: n={len(vals)}, PnL rong TB=${net.mean():+.3f}, median=${np.median(net):+.3f}, "
                  f"win rate={100*(net>0).mean():.1f}%, min=${net.min():.2f}, p1={np.percentile(net,1):.2f}, p5={np.percentile(net,5):.2f}")


if __name__ == "__main__":
    main()
