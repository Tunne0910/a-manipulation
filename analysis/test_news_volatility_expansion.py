"""Domain tin tuc (tiep) - gia thuyet N2: BIEN DONG (khong phai huong) mo rong ro ret sau
gio cong bo tin tuc so voi thoi diem ngau nhien - day la phat hien on dinh nhat trong
literature (thong tin cong khai -> spike thanh khoan/bien dong), khong can gia thuyet ve
HUONG (N1 da test, khong co y nghia). Neu bien dong that su lon hon, co the khai thac bang
chien luoc "straddle breakout" (dat lenh buy-stop/sell-stop 2 phia truoc gio tin, khong can
du doan huong) - khac han logic directional cua Nhom H/G1/G2.

Metric: range chuan hoa ATR = (max(high) - min(low)) trong K bar SAU bar su kien, chia ATR
tai bar su kien. So sanh REAL (quanh tin) vs PLACEBO (thoi diem ngau nhien).

Chay: python test_news_volatility_expansion.py > results_news_volatility_expansion.txt
"""
import sys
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
RANDOM_SEED = 42
N_PLACEBO = 3000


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
                event_bars.append((idx, name))
    return event_bars


def run_one(fname, label, cutoff, freq_minutes, K_list):
    df = pd.read_csv(DATA_DIR / fname, parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    if cutoff:
        df = df[df["time"] >= pd.Timestamp(cutoff, tz="UTC")]
    df = df.sort_values("time").reset_index(drop=True)
    df["time_naive"] = df["time"].dt.tz_localize(None)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    atr_mean = np.nanmean(atr)

    event_bars = sorted(set(load_event_bars(df["time_naive"], freq_minutes)))
    event_idx = [b for b, name in event_bars]

    print(f"\n{'#'*90}\n# {label} - n bar={n}, ATR TB=${atr_mean:.4f}, so su kien={len(event_idx)}\n{'#'*90}")

    rng = np.random.default_rng(RANDOM_SEED)
    placebo_idx = rng.integers(0, n, size=N_PLACEBO)

    for K in K_list:
        def compute_range(idx_list):
            vals = []
            for b in idx_list:
                b_end = b + K
                if b_end >= n or b < 0 or atr[b] <= 0 or np.isnan(atr[b]):
                    continue
                rng_val = high[b:b_end + 1].max() - low[b:b_end + 1].min()
                vals.append(rng_val / atr[b])
            return np.array(vals)

        real_vals = compute_range(event_idx)
        placebo_vals = compute_range(list(placebo_idx))

        if len(real_vals) < 10 or len(placebo_vals) < 10:
            print(f"K={K}: KHONG DU DU LIEU")
            continue

        u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
        t_stat, t_p = stats.ttest_ind(real_vals, placebo_vals, equal_var=False, alternative="greater")
        edge_atr = real_vals.mean() - placebo_vals.mean()
        edge_dollar = edge_atr * atr_mean
        ratio_mult = real_vals.mean() / placebo_vals.mean() if placebo_vals.mean() != 0 else float("nan")
        print(f"\nK={K} bar: REAL n={len(real_vals)} range/ATR mean={real_vals.mean():.4f} | "
              f"PLACEBO n={len(placebo_vals)} range/ATR mean={placebo_vals.mean():.4f} | boi so={ratio_mult:.2f}x")
        print(f"  chenh lech=${edge_dollar:+.4f}  Mann-Whitney p={u_p:.2e}  Welch p={t_p:.2e}")


def main():
    run_one("xauusd_h1.csv", "H1", "2017-02-27", 60, K_list=[1, 2, 3])
    run_one("xauusd_m5.csv", "M5", None, 5, K_list=[1, 3, 6, 12])


if __name__ == "__main__":
    main()
