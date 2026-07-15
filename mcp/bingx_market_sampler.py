"""mcp/bingx_market_sampler.py — them 2026-07-12 (xem bingx_execution_research.md muc 8c).

Sampler one-shot: moi lan chay goi 3 public API BingX Swap V2 cho GOLD-USDT perpetual
(API symbol that: NCCOGOLD2USD-USDT — KHONG phai ten hien thi "GOLD-USDT", goi thang ten
hien thi tra loi 109425, xem bingx_execution_research.md muc 7 diem 6), roi APPEND dung
1 dong vao data/bingx_gold_samples.csv. Muc dich: thu thap spread/basis/depth quan sat
THAT theo thoi gian — input con thieu duy nhat cua 2 candidate muc 8a (funding-aware
trade gate) va 8b (execution-transfer regime map). KHONG phai tin hieu huong.

3 endpoint (deu verify SONG 2026-07-12 trong chinh phien trien khai nay, khong doan path):
  - GET /openApi/swap/v2/quote/bookTicker  -> data.book_ticker.{bid_price,ask_price,
    bid_qty,ask_qty,time}  (bid/ask tot nhat; "time" la timestamp ms cua feed — dung
    tinh feed_age_sec)
  - GET /openApi/swap/v2/quote/depth&limit=5 -> data.{T,bids,asks} (bids/asks la list
    [gia,qty] dang CHUOI, sap best-first; "T" timestamp ms)
  - GET /openApi/swap/v2/quote/premiumIndex -> data.{markPrice,indexPrice,
    lastFundingRate,updateTime}  (CHU Y: updateTime la moc KY FUNDING gan nhat, co the
    cu vai gio — KHONG dung tinh feed_age_sec)

Schema CSV (1 dong/lan chay, header tu tao neu file chua ton tai):
  timestamp_utc, bid, ask, mid, spread_pct, mark_price, index_price, basis_pct,
  depth_bid_top5_qty, depth_ask_top5_qty, feed_age_sec, source_ok
  - spread_pct = (ask-bid)/mid;  basis_pct = (mark-index)/index (dinh nghia muc 8b)
  - depth_*_top5_qty = tong qty 5 muc gia tot nhat moi ben
  - feed_age_sec = (gio he thong UTC - bookTicker.time)/1000, fallback depth.T neu
    bookTicker loi; de trong neu ca 2 cung loi
  - source_ok = True CHI khi ca 3 API cung thanh cong lan nay

Fail-safe (theo dung pattern live_state_writer.py/alert_watcher.py):
  - Moi lenh goi API boc try/except RIENG — 1 API loi khong lam hong ca lan chay, cot
    tuong ung de TRONG va source_ok=False, van ghi dong.
  - Ghi CSV an toan: neu file CHUA ton tai -> tao qua .tmp + os.replace() (atomic, y het
    _atomic_write_json cua live_state_writer.py); neu DA ton tai -> soan TRON VEN dong
    trong bo nho truoc, mo append ghi DUNG 1 lan write() + flush + os.fsync — khong bao
    gio ghi tung phan de CSV half-written neu crash giua chung.
  - Loi ghi vao mcp/bingx_market_sampler_errors.log (format y het
    live_state_writer_errors.log: "=== LOI luc <ts> (<context>) ===" + traceback).
  - _safe_print() de chay duoc qua pythonw.exe (sys.stdout la None).

Chay 1 lan: python bingx_market_sampler.py    (co console)
Chay qua Task Scheduler: pythonw.exe — job XAUUSD-BingXGoldSampler lap moi 5 phut
(cung cadence XAUUSD-LiveStateWriter nhung job RIENG, khong dinh gi toi MT5).

CHI DOC public API + ghi 1 file CSV cua rieng no — khong API key, khong dat lenh,
khong dung toi bat ky file nao khac cua du an.
"""
import json
import os
import sys
import traceback
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT_ROOT / "data" / "bingx_gold_samples.csv"
ERROR_LOG = Path(__file__).resolve().parent / "bingx_market_sampler_errors.log"

BASE_URL = "https://open-api.bingx.com"
API_SYMBOL = "NCCOGOLD2USD-USDT"  # API symbol that — KHONG doi sang "GOLD-USDT" (loi 109425)
HTTP_TIMEOUT_SEC = 10
DEPTH_LIMIT = 5

CSV_HEADER = ("timestamp_utc,bid,ask,mid,spread_pct,mark_price,index_price,basis_pct,"
              "depth_bid_top5_qty,depth_ask_top5_qty,feed_age_sec,source_ok")


def _safe_print(msg: str):
    """In binh thuong khi co console (python.exe); tu bo qua khong crash khi chay qua
    pythonw.exe (sys.stdout la None) — copy y het pattern live_state_writer.py."""
    try:
        print(msg)
    except Exception:
        pass


