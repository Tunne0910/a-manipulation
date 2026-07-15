"""mcp/btc_get_recent_swings.py — them 2026-07-14 (Phase 2 lop phan tich song BTC).

Ban sao vai tro 1-1 cua mcp/get_recent_swings.py (XAUUSD/MT5) cho BTC-USDT qua
mcp/market_data_adapter.py (BingXAdapter, Phase 1). KHONG import get_recent_swings.py
(no gan MT5), KHONG sua no.

Dinh nghia swing: NGUYEN VAN fractal 5-bar tu analysis/swing_utils.py (find_fractals,
FRACTAL_WING=2) — import truc tiep module thuan numpy do (khong MT5, khong I/O), y het
cach get_recent_swings.py lam. KHONG copy lai cong thuc de tranh hai ban dinh nghia
lech nhau ve sau (mot nguon su that duy nhat cho "swing" toan du an).

TF ladder BTC (Phase 2): M15/H1/D1 — lop phan tich song theo dung nhip swing M15 ~6 bar
da do o B2-BTC; KHONG mo rong 7 khung nhu ladder QUAN SAT cua XAUUSD (do la quyet dinh
rieng cho XAUUSD 2026-07-13, chua co nhu cau tuong duong cho BTC o Phase nay).

Chong look-ahead: adapter.get_ohlc mac dinh (include_unclosed=False) DA loai bar dang
chay — bar cuoi trong du lieu la bar DA DONG gan nhat, khop quy uoc rates[:-1] cua ban
MT5. Fractal wing=2 tu no khong xac nhan 2 bar cuoi (find_fractals chi xet i trong
[w, n-w)) — y het ban goc.

Output: mcp/btc_recent_swings_state.json — mirror schema recent_swings_state.json
(generated_utc / symbol / timeframes{TF: {n_bars, data_range_utc, swings[]}}), moi khung
xu ly DOC LAP trong try/except rieng (1 khung loi ghi {"error": ...}, khong hong khung
khac — pattern per-row isolation).

Fail-safe (pattern btc_market_sampler.py): _safe_print, error log rieng
mcp/btc_get_recent_swings_errors.log; ghi state qua .tmp + os.replace (atomic) + doc
lai parse (postcondition); neu TAT CA khung deu loi -> KHONG ghi de state cu.

CHI DOC public API qua adapter — khong key, khong dat lenh. Chay:
python btc_get_recent_swings.py
"""
import json
import os
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parent / "analysis"))
from market_data_adapter import BingXAdapter  # noqa: E402 — standalone, khong MT5
from swing_utils import find_fractals, FRACTAL_WING  # noqa: E402 — thuan numpy

import numpy as np  # noqa: E402

SYMBOL = "BTC-USDT"
STATE_FILE = _HERE / "btc_recent_swings_state.json"
ERROR_LOG = _HERE / "btc_get_recent_swings_errors.log"

# (ten_khung, interval_adapter, n_bars, n_swings) — n_bars/n_swings theo quy uoc
# get_recent_swings.py: khung lon 300 bar / 5 swing, M15 lay 8 swing gan nhat.
TF_LADDER = [
    ("D1",  "1d",  300, 5),
    ("H1",  "1h",  300, 5),
    ("M15", "15m", 300, 8),
]


def _safe_print(msg: str):
    """In binh thuong khi co console; tu bo qua khong crash khi chay qua pythonw.exe."""
    try:
        print(msg)
    except Exception:
        pass


def _log_exception(context: str):
    ts = datetime.now(timezone.utc).isoformat()
    try:
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
            traceback.print_exc(file=f)
    except Exception:
        pass


