"""E2 (hypotheses_to_test.md): spread/tick_volume gian ra quanh gio cong bo tin lon
(NFP, CPI, FOMC) so voi cung khung gio cac ngay khong co tin.

NGUONG DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua):
- Gio cong bo chuan (theo gio dia phuong My, xu ly DST dung bang zoneinfo
  America/New_York cho tung ngay cu the, khong hardcode offset UTC co dinh):
    + NFP, CPI: 08:30 ET
    + FOMC: 14:00 ET
  Day la gio cong bo chuan pho bien, KHONG tu chinh theo tung nam du co the co
  ngoai le lich su (vi du FOMC truoc 2011 doi khi 14:15 ET - ngoai pham vi mau nay).
- "Cua so su kien": bar H1 CHUA gio cong bo + bar NGAY SAU (2-bar window) - vi du NFP
  8:30 ET roi vao bar H1 bat dau 8:00 ET (hoac 13:00 GMT / 12:00 GMT tuy DST) + bar
  ke tiep. Chon 2-bar (khong phai 1 bar) vi cua so ±15-30 phut trong hypothesis goc
  co the trai qua ranh gioi bar H1.
- Doi chung: TAT CA bar cung gio-trong-ngay-GMT (sau khi da quy doi timezone cho tung
  ngay), tren cac ngay KHONG co bat ky su kien NFP/CPI/FOMC nao (loai ca ngay truoc/sau
  1 ngay de tranh nhieu tu tin ke can), lay tu toan bo mau da loc.
- Metric: spread (field MT5, KEM CAVEAT do tin cay chua xac minh doc lap - da neu o A2)
  va tick_volume (proxy thay the). Ca 2 deu bao cao, khong chi chon 1 cai dep hon.
- Kiem dinh: Welch t-test + Mann-Whitney (2 phia) so sanh trung binh cua so su kien vs
  doi chung, cho tung loai tin (NFP, CPI, FOMC) rieng va gop chung.

Du lieu: data/xauusd_h1.csv (loc >=2017-02-27), data/nfp_release_dates.csv,
data/cpi_release_dates.csv, data/fomc_dates.csv (da keo qua analysis/fetch_calendar.py,
nguon ALFRED/federalreserve.gov, xem file do cho chi tiet nguon).

Chay: python test_group_e2.py > ../analysis/results_group_e2.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")

RELEASE_TIME_ET = {"nfp": (8, 30), "cpi": (8, 30), "fomc": (14, 0)}


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def load_h1():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    return df


def release_dates_to_utc_bar_starts(name):
    """Voi moi ngay release, tinh gio UTC cua thoi diem cong bo (DST-aware qua
    zoneinfo), roi lam tron XUONG ve dau gio (bar H1 bat dau) - do la bar 'chua'
    thoi diem cong bo."""
    filename = "fomc_dates.csv" if name == "fomc" else f"{name}_release_dates.csv"
    df = pd.read_csv(DATA_DIR / filename, parse_dates=["date"])
    hour, minute = RELEASE_TIME_ET[name]
    utc_bar_starts = []
    for d in df["date"]:
        local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day,
                                 hour=hour, minute=minute, tz=ET)
        utc_dt = local_dt.tz_convert(UTC)
        bar_start = utc_dt.floor("h")
        utc_bar_starts.append(bar_start)
    return pd.Series(utc_bar_starts)


def main():
    h1 = load_h1()
    print(f"So bar H1 (da loc >=2017-02-27): {len(h1)}")

    event_bar_starts = {}
    for name in ["nfp", "cpi", "fomc"]:
        bars = release_dates_to_utc_bar_starts(name)
        bars = bars[(bars >= CUTOFF)]
        event_bar_starts[name] = set(bars)
        print(f"{name}: {len(bars)} ngay release trong pham vi mau, "
              f"vi du 3 ngay dau: {sorted(bars)[:3]}")

    h1 = h1.set_index("time", drop=False)
    all_event_starts = set().union(*event_bar_starts.values())

    # danh dau moi bar: co phai la bar-su-kien (chua thoi diem cong bo) hay bar-ke-tiep
    h1["is_event_bar"] = h1["time"].isin(all_event_starts)
    h1["is_event_next_bar"] = h1["time"].isin({t + pd.Timedelta(hours=1) for t in all_event_starts})
    h1["in_event_window"] = h1["is_event_bar"] | h1["is_event_next_bar"]

    # ngay bi loai khoi doi chung: ngay co su kien +-1 ngay lich (tranh nhieu tu tin ke can)
    event_dates = pd.to_datetime(sorted({t.normalize() for t in all_event_starts}))
    excluded_dates = set()
    for d in event_dates:
        excluded_dates.update([d - pd.Timedelta(days=1), d, d + pd.Timedelta(days=1)])
    h1["date_norm"] = h1["time"].dt.normalize()
    h1["is_control_eligible_day"] = ~h1["date_norm"].isin(excluded_dates)

    def run_test(label, event_mask):
        section(f"E2 - {label}")
        event_bars = h1[event_mask]
        if len(event_bars) == 0:
            print("Khong co bar su kien nao trong mau, bo qua.")
            return
        event_hours = set(event_bars["time"].dt.hour)
        print(f"So bar su kien: {len(event_bars)}, cac gio GMT lien quan: {sorted(event_hours)}")

        control_bars = h1[h1["is_control_eligible_day"] & h1["time"].dt.hour.isin(event_hours)]
        print(f"So bar doi chung (cung gio GMT, ngay khong co su kien +-1 ngay): {len(control_bars)}")

        for metric in ["spread", "tick_volume"]:
            e = event_bars[metric].dropna()
            c = control_bars[metric].dropna()
            t_stat, t_p = stats.ttest_ind(e, c, equal_var=False)
            u_stat, u_p = stats.mannwhitneyu(e, c, alternative="two-sided")
            print(f"\n  {metric}: event mean={e.mean():.2f} (n={len(e)}) vs "
                  f"control mean={c.mean():.2f} (n={len(c)})")
            print(f"    Welch t-test: t={t_stat:.3f}, p={t_p:.3e}")
            print(f"    Mann-Whitney: U={u_stat:.0f}, p={u_p:.3e}")

    run_test("NFP", h1["time"].isin(event_bar_starts["nfp"]) | h1["time"].isin({t + pd.Timedelta(hours=1) for t in event_bar_starts["nfp"]}))
    run_test("CPI", h1["time"].isin(event_bar_starts["cpi"]) | h1["time"].isin({t + pd.Timedelta(hours=1) for t in event_bar_starts["cpi"]}))
    run_test("FOMC", h1["time"].isin(event_bar_starts["fomc"]) | h1["time"].isin({t + pd.Timedelta(hours=1) for t in event_bar_starts["fomc"]}))
    run_test("GOP CHUNG (NFP+CPI+FOMC)", h1["in_event_window"])


if __name__ == "__main__":
    main()
