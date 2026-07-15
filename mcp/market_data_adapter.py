"""mcp/market_data_adapter.py — them 2026-07-13 (Phase 1 lop phan tich song BTC, xem
system_architecture_multi_asset_plan.md muc 5 buoc 4 + muc 6).

Thu vien adapter nguon du lieu OHLC song — KHONG import/khong dung toi bat ky script song
nao khac cua du an. CHI DOC public API, khong API key, khong dat lenh.

Interface toi thieu (muc 5 buoc 4 — adapter pattern de sau nay them asset/nguon khac):
  MarketDataAdapter.get_current_price(symbol) -> float | None
  MarketDataAdapter.get_ohlc(symbol, interval, n_bars=... HOAC start_utc=...,end_utc=...)
      -> list[dict] bar sach, moi bar:
      {open_time_utc, open, high, low, close, volume, is_closed}
      SAP XEP CU->MOI (ascending theo open_time_utc).

Implement hien tai: BingXAdapter (BTC-USDT swap perp — noi thuc thi). HOAN MT5Adapter
(muc 6 da quyet hoan boc MT5) — chi BingX bay gio.

Endpoint klines DA VERIFY SONG tu may nay 2026-07-13 (khong tin tri nho):
  GET /openApi/swap/v3/quote/klines?symbol=BTC-USDT&interval=...&startTime=...&endTime=...&limit=...
  - Tra data = list DICT (KHONG phai array kieu Binance):
    {"open","close","high","low","volume","time"} — gia/volume la CHUOI, time la epoch MS.
  - "time" = OPEN time cua bar (da kiem: 15m chia het 900s; luc 10:39Z bar 1h moi nhat
    time=10:00Z — tuc bar MOI NHAT la bar DANG CHAY, CHUA dong).
  - Thu tu tra ve: MOI -> CU (descending). Adapter dao lai thanh cu->moi.
  - interval ho tro da verify: 15m, 1h, 1d (v2 cung ton tai, cung format dict — dung v3).
  - limit toi da THUC TE = 1000/request (goi limit=1440 chi tra 1000).
  - BAY startTime+limit>1000: server tinh cua so [startTime, startTime+limit*interval)
    roi tra 1000 bar MOI NHAT cua cua so do -> MAT bar dau cua so. Vi vay adapter LUON
    phan trang chunk <= 1000 bar voi CA startTime va endTime.
  - endTime: bar co open time == endTime KHONG duoc tra (da kiem cua so 00:00->01:00 chi
    tra 4 bar 15m 00:00..00:45). De an toan truoc thay doi phia server, chunk van gioi han
    999 khoang interval.
  - Gioi han lookback intraday (probe 2026-07-13): 15m/1h co du lieu tu ~2025-12-01,
    KHONG co truoc 2025-11-01; 1d co it nhat tu 2024-01-01.

Chong look-ahead (Phase 2): bar CHUA dong bi LOAI mac dinh (include_unclosed=False).
Neu can bar dang chay phai xin ro include_unclosed=True va bar do co is_closed=False.

Fail-safe (theo dung pattern mcp/btc_market_sampler.py):
  - Loi mang/parse: ghi traceback vao mcp/market_data_adapter_errors.log + _safe_print,
    KHONG crash caller — get_current_price tra None, get_ohlc tra [] (caller tu kiem tra
    rong/None truoc khi dung).
  - _safe_print() de chay duoc qua pythonw.exe.

Chay smoke test: python market_data_adapter.py
"""
import json
import sys
import traceback
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

ERROR_LOG = Path(__file__).resolve().parent / "market_data_adapter_errors.log"

HTTP_TIMEOUT_SEC = 15
MAX_BARS_PER_REQUEST = 1000  # cap thuc te cua BingX v3 klines, da verify

INTERVAL_MS = {
    "15m": 15 * 60 * 1000,
    "1h": 60 * 60 * 1000,
    "1d": 24 * 60 * 60 * 1000,
}


def _safe_print(msg: str):
    """In binh thuong khi co console; tu bo qua khong crash khi chay qua pythonw.exe."""
    try:
        print(msg)
    except Exception:
        pass


def _log_exception(context: str):
    """Ghi traceback DAY DU + timestamp vao market_data_adapter_errors.log."""
    ts = datetime.now(timezone.utc).isoformat()
    try:
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
            traceback.print_exc(file=f)
    except Exception:
        pass