def _swing_data_for_timeframe(adapter, symbol, interval, tf_name, n_bars, n_swings):
    """Tinh du lieu swing thuan tuy cho 1 khung — SAO CHEP logic
    _swing_data_for_timeframe() cua get_recent_swings.py, chi doi nguon bar tu MT5
    sang adapter. Raise neu loi (caller quyet dinh xu ly)."""
    bars = adapter.get_ohlc(symbol, interval, n_bars=n_bars)
    if len(bars) < n_bars:
        raise RuntimeError(f"[{tf_name}] get_ohlc tra {len(bars)}/{n_bars} bar")
    if any(not b["is_closed"] for b in bars):
        raise RuntimeError(f"[{tf_name}] co bar CHUA dong trong du lieu — vi pham "
                           "chong look-ahead, dung lai kiem tra adapter")

    high = np.array([b["high"] for b in bars])
    low = np.array([b["low"] for b in bars])
    times = [datetime.strptime(b["open_time_utc"], "%Y-%m-%dT%H:%M:%SZ")
             .replace(tzinfo=timezone.utc) for b in bars]

    is_sh, is_sl = find_fractals(high, low)
    n = len(high)

    events = []
    for i in range(n):
        if is_sh[i]:
            events.append((i, "SWING HIGH", high[i]))
        if is_sl[i]:
            events.append((i, "SWING LOW", low[i]))
    events.sort(key=lambda e: e[0])
    recent = events[-n_swings:]

    swings = []
    for i, label, price in recent:
        swings.append({
            "type": label,
            "price": float(price),
            "time_utc": times[i].isoformat(),
            "bars_ago": n - 1 - i,
        })

    return {
        "n_bars": n,
        "data_range_utc": [times[0].isoformat(), times[-1].isoformat()],
        "swings": swings,
    }


def compute_all_swings(adapter=None, symbol=SYMBOL) -> dict:
    """Dict moi khung trong TF_LADDER — moi khung try/except RIENG, khung loi ghi
    {"error": "..."} thay vi {"swings": [...]} (y het compute_all_swings() goc)."""
    if adapter is None:
        adapter = BingXAdapter()

    timeframes = {}
    for tf_name, interval, n_bars, n_swings in TF_LADDER:
        try:
            timeframes[tf_name] = _swing_data_for_timeframe(
                adapter, symbol, interval, tf_name, n_bars, n_swings)
        except Exception as e:
            timeframes[tf_name] = {"error": str(e)}
            _log_exception(f"swings {tf_name}")

    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "symbol": symbol,
        "timeframes": timeframes,
    }


def write_state(state: dict):
    """Ghi atomic (.tmp + os.replace) roi DOC LAI parse xac minh (postcondition)."""
    tmp = STATE_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, STATE_FILE)
    verify = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    if verify.get("generated_utc") != state["generated_utc"]:
        raise RuntimeError("Postcondition that bai: state doc lai khong khop vua ghi")


def main():
    state = compute_all_swings()

    ok_tfs = [tf for tf, d in state["timeframes"].items() if "error" not in d]
    if not ok_tfs:
        _safe_print("[LOI] TAT CA khung deu loi — GIU NGUYEN state cu, "
                    "xem btc_get_recent_swings_errors.log")
        return

    try:
        write_state(state)
    except Exception:
        _safe_print("[LOI] ghi state that bai — xem btc_get_recent_swings_errors.log")
        _log_exception("write_state")
        return

    for tf_name, _, _, n_swings in TF_LADDER:
        data = state["timeframes"][tf_name]
        _safe_print(f"\n=== {tf_name} — swing gan nhat (fractal 5-bar, wing={FRACTAL_WING}) ===")
        if "error" in data:
            _safe_print(f"  [LOI] {data['error']}")
            continue
        _safe_print(f"(du lieu {data['n_bars']} bar da dong, "
                    f"{data['data_range_utc'][0]} -> {data['data_range_utc'][1]})")
        if not data["swings"]:
            _safe_print("  Khong tim thay swing nao trong cua so du lieu nay.")
            continue
        for sw in data["swings"]:
            t = datetime.fromisoformat(sw["time_utc"])
            _safe_print(f"  {sw['type']:10s}  ${sw['price']:>12,.1f}   "
                        f"{t.strftime('%Y-%m-%d %H:%M')} UTC   "
                        f"({sw['bars_ago']} bar truoc bar dong gan nhat)")
    _safe_print(f"\nstate -> {STATE_FILE.name}")


if __name__ == "__main__":
    main()
