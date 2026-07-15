"""mcp/btc_market_sampler.py — them 2026-07-12 (xem system_architecture_multi_asset_plan.md
muc 6 DA QUYET + prompt_claude_code_btc_infra_2026-07-12.md Viec 1).

Ban sao vai tro 1-1 cua mcp/bingx_market_sampler.py (GOLD) cho BTC-USDT tren BingX Swap V2
perpetual — cung 3 endpoint, cung schema CSV, cung fail-safe pattern. Muc dich: thu thap
spread/basis/depth quan sat THAT theo thoi gian, input con thieu cho analysis/btc_cost_gate.py
(spread_slippage_R that) — KHONG phai tin hieu huong.

Khac GOLD (co chu dich, KHONG phai loi):
  - Symbol goi thang **BTC-USDT** — KHONG co bay mapping nhu GOLD (API GOLD phai dung
    "NCCOGOLD2USD-USDT", BTC goi thang ten hien thi duoc). Da re-verify song tu may nay
    2026-07-12: GET contracts?symbol=BTC-USDT tra tradeMinQuantity=0.0001,
    takerFeeRate=0.0005, makerFeeRate=0.0002 — khop dung [EMPIRICAL API] da ghi
    system_architecture_multi_asset_plan.md muc 6. KHONG can markup ten hien thi/API rieng.
  - BTC giao dich 24/7 — KHONG co nhanh xu ly gio dong cua (GOLD sampler goc cung KHONG co
    nhanh nay trong file duoc mirror, nen khong co gi de bo o day — ghi lai de tra loi ro
    yeu cau doi chieu trong prompt, khong phai bo sot).
  - Da tu kiem tra feed_age_sec lan dau tu may nay (khong phai sandbox Cowork): bookTicker.time
    lech ~17s so voi gio he thong — TUOI, khong co dau hieu cache/stale nhu canh bao
    "premiumIndex tra updateTime cu ~40 ngay" trong prompt goc. premiumIndex.updateTime O DAY
    la moc KY FUNDING gan nhat (~vai gio truoc, dung nhu thiet ke), KHONG dung tinh
    feed_age_sec (giu nguyen quy tac GOLD) — neu lan chay dau qua Task Scheduler thay
    feed_age_sec (tu bookTicker/depth) lon bat thuong, PHAI dung lai bao cao, KHONG tu suy
    dien la binh thuong.

3 endpoint (BTC-USDT, verify song 2026-07-12 tu may nay):
  - GET /openApi/swap/v2/quote/bookTicker  -> data.book_ticker.{bid_price,ask_price,
    bid_qty,ask_qty,time}
  - GET /openApi/swap/v2/quote/depth&limit=5 -> data.{T,bids,asks}
  - GET /openApi/swap/v2/quote/premiumIndex -> data.{markPrice,indexPrice,
    lastFundingRate,updateTime,fundingIntervalHours}  (fundingIntervalHours=8 cho BTC,
    KHAC GOLD 4h — da xac nhan lai o day, dung cho analysis/btc_cost_gate.py)

Schema CSV (1 dong/lan chay, header tu tao neu file chua ton tai) — Y HET GOLD:
  timestamp_utc, bid, ask, mid, spread_pct, mark_price, index_price, basis_pct,
  depth_bid_top5_qty, depth_ask_top5_qty, feed_age_sec, source_ok
  - spread_pct = (ask-bid)/mid;  basis_pct = (mark-index)/index
  - depth_*_top5_qty = tong qty 5 muc gia tot nhat moi ben
  - feed_age_sec = (gio he thong UTC - bookTicker.time)/1000, fallback depth.T neu
    bookTicker loi; de trong neu ca 2 cung loi
  - source_ok = True CHI khi ca 3 API cung thanh cong lan nay

Fail-safe (theo dung pattern bingx_market_sampler.py/live_state_writer.py):
  - Moi lenh goi API boc try/except RIENG.
  - Ghi CSV an toan: file chua ton tai -> tao qua .tmp + os.replace(); da ton tai -> 1 lan
    write() + flush + os.fsync.
  - Loi ghi vao mcp/btc_market_sampler_errors.log.
  - _safe_print() de chay duoc qua pythonw.exe.

Chay 1 lan: python btc_market_sampler.py    (co console)
Chay qua Task Scheduler: pythonw.exe — job BTC-MarketSampler lap moi 5 phut, RIENG voi
XAUUSD-BingXGoldSampler (mien loi khac nhau — xem system_architecture_multi_asset_plan.md
muc 3c: BTC/GOLD deu qua REST BingX nhung van tach job vi day la 2 asset/2 miem loi doc lap
theo dung nguyen tac per-component isolation, khong phai vi khac loai nguon du lieu).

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
CSV_FILE = PROJECT_ROOT / "data" / "btc_market_samples.csv"
ERROR_LOG = Path(__file__).resolve().parent / "btc_market_sampler_errors.log"

BASE_URL = "https://open-api.bingx.com"
API_SYMBOL = "BTC-USDT"  # goi thang duoc - khong co bay mapping nhu GOLD, da re-verify song
HTTP_TIMEOUT_SEC = 10
DEPTH_LIMIT = 5

CSV_HEADER = ("timestamp_utc,bid,ask,mid,spread_pct,mark_price,index_price,basis_pct,"
              "depth_bid_top5_qty,depth_ask_top5_qty,feed_age_sec,source_ok")


def _safe_print(msg: str):
    """In binh thuong khi co console (python.exe); tu bo qua khong crash khi chay qua
    pythonw.exe (sys.stdout la None) — copy y het pattern bingx_market_sampler.py."""
    try:
        print(msg)
    except Exception:
        pass


def _log_exception(context: str):
    """Ghi traceback DAY DU + timestamp vao btc_market_sampler_errors.log — format y het
    bingx_market_sampler_errors.log."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n=== LOI luc {ts} ===\n")
        traceback.print_exc(file=f)


