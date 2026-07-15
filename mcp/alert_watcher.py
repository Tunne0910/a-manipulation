"""Alert watcher — CHI trigger "structural level watch" (phase5_alerting_when_to_check_in.md,
bo sung 2026-07-07, chua co trong dac ta goc). CAC trigger khac cua dac ta goc (session/volume
spike/London Fix/tin vi mo, theo doi vi the mo) CHUA duoc build — xem bao cao trang thai kem theo.

Kien truc dung dung muc 3 cua dac ta: script nay la "chuong bao", KHONG goi AI, KHONG dat/sua/
dong lenh — CHI DOC gia qua MT5 + so sanh dieu kien co hoc + ban Windows toast notification.

Thiet ke: MOI LAN CHAY la 1 lan kiem tra (khong tu lap vong ben trong) — Task Scheduler
chiu trach nhiem lap lai moi 1-2 phut (dung nhu muc 3 dac ta: "khong phai vong lap trong 1
cua so terminal phai mo mai").

watch_levels.csv (goc du an, KHONG doi schema — dung 5 cot Mduc da chot qua chat):
  level_price, direction_note, reason, created_utc, expires_utc

Co che chong bao lap: file trang thai rieng watch_levels_state.json (KHONG ghi de len
watch_levels.csv — file do Mduc/Cowork tu tay them dong qua chat, tranh xung dot ghi).
Key = (level_price, created_utc) — moi dong watch_levels.csv chi ban toast DUNG 1 LAN
trong toan bo doi song cua dong do (khong "tai vu trang" khi gia roi xa roi quay lai —
dung 1 muc gia tinh, khac cac trigger kieu +0.5R/+1R co nhieu nguong roi rac).

Chay 1 lan: python alert_watcher.py       (co console, thay print binh thuong)
Chay qua Task Scheduler: pythonw.exe (KHONG console) — Task Scheduler lap lai moi 1-2 phut.

QUAN TRONG khi chay bang pythonw.exe: sys.stdout/sys.stderr la None (khong co console de
ghi ra) — MOI print() se nem AttributeError neu khong bao ve. Toan bo logic chinh boc trong
try/except o entry point; loi bat duoc GHI DAY DU traceback + timestamp vao
mcp/alert_watcher_errors.log (append) thay vi hien console (vi console khong ton tai nua).
In thuong (khong phai loi) dung _safe_print() — tu bo qua neu khong co console, khong crash.
"""
import csv
import json
import os
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import MetaTrader5 as mt5
import requests

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WATCH_LEVELS_CSV = PROJECT_ROOT / "watch_levels.csv"
STATE_FILE = PROJECT_ROOT / "mcp" / "watch_levels_state.json"
ERROR_LOG = Path(__file__).resolve().parent / "alert_watcher_errors.log"
SYMBOL = "XAUUSDm"
TOLERANCE_DOLLAR = 1.0
# Topic ntfy.sh ngau nhien (secrets, khong doan duoc) - Mduc subscribe qua app ntfy
# (iOS/Android), khong can tai khoan/API key. KHONG doi topic nay tru khi bi lo.
NTFY_TOPIC = "xauusd-mduc-6mrziuzdypj1"


def _safe_print(msg: str):
    """In binh thuong khi co console (python.exe); tu bo qua khong crash khi chay qua
    pythonw.exe (sys.stdout la None, khong co console de ghi ra)."""
    try:
        print(msg)
    except Exception:
        pass


def _log_line(line: str):
    """Ghi 1 dong co timestamp vao alert_watcher_errors.log — dung cho canh bao khong
    fatal (vd ntfy that bai) de khong bi mat hoan toan khi chay pythonw (khong console)."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {line}\n")


def _log_exception(context: str):
    """Ghi traceback DAY DU + timestamp vao alert_watcher_errors.log — goi tu try/except
    o entry point khi co loi bat ky trong logic chinh."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n=== LOI luc {ts} ===\n")
        traceback.print_exc(file=f)


def _ensure_initialized():
    if mt5.account_info() is not None:
        return
    if not mt5.initialize():
        raise RuntimeError(f"mt5.initialize() that bai: {mt5.last_error()}")


def _resolve_symbol():
    if mt5.symbol_select(SYMBOL, True):
        return SYMBOL
    candidates = [s.name for s in mt5.symbols_get() if "XAU" in s.name.upper()]
    raise RuntimeError(f"Khong chon duoc symbol {SYMBOL!r}. Ung vien: {candidates}")


