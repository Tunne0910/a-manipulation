"""Sinh file news_blackout.csv cho EA MQL5 (Phase 7) - danh sach cua so tranh entry
moi quanh NFP/CPI/FOMC, dung LAI dung logic quy doi gio ET->UTC (DST-aware qua
zoneinfo) da dung trong analysis/test_group_e2.py, khong viet lai tu dau.

Cua so blackout = bar H1 chua thoi diem cong bo, +-1 bar (~3 gio bao trum, nam trong
khoang "+-1-2 gio" da neu trong phase6_strategy_spec.md muc 2) - quyet dinh TRUOC khi
dung cho EA, khong chinh sau.

Output: data/news_blackout.csv (start_utc,end_utc, format YYYY.MM.DD HH:MM:SS - MQL5
StringToTime doc duoc truc tiep), va copy vao MQL5/Files/GoldFadeBreakout/ de EA doc
duoc luc backtest.

Chay: python gen_news_blackout.py
"""
import pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo
import shutil

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
RELEASE_TIME_ET = {"nfp": (8, 30), "cpi": (8, 30), "fomc": (14, 0)}
BLACKOUT_HALF_WIDTH_HOURS = 1  # +-1 bar H1 quanh bar chua thoi diem cong bo


def release_dates_to_blackout(name):
    filename = "fomc_dates.csv" if name == "fomc" else f"{name}_release_dates.csv"
    df = pd.read_csv(DATA_DIR / filename, parse_dates=["date"])
    hour, minute = RELEASE_TIME_ET[name]
    windows = []
    for d in df["date"]:
        local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=ET)
        utc_dt = local_dt.tz_convert(UTC)
        bar_start = utc_dt.floor("h")
        start = bar_start - pd.Timedelta(hours=BLACKOUT_HALF_WIDTH_HOURS)
        end = bar_start + pd.Timedelta(hours=BLACKOUT_HALF_WIDTH_HOURS + 1)  # +1 vi bar_start la START cua bar chua release
        windows.append((start, end))
    return windows


def main():
    all_windows = []
    for name in ["nfp", "cpi", "fomc"]:
        w = release_dates_to_blackout(name)
        print(f"{name}: {len(w)} cua so blackout")
        all_windows.extend(w)

    all_windows.sort()
    out_path = DATA_DIR / "news_blackout.csv"
    with open(out_path, "w") as f:
        f.write("start_utc,end_utc\n")
        for start, end in all_windows:
            f.write(f"{start.strftime('%Y.%m.%d %H:%M:%S')},{end.strftime('%Y.%m.%d %H:%M:%S')}\n")
    print(f"Tong so cua so blackout: {len(all_windows)} -> {out_path}")

    # Copy vao Common/Files (dung chung cho MOI terminal/Strategy Tester agent - da xac
    # nhan qua smoke test rang Tester agent chay sandbox rieng, KHONG thay duoc
    # MQL5/Files cua terminal chinh, chi thay duoc Common/Files qua FILE_COMMON flag).
    common_files_dir = Path(r"C:\Users\Admin\AppData\Roaming\MetaQuotes\Terminal\Common\Files\GoldFadeBreakout")
    common_files_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(out_path, common_files_dir / "news_blackout.csv")
    print(f"Da copy vao {common_files_dir / 'news_blackout.csv'}")


if __name__ == "__main__":
    main()
