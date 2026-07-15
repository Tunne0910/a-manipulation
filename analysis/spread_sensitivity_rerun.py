"""Chay lai chinh xac cau hinh da tao ra con so headline I7/I8 (440 lenh, $2.076,83) -
NFP/CPI/FOMC (K=2,N=10,SL=2.0xATR, tu test_news_straddle_with_sl.py) + Jobless Claims
(K=1,N=1,SL=2.0xATR, tu test_news_extended_events.py) - nhung thay LIVE_SPREAD_DOLLAR co
dinh $0,24 bang cac muc gia lap gian no luc tin ra (2,5x va 3x muc binh thuong, theo dung
spread_verification_report.md/slippage_verification_report.md). KHONG doi logic straddle_
with_sl() - copy nguyen ham tu 2 file goc, chi doi tham so spread truyen vao.

Uu tien 1 (spread THAT tung bar su kien) DA LOAI - kiem tra truc tiep spread field trong
data/xauusd_h1.csv tai 759 bar su kien vs 5000 bar ngau nhien: mean=212,6 vs 214,5 diem -
gan nhu GIONG HET nhau, khong co dau hieu gian no that luc tin ra trong du lieu lich su nay
(khop voi phat hien cu o spread_verification_report.md rang truong 'spread' trong CSV lich
su khong dang tin, chi la gia tri mac dinh cua broker, khong phai spread that da ghi nhan).
Vi vay dung Uu tien 2 (sensitivity analysis).

Chay: python spread_sensitivity_rerun.py
"""
import numpy as np
import pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
SPREAD_LEVELS = {"binh thuong (goc, $0.24)": 0.24, "2.5x binh thuong ($0.60)": 0.60, "3x binh thuong ($0.72)": 0.72}


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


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


def load_event_bars_nfp_cpi_fomc(df_time):
    sorted_times = df_time.values
    event_bars = []
    RELEASE_TIME_ET = {"nfp": (8, 30), "cpi": (8, 30), "fomc": (14, 0)}
    for name in ["nfp", "cpi", "fomc"]:
        fname = "fomc_dates.csv" if name == "fomc" else f"{name}_release_dates.csv"
        dts = pd.read_csv(DATA_DIR / fname, parse_dates=["date"])
        hour, minute = RELEASE_TIME_ET[name]
        for d in dts["date"]:
            local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=ET)
            utc_dt = local_dt.tz_convert(UTC)
            bar_start = utc_dt.floor("h")
            idx = np.searchsorted(sorted_times, np.datetime64(bar_start.tz_localize(None)))
            if 0 <= idx < len(sorted_times):
                event_bars.append(idx)
    return sorted(set(event_bars))


def load_event_bars_claims(df_time):
    sorted_times = df_time.values
    dts = pd.read_csv(DATA_DIR / "jobless_claims_release_dates.csv", parse_dates=["date"])
    event_bars = []
    for d in dts["date"]:
        local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=8, minute=30, tz=ET)
        utc_dt = local_dt.tz_convert(UTC)
        bar_start = utc_dt.floor("h")
        idx = np.searchsorted(sorted_times, np.datetime64(bar_start.tz_localize(None)))
        if 0 <= idx < len(sorted_times):
            event_bars.append(idx)
    return sorted(set(event_bars))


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

    macro_idx = load_event_bars_nfp_cpi_fomc(df["time_naive"])
    claims_idx = load_event_bars_claims(df["time_naive"])

    macro_vals = np.array([v for b in macro_idx if (v := straddle_with_sl(b, 2, 10, SL_MULT, high, low, close, atr, n)) is not None])
    claims_vals = np.array([v for b in claims_idx if (v := straddle_with_sl(b, 1, 1, SL_MULT, high, low, close, atr, n)) is not None])
    print(f"NFP/CPI/FOMC (K=2,N=10,SL=2.0xATR): n={len(macro_vals)}")
    print(f"Jobless Claims (K=1,N=1,SL=2.0xATR): n={len(claims_vals)}\n")

    baseline_total = None
    for label, spread in SPREAD_LEVELS.items():
        macro_net = macro_vals - spread
        claims_net = claims_vals - spread
        total_n = len(macro_net) + len(claims_net)
        total_pnl = macro_net.sum() + claims_net.sum()
        if baseline_total is None:
            baseline_total = total_pnl
        eaten = baseline_total - total_pnl
        print(f"=== Spread {label} ===")
        print(f"  NFP/CPI/FOMC: PnL TB=${macro_net.mean():+.3f}, tong=${macro_net.sum():+.2f}")
        print(f"  Claims:       PnL TB=${claims_net.mean():+.3f}, tong=${claims_net.sum():+.2f}")
        print(f"  TONG {total_n} lenh: ${total_pnl:+.2f} (so voi baseline $0.24: an mon them ${eaten:.2f})\n")

    gap_to_explain = 2076.83 - baseline_total  # baseline_total = ket qua khi spread=0.24 (dung nhu Python goc)
    print(f"Khoang chenh can giai thich (Python $2.076,83 vs MQL5 that $355,05... theo bao cao truoc): "
          f"tham chieu, KHONG phai tinh truc tiep tu day (xem file bao cao tong hop de doi chieu chinh xac)")


if __name__ == "__main__":
    main()
