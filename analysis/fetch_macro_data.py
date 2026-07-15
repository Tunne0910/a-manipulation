"""Keo du lieu vi mo cong khai cho nhom B/D (hypotheses_to_test.md) bang Python
requests/pandas truc tiep (khong qua web_fetch cua Cowork - da xac nhan bi cat/loi
binary, xem decision_log.md).

Nguon:
- FRED (fred.stlouisfed.org/graph/fredgraph.csv) - CSV endpoint chuan, KHONG bi loi
  binary/cat khi goi bang requests thuong (khac voi web_fetch cua Cowork):
    DFII10   = TIPS 10Y real yield
    DTWEXBGS = Broad Trade Weighted Dollar Index (KHONG PHAI DXY that - basket khac,
               nhieu currency hon, trong so khac - dung lam proxy dai han vi DXY that
               qua MT5 chi co tu 2021)
    VIXCLS   = CBOE VIX
- MT5 DXYm (US Dollar Index CFD cua broker Exness) - DXY THAT (hoac rat gan), nhung
  chi co lich su tu 2021-05-19 (broker moi list symbol nay gan day).
- WGC (World Gold Council) fsapi.gold.org - API cong khai dang sau dashboard Goldhub,
  tim thay qua doc HTML cua trang goldhub/data/gold-demand-by-country (thuoc tinh
  data-chart-data-endpoint). Tra ve JSON that (khong phai HTML), du lieu "Central
  banks" va "Etfs" net demand theo quy, tu Q1'10 den quy gan nhat.
- Gold XAUUSD D1: dung lai data/xauusd_d1.csv da co, KHONG keo lai.

Chay: python fetch_macro_data.py
"""
import requests
import pandas as pd
import json
import time
import subprocess
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}


def curl_get(url, retries=3):
    """Python requests/urllib3 bi ConnectionResetError lien tuc voi fred.stlouisfed.org
    (co the do TLS fingerprint bi chan sau vai request dau) - curl.exe (co san tren
    Windows 10+) tai duoc on dinh, dung no thay the."""
    last_err = None
    for attempt in range(retries):
        result = subprocess.run(
            ["curl.exe", "-s", "-S", "--max-time", "45", "-w", "\n__HTTP_CODE__%{http_code}", url],
            capture_output=True, text=True,
        )
        if result.returncode == 0 and "__HTTP_CODE__200" in result.stdout:
            return result.stdout.split("__HTTP_CODE__")[0]
        last_err = f"returncode={result.returncode}, stderr={result.stderr}, stdout_tail={result.stdout[-200:]}"
        print(f"  curl attempt {attempt+1} failed: {last_err}")
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"curl_get failed after {retries} attempts: {last_err}")


def fetch_fred(series_id):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    text = curl_get(url)
    from io import StringIO
    df = pd.read_csv(StringIO(text))
    df.columns = ["date", series_id]
    df["date"] = pd.to_datetime(df["date"])
    df[series_id] = pd.to_numeric(df[series_id], errors="coerce")
    out_path = DATA_DIR / f"{series_id.lower()}.csv"
    df.to_csv(out_path, index=False)
    print(f"{series_id}: {len(df)} rows, {df['date'].min().date()} -> {df['date'].max().date()}, "
          f"{df[series_id].isna().sum()} NaN -> {out_path}")
    return df


def fetch_dxym():
    import MetaTrader5 as mt5
    if not mt5.initialize():
        raise RuntimeError(f"mt5.initialize failed: {mt5.last_error()}")
    if not mt5.symbol_select("DXYm", True):
        raise RuntimeError(f"symbol_select DXYm failed: {mt5.last_error()}")
    rates = mt5.copy_rates_from_pos("DXYm", mt5.TIMEFRAME_D1, 0, 5000)
    if rates is None:
        raise RuntimeError(f"copy_rates_from_pos DXYm failed: {mt5.last_error()}")
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s", utc=True)
    out_path = DATA_DIR / "dxym_d1.csv"
    df.to_csv(out_path, index=False)
    print(f"DXYm: {len(df)} rows, {df['time'].iloc[0]} -> {df['time'].iloc[-1]} -> {out_path}")
    mt5.shutdown()
    return df


def fetch_wgc():
    url = "https://fsapi.gold.org/api/v11/charts/supply-and-demand/42"
    text = curl_get(url)
    data = json.loads(text)
    cd = data["chartData"]
    print("WGC asOfDate:", cd.get("asOfDate"))

    dq = cd["Demand_Quarterly"]
    categories = dq["categories"]  # e.g. "Q1 '10", "Q2 '10", ...
    series_map = {s["name"]: s["data"] for s in dq["series"]}

    wanted = ["Central banks", "Etfs", "Investment", "Jewellery consumption", "LBMA"]
    out = pd.DataFrame({"quarter": categories})
    for name in wanted:
        if name in series_map:
            out[name] = series_map[name]
        else:
            print(f"  WARNING: series '{name}' not found in WGC response")

    out_path = DATA_DIR / "wgc_demand_quarterly.csv"
    out.to_csv(out_path, index=False)
    print(f"WGC demand quarterly: {len(out)} rows, {out['quarter'].iloc[0]} -> {out['quarter'].iloc[-1]} -> {out_path}")

    # luu ca JSON tho de doi chieu neu can (evidence, dung working_rules.md rule 1/2)
    raw_path = DATA_DIR / "wgc_raw_response.json"
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"  raw JSON luu tai {raw_path}")
    return out


def main():
    print("=== FRED ===")
    fetch_fred("DFII10")
    fetch_fred("DTWEXBGS")
    fetch_fred("VIXCLS")
    print("\n=== MT5 DXYm ===")
    fetch_dxym()
    print("\n=== WGC ===")
    fetch_wgc()


if __name__ == "__main__":
    main()
