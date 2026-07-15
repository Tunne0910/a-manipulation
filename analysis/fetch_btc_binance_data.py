"""analysis/fetch_btc_binance_data.py — them 2026-07-12 (Viec 5, prompt_claude_code_btc_infra_2026-07-12.md).

Tai du lieu lich su BTCUSDT (Binance USDT-M perpetual futures) tu data.binance.vision (bulk
dump cong khai, KHONG can API key) — nguon nghien cuu da CHOT o
system_architecture_multi_asset_plan.md muc 6 (tach khoi san thuc thi BingX).

MAU THUAN DA PHAT HIEN VOI DAC TA GOC (bat buoc dung theo nguyen tac dau prompt trien khai —
"neu phat hien mau thuan, dung lai, chon so khop bang chung"): prompt Viec 5 ghi "tu 2019-09
(thang list perp)". Da tu verify song 2026-07-12 qua S3 ListObjectsV2
(https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?list-type=2&prefix=...) cho CA
4 dataset (klines 15m/1h/1d + fundingRate): thang SOM NHAT thuc su co tren data.binance.vision
la **2020-01**, KHONG phai 2019-09 — tat ca deu tra dung 78 file .zip (2020-01 -> 2026-06,
thang gan nhat da dong du lieu tai thoi diem chay). Dieu nay KHOP voi chinh
bingx_execution_research.md muc 6 da ghi truoc do ("klines 15m va fundingRate ton tai tu
2020-01 (perp list 2019-09)") — 2019-09 la thang BTCUSDT-PERP LIST TREN BINANCE, khong phai
thang co du lieu monthly dump. Script nay DUNG 2020-01 lam moc bat dau, khong dung 2019-09.

LOI TU PHAT HIEN LAN CHAY DAU (khong phai mau thuan tu prompt — loi gia dinh cua chinh
script nay, da sua): mau CSV klines 2020-01 KHONG co header, nhung Binance doi dinh dang
tu ~2022-01 tro di THEM header row (open_time,open,high,low,close,volume,close_time,
quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore) vao dau file klines —
lan chay dau chi bo header cho fundingRate (von co header tu truoc gio), khien 54/78 thang
klines (2022-01 -> 2026-06) that bai voi loi "invalid literal for int(): 'open_time'". Da
tu phat hien qua chinh log loi cua lan chay dau, verify lai bang tay (tai rieng file
2022-01, xem 3 dong dau), sua transform_klines_row/fetch_dataset de tu dong bo qua dong
dau neu no la header (kiem tra field dau tien == "open_time"), ap dung cho CA 3 interval
klines giong het cach da lam voi fundingRate.

Quy trinh:
    1. Liet ke chinh xac cac thang co san qua S3 ListObjectsV2 API (KHONG doan/hardcode range
       thang — tu dong thich ung neu Binance bo sung/xoa thang nao ve sau).
    2. Voi moi thang: tai .zip + .zip.CHECKSUM, tinh sha256 file .zip vua tai, so khop VOI
       CHECKSUM cong bo — LOI neu khong khop (dung lai, KHONG dua du lieu nghi ngo vao CSV
       gop, ghi ro thang loi).
    3. Giai nen CSV trong zip (1 file duy nhat/zip), gop theo dung thu tu thoi gian vao 4 file
       CSV dau ra, ghi HEADER RO RANG (klines goc KHONG co header, tu them; fundingRate goc DA
       co header, giu nguyen ten cot).
    4. Ghi file dau ra qua .tmp + os.replace() (atomic) — day la build 1-lan cho du lieu lich
       su (khong phai file ghi lien tuc nhu live_state_writer), nhung van giu quy uoc atomic
       chung cua du an de tranh file dang do neu bi ngat giua chung.
    5. Per-month isolation: 1 thang loi (network/checksum) KHONG lam hong cac thang khac —
       ghi vao fetch_btc_binance_data_errors.log, tiep tuc thang tiep theo, bao cao ro thang
       nao thieu o cuoi.

Schema CSV dau ra (UTC, cot dau tien luon la timestamp ISO8601 UTC):
    data/btc_15m.csv, data/btc_1h.csv, data/btc_1d.csv (tu klines, cung schema, khac interval):
        open_time_utc,open,high,low,close,volume,close_time_utc,quote_volume,trade_count,
        taker_buy_volume,taker_buy_quote_volume
        (bo cot "ignore" cuoi cung cua Binance goc — luon =0, khong dung)
    data/btc_funding_binance.csv (tu fundingRate, giu nguyen 3 cot goc + doi calc_time sang ISO):
        calc_time_utc,funding_interval_hours,last_funding_rate

Nguon: https://data.binance.vision/data/futures/um/monthly/{klines/BTCUSDT/<interval>,
fundingRate/BTCUSDT}/BTCUSDT-<klines:interval|fundingRate>-<YYYY-MM>.zip

Chay: python analysis/fetch_btc_binance_data.py
(co the mat vai phut — ~78 thang x 4 dataset x 2 file/thang = ~624 request HTTP)
"""
import hashlib
import io
import os
import sys
import time
import traceback
import urllib.request
import urllib.error
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
ERROR_LOG = Path(__file__).resolve().parent / "fetch_btc_binance_data_errors.log"

