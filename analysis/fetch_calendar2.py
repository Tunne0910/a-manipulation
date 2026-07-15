"""Keo lich cong bo Jobless Claims / PPI / Retail Sales tu ALFRED (St. Louis Fed
archive), cung phuong phap va nguon loai voi analysis/fetch_calendar.py (NFP/CPI) -
khong tu suy dien ngay, moi ngay deu la ngay ALFRED ghi lai thuc te (nguon goc BLS/
Census/DOL).

Release ID xac dinh qua series FRED tuong ung (kiem tra truc tiep, khong doan):
- Jobless Claims (Initial Claims, series ICSA) -> release rid=180
  "Unemployment Insurance Weekly Claims Report" (nguon goc: DOL/ETA)
- PPI (series PPIACO) -> release rid=46 "Producer Price Index" (nguon goc: BLS)
- Retail Sales (series RSAFS/RSXFS) -> release rid=9
  "Advance Monthly Sales for Retail and Food Services" (nguon goc: Census Bureau)

Loc tu 2017-01-01 tro di (ca 3 release deu co du lieu ALFRED tu truoc 2017 rat lau,
xem log fetch).

Chay: python fetch_calendar2.py
"""
import re
import subprocess
import time
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
CUTOFF = pd.Timestamp("2017-01-01")


def curl_get(url, retries=3):
    last_err = None
    for attempt in range(retries):
        result = subprocess.run(
            ["curl.exe", "-s", "-S", "--max-time", "45", "-w", "\n__HTTP_CODE__%{http_code}", url],
            capture_output=True, text=True,
        )
        if result.returncode == 0 and "__HTTP_CODE__200" in result.stdout:
            return result.stdout.split("__HTTP_CODE__")[0]
        last_err = f"returncode={result.returncode}, stderr={result.stderr}, stdout_tail={result.stdout[-200:]}"
        print(f"  curl attempt {attempt+1} failed for {url}: {last_err}")
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"curl_get failed after {retries} attempts: {last_err}")


def fetch_alfred_release_dates(rid, name, release_title):
    url = f"https://alfred.stlouisfed.org/release/downloaddates?rid={rid}&ff=txt"
    text = curl_get(url)
    assert f"Release: {release_title}" in text, f"Ten release khong khop, kiem tra lai rid={rid}: {text[:200]}"
    marker = "Release Dates:"
    idx = text.find(marker)
    if idx == -1:
        raise RuntimeError(f"'{marker}' not found in ALFRED response for rid={rid}")
    tail = text[idx + len(marker):]
    dates = re.findall(r"\d{4}-\d{2}-\d{2}", tail)
    df_all = pd.DataFrame({"date": pd.to_datetime(dates)})
    df = df_all[df_all["date"] >= CUTOFF].reset_index(drop=True)
    out_path = DATA_DIR / f"{name}_release_dates.csv"
    df.to_csv(out_path, index=False)
    print(f"{name}: toan bo lich su ALFRED {len(df_all)} ngay ({df_all['date'].min().date()} -> "
          f"{df_all['date'].max().date()}), sau khi loc >=2017-01-01: {len(df)} ngay "
          f"({df['date'].min().date()} -> {df['date'].max().date()}) -> {out_path}")
    return df


def main():
    print("=== Jobless Claims (Initial Claims) qua ALFRED rid=180 ===")
    fetch_alfred_release_dates(180, "jobless_claims", "Unemployment Insurance Weekly Claims Report")
    print("\n=== PPI qua ALFRED rid=46 ===")
    fetch_alfred_release_dates(46, "ppi", "Producer Price Index")
    print("\n=== Retail Sales qua ALFRED rid=9 ===")
    fetch_alfred_release_dates(9, "retail_sales", "Advance Monthly Sales for Retail and Food Services")


if __name__ == "__main__":
    main()
