"""Writer health watcher — dead-man alert LOCAL cho case writer chet luc may con thuc
(vd mt5.initialize() Authorization failed). Bo sung 2026-07-14 sau su co 2026-07-13:
may sleep -> live_state_writer.py/alert_watcher.py ngung ghi ~1.5h, khong ai bao.

Boi canh QUYET DINH (dung lam khac):
  - Lop 1 (may khong tu sleep nua, powercfg standby/hibernate-timeout-ac = 0) da xong —
    chan DUNG nguyen nhan su co hom 2026-07-13.
  - Drill 2026-07-13: watcher chay tren cloud KHONG doc duoc file tren may (khong co
    bridge remote-devices trong scheduled task) -> phat hien "may chet TU NGOAI" bat
    buoc may PHAI DAY heartbeat ra ngoai. Mduc chon KHONG ("khong gi roi may", nhat
    quan voi quyet dinh truoc do 2026-07-11). Chap nhan co y thuc: may chet HAN (mat
    dien/crash/reboot) se KHONG co canh bao chu dong tu watcher nay, chi co luoi
    re-sync dau phien (Mduc tu nhan ra khi mo lai).
  - Viec CON LAM DUOC trong rang buoc nay: bat case writer DUNG (con thuc, con chay
    Task Scheduler) nhung ngung cap nhat state file — vi du MT5 mat phien dang nhap,
    loi tam thoi khong duoc retry, script bi treo/crash lang le.

Kien truc: CHI DOC 3 state file (context_snapshot_state.json, recent_swings_state.json,
watch_levels_state.json) qua chinh ham _freshness_components() cua live_state_writer.py
(import lai, KHONG chep code — 1 nguon su that DUY NHAT cho nguong staleness/ten field).
KHONG goi bat ky ham MT5 nao (khac live_state_writer.py — script do CAN goi MT5 de tinh
snapshot moi, con script nay chi DOC LAI ket qua da ghi san). KHONG mo ket noi mang nao
("khong gi roi may", nhat quan quyet dinh 2026-07-11/2026-07-13).

Canh bao LOCAL: MessageBoxW (user32) co co MB_TOPMOST|MB_SETFOREGROUND|MB_SYSTEMMODAL +
winsound.MessageBeep — day la co che DUY NHAT chac chan hien tren desktop khi chay qua
Task Scheduler "Interactive only" (task chay TRONG session cua user dang dang nhap, khac
service Session-0 khong co UI). Toast (win11toast, dung boi alert_watcher.py) KHONG dung
lai o day vi kenh Mduc thuc su theo doi la app ntfy tren dien thoai (network) — writer
nay PHAI hoat dong ngay ca khi may offline mang, va PHAI "hard to miss" tren chinh man
hinh may, khong phai thong bao Action Center co the bi bo qua/tu bien mat.

Chong bao lap: mcp/writer_health_watcher_state.json (atomic write, single-writer = chinh
script nay) ghi outage dang dien ra {ten_component: {since_utc, last_notified_utc,
last_seen_stale_utc}}. Chi bao lai khi outage MOI hoac da qua COOLDOWN_MINUTES cho outage
dang dien. Khi tuoi lai -> xoa outage khoi state + toast "recovered" 1 lan.

Chay 1 lan: python writer_health_watcher.py     (co console, thay print binh thuong)
Chay qua Task Scheduler: pythonw.exe (KHONG console) — dang ky XAUUSD-WriterHealthWatch,
Interactive only, Start In = mcp/, lap lai moi 5 phut (mirror XAUUSD-LiveStateWriter).
"""
import ctypes
import json
import os
import sys
import traceback
import winsound
from datetime import datetime, timezone
from pathlib import Path

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

_MCP_DIR = Path(__file__).resolve().parent
if str(_MCP_DIR) not in sys.path:
    sys.path.insert(0, str(_MCP_DIR))

