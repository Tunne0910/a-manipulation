"""mcp/btc_basis_probe.py — them 2026-07-13. STUDY CO THOI HAN (~5 ngay), KHONG phai
ha tang vinh vien — du kien DISABLE job Task Scheduler BTC-BasisProbe sau khi du du lieu
do phan phoi basis (Cowork phan tich).

Muc dich: do basis THAT cross-venue BingX <-> Binance cho BTC perp — rui ro [CHUA XAC NHAN]
ghi o system_architecture_multi_asset_plan.md muc 6 + market_analysis_method_btc.md: moi
Confirmed/Rejected Nhom A/B tinh tren du lieu Binance, nhung thuc thi + doc-song la BingX.
Truoc khi xay bat ky lop phan tich song BTC nao, phai biet 2 san lech nhau bao nhieu.

Ban sao pattern 1-1 cua mcp/btc_market_sampler.py (_safe_print, _log_exception, _get_json,
main() boc try/except rieng tung endpoint, append_row atomic-first-write + flush + fsync).
KHAC DUY NHAT: moi lan chay goi CA HAI san va ghi 1 dong gom ca hai + basis da tinh.

Nguon (doc-only public API, KHONG key, KHONG dat lenh):
  - BingX Swap V2, BTC-USDT (tai dung nguyen endpoint tu btc_market_sampler.py, da verify
    song 2026-07-12):
      GET /openApi/swap/v2/quote/bookTicker  -> data.book_ticker.{bid_price,ask_price,time}
      GET /openApi/swap/v2/quote/premiumIndex -> data.{markPrice,indexPrice,updateTime}
      (updateTime = moc KY FUNDING, KHONG dung tinh feed_age — giu nguyen quy tac sampler)
  - Binance USDT-M perp, BTCUSDT — CUNG venue voi du lieu research cua du an. Da verify
    song 2026-07-13 TU MAY NAY (khong tin ten field theo tri nho):
      GET /fapi/v1/ticker/bookTicker?symbol=BTCUSDT
        -> {bidPrice,askPrice,bidQty,askQty,time,lastUpdateId}   (time = ms)
      GET /fapi/v1/premiumIndex?symbol=BTCUSDT
        -> {markPrice,indexPrice,estimatedSettlePrice,lastFundingRate,interestRate,
            nextFundingTime,time}                                 (time = ms, TUOI —
            KHAC premiumIndex BingX: field time cua Binance la moc du lieu hien tai,
            doi chieu /fapi/v1/time chi cu ~0.5s)
      Do TUOI thuc te 2026-07-13: bookTicker.time cu ~1.4s so voi /fapi/v1/time serverTime;
      chenh ~16-17s so voi gio he thong la do DONG HO MAY lech (~16s nhanh hon server),
      cung hien tuong ~17s da ghi nhan voi BingX trong btc_market_sampler.py — feed_age_sec
      trong CSV vi the mang ca offset dong ho nay. LUU Y THEM (quan sat 2026-07-13 luc chay
      thu): offset NHAY tu ~+15s xuong ~-1s giua 2 lan chay cach 3 phut vi Windows tu sync
      dong ho giua chung — feed_age co the AM nhe va baseline doi theo thoi gian; doc phan
      phoi feed_age nhu chi bao TUONG DOI (phat hien stale khi lech HANG PHUT), khong phai
      do tre tuyet doi.

Schema CSV (data/btc_basis_probe.csv, 1 dong/lan chay, header tu tao neu chua co):
  timestamp_utc,
  bx_bid,bx_ask,bx_mid,bx_mark,bx_index,bx_spread_pct,bx_feed_age_sec,bx_ok,
  bn_bid,bn_ask,bn_mid,bn_mark,bn_index,bn_spread_pct,bn_feed_age_sec,bn_ok,
  mid_basis_pct,mark_basis_pct,index_basis_pct,both_ok
  - *_mid = (bid+ask)/2 ; *_spread_pct = (ask-bid)/mid
  - *_feed_age_sec = (gio UTC he thong - timestamp server ms)/1000, tu bookTicker.time
    cua tung san (ca 2 san deu expose field nay dang ms — verify song o tren)
  - *_ok = True CHI khi moi endpoint san do thanh cong lan nay (bookTicker VA premiumIndex)
  - mid_basis_pct = (bx_mid-bn_mid)/bn_mid ; tuong tu mark/index (BingX tru Binance,
    chuan hoa theo Binance). Chi tinh khi ca 2 phia co so; thieu -> de trong.
  - both_ok = bx_ok AND bn_ok

Fail-safe (y het btc_market_sampler.py):
  - Moi endpoint moi san boc try/except RIENG; 1 endpoint loi KHONG keo sap dong — van ghi
    dong voi o trong + co *_ok=False.
  - Ghi CSV an toan: chua ton tai -> .tmp + os.replace() atomic; da co -> 1 write()+flush+fsync.
  - Loi ghi mcp/btc_basis_probe_errors.log (rieng). _safe_print chay duoc qua pythonw.exe.
  - KHONG sua/khong import btc_market_sampler.py hay file du an nao khac — per-component
    isolation: file nay + data/btc_basis_probe.csv + error log rieng.

Chay 1 lan: python btc_basis_probe.py    (co console)
Chay qua Task Scheduler: pythonw.exe — job BTC-BasisProbe lap moi 5 phut, DOC LAP hoan toan
voi BTC-MarketSampler va XAUUSD-BingXGoldSampler. Job TAM THOI — disable sau ~5 ngay.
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
CSV_FILE = PROJECT_ROOT / "data" / "btc_basis_probe.csv"
ERROR_LOG = Path(__file__).resolve().parent / "btc_basis_probe_errors.log"

BINGX_BASE_URL = "https://open-api.bingx.com"
BINGX_SYMBOL = "BTC-USDT"
BINANCE_BASE_URL = "https://fapi.binance.com"
BINANCE_SYMBOL = "BTCUSDT"
HTTP_TIMEOUT_SEC = 10

CSV_HEADER = ("timestamp_utc,"
              "bx_bid,bx_ask,bx_mid,bx_mark,bx_index,bx_spread_pct,bx_feed_age_sec,bx_ok,"
              "bn_bid,bn_ask,bn_mid,bn_mark,bn_index,bn_spread_pct,bn_feed_age_sec,bn_ok,"
              "mid_basis_pct,mark_basis_pct,index_basis_pct,both_ok")


def _safe_print(msg: str):
    """In binh thuong khi co console (python.exe); tu bo qua khong crash khi chay qua
    pythonw.exe (sys.stdout la None) — copy y het pattern btc_market_sampler.py."""
    try:
        print(msg)
    except Exception:
        pass


def _log_exception(context: str):
    """Ghi traceback DAY DU + timestamp vao btc_basis_probe_errors.log — format y het
    btc_market_sampler_errors.log."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
        traceback.print_exc(file=f)


