"""Keo tick THAT (bid/ask) XAUUSD tu Dukascopy Historical Data Feed.

CACH KET NOI (da verify bang curl truoc khi viet):
- DNS noi bo tro datafeed.dukascopy.com -> 127.0.0.1 (bi chan cuc bo), va
  npm dukascopy-node / curl theo hostname deu 'fetch failed' / connection refused.
- Ket noi THANG bang IP thuc (194.8.15.180) + header Host + KHONG verify TLS +
  KHONG gui SNI hostname thi qua duoc (server bo qua SNI). Day la cach script dung.

FORMAT bi5 (da verify): nen LZMA, moi tick 20 byte big-endian:
  ms_offset (u32, offset tu dau gio UTC), ask (u32), bid (u32), ask_vol (f32), bid_vol (f32)
  Gia XAUUSD = gia_nguyen / 1000. Vol tinh bang trieu (million units).
Moi file .bi5 = 1 GIO: /datafeed/XAUUSD/YYYY/MM/DD/HHh_ticks.bi5
  LUU Y: MM la 0-indexed (00=Thang 1, 11=Thang 12) - dac thu Dukascopy.
Cuoi tuan / gio khong giao dich: file thieu (404) hoac rong -> bo qua.

CAVEAT BAT BUOC (ghi trong report, khong duoc quen):
  Dukascopy la ECN RIENG cua ho, spread/liquidity model KHAC Exness (broker du an).
  KHONG coi 2 nguon tuong duong khi so PnL tuyet doi. Chi dung tick nay de xac nhan
  THU TU CHAM GIA (bid/ask timeline that) ma backtest Model=0/bar-level khong phan giai.

Chay: python fetch_dukascopy_ticks.py <year> [end_year]
  Vd: python fetch_dukascopy_ticks.py 2017        (chi 2017)
      python fetch_dukascopy_ticks.py 2017 2026   (2017..2026)
Xuat: data/dukascopy_xauusd_ticks_<year>.csv  (time UTC, bid, ask, bid_volume, ask_volume)
"""
import sys
import time
import ssl
import lzma
import struct
import http.client
import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path
import threading

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SYMBOL = "XAUUSD"
PRICE_DIV = 1000.0
# IP thuc cua datafeed.dukascopy.com (Cloudflare/anycast) - DNS noi bo bi chan.
HOSTS = ["194.8.15.180", "104.20.28.213", "172.66.145.22"]
HOST_HEADER = "datafeed.dukascopy.com"
MAX_WORKERS = 12
TICK_STRUCT = struct.Struct(">IIIff")

_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_ctx.verify_mode = ssl.CERT_NONE
_tls = threading.local()


def _conn():
    """1 ket noi HTTPS/IP moi thread, tai su dung. SNI = IP (server bo qua).
    Moi thread bam theo 1 host trong HOSTS (xoay vong khi loi dai)."""
    c = getattr(_tls, "conn", None)
    if c is None:
        host = HOSTS[getattr(_tls, "host_idx", 0) % len(HOSTS)]
        c = http.client.HTTPSConnection(host, 443, timeout=30, context=_ctx)
        _tls.conn = c
    return c


def fetch_bi5(path, max_attempts=8):
    """GET 1 file .bi5, tra bytes nen (hoac None neu 404/rong).
    Ben voi loi mang thoang qua: retry nhieu lan, backoff, xoay IP host.
    Nem OSError chi khi that bai sau max_attempts lan (goi ben ngoai xu ly, KHONG
    de 1 file lam sap ca nam)."""
    for attempt in range(max_attempts):
        try:
            c = _conn()
            c.request("GET", path, headers={"Host": HOST_HEADER, "User-Agent": "research"})
            r = c.getresponse()
            body = r.read()
            if r.status == 404:
                return None
            if r.status != 200:
                raise OSError(f"HTTP {r.status}")
            return body if body else None
        except Exception:
            _tls.conn = None  # bo ket noi hong
            # sau vai lan lien tiep hong -> doi sang IP host khac
            if attempt >= 2:
                _tls.host_idx = getattr(_tls, "host_idx", 0) + 1
            time.sleep(min(0.5 * (attempt + 1), 3.0))  # backoff tuyen tinh, cap 3s
    raise OSError(f"That bai sau {max_attempts} lan: {path}")