# Tai dung DUNG nguon su that cua live_state_writer.py — KHONG dinh nghia lai nguong/ten
# field o day (DRY, theo yeu cau). Import module nay CHI nap constant + import
# MetaTrader5 (khong initialize/goi gi ca) — khong tao ket noi MT5 nao.
from live_state_writer import (  # noqa: E402
    PROJECT_ROOT,
    SNAPSHOT_STATE_FILE,
    SWINGS_STATE_FILE,
    WATCH_LEVELS_STATE_FILE,
    _freshness_components,
    _read_json_safe,
)

STATE_FILE = _MCP_DIR / "writer_health_watcher_state.json"
ERROR_LOG = _MCP_DIR / "writer_health_watcher_errors.log"
ALERTS_LOG = _MCP_DIR / "writer_health_alerts.log"
COOLDOWN_MINUTES = 60

# MessageBoxW flags (winuser.h)
MB_ICONWARNING = 0x00000030
MB_ICONINFORMATION = 0x00000040
MB_SYSTEMMODAL = 0x00001000
MB_TOPMOST = 0x00040000
MB_SETFOREGROUND = 0x00010000


def _safe_print(msg: str):
    """In binh thuong khi co console (python.exe); tu bo qua khong crash khi chay qua
    pythonw.exe (sys.stdout la None, khong co console de ghi ra) — rui ro #9."""
    try:
        print(msg)
    except Exception:
        pass


def _log_line(line: str):
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {line}\n")


def _log_exception(context: str):
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
        traceback.print_exc(file=f)


def _load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            _log_exception("_load_state (file hong, coi nhu rong)")
            return {}
    return {}


def _atomic_write_json(path: Path, data: dict):
    """Copy y het pattern _atomic_write_json() cua live_state_writer.py / _save_state()
    cua alert_watcher.py — ghi .tmp roi os.replace() atomic."""
    tmp_path = path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp_path, path)


def _parse_iso(ts):
    if not ts:
        return None
    try:
        s = str(ts).strip().replace("Z", "+00:00")
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


def _show_alert(title: str, message: str, icon_flag: int):
    """Popup LOCAL, chan (blocking) toi khi user bam OK — day chinh la diem "hard to
    miss": task ke tiep (5 phut sau) se khong tao instance moi trong khi box con mo
    (Task Scheduler mac dinh khong start instance thu 2), nen canh bao khong tu bien
    mat cho toi khi duoc thay.

    Audit-trail (them 2026-07-15, Task 3 dead-man gap (a)): moi lan popup/beep no thi
    append 1 dong vao ALERTS_LOG TRUOC khi hien popup (popup blocking — ghi truoc de
    timestamp = gio no that, khong phai gio bam OK). Duoi pythonw khong co console,
    _safe_print mat trang — day la bang chung ben vung duy nhat rang alert DA no."""
    try:
        flat = " | ".join(part for part in message.splitlines() if part.strip())
        with open(ALERTS_LOG, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now(timezone.utc).isoformat()}] {title} :: {flat}\n")
    except Exception:
        _log_exception("append ALERTS_LOG")
    try:
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
    except Exception:
        _log_exception("winsound.MessageBeep")
    try:
        ctypes.windll.user32.MessageBoxW(
            0, message, title,
            MB_SYSTEMMODAL | MB_TOPMOST | MB_SETFOREGROUND | icon_flag,
        )
    except Exception:
        _log_exception("MessageBoxW")


def _component_line(c: dict) -> str:
    if c["last_update"] is not None:
        last_str = c["last_update"].strftime("%Y-%m-%d %H:%M:%S UTC")
        ago_str = f"{c['minutes_ago']:.1f} phut"
    else:
        last_str = "khong doc duoc"
        ago_str = "?"
    return (f"- {c['name']} (ghi boi {c['source']}): lan cuoi {last_str}, "
            f"tre {ago_str} (ky vong moi {c['expected_minutes']} phut)")


