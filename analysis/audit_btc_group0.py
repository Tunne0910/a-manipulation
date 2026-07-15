"""analysis/audit_btc_group0.py — them 2026-07-12 (Viec 5, prompt_claude_code_btc_infra_2026-07-12.md).

Audit Nhom 0-BTC (btc_hypotheses_to_test.md muc "Nhom 0-BTC — Audit chat luong du lieu",
BAT BUOC truoc moi nhom test khac) tren data/btc_15m.csv, data/btc_1h.csv, data/btc_1d.csv,
data/btc_funding_binance.csv (tai boi analysis/fetch_btc_binance_data.py):

  0.1 Gap timestamp (BTC 24/7 -> gap >1 bar la BAT THUONG THAT, khac XAUUSD co weekend hop
      le), bar trung lap, OHLC khong nhat quan (high<low, high<open/close, low>open/close,
      volume<0...).
  0.2 Doi chieu NGOAI >=4 checkpoint gia da biet — dung Yahoo Finance BTC-USD (nguon DOC LAP
      voi Binance, khong phai chinh san dang tai du lieu) qua
      query1.finance.yahoo.com/v8/finance/chart/BTC-USD, tu verify song 2026-07-12:
        (1) 2021-11-10 dinh ATH chu ky truoc: Yahoo daily high = 68,789.63
        (2) 2022-11-21 day sau sup do FTX: Yahoo daily low = 15,599.05
        (3) 2024-04-20 ngay halving: Yahoo daily close = 63,843.57 (range 59,651.39-65,481.60)
        (4) 2025-10-06 dinh chu ky nay: Yahoo daily high = 126,198.07 (khop ca
            "fiftyTwoWeekHigh" trong chinh metadata Yahoo tra ve — 2 nguon doc lap trong
            cung 1 lan goi dong thuan)
      Nguong PASS: |gia Binance - gia Yahoo| / gia Yahoo <= 2% (2 san khac nhau, basis nho
      la binh thuong — nguong nay CHUA tinh chinh, chi de bat loi gan nhan sai/don vi sai,
      khong phai kiem dinh basis chinh xac).
  0.3 Checksum — DA verify o buoc tai (analysis/fetch_btc_binance_data.py raise ngay neu
      sha256 khong khop CHECKSUM cong bo, khong ghi du lieu nghi ngo vao CSV gop) — audit
      nay chi doc lai bao cao tai (report o cuoi fetch_btc_binance_data.py) de xac nhan
      KHONG co thang nao bi thieu do checksum fail.

Chay: python analysis/audit_btc_group0.py
"""
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# (nhan, file, cot timestamp, khoang cach ky vong giay)
DATASETS = [
    ("15m", DATA_DIR / "btc_15m.csv", "open_time_utc", 15 * 60),
    ("1h", DATA_DIR / "btc_1h.csv", "open_time_utc", 60 * 60),
    ("1d", DATA_DIR / "btc_1d.csv", "open_time_utc", 24 * 60 * 60),
]

# Checkpoint gia NGOAI [EMPIRICAL API, Yahoo Finance BTC-USD, tu verify song 2026-07-12]
# (nhan, ngay UTC "YYYY-MM-DD", loai gia can so ("high"/"low"/"close"), gia Yahoo)
CHECKPOINTS = [
    ("ATH chu ky truoc (2021-11-10)", "2021-11-10", "high", 68789.63),
    ("Day sau sup do FTX (2022-11-21)", "2022-11-21", "low", 15599.05),
    ("Ngay halving (2024-04-20)", "2024-04-20", "close", 63843.57),
    ("Dinh chu ky nay (2025-10-06)", "2025-10-06", "high", 126198.07),
]
CHECKPOINT_TOLERANCE_PCT = 0.02  # 2% — nguong tho, chi bat loi gan nhan sai/don vi sai


def _parse_iso_to_epoch(iso_str: str) -> float:
    """'YYYY-MM-DDTHH:MM:SSZ' -> epoch giay UTC, khong dung thu vien ngoai chuan."""
    from datetime import datetime, timezone
    return datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()


