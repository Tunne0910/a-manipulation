"""
Keo du lieu COT (Commitment of Traders) Legacy Futures-only cho GOLD (COMEX).

Nguon: file zip lich su hang nam cua CFTC
  https://www.cftc.gov/files/dea/history/deacot{year}.zip  (Legacy Futures-only)
Day cung chinh la nguon ma thu vien cot_reports dung. KHONG dung duoc
publicreporting.cftc.gov (Socrata API) vi endpoint do tra 403 tu mang nay
(WAF/geo-block) - da thu ca User-Agent trinh duyet.

Keo tu 2011 (khong phai 2014) de rolling z-score 156 tuan (3 nam) co du lieu
"am" truoc khi bat dau giai doan test 2014+ (khop xauusd_d1.csv) - neu keo tu
2014 thi 3 nam dau khong co tin hieu nao.

Loc GOLD bang ma thi truong CFTC Contract Market Code = '088691'
(ten day du trong cot Market and Exchange Names se duoc in ra de kiem tra).

Output: data/cot_gold_weekly.csv
"""
import io
import zipfile
import urllib.request
import pandas as pd
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "cot_gold_weekly.csv"
YEARS = range(2011, 2027)
GOLD_CODE = "088691"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}

frames = []
for year in YEARS:
    url = f"https://www.cftc.gov/files/dea/history/deacot{year}.zip"
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            raw = r.read()
    except Exception as e:
        print(f"{year}: LOI tai file - {e}")
        continue
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name = z.namelist()[0]  # annual.txt
        with z.open(name) as f:
            df = pd.read_csv(f, low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    code_col = "CFTC Contract Market Code"
    gold = df[df[code_col].astype(str).str.strip() == GOLD_CODE].copy()
    print(f"{year}: {len(df)} dong tong, {len(gold)} dong GOLD")
    frames.append(gold)

df = pd.concat(frames, ignore_index=True)
print("\nTen thi truong trong du lieu GOLD:",
      df["Market and Exchange Names"].str.strip().unique())

df["report_date"] = pd.to_datetime(df["As of Date in Form YYYY-MM-DD"])
cols = {
    "Open Interest (All)": "open_interest_all",
    "Noncommercial Positions-Long (All)": "noncomm_long_all",
    "Noncommercial Positions-Short (All)": "noncomm_short_all",
    "Commercial Positions-Long (All)": "comm_long_all",
    "Commercial Positions-Short (All)": "comm_short_all",
}
for src, dst in cols.items():
    df[dst] = pd.to_numeric(df[src], errors="coerce")

df = df.sort_values("report_date").reset_index(drop=True)
dup = df["report_date"].duplicated().sum()
print("Trung lap ngay bao cao:", dup)
if dup:
    df = df.drop_duplicates(subset="report_date", keep="last").reset_index(drop=True)

df["noncommercial_net"] = df["noncomm_long_all"] - df["noncomm_short_all"]
df["commercial_net"] = df["comm_long_all"] - df["comm_short_all"]

out_cols = (["report_date"] + ["market_name"] + list(cols.values())
            + ["noncommercial_net", "commercial_net"])
df["market_name"] = df["Market and Exchange Names"].str.strip()
df[out_cols].to_csv(OUT, index=False)
print(f"\nDa luu {len(df)} tuan -> {OUT}")
print(f"Khoang: {df['report_date'].min().date()} -> {df['report_date'].max().date()}")
print(df[out_cols].tail(3).to_string(index=False))
