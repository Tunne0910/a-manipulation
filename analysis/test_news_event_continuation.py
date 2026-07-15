"""Domain moi (2026-07-03): tin tuc vi mo theo lich (NFP/CPI/FOMC) - event-time trigger,
KHAC HAN price-action/swing da test truoc do (order flow, VWAP, Nhom H). Nguon hoc thuat:
bien dong vang mo rong dan trong 5-10 phut dau sau cong bo FOMC (ScienceDirect), thong tin
hap thu het trong ~60 phut (ScienceDirect, 62 su kien vi mo). Xem phase3b_domain_map.md muc 6.

Gia thuyet N1: "momentum ban dau" (huong di trong K bar dau sau gio cong bo) co TIEP DIEN
trong N bar tiep theo hay khong - so voi doi chung PLACEBO (cung logic ap dung tai THOI DIEM
NGAU NHIEN, khong phai gio tin tuc) - dung domain/pattern/constraint (working_rules.md #5):
domain chung = "bat ky cu hich K-bar nao cung co the co tiep dien/dao chieu tu nhien"; muc
tieu la do xem tin tuc co TANG THEM tiep dien so voi domain chung hay khong.

Su kien tin tuc THUA (NFP/CPI hang thang, FOMC ~8 lan/nam) -> KHONG bi loi overlap da phat
hien o Nhom H (H4) - se tu kiem tra gap giua su kien de xac nhan.

Chay: python test_news_event_continuation.py > results_news_event_continuation.txt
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
    """Tra ve list index bar (trong df da sap xep theo time tang dan) tuong ung voi gio
    cong bo tin tuc, quy doi ET->UTC DST-aware, lam tron xuong bar gan nhat."""
    time_to_idx = {t: i for i, t in enumerate(df_time)}
    sorted_times = df_time.values  # numpy datetime64 array, da sort
    event_bars = []
    for name in ["nfp", "cpi", "fomc"]:
        fname = "fomc_dates.csv" if name == "fomc" else f"{name}_release_dates.csv"
        dts = pd.read_csv(DATA_DIR / fname, parse_dates=["date"])
        hour, minute = RELEASE_TIME_ET[name]
        for d in dts["date"]:
            local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=ET)
            utc_dt = local_dt.tz_convert(UTC)
            bar_start = utc_dt.floor(f"{freq_minutes}min" if freq_minutes < 60 else "h")
            # tim bar dau tien co time >= bar_start (bar chua hoac ngay sau gio cong bo)
            idx = np.searchsorted(sorted_times, np.datetime64(bar_start.tz_localize(None)))
            if 0 <= idx < len(sorted_times):
                event_bars.append((idx, name))
    return event_bars


def run_one(fname, label, cutoff, freq_minutes, K_list, N_list):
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

    event_bars = load_event_bars(df["time_naive"], freq_minutes)
    event_bars = sorted(set(event_bars))  # loai trung neu 2 tin cung bar
    event_idx = [b for b, name in event_bars]

    print(f"\n{'#'*90}\n# {label} - n bar={n}, ATR TB=${atr_mean:.4f}, so su kien tin tuc tim thay trong mau={len(event_bars)}\n{'#'*90}")

    if len(event_idx) >= 2:
        gaps = np.diff(np.array(sorted(event_idx)))
        print(f"Gap giua su kien tin tuc: median={np.median(gaps):.0f} bar, min={gaps.min()} bar (kiem tra khong bi overlap nhu Nhom H)")

    rng = np.random.default_rng(RANDOM_SEED)
    placebo_idx = rng.integers(0, n, size=N_PLACEBO)

    for K in K_list:
        for Nn in N_list:
            def compute_metric(idx_list):
                vals = []
                for b in idx_list:
                    b1, b2, b3 = b, b + K, b + K + Nn
                    if b3 >= n or b < 0 or atr[b] <= 0 or np.isnan(atr[b]):
                        continue
                    thrust = close[b2] - close[b1]
                    if thrust == 0:
                        continue
                    direction = np.sign(thrust)
                    cont = (close[b3] - close[b2]) * direction
                    vals.append(cont / atr[b])
                return np.array(vals)

            real_vals = compute_metric(event_idx)
            placebo_vals = compute_metric(list(placebo_idx))

            if len(real_vals) < 10 or len(placebo_vals) < 10:
                print(f"K={K}, N={Nn}: KHONG DU DU LIEU (real n={len(real_vals)})")
                continue

            u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
            t_stat, t_p = stats.ttest_ind(real_vals, placebo_vals, equal_var=False, alternative="greater")
            edge_atr = real_vals.mean() - placebo_vals.mean()
            edge_dollar = edge_atr * atr_mean
            print(f"\nK={K} bar thrust, N={Nn} bar continuation: REAL n={len(real_vals)} mean={real_vals.mean():+.4f} ATR | "
                  f"PLACEBO n={len(placebo_vals)} mean={placebo_vals.mean():+.4f} ATR")
            print(f"  chenh lech={edge_atr:+.4f} ATR = ${edge_dollar:+.4f}  Mann-Whitney p={u_p:.4f}  Welch p={t_p:.4f}")


def main():
    # H1: nhieu du lieu nhat (2017-2026), do bang bar H1 (K,N tinh theo GIO)
    run_one("xauusd_h1.csv", "H1", "2017-02-27", 60, K_list=[1], N_list=[1, 3, 5, 10])
    # M5: can chinh nhat voi literature (K,N tinh theo 5-phut)
    run_one("xauusd_m5.csv", "M5", None, 5, K_list=[1, 3], N_list=[1, 3, 6, 12])


if __name__ == "__main__":
    main()