def _parse_utc(s: str) -> datetime:
    """Chap nhan '2026-07-10T12:00:00Z' hoac '...+00:00'."""
    s = s.strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def _save_state(state: dict):
    """Ghi ra file tam roi os.replace() atomic sang file that — tranh file state bi
    hong/do dang neu tien trinh bi kill giua chung luc dang ghi (mat dien, Task
    Scheduler kill, ...). os.replace() la atomic o cap OS tren ca Windows va POSIX."""
    tmp_path = STATE_FILE.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp_path, STATE_FILE)


def _notify(title: str, message: str):
    from win11toast import notify
    notify(title, message)
    try:
        requests.post(f"https://ntfy.sh/{NTFY_TOPIC}",
                      data=f"{title} — {message}".encode("utf-8"), timeout=10)
    except Exception as e:
        _log_line(f"CANH BAO: ntfy.sh push that bai (toast van da ban): {e}")


def main():
    if not WATCH_LEVELS_CSV.exists():
        _safe_print(f"Khong co {WATCH_LEVELS_CSV} — khong co gi de theo doi.")
        return

    _ensure_initialized()
    symbol = _resolve_symbol()
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise RuntimeError(f"symbol_info_tick({symbol!r}) tra None: {mt5.last_error()}")
    bid = tick.bid
    now = datetime.now(timezone.utc)

    state = _load_state()
    prev_poll = state.get("_last_poll")
    prev_bid = prev_poll["bid"] if prev_poll else None
    n_active = n_expired = n_notified_now = n_already_done = n_cross_now = 0

    with open(WATCH_LEVELS_CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        try:
            level_price = float(row["level_price"])
            expires_utc = _parse_utc(row["expires_utc"])
            key = f"{row['level_price']}|{row['created_utc']}"

            if now > expires_utc:
                n_expired += 1
                continue
            n_active += 1

            if state.get(key, {}).get("notified"):
                n_already_done += 1
                continue

            distance = abs(bid - level_price)
            if distance <= TOLERANCE_DOLLAR:
                title = f"XAUUSD cham muc ${level_price:,.2f}"
                message = (f"Gia hien tai ${bid:,.3f} (cach ${distance:.2f}). "
                          f"{row['direction_note']} — {row['reason']}")
                _notify(title, message)
                state[key] = {
                    "notified": True,
                    "notified_utc": now.isoformat(),
                    "bid_at_notify": bid,
                }
                n_notified_now += 1
                _safe_print(f"[BAN TOAST] {title} — {message}")
            elif prev_bid is not None and (prev_bid - level_price) * (bid - level_price) < 0:
                # Gia da "nhay qua" muc nay giua 2 lan poll ma khong lan nao roi vao tolerance
                # (bo sung cho ca thuc te da xay ra voi $4116.391: gia roi thang qua, khong
                # lan poll nao gan trong $1, nen tolerance-check don thuan bo lot hoan toan).
                title = f"XAUUSD DA CAT NGANG muc ${level_price:,.2f}"
                message = (f"Gia da CAT NGANG giua 2 lan poll (khong lan nao nam trong tolerance "
                          f"${TOLERANCE_DOLLAR:.0f}): bid truoc ${prev_bid:,.3f} -> "
                          f"bid hien tai ${bid:,.3f}, muc ${level_price:,.2f}. "
                          f"{row['direction_note']} — {row['reason']}")
                _notify(title, message)
                state[key] = {
                    "notified": True,
                    "notified_utc": now.isoformat(),
                    "bid_at_notify": bid,
                }
                n_notified_now += 1
                n_cross_now += 1
                _safe_print(f"[BAN TOAST - CAT NGANG] {title} — {message}")
        except Exception:
            _log_line(f"LOI xu ly 1 dong watch_levels.csv, BO QUA dong nay, cac dong khac van tiep tuc: {row!r}")
            _log_exception(f"LOI xu ly dong: {row!r}")

    state["_last_poll"] = {"bid": bid, "utc": now.isoformat()}
    _save_state(state)
    _safe_print(f"[{now.isoformat()}] bid={bid:.3f}  dong active={n_active}  "
                f"het han(bo qua)={n_expired}  da bao truoc do={n_already_done}  "
                f"vua ban toast={n_notified_now} (cat-ngang={n_cross_now})")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log_exception("LOI trong main()")