def parse_bi5(body, hour_start):
    """Giai nen + parse -> list (utc_datetime, bid, ask, bidvol, askvol)."""
    if not body:
        return []
    raw = lzma.decompress(body)
    out = []
    for off in range(0, len(raw), 20):
        ms, ask, bid, askv, bidv = TICK_STRUCT.unpack(raw[off:off + 20])
        t = hour_start + timedelta(milliseconds=ms)
        out.append((t, bid / PRICE_DIV, ask / PRICE_DIV, round(bidv, 4), round(askv, 4)))
    return out


def hour_paths_for_year(year):
    """Sinh (path, hour_start) cho moi gio trong nam (bo T7/CN - Dukascopy nghi)."""
    start = datetime(year, 1, 1, tzinfo=timezone.utc)
    end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    cur = start
    while cur < end:
        # Dukascopy: du lieu tu ~Chu Nhat 21:00 UTC den T6 ~21:00. Bo T7 (5) va
        # phan lon CN (6) truoc 21h - nhung cu thu het, file rong tra 404, re thoi.
        if cur.weekday() != 5:  # bo han thu Bay
            mm = f"{cur.month - 1:02d}"  # 0-indexed month
            path = f"/datafeed/{SYMBOL}/{cur.year}/{mm}/{cur.day:02d}/{cur.hour:02d}h_ticks.bi5"
            yield path, cur
        cur += timedelta(hours=1)


def fetch_year(year):
    tasks = list(hour_paths_for_year(year))
    print(f"[{year}] {len(tasks)} gio can kiem tra (da bo thu Bay)...")
    all_ticks = []
    done = 0
    n_files = 0
    failed = []  # (path, hour_start) cac gio nem OSError -> retry cuoi
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        fut_map = {ex.submit(fetch_bi5, p): (p, hs) for p, hs in tasks}
        for fut in as_completed(fut_map):
            p, hs = fut_map[fut]
            try:
                body = fut.result()
            except Exception as e:
                failed.append((p, hs))  # KHONG sap ca nam - gom lai retry sau
                body = None
            if body:
                all_ticks.extend(parse_bi5(body, hs))
                n_files += 1
            done += 1
            if done % 1000 == 0:
                print(f"  [{year}] {done}/{len(tasks)} gio, {n_files} file co data, "
                      f"{len(all_ticks):,} tick, {len(failed)} loi tam", flush=True)

    # Retry tuan tu cac gio con loi (mang da on dinh lai). Toi da 3 vong.
    for rnd in range(3):
        if not failed:
            break
        print(f"  [{year}] retry vong {rnd+1}: {len(failed)} gio con loi", flush=True)
        still = []
        for p, hs in failed:
            try:
                body = fetch_bi5(p, max_attempts=12)
                if body:
                    all_ticks.extend(parse_bi5(body, hs))
                    n_files += 1
            except Exception:
                still.append((p, hs))
        failed = still
    if failed:
        print(f"  [{year}] CANH BAO: {len(failed)} gio KHONG tai duoc sau moi retry "
              f"(vd {failed[0][0]}) - nam van ghi CSV, thieu cac gio nay.", flush=True)

    all_ticks.sort(key=lambda x: x[0])
    out = DATA_DIR / f"dukascopy_xauusd_ticks_{year}.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "bid", "ask", "bid_volume", "ask_volume"])
        for t, bid, ask, bv, av in all_ticks:
            w.writerow([t.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + "+00:00", bid, ask, bv, av])
    if all_ticks:
        print(f"[{year}] XONG: {len(all_ticks):,} tick, "
              f"{all_ticks[0][0].date()} -> {all_ticks[-1][0].date()} -> {out.name}", flush=True)
    else:
        print(f"[{year}] KHONG co tick nao -> {out.name}", flush=True)
    return len(all_ticks)


if __name__ == "__main__":
    y0 = int(sys.argv[1])
    y1 = int(sys.argv[2]) if len(sys.argv) > 2 else y0
    total = 0
    for y in range(y0, y1 + 1):
        total += fetch_year(y)
    print(f"\nTONG cong {total:,} tick cho {y0}..{y1}")
