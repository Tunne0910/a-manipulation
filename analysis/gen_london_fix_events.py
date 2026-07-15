"""Sinh file london_fix_events.csv (PM fix bar UTC, 15:00 Europe/London MOI NGAY LAM VIEC)
cho EA MQL5 LondonFixStraddle - dung LAI dung phuong phap zoneinfo DST-aware da dung o
gen_news_events.py/test_group_j1_london_fix.py (Cowork), khong viet lai tu dau.

LUU Y (da ghi nhan tu test_group_j1_london_fix.py cua Cowork): dung 'B' (business day) cua
pandas - KHONG loai duoc ngay le ngan hang Anh (UK bank holiday). Rui ro nho: vai ngay PM fix
khong ton tai thuc su bi tinh la co du lieu binh thuong -> PHA LOANG tin hieu neu co (khong
tao tin hieu gia) - chap nhan gioi han nay cho lan test dau, khong dau tu them lich UK bank
holiday o buoc nay (Cowork da danh gia rui ro thap).

Chi test PM fix (15:00 London) - AM fix (10:30) KHONG co tin hieu theo pilot cua Cowork,
KHONG can test them (dung yeu cau task).

Output: data/london_fix_events.csv (event_bar_utc, event_type=PMFIX), copy vao
Common/Files/LondonFixStraddle/ cho Strategy Tester doc (bai hoc FILE_COMMON).

Chay: python gen_london_fix_events.py
"""
import pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo
import shutil

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LONDON = ZoneInfo("Europe/London")
UTC = ZoneInfo("UTC")
PM_FIX_HOUR, PM_FIX_MINUTE = 15, 0
FIRST_DATE = "2017-02-27"
LAST_DATE = "2026-07-04"


def main():
    rows = []
    for d in pd.date_range(FIRST_DATE, LAST_DATE, freq="B"):
        local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day,
                                 hour=PM_FIX_HOUR, minute=PM_FIX_MINUTE, tz=LONDON)
        utc_dt = local_dt.tz_convert(UTC)
        bar_start = utc_dt.floor("h")
        rows.append((bar_start, "PMFIX"))

    rows.sort(key=lambda r: r[0])
    out_path = DATA_DIR / "london_fix_events.csv"
    with open(out_path, "w") as f:
        f.write("event_bar_utc,event_type\n")
        for bt, label in rows:
            f.write(f"{bt.strftime('%Y.%m.%d %H:%M:%S')},{label}\n")
    print(f"Tong so su kien PM fix: {len(rows)} ({rows[0][0]} -> {rows[-1][0]}) -> {out_path}")

    common_files_dir = Path(r"C:\Users\Admin\AppData\Roaming\MetaQuotes\Terminal\Common\Files\LondonFixStraddle")
    common_files_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(out_path, common_files_dir / "london_fix_events.csv")
    print(f"Da copy vao {common_files_dir / 'london_fix_events.csv'}")


if __name__ == "__main__":
    main()