def _log_exception(context: str):
    """Ghi traceback DAY DU + timestamp vao bingx_market_sampler_errors.log — format
    y het live_state_writer_errors.log."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
        traceback.print_exc(file=f)


def _get_json(path_and_query: str) -> dict:
    """GET 1 endpoint public, parse JSON, raise neu HTTP loi/JSON loi/code != 0.
    Caller boc try/except rieng cho tung endpoint."""
    url = f"{BASE_URL}{path_and_query}"
    req = urllib.request.Request(url, headers={"User-Agent": "bingx-market-sampler/1.0"})
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if payload.get("code") != 0:
        raise RuntimeError(f"BingX API code={payload.get('code')} msg={payload.get('msg')}")
    return payload["data"]


def fetch_book_ticker():
    """-> dict {bid, ask, bid_qty, ask_qty, time_ms} (float/int) tu bookTicker."""
    data = _get_json(f"/openApi/swap/v2/quote/bookTicker?symbol={API_SYMBOL}")
    bt = data["book_ticker"]
    return {
        "bid": float(bt["bid_price"]),
        "ask": float(bt["ask_price"]),
        "time_ms": int(bt["time"]),
    }


def fetch_depth():
    """-> dict {bid_top5_qty, ask_top5_qty, time_ms} — tong qty 5 muc tot nhat moi ben
    (bids/asks tra ve dang list [gia,qty] chuoi, best-first, limit=5 da gioi han san)."""
    data = _get_json(f"/openApi/swap/v2/quote/depth?symbol={API_SYMBOL}&limit={DEPTH_LIMIT}")
    bid_qty = sum(float(level[1]) for level in data["bids"][:DEPTH_LIMIT])
    ask_qty = sum(float(level[1]) for level in data["asks"][:DEPTH_LIMIT])
    return {"bid_top5_qty": bid_qty, "ask_top5_qty": ask_qty, "time_ms": int(data["T"])}


def fetch_premium_index():
    """-> dict {mark_price, index_price} tu premiumIndex (endpoint da verify song
    2026-07-12 truoc do, xem bingx_execution_research.md 'Sua loi 2026-07-12')."""
    data = _get_json(f"/openApi/swap/v2/quote/premiumIndex?symbol={API_SYMBOL}")
    return {"mark_price": float(data["markPrice"]), "index_price": float(data["indexPrice"])}


def _fmt(value, decimals=None):
    """1 gia tri float -> chuoi CSV; None -> cot trong (theo spec: cot thieu DE TRONG)."""
    if value is None:
        return ""
    if decimals is not None:
        return f"{value:.{decimals}f}"
    return f"{value}"


def build_row(now_utc: datetime, book, depth, premium) -> str:
    """Soan TRON VEN 1 dong CSV trong bo nho tu 3 ket qua fetch (moi cai co the la None
    neu API do loi) — tach rieng khoi I/O de test duoc khong can mang."""
    bid = book["bid"] if book else None
    ask = book["ask"] if book else None
    mid = (bid + ask) / 2 if (bid is not None and ask is not None) else None
    spread_pct = (ask - bid) / mid if (mid not in (None, 0)) else None

    mark = premium["mark_price"] if premium else None
    index = premium["index_price"] if premium else None
    basis_pct = (mark - index) / index if (mark is not None and index not in (None, 0)) else None

    # feed_age: uu tien bookTicker.time (feed bid/ask chinh), fallback depth.T —
    # KHONG dung premiumIndex.updateTime (do la moc ky funding, cu vai gio la binh thuong)
    feed_ms = book["time_ms"] if book else (depth["time_ms"] if depth else None)
    now_ms = now_utc.timestamp() * 1000
    feed_age_sec = (now_ms - feed_ms) / 1000 if feed_ms is not None else None

    source_ok = all(x is not None for x in (book, depth, premium))

    return ",".join([
        now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        _fmt(bid), _fmt(ask), _fmt(mid),
        _fmt(spread_pct, 8),
        _fmt(mark), _fmt(index),
        _fmt(basis_pct, 8),
        _fmt(depth["bid_top5_qty"] if depth else None, 4),
        _fmt(depth["ask_top5_qty"] if depth else None, 4),
        _fmt(feed_age_sec, 3),
        str(source_ok),
    ])


def append_row(row: str):
    """Ghi an toan: file chua ton tai -> tao header+dong dau qua .tmp + os.replace()
    (atomic); da ton tai -> 1 lan write() duy nhat + flush + os.fsync, khong ghi tung
    phan (xem docstring dau file)."""
    if not CSV_FILE.exists():
        tmp_path = CSV_FILE.with_suffix(".csv.tmp")
        tmp_path.write_text(CSV_HEADER + "\n" + row + "\n", encoding="utf-8")
        os.replace(tmp_path, CSV_FILE)
        return
    with open(CSV_FILE, "a", encoding="utf-8", newline="") as f:
        f.write(row + "\n")
        f.flush()
        os.fsync(f.fileno())


def main():
    now_utc = datetime.now(timezone.utc)

    # Moi API 1 khoi try/except RIENG — 1 API loi khong duoc lam hong ca lan chay
    book = None
    try:
        book = fetch_book_ticker()
    except Exception:
        _safe_print("[LOI] bookTicker that bai — xem bingx_market_sampler_errors.log")
        _log_exception("fetch_book_ticker")

    depth = None
    try:
        depth = fetch_depth()
    except Exception:
        _safe_print("[LOI] depth that bai — xem bingx_market_sampler_errors.log")
        _log_exception("fetch_depth")

    premium = None
    try:
        premium = fetch_premium_index()
    except Exception:
        _safe_print("[LOI] premiumIndex that bai — xem bingx_market_sampler_errors.log")
        _log_exception("fetch_premium_index")

    try:
        row = build_row(now_utc, book, depth, premium)
        append_row(row)
        _safe_print(f"[OK] {CSV_FILE.name} += {row}")
    except Exception:
        _safe_print("[LOI] ghi CSV that bai — xem bingx_market_sampler_errors.log")
        _log_exception("append_row")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log_exception("main()")