def _get_json(path_and_query: str) -> dict:
    """GET 1 endpoint public, parse JSON, raise neu HTTP loi/JSON loi/code != 0.
    Caller boc try/except rieng cho tung endpoint."""
    url = f"{BASE_URL}{path_and_query}"
    req = urllib.request.Request(url, headers={"User-Agent": "btc-market-sampler/1.0"})
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if payload.get("code") != 0:
        raise RuntimeError(f"BingX API code={payload.get('code')} msg={payload.get('msg')}")
    return payload["data"]


def fetch_book_ticker():
    """-> dict {bid, ask, time_ms} tu bookTicker."""
    data = _get_json(f"/openApi/swap/v2/quote/bookTicker?symbol={API_SYMBOL}")
    bt = data["book_ticker"]
    return {
        "bid": float(bt["bid_price"]),
        "ask": float(bt["ask_price"]),
        "time_ms": int(bt["time"]),
    }


def fetch_depth():
    """-> dict {bid_top5_qty, ask_top5_qty, time_ms} — tong qty 5 muc tot nhat moi ben."""
    data = _get_json(f"/openApi/swap/v2/quote/depth?symbol={API_SYMBOL}&limit={DEPTH_LIMIT}")
    bid_qty = sum(float(level[1]) for level in data["bids"][:DEPTH_LIMIT])
    ask_qty = sum(float(level[1]) for level in data["asks"][:DEPTH_LIMIT])
    return {"bid_top5_qty": bid_qty, "ask_top5_qty": ask_qty, "time_ms": int(data["T"])}


def fetch_premium_index():
    """-> dict {mark_price, index_price} tu premiumIndex."""
    data = _get_json(f"/openApi/swap/v2/quote/premiumIndex?symbol={API_SYMBOL}")
    return {"mark_price": float(data["markPrice"]), "index_price": float(data["indexPrice"])}


def _fmt(value, decimals=None):
    """1 gia tri float -> chuoi CSV; None -> cot trong."""
    if value is None:
        return ""
    if decimals is not None:
        return f"{value:.{decimals}f}"
    return f"{value}"


def build_row(now_utc: datetime, book, depth, premium) -> str:
    """Soan TRON VEN 1 dong CSV trong bo nho tu 3 ket qua fetch — tach rieng khoi I/O
    de test duoc khong can mang."""
    bid = book["bid"] if book else None
    ask = book["ask"] if book else None
    mid = (bid + ask) / 2 if (bid is not None and ask is not None) else None
    spread_pct = (ask - bid) / mid if (mid not in (None, 0)) else None

    mark = premium["mark_price"] if premium else None
    index = premium["index_price"] if premium else None
    basis_pct = (mark - index) / index if (mark is not None and index not in (None, 0)) else None

    # feed_age: uu tien bookTicker.time, fallback depth.T — KHONG dung premiumIndex.updateTime
    # (do la moc ky funding, cu vai gio la binh thuong, khong phai loi feed)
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
    (atomic); da ton tai -> 1 lan write() duy nhat + flush + os.fsync."""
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

    book = None
    try:
        book = fetch_book_ticker()
    except Exception:
        _safe_print("[LOI] bookTicker that bai — xem btc_market_sampler_errors.log")
        _log_exception("fetch_book_ticker")

    depth = None
    try:
        depth = fetch_depth()
    except Exception:
        _safe_print("[LOI] depth that bai — xem btc_market_sampler_errors.log")
        _log_exception("fetch_depth")

    premium = None
    try:
        premium = fetch_premium_index()
    except Exception:
        _safe_print("[LOI] premiumIndex that bai — xem btc_market_sampler_errors.log")
        _log_exception("fetch_premium_index")

    try:
        row = build_row(now_utc, book, depth, premium)
        append_row(row)
        _safe_print(f"[OK] {CSV_FILE.name} += {row}")
    except Exception:
        _safe_print("[LOI] ghi CSV that bai — xem btc_market_sampler_errors.log")
        _log_exception("append_row")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log_exception("main()")