def _utc_iso(epoch_ms: int) -> str:
    return datetime.fromtimestamp(epoch_ms / 1000, tz=timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


def _to_epoch_ms(t) -> int:
    """Nhan datetime (aware hoac naive-coi-la-UTC) hoac epoch ms int -> epoch ms."""
    if isinstance(t, datetime):
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        return int(t.timestamp() * 1000)
    return int(t)


class MarketDataAdapter:
    """Interface chung — implement moi nguon (BingX bay gio; MT5 hoan, xem muc 6)."""

    def get_current_price(self, symbol: str):
        raise NotImplementedError

    def get_ohlc(self, symbol: str, interval: str, n_bars: int = None,
                 start_utc=None, end_utc=None, include_unclosed: bool = False):
        raise NotImplementedError


class BingXAdapter(MarketDataAdapter):
    """BingX Swap perpetual, REST public v3 (klines) + v2 (bookTicker) — khong key.

    symbol goi thang "BTC-USDT" (khong co bay mapping ten nhu GOLD — xem
    btc_market_sampler.py). Voi asset khac tren BingX phai tu verify ten API truoc.
    """

    BASE_URL = "https://open-api.bingx.com"

    def _get_json(self, path_and_query: str) -> dict:
        """GET 1 endpoint public, parse JSON, raise neu HTTP/JSON/code loi.
        Caller trong class nay boc try/except + log."""
        url = f"{self.BASE_URL}{path_and_query}"
        req = urllib.request.Request(url, headers={"User-Agent": "market-data-adapter/1.0"})
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if payload.get("code") != 0:
            raise RuntimeError(
                f"BingX API code={payload.get('code')} msg={payload.get('msg')}")
        return payload["data"]

    def get_current_price(self, symbol: str):
        """Mid tu bookTicker (cung nguon voi sampler) -> float; None neu loi."""
        try:
            data = self._get_json(f"/openApi/swap/v2/quote/bookTicker?symbol={symbol}")
            bt = data["book_ticker"]
            return (float(bt["bid_price"]) + float(bt["ask_price"])) / 2
        except Exception:
            _safe_print("[LOI] get_current_price that bai — xem market_data_adapter_errors.log")
            _log_exception(f"get_current_price({symbol})")
            return None

    def _fetch_klines_chunk(self, symbol: str, interval: str,
                            start_ms: int = None, end_ms: int = None,
                            limit: int = MAX_BARS_PER_REQUEST) -> list:
        """1 request klines tho -> list dict tho cua BingX (moi->cu). Raise neu loi."""
        q = f"/openApi/swap/v3/quote/klines?symbol={symbol}&interval={interval}&limit={limit}"
        if start_ms is not None:
            q += f"&startTime={start_ms}"
        if end_ms is not None:
            q += f"&endTime={end_ms}"
        return self._get_json(q)

    def get_ohlc(self, symbol: str, interval: str, n_bars: int = None,
                 start_utc=None, end_utc=None, include_unclosed: bool = False):
        """Bar sach cu->moi. Goi 1 trong 2 kieu:
          - n_bars=N: N bar DA DONG moi nhat.
          - start_utc,end_utc (datetime UTC hoac epoch ms): bar co open time trong
            [start, end) — end exclusive theo hanh vi endTime da verify.
        Tra [] neu loi mang/tham so (da log) — caller PHAI kiem tra rong truoc khi dung."""
        try:
            if interval not in INTERVAL_MS:
                raise ValueError(f"interval '{interval}' chua verify — chi ho tro "
                                 f"{sorted(INTERVAL_MS)}")
            if n_bars is None and (start_utc is None or end_utc is None):
                raise ValueError("phai truyen n_bars HOAC ca start_utc va end_utc")

            iv_ms = INTERVAL_MS[interval]
            now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)

            if n_bars is not None:
                # Quy ve duong start/end da verify: lui du xa (+5 bar dem) roi cat duoi.
                start_ms = now_ms - (n_bars + 5) * iv_ms
                end_ms = now_ms + iv_ms  # lay ca bar dang chay, loc is_closed o duoi
            else:
                start_ms = _to_epoch_ms(start_utc)
                end_ms = _to_epoch_ms(end_utc)

            # Phan trang chunk <= 999 khoang interval — tranh bay limit>1000 mat bar dau.
            raw_by_time = {}
            cursor = start_ms
            chunk_span = 999 * iv_ms
            while cursor < end_ms:
                chunk_end = min(cursor + chunk_span, end_ms)
                data = self._fetch_klines_chunk(symbol, interval, cursor, chunk_end)
                for b in data:
                    raw_by_time[int(b["time"])] = b
                cursor = chunk_end  # tien theo cua so ke ca chunk rong (gap du lieu)

            bars = []
            for t in sorted(raw_by_time):
                b = raw_by_time[t]
                is_closed = (t + iv_ms) <= now_ms
                if not is_closed and not include_unclosed:
                    continue  # chong look-ahead: loai bar dang chay
                bars.append({
                    "open_time_utc": _utc_iso(t),
                    "open": float(b["open"]),
                    "high": float(b["high"]),
                    "low": float(b["low"]),
                    "close": float(b["close"]),
                    "volume": float(b["volume"]),
                    "is_closed": is_closed,
                })

            if n_bars is not None:
                bars = bars[-n_bars:]
            return bars
        except Exception:
            _safe_print("[LOI] get_ohlc that bai — xem market_data_adapter_errors.log")
            _log_exception(f"get_ohlc({symbol},{interval},n_bars={n_bars})")
            return []


if __name__ == "__main__":
    # Smoke test: khong ghi file du an nao, chi in ra console.
    adapter = BingXAdapter()
    price = adapter.get_current_price("BTC-USDT")
    _safe_print(f"current mid BTC-USDT: {price}")
    for iv in ("15m", "1h", "1d"):
        bars = adapter.get_ohlc("BTC-USDT", iv, n_bars=3)
        _safe_print(f"--- {iv}: {len(bars)} bar da dong moi nhat ---")
        for bar in bars:
            _safe_print(f"  {bar}")
