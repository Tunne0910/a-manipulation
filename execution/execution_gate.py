"""execution_gate.py — arming gate + kill-switch cho MOI script order-capable (Phase 0.1).

POLICY (xem EXECUTION_MANIFEST.md — source-of-truth): script chi duoc gui lenh
(order_send / signed-POST) NEU (1) co ten trong manifest, VA (2) goi assert_armed()
truoc bat ky code-path gui lenh nao, VA (3) assert_armed() cho qua.

Co che (fail-safe, mac dinh REFUSE):
  - Neu ton tai file `execution/KILL`  -> REFUSE moi send, bat ke ARMED.
  - Neu KHONG ton tai `execution/ARMED` -> REFUSE (trang thai mac dinh: khong co file = OFF).
  - `execution/ARMED` dong dau tien PHAI la ngay UTC hom nay dang YYYY-MM-DD,
    cac dong sau = intent (vi du: "2026-07-16\ndo slippage CPI, demo"). Ngay khac
    hom nay = STALE -> REFUSE (arming la per-ngay, khong phai bat-mot-lan-quen-luon).
  - Moi lan refuse/pass deu append vao `execution/execution_gate.log` (gitignored,
    runtime log) de co audit trail.

Gate nay la LOP THEM (defense-in-depth) — KHONG thay the demo-guard cu trong tung
script. KHONG chua pre-trade risk control (max-size/price-tolerance/...) — do la
Phase 4 theo roadmap D7.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

_EXEC_DIR = Path(__file__).resolve().parent
ARMED_PATH = _EXEC_DIR / "ARMED"
KILL_PATH = _EXEC_DIR / "KILL"
GATE_LOG_PATH = _EXEC_DIR / "execution_gate.log"


def _log(line: str) -> None:
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with GATE_LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(f"{stamp} {line}\n")
    except OSError:
        pass  # log that bai khong duoc phep chan gate (gate van refuse/pass dung)


def check_armed(script_name: str) -> tuple[bool, str]:
    """Tra ve (ok, reason). ok=True CHI khi khong co KILL, co ARMED, va ARMED con han hom nay."""
    if KILL_PATH.exists():
        return False, "KILL-SWITCH: file execution/KILL ton tai -> refuse moi send"
    if not ARMED_PATH.exists():
        return False, "KHONG co file execution/ARMED (mac dinh OFF) -> refuse"
    try:
        content = ARMED_PATH.read_text(encoding="utf-8").strip()
    except OSError as e:
        return False, f"khong doc duoc execution/ARMED ({e}) -> refuse"
    if not content:
        return False, "execution/ARMED rong (thieu ngay + intent) -> refuse"
    first_line = content.splitlines()[0].strip()
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if first_line != today_utc:
        return False, (f"execution/ARMED STALE: dong dau '{first_line}' != hom nay UTC "
                       f"'{today_utc}' -> refuse (arming per-ngay)")
    return True, f"ARMED hop le ({content.splitlines()[0]}; intent: {' | '.join(content.splitlines()[1:]) or 'KHONG GHI'})"


def assert_armed(script_name: str) -> None:
    """Goi o DAU main() cua moi script order-capable, TRUOC mt5.initialize()/moi send.
    Refuse -> in ly do + log + sys.exit(2). Pass -> log + tiep tuc."""
    ok, reason = check_armed(script_name)
    if not ok:
        msg = f"[{script_name}] GATE REFUSE: {reason}"
        _log(msg)
        print(msg)
        print("De arm: tao file execution/ARMED, dong 1 = ngay UTC hom nay (YYYY-MM-DD), "
              "dong 2 = intent. De khoa khan cap: tao file execution/KILL.")
        sys.exit(2)
    _log(f"[{script_name}] GATE PASS: {reason}")
    print(f"[{script_name}] Gate PASS — {reason}")