def _get_json_bingx(path_and_query: str) -> dict:
    """GET 1 endpoint public BingX, parse JSON, raise neu HTTP loi/JSON loi/code != 0.
    Envelope BingX: {code, msg, data}. Caller boc try/except rieng cho tung endpoint."""
    url = f"{BINGX_BASE_URL}{path_and_query}"
    req = urllib.request.Request(url, headers={"User-Agent": "btc-basis-probe/1.0"})
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if payload.get("code") != 0:
        raise RuntimeError(f"BingX API code={payload.get('code')} msg={payload.get('msg')}")
    return payload["data"]


def _get_json_binance(path_and_query: str) -> dict:
    """GET 1 endpoint public Binance fapi, parse JSON, raise neu HTTP loi/JSON loi.
    KHAC BingX: Binance tra object tran, KHONG co envelope {code,msg,data}; loi tra
    {code,msg} voi code AM kem HTTP status != 200 (urlopen tu raise HTTPError)."""
    url = f"{BINANCE_BASE_URL}{path_and_query}"
    req = urllib.request.Request(url, headers={"User-Agent": "btc-basis-probe/1.0"})
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise RuntimeError(f"Binance API tra kieu la: {type(payload).__name__}")
    return payload


def fetch_bingx_book_ticker():
    """-> dict {bid, ask, time_ms} — endpoint + field y het btc_market_sampler.py."""
    data = _get_json_bingx(f"/openApi/swap/v2/quote/bookTicker?symbol={BINGX_SYMBOL}")
    bt = data["book_ticker"]
    return {
        "bid": float(bt["bid_price"]),
        "ask": float(bt["ask_price"]),
        "time_ms": int(bt["time"]),
    }


def fetch_bingx_premium_index():
    """-> dict {mark, index} — updateTime la moc ky funding, KHONG dung cho feed_age."""
    data = _get_json_bingx(f"/openApi/swap/v2/quote/premiumIndex?symbol={BINGX_SYMBOL}")
    return {"mark": float(data["markPrice"]), "index": float(data["indexPrice"])}


def fetch_binance_book_ticker():
    """-> dict {bid, ask, time_ms} — field bidPrice/askPrice/time verify song 2026-07-13."""
    data = _get_json_binance(f"/fapi/v1/ticker/bookTicker?symbol={BINANCE_SYMBOL}")
    return {
        "bid": float(data["bidPrice"]),
        "ask": float(data["askPrice"]),
        "time_ms": int(data["time"]),
    }