def load_rows(path: Path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def audit_gaps_dups_ohlc(label, rows, ts_col, expected_gap_sec):
    print(f"\n--- {label}: {len(rows)} dong ---")
    epochs = [_parse_iso_to_epoch(r[ts_col]) for r in rows]

    dup_count = len(epochs) - len(set(epochs))
    print(f"  Bar trung lap (cung {ts_col}): {dup_count}")

    gap_anomalies = []
    for i in range(1, len(epochs)):
        diff = epochs[i] - epochs[i - 1]
        if diff != expected_gap_sec:
            gap_anomalies.append((rows[i - 1][ts_col], rows[i][ts_col], diff))
    print(f"  Gap bat thuong (!= {expected_gap_sec}s ky vong, BTC 24/7 khong co weekend hop le): "
          f"{len(gap_anomalies)}")
    for a, b, diff in gap_anomalies[:10]:
        print(f"    {a} -> {b} (cach {diff:.0f}s, ky vong {expected_gap_sec}s)")
    if len(gap_anomalies) > 10:
        print(f"    ... con {len(gap_anomalies) - 10} gap khac (xem chi tiet neu can)")

    ohlc_bad = []
    for r in rows:
        o, h, l, c = float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"])
        vol = float(r["volume"])
        if not (l <= o <= h and l <= c <= h and l <= h):
            ohlc_bad.append((r[ts_col], "OHLC khong nhat quan", o, h, l, c))
        if vol < 0:
            ohlc_bad.append((r[ts_col], "volume am", vol))
        if o <= 0 or h <= 0 or l <= 0 or c <= 0:
            ohlc_bad.append((r[ts_col], "gia <= 0", o, h, l, c))
    print(f"  Dong OHLC/volume bat thuong: {len(ohlc_bad)}")
    for row in ohlc_bad[:10]:
        print(f"    {row}")

    return {"label": label, "n_rows": len(rows), "dup_count": dup_count,
            "gap_anomalies": len(gap_anomalies), "ohlc_bad": len(ohlc_bad)}


def audit_checkpoints(rows_1d):
    print("\n--- Doi chieu NGOAI (Yahoo Finance BTC-USD, doc lap voi Binance) ---")
    by_date = {}
    for r in rows_1d:
        date_str = r["open_time_utc"][:10]
        by_date[date_str] = r

    results = []
    for label, date_str, field, yahoo_price in CHECKPOINTS:
        row = by_date.get(date_str)
        if row is None:
            print(f"  [THIEU] {label} ({date_str}): KHONG co dong du lieu cho ngay nay")
            results.append({"label": label, "status": "THIEU"})
            continue
        binance_price = float(row[field])
        diff_pct = abs(binance_price - yahoo_price) / yahoo_price * 100
        status = "PASS" if diff_pct <= CHECKPOINT_TOLERANCE_PCT * 100 else "FAIL"
        print(f"  [{status}] {label} ({date_str}): Binance {field}={binance_price:,.2f} vs "
              f"Yahoo {field}={yahoo_price:,.2f} (lech {diff_pct:.3f}%)")
        results.append({"label": label, "status": status, "diff_pct": diff_pct})
    return results


def main():
    reports = []
    rows_1d = None
    for label, path, ts_col, expected_gap in DATASETS:
        if not path.exists():
            print(f"[BO QUA] {label}: {path} khong ton tai — chua tai du lieu?")
            continue
        rows = load_rows(path)
        reports.append(audit_gaps_dups_ohlc(label, rows, ts_col, expected_gap))
        if label == "1d":
            rows_1d = rows

    checkpoint_results = audit_checkpoints(rows_1d) if rows_1d else []

    print("\n=== TONG KET AUDIT NHOM 0-BTC ===")
    all_clean = True
    for r in reports:
        clean = r["dup_count"] == 0 and r["gap_anomalies"] == 0 and r["ohlc_bad"] == 0
        all_clean = all_clean and clean
        print(f"  {r['label']}: {r['n_rows']} dong — {'SACH' if clean else 'CO VAN DE'} "
              f"(dup={r['dup_count']}, gap={r['gap_anomalies']}, ohlc_bad={r['ohlc_bad']})")

    checkpoints_pass = all(c.get("status") == "PASS" for c in checkpoint_results) and len(checkpoint_results) >= 4
    print(f"  Checkpoint ngoai: {sum(1 for c in checkpoint_results if c.get('status') == 'PASS')}/"
          f"{len(checkpoint_results)} PASS")

    print(f"\nKET LUAN: {'DU DIEU KIEN chay Nhom A-BTC' if (all_clean and checkpoints_pass) else 'CHUA DU DIEU KIEN — xem chi tiet o tren truoc khi chay Nhom A-BTC'}")


if __name__ == "__main__":
    main()