def _run_selftest():
    """Ban DUY NHAT 1 popup+beep de kiem chung co che canh bao THAT SU hien tren desktop
    khi task chay qua Task Scheduler (case (c) trong VERIFY) — CO Y KHONG doc bat ky state
    file nao, KHONG ghi writer_health_watcher_state.json, KHONG dung/dat cooldown. Chi
    chung minh duong dan _show_alert() render duoc, tach hoan toan khoi logic main()."""
    title = "XAUUSD — Writer Health Watch [SELFTEST]"
    message = ("[SELFTEST] Test chuong — writer health watcher con song, popup hien thi OK.\n\n"
               "Neu ban thay thong bao nay + nghe beep tuc la co che canh bao hoat dong dung "
               "khi chay qua Task Scheduler. Khong can lam gi — bam OK de dong.")
    _show_alert(title, message, MB_ICONINFORMATION)
    _safe_print("[SELFTEST] da goi _show_alert() 1 lan (khong doc/ghi state).")


def main():
    now = datetime.now(timezone.utc)

    # Doc 3 state file — moi file 1 try/except rieng, that bai -> None (rui ro #5:
    # fail-safe mac dinh la STALE, _freshness_components() se tu quy ve mtime/None).
    snapshot = None
    try:
        snapshot = _read_json_safe(SNAPSHOT_STATE_FILE)
    except Exception:
        _log_exception("doc context_snapshot_state.json")

    swings = None
    try:
        swings = _read_json_safe(SWINGS_STATE_FILE)
    except Exception:
        _log_exception("doc recent_swings_state.json")

    watch_state = None
    try:
        watch_state = _read_json_safe(WATCH_LEVELS_STATE_FILE)
    except Exception:
        _log_exception("doc watch_levels_state.json")

    components = _freshness_components(snapshot, swings, watch_state, now)
    stale_now = {c["name"]: c for c in components if not c["fresh"]}

    state = _load_state()
    outages = state.get("outages") or {}

    to_notify = []
    for name, c in stale_now.items():
        entry = outages.get(name)
        if entry is None:
            entry = {"since_utc": now.isoformat(), "last_notified_utc": None}
            outages[name] = entry
            due = True
        else:
            last_notified = _parse_iso(entry.get("last_notified_utc"))
            due = last_notified is None or (now - last_notified).total_seconds() >= COOLDOWN_MINUTES * 60
        entry["last_seen_stale_utc"] = now.isoformat()
        if due:
            entry["last_notified_utc"] = now.isoformat()
            to_notify.append(c)

    recovered_names = [name for name in list(outages.keys()) if name not in stale_now]
    for name in recovered_names:
        del outages[name]

    state["outages"] = outages
    try:
        _atomic_write_json(STATE_FILE, state)
    except Exception:
        _log_exception("_atomic_write_json(STATE_FILE)")

    if to_notify:
        lines = "\n".join(_component_line(c) for c in to_notify)
        title = "XAUUSD — Writer Health Watch: DU LIEU CO THE DA TRE"
        message = (
            "Mot hoac nhieu file trang thai live KHONG cap nhat dung nhip:\n\n"
            f"{lines}\n\n"
            "Kiem tra: may co dang thuc/khong ngu? MT5 con dang nhap khong (loi thuong "
            "gap: Authorization failed)? Task Scheduler XAUUSD-LiveStateWriter / "
            "XAUUSD-StructuralLevelWatch co dang Ready/chay dung khong?"
        )
        _show_alert(title, message, MB_ICONWARNING)
        _safe_print(f"[CANH BAO] {len(to_notify)} thanh phan tre, da hien popup: "
                    f"{[c['name'] for c in to_notify]}")
    else:
        _safe_print(f"[OK] khong co thanh phan nao tre (hoac dang trong cooldown).")

    if recovered_names:
        title = "XAUUSD — Writer Health Watch: da phuc hoi"
        message = "Cac thanh phan sau da cap nhat lai binh thuong:\n\n" + "\n".join(
            f"- {n}" for n in recovered_names
        )
        _show_alert(title, message, MB_ICONINFORMATION)
        _safe_print(f"[PHUC HOI] {recovered_names}")


if __name__ == "__main__":
    try:
        if "--selftest" in sys.argv:
            _run_selftest()
        else:
            main()
    except Exception:
        _log_exception("main() / selftest")