def fetch_binance_premium_index():
    """-> dict {mark, index} — field markPrice/indexPrice verify song 2026-07-13.
    (Field time cua Binance premiumIndex TUOI — khac BingX — nhung feed_age da lay tu
    bookTicker cho doi xung 2 san, khong dung o day.)"""
    data = _get_json_binance(f"/fapi/v1/premiumIndex?symbol={BINANCE_SYMBOL}")
    return {"mark": float(data["markPrice"]), "index": float(data["indexPrice"])}


def _fmt(value, decimals=None):
    """1 gia tri float -> chuoi CSV; None -> cot trong."""
    if value is None:
        return ""
    if decimals is not None:
        return f"{value:.{decimals}f}"
    return f"{value}"


def _venue_fields(now_utc: datetime, book, premium):
    """Tinh bo 8 field cua 1 san tu ket qua fetch (book/premium co the None neu loi):
    -> dict {bid, ask, mid, mark, index, spread_pct, feed_age_sec, ok}."""
    bid = book["bid"] if book else None
    ask = book["ask"] if book else None
    mid = (bid + ask) / 2 if (bid is not None and ask is not None) else None
    spread_pct = (ask - bid) / mid if (mid not in (None, 0)) else None

    mark = premium["mark"] if premium else None
    index = premium["index"] if premium else None

    now_ms = now_utc.timestamp() * 1000
    feed_age_sec = (now_ms - book["time_ms"]) / 1000 if book else None

    ok = book is not None and premium is not None
    return {"bid": bid, "ask": ask, "mid": mid, "mark": mark, "index": index,
            "spread_pct": spread_pct, "feed_age_sec": feed_age_sec, "ok": ok}


def _basis_pct(bx_value, bn_value):
    """(BingX - Binance)/Binance — chi tinh khi ca 2 phia co so, thieu -> None."""
    if bx_value is None or bn_value in (None, 0):
        return None
    return (bx_value - bn_value) / bn_value


def build_row(now_utc: datetime, bx_book, bx_premium, bn_book, bn_premium) -> str:
    """Soan TRON VEN 1 dong CSV trong bo nho tu 4 ket qua fetch — tach rieng khoi I/O
    de test duoc khong can mang."""
    bx = _venue_fields(now_utc, bx_book, bx_premium)
    bn = _venue_fields(now_utc, bn_book, bn_premium)

    mid_basis = _basis_pct(bx["mid"], bn["mid"])
    mark_basis = _basis_pct(bx["mark"], bn["mark"])
    index_basis = _basis_pct(bx["index"], bn["index"])
    both_ok = bx["ok"] and bn["ok"]

    cols = [now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")]
    for venue in (bx, bn):
        cols += [
            _fmt(venue["bid"]), _fmt(venue["ask"]), _fmt(venue["mid"]),
            _fmt(venue["mark"]), _fmt(venue["index"]),
            _fmt(venue["spread_pct"], 8),
            _fmt(venue["feed_age_sec"], 3),
            str(venue["ok"]),
        ]
    cols += [
        _fmt(mid_basis, 8), _fmt(mark_basis, 8), _fmt(index_basis, 8),
        str(both_ok),
    ]
    return ",".join(cols)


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

    bx_book = None
    try:
        bx_book = fetch_bingx_book_ticker()
    except Exception:
        _safe_print("[LOI] BingX bookTicker that bai — xem btc_basis_probe_errors.log")
        _log_exception("fetch_bingx_book_ticker")

    bx_premium = None
    try:
        bx_premium = fetch_bingx_premium_index()
    except Exception:
        _safe_print("[LOI] BingX premiumIndex that bai — xem btc_basis_probe_errors.log")
        _log_exception("fetch_bingx_premium_index")

    bn_book = None
    try:
        bn_book = fetch_binance_book_ticker()
    except Exception:
        _safe_print("[LOI] Binance bookTicker that bai — xem btc_basis_probe_errors.log")
        _log_exception("fetch_binance_book_ticker")

    bn_premium = None
    try:
        bn_premium = fetch_binance_premium_index()
    except Exception:
        _safe_print("[LOI] Binance premiumIndex that bai — xem btc_basis_probe_errors.log")
        _log_exception("fetch_binance_premium_index")

    try:
        row = build_row(now_utc, bx_book, bx_premium, bn_book, bn_premium)
        append_row(row)
        _safe_print(f"[OK] {CSV_FILE.name} += {row}")
    except Exception:
        _safe_print("[LOI] ghi CSV that bai — xem btc_basis_probe_errors.log")
        _log_exception("append_row")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log_exception("main()")
