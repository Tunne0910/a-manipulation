"""Sinh file news_events.csv cho EA MQL5 NewsStraddleBreakout (phase6_strategy_spec_news_straddle.md
muc 1, 8) - danh sach thoi diem bar H1 CHUA su kien tin (NFP/CPI/FOMC/Jobless Claims), dung
LAI dung logic quy doi gio ET->UTC (DST-aware qua zoneinfo) da dung trong
analysis/gen_news_blackout.py, khong viet lai tu dau.

Khac gen_news_blackout.py (sinh CUA SO tranh entry cho GoldFadeBreakout): file nay sinh
THOI DIEM BAR SU KIEN (khong phai cua so blackout) - dung lam trigger dat lenh cho.

Output: data/news_events.csv (event_bar_utc, event_type - format YYYY.MM.DD HH:MM:SS,
MQL5 StringToTime doc duoc truc tiep), sap xep theo thoi gian tang dan, va copy vao
Common/Files/NewsStraddleBreakout/ de EA doc duoc luc backtest (Strategy Tester sandbox
khong thay MQL5/Files rieng cua terminal chinh - bai hoc da rut ra tu GoldFadeBreakout,
xem rule_corrections.md).

Chay: python gen_news_events.py
"""
import pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo
import shutil

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")

# (ten file, gio cong bo ET, nhan loai tin dung trong EA) - dung DUNG file/gio da verify
# doc lap o phase3b_macro_calendar_report.md va phase6_strategy_spec_news_straddle.md muc 1
EVENT_SOURCES = [
    ("nfp_release_dates.csv", (8, 30), "NFP"),
    ("cpi_release_dates.csv", (8, 30), "CPI"),
    ("fomc_dates.csv", (14, 0), "FOMC"),
    ("jobless_claims_release_dates.csv", (8, 30), "CLAIMS"),
]


def event_dates_to_bar_times(filename, hour, minute):
    df = pd.read_csv(DATA_DIR / filename, parse_dates=["date"])
    bar_times = []
    for d in df["date"]:
        local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=ET)
        utc_dt = local_dt.tz_convert(UTC)
        bar_start = utc_dt.floor("h")  # bar H1 CHUA thoi diem cong bo (giong het gen_news_blackout.py)
        bar_times.append(bar_start)
    return bar_times


def main():
    rows = []
    for filename, (hour, minute), label in EVENT_SOURCES:
        bar_times = event_dates_to_bar_times(filename, hour, minute)
        print(f"{label}: {len(bar_times)} su kien, {min(bar_times)} -> {max(bar_times)}")
        for bt in bar_times:
            rows.append((bt, label))

    rows.sort(key=lambda r: r[0])
    # Phat hien trung lap thoi gian bar giua cac loai tin: dac ta ban dau gia dinh "khong
    # chong lan" nhung du lieu THAT cho thay CPI/NFP trung bar voi Jobless Claims 29/797
    # lan (3.6%, CPI hay roi vao Thu Nam = ngay Claims cong bo hang tuan; NFP doi sang Thu
    # Nam do le vai lan). Da hoi nguoi dung truc tiep (khong tu suy dien) - quyet dinh:
    # UU TIEN NFP/CPI, BO QUA Claims tuan do hoan toan (K/N dung theo NFP/CPI = K=2,N=10).
    PRIORITY = {"NFP": 0, "CPI": 1, "FOMC": 2, "CLAIMS": 3}  # so nho hon = uu tien cao hon
    by_bar = {}
    for bt, label in rows:
        if bt not in by_bar or PRIORITY[label] < PRIORITY[by_bar[bt]]:
            by_bar[bt] = label
        else:
            print(f"BO QUA (trung bar, uu tien loai khac): {bt} {label} (giu {by_bar[bt]})")
    rows = sorted(by_bar.items(), key=lambda r: r[0])
    print(f"\nSau khi loai trung bar (uu tien NFP>CPI>FOMC>Claims): {len(rows)} su kien")

    out_path = DATA_DIR / "news_events.csv"
    with open(out_path, "w") as f:
        f.write("event_bar_utc,event_type\n")
        for bt, label in rows:
            f.write(f"{bt.strftime('%Y.%m.%d %H:%M:%S')},{label}\n")
    print(f"\nTong so su kien: {len(rows)} -> {out_path}")

    common_files_dir = Path(r"C:\Users\Admin\AppData\Roaming\MetaQuotes\Terminal\Common\Files\NewsStraddleBreakout")
    common_files_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(out_path, common_files_dir / "news_events.csv")
    print(f"Da copy vao {common_files_dir / 'news_events.csv'}")


if __name__ == "__main__":
    main()
