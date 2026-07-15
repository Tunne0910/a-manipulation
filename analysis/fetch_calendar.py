"""Keo lich cong bo tin kinh te lon (NFP, CPI, FOMC) tu nguon cong khai co trich dan
duoc, cho hypothesis E2 (hypotheses_to_test.md). KHONG tu bia ngay - moi ngay deu co
nguon xac minh duoc:

- NFP (Employment Situation): ALFRED (St. Louis Fed archive) release-date export,
  rid=50, https://alfred.stlouisfed.org/release/downloaddates?rid=50&ff=txt
  Day la ngay release THAT do ALFRED ghi lai (khong phai tu suy dien), nguon = BLS.
- CPI (Consumer Price Index): tuong tu, rid=10,
  https://alfred.stlouisfed.org/release/downloaddates?rid=10&ff=txt
- FOMC statement dates: khong co qua ALFRED release-list kieu tren (FOMC khong phai
  "data release" theo nghia FRED) - lay truc tiep tu federalreserve.gov:
    + 2021-2026: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
    + 2017-2020: https://www.federalreserve.gov/monetarypolicy/fomchistorical<YYYY>.htm
  Ngay lay = ngay cua link statement HTML "monetary<YYYYMMDD>a.htm" (ngay cong bo
  quyet dinh, la ngay cuoi cua khoang hop 2 ngay, khop voi thong le FOMC cong bo
  luc 2pm ET ngay cuoi).
  DA THU BLS.gov truc tiep (bls.gov/schedule/news_release/...) nhung bi chan bot
  (HTTP 403, "Access Denied" - BLS co chinh sach chan bot ro rang) - KHONG co gang
  vuot qua, chuyen sang nguon ALFRED/federalreserve.gov thay the.

Da tu BAT LOI truoc khi dung: BLS chan bot 403 -> khong retry/gia mao thanh cong,
ghi nhan va chuyen nguon khac (xem rule_corrections.md neu can).

Chay: python fetch_calendar.py
"""
import re
import subprocess
import time
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)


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


def fetch_alfred_release_dates(rid, name):
    url = f"https://alfred.stlouisfed.org/release/downloaddates?rid={rid}&ff=txt"
    text = curl_get(url)
    marker = "Release Dates:"
    idx = text.find(marker)
    if idx == -1:
        raise RuntimeError(f"'{marker}' not found in ALFRED response for rid={rid}")
    tail = text[idx + len(marker):]
    dates = re.findall(r"\d{4}-\d{2}-\d{2}", tail)
    df = pd.DataFrame({"date": pd.to_datetime(dates)})
    out_path = DATA_DIR / f"{name}_release_dates.csv"
    df.to_csv(out_path, index=False)
    print(f"{name}: {len(df)} ngay, {df['date'].min().date()} -> {df['date'].max().date()} -> {out_path}")
    return df


def fetch_fomc_dates():
    all_dates = set()

    # 2021-2026 tu trang calendar chinh
    url = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
    html = curl_get(url)
    dates = re.findall(r"monetary(20\d{6})a\.htm", html)
    all_dates.update(dates)
    print(f"  fomccalendars.htm (2021-2026): {len(set(dates))} ngay")

    # 2017-2020 tu trang historical materials theo nam
    for yr in [2017, 2018, 2019, 2020]:
        url = f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{yr}.htm"
        html = curl_get(url)
        dates = re.findall(r"monetary(20\d{6})a\.htm", html)
        all_dates.update(dates)
        print(f"  fomchistorical{yr}.htm: {len(set(dates))} ngay")

    sorted_dates = sorted(all_dates)
    df = pd.DataFrame({"date": pd.to_datetime(sorted_dates)})
    out_path = DATA_DIR / "fomc_dates.csv"
    df.to_csv(out_path, index=False)
    print(f"FOMC tong hop: {len(df)} ngay, {df['date'].min().date()} -> {df['date'].max().date()} -> {out_path}")
    return df


def main():
    print("=== NFP (Employment Situation) qua ALFRED ===")
    fetch_alfred_release_dates(50, "nfp")
    print("\n=== CPI qua ALFRED ===")
    fetch_alfred_release_dates(10, "cpi")
    print("\n=== FOMC qua federalreserve.gov ===")
    fetch_fomc_dates()


if __name__ == "__main__":
    main()