S3_LIST_URL = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
DL_BASE = "https://data.binance.vision"
SYMBOL = "BTCUSDT"
INTERVALS = ["15m", "1h", "1d"]
HTTP_TIMEOUT_SEC = 30
RETRY_PER_FILE = 2

KLINES_HEADER = ("open_time_utc,open,high,low,close,volume,close_time_utc,quote_volume,"
                 "trade_count,taker_buy_volume,taker_buy_quote_volume")
FUNDING_HEADER = "calc_time_utc,funding_interval_hours,last_funding_rate"


def _log_exception(context: str):
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
        traceback.print_exc(file=f)


def _ms_to_iso(ms: int) -> str:
    return datetime.fromtimestamp(int(ms) / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def list_available_months(prefix: str) -> list:
    """Liet ke chinh xac cac thang YYYY-MM co san qua S3 ListObjectsV2 — KHONG doan range."""
    url = f"{S3_LIST_URL}?list-type=2&prefix={prefix}&max-keys=1000"
    req = urllib.request.Request(url, headers={"User-Agent": "btc-binance-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
        xml_bytes = resp.read()
    root = ElementTree.fromstring(xml_bytes)
    ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
    months = set()
    for key_el in root.findall(".//s3:Key", ns):
        key = key_el.text
        if key.endswith(".zip"):
            # ...-YYYY-MM.zip
            stem = key.rsplit("-", 2)
            yyyy_mm = f"{stem[-2]}-{stem[-1].replace('.zip', '')}"
            months.add(yyyy_mm)
    return sorted(months)


def _download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "btc-binance-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
        return resp.read()


def download_and_verify(zip_url: str, checksum_url: str) -> bytes:
    """Tai .zip + .zip.CHECKSUM, verify sha256 khop — raise neu khong khop hoac loi mang."""
    last_err = None
    for attempt in range(RETRY_PER_FILE + 1):
        try:
            zip_bytes = _download_bytes(zip_url)
            checksum_text = _download_bytes(checksum_url).decode("utf-8")
            expected_sha256 = checksum_text.strip().split()[0]
            actual_sha256 = hashlib.sha256(zip_bytes).hexdigest()
            if actual_sha256 != expected_sha256:
                raise ValueError(
                    f"CHECKSUM KHONG KHOP: expected={expected_sha256} actual={actual_sha256} url={zip_url}")
            return zip_bytes
        except Exception as e:
            last_err = e
            time.sleep(1)
    raise last_err


def extract_single_csv(zip_bytes: bytes) -> list:
    """Giai nen zip (1 file CSV duy nhat), tra ve list dong (khong ket thuc \\n), KHONG
    phan biet co header hay khong o day (caller tu xu ly theo dataset)."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = zf.namelist()
        if len(names) != 1:
            raise ValueError(f"Ky vong 1 file trong zip, thay {len(names)}: {names}")
        raw = zf.read(names[0]).decode("utf-8")
    return [line for line in raw.splitlines() if line.strip()]


def transform_klines_row(line: str) -> str:
    """CSV goc Binance klines (KHONG header): open_time,open,high,low,close,volume,
    close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore
    -> them 2 cot ISO UTC, bo cot 'ignore' cuoi."""
    parts = line.split(",")
    open_time_ms, o, h, l, c, vol, close_time_ms, qvol, cnt, tbv, tbqv = parts[:11]
    return ",".join([
        _ms_to_iso(open_time_ms), o, h, l, c, vol,
        _ms_to_iso(close_time_ms), qvol, cnt, tbv, tbqv,
    ])


def transform_funding_row(line: str) -> str:
    """CSV goc Binance fundingRate (CO header calc_time,funding_interval_hours,
    last_funding_rate) -> doi calc_time (ms) sang ISO UTC, giu nguyen 2 cot con lai."""
    calc_time_ms, interval_hours, rate = line.split(",")
    return ",".join([_ms_to_iso(calc_time_ms), interval_hours, rate])


def _atomic_write_lines(path: Path, header: str, lines: list):
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with open(tmp_path, "w", encoding="utf-8", newline="") as f:
        f.write(header + "\n")
        for line in lines:
            f.write(line + "\n")
    os.replace(tmp_path, path)


def fetch_dataset(dataset_label: str, months: list, url_builder, transform_fn,
                   header: str, out_path: Path) -> dict:
    """Tai toan bo cac thang cua 1 dataset, gop theo thu tu thoi gian, ghi atomic.
    Per-month isolation: loi 1 thang khong lam hong cac thang khac — bao cao list thang loi."""
    all_lines = []
    failed_months = []
    for ym in months:
        zip_url, checksum_url = url_builder(ym)
        try:
            zip_bytes = download_and_verify(zip_url, checksum_url)
            raw_lines = extract_single_csv(zip_bytes)
            # Bo dong header neu co — fundingRate LUON co header (calc_time,...); klines
            # KHONG co header truoc ~2022-01 nhung Binance THEM header (open_time,...) tu
            # do tro di — kiem tra truc tiep noi dung dong dau thay vi gia dinh theo thang.
            if raw_lines and raw_lines[0].split(",")[0] in ("calc_time", "open_time"):
                raw_lines = raw_lines[1:]
            transformed = [transform_fn(line) for line in raw_lines]
            all_lines.extend(transformed)
            print(f"  [OK] {dataset_label} {ym}: {len(transformed)} dong")
        except Exception as e:
            print(f"  [LOI] {dataset_label} {ym}: {e}")
            _log_exception(f"{dataset_label} {ym}")
            failed_months.append(ym)

    if all_lines:
        _atomic_write_lines(out_path, header, all_lines)
        print(f"[GHI] {out_path} — {len(all_lines)} dong, {len(months) - len(failed_months)}/{len(months)} thang OK")
    else:
        print(f"[BO QUA GHI] {out_path} — khong co dong nao thanh cong")

    return {"dataset": dataset_label, "total_months": len(months),
            "failed_months": failed_months, "total_rows": len(all_lines)}


def main():
    DATA_DIR.mkdir(exist_ok=True)
    reports = []

    for interval in INTERVALS:
        prefix = f"data/futures/um/monthly/klines/{SYMBOL}/{interval}/"
        months = list_available_months(prefix)
        print(f"\n=== klines {interval}: {len(months)} thang co san ({months[0]} -> {months[-1]}) ===")

        def url_builder(ym, _interval=interval):
            base = f"{DL_BASE}/{prefix}{SYMBOL}-{_interval}-{ym}.zip"
            return base, base + ".CHECKSUM"

        out_path = DATA_DIR / f"btc_{interval}.csv"
        report = fetch_dataset(f"klines-{interval}", months, url_builder,
                               transform_klines_row, KLINES_HEADER, out_path)
        reports.append(report)

    funding_prefix = f"data/futures/um/monthly/fundingRate/{SYMBOL}/"
    months = list_available_months(funding_prefix)
    print(f"\n=== fundingRate: {len(months)} thang co san ({months[0]} -> {months[-1]}) ===")

    def funding_url_builder(ym):
        base = f"{DL_BASE}/{funding_prefix}{SYMBOL}-fundingRate-{ym}.zip"
        return base, base + ".CHECKSUM"

    out_path = DATA_DIR / "btc_funding_binance.csv"
    report = fetch_dataset("fundingRate", months, funding_url_builder,
                           transform_funding_row, FUNDING_HEADER, out_path)
    reports.append(report)

    print("\n=== TONG KET ===")
    any_failed = False
    for r in reports:
        status = "OK" if not r["failed_months"] else f"THIEU {len(r['failed_months'])} thang: {r['failed_months']}"
        print(f"  {r['dataset']}: {r['total_rows']} dong, {r['total_months']} thang du kien — {status}")
        if r["failed_months"]:
            any_failed = True
    if any_failed:
        print("\nCANH BAO: co dataset thieu thang — xem fetch_btc_binance_data_errors.log truoc khi audit.")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log_exception("main()")
        raise
