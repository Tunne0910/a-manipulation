"""Doc swing high/low GAN NHAT tren du lieu MT5 SONG, dung NGUYEN dinh nghia fractal
goc tu analysis/swing_utils.py (find_fractals: fractal 5-bar wing=2, khong doi gi).
CHI DOC — khong dat/sua/dong lenh.

Chay: python get_recent_swings.py   (terminal MT5 dang mo, da dang nhap)

compute_all_swings() (them 2026-07-09, xem prompt_claude_code_live_state_writer_2026-07-09.md):
ham thuan tuy tra ve dict moi khung trong TF_LADDER cho mcp/live_state_writer.py. Moi khung
xu ly DOC LAP trong try/except rieng (1 khung loi khong lam hong cac khung con lai — giong
pattern per-row isolation cua alert_watcher.py). main() KHONG doi hanh vi console.

Mo rong 2026-07-13 (Mduc quyet): lop QUAN SAT (state + dashboard) thu THAT RONG nhieu khung
de phuc vu doc/quan lenh — KHAC lop chien luoc (narrow). Ladder tu [D1,H4,M15] thanh
[D1,H4,H1,M30,M15,M5,M1]. Day KHONG mo lai scalping (market_analysis_method.md muc 8 van
dong), chi bo sung goc nhin timeframe. Cap so swing tra ve theo khung (TF_LADDER) de M1/M5
khong tra hang tram diem; khung nho pull nhieu bar hon (600) nhung cap de khong nang.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "analysis"))
from swing_utils import find_fractals, FRACTAL_WING

import MetaTrader5 as mt5
import numpy as np
from datetime import datetime, timezone

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    # kiem tra "is not None" (them 2026-07-09): script nay gio duoc import boi
    # live_state_writer.py, co the chay qua pythonw.exe (sys.stdout la None) — thieu
    # kiem tra nay se crash ngay o import time, TRUOC ca khi vao try/except cua caller.
    sys.stdout.reconfigure(encoding="utf-8")

SYMBOL = "XAUUSDm"
N_BARS = 300  # du de co it nhat 4-5 swing gan nhat + wing cho fractal cuoi cung
N_SWINGS_SHOW = 5

# Ladder day du cho lop QUAN SAT (Mduc quyet 2026-07-13): (ten, mt5_tf, n_bars, n_swings).
# Khung lon giu nguyen 300 bar / 5 swing nhu truoc; M15/M5/M1 lay 8 swing gan nhat,
# M5/M1 pull 600 bar (M1 600 bar ~ 10h) de chac chan du swing gan day ma van nhe.
TF_LADDER = [
    ("D1",  mt5.TIMEFRAME_D1,  N_BARS, N_SWINGS_SHOW),
    ("H4",  mt5.TIMEFRAME_H4,  N_BARS, N_SWINGS_SHOW),
    ("H1",  mt5.TIMEFRAME_H1,  N_BARS, N_SWINGS_SHOW),
    ("M30", mt5.TIMEFRAME_M30, N_BARS, N_SWINGS_SHOW),
    ("M15", mt5.TIMEFRAME_M15, N_BARS, 8),
    ("M5",  mt5.TIMEFRAME_M5,  600,    8),
    ("M1",  mt5.TIMEFRAME_M1,  600,    8),
]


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


def _swing_data_for_timeframe(symbol, tf, tf_name, n_bars=N_BARS, n_swings=N_SWINGS_SHOW):
    """Tinh du lieu swing thuan tuy cho 1 khung, tra ve dict. Raise Exception neu loi
    (caller — CLI hoac compute_all_swings — quyet dinh xu ly). Dung lai NGUYEN logic tinh
    toan cua swings_for_timeframe() ban dau; 2026-07-13 them n_bars/n_swings theo khung
    (TF_LADDER), default giu nguyen gia tri cu."""
    rates = mt5.copy_rates_from_pos(symbol, tf, 0, n_bars)
    if rates is None or len(rates) < n_bars:
        raise RuntimeError(f"[{tf_name}] copy_rates_from_pos tra ve "
                           f"{0 if rates is None else len(rates)}/{n_bars} bar: {mt5.last_error()}")
    rates = rates[:-1]  # bo bar dang hinh thanh — dung y het quy uoc context_snapshot.py
    high = rates["high"].astype(float)
    low = rates["low"].astype(float)
    times = rates["time"]

    is_sh, is_sl = find_fractals(high, low)
    # fractal wing=2 -> FRACTAL_WING bar cuoi cung chua the xac nhan (thieu du bar sau)
    # da tu dong loai vi find_fractals chi xet i trong [w, n-w)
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
        t = datetime.fromtimestamp(int(times[i]), tz=timezone.utc)
        bars_ago = n - 1 - i
        swings.append({
            "type": label,
            "price": float(price),
            "time_utc": t.isoformat(),
            "bars_ago": bars_ago,
        })

    return {
        "n_bars": n,
        "data_range_utc": [
            datetime.fromtimestamp(int(times[0]), tz=timezone.utc).isoformat(),
            datetime.fromtimestamp(int(times[-1]), tz=timezone.utc).isoformat(),
        ],
        "swings": swings,
    }


def swings_for_timeframe(symbol, tf, tf_name, n_bars=N_BARS, n_swings=N_SWINGS_SHOW):
    """CLI: tinh + print y het hanh vi ban dau. Parse lai isoformat string tu
    _swing_data_for_timeframe() thanh datetime de dinh dang print (str()/strftime) khop
    byte-for-byte voi truoc khi refactor — gia tri datetime khong doi, chi doi duong di."""
    data = _swing_data_for_timeframe(symbol, tf, tf_name, n_bars=n_bars, n_swings=n_swings)
    n = data["n_bars"]
    range_start = datetime.fromisoformat(data["data_range_utc"][0])
    range_end = datetime.fromisoformat(data["data_range_utc"][1])

    print(f"\n=== {tf_name} — {n_swings} swing gan nhat (fractal 5-bar, wing={FRACTAL_WING}) ===")
    print(f"(du lieu {n} bar da dong, {range_start} "
          f"-> {range_end})")
    if not data["swings"]:
        print("  Khong tim thay swing nao trong cua so du lieu nay.")
        return
    for sw in data["swings"]:
        t = datetime.fromisoformat(sw["time_utc"])
        print(f"  {sw['type']:10s}  ${sw['price']:,.3f}   {t.strftime('%Y-%m-%d %H:%M')} UTC   "
              f"({sw['bars_ago']} bar truoc bar dong gan nhat)")


def compute_all_swings(symbol=SYMBOL) -> dict:
    """Tra dict cho moi khung trong TF_LADDER (D1/H4/H1/M30/M15/M5/M1 tu 2026-07-13).
    Moi khung xu ly DOC LAP trong try/except rieng — 1 khung loi (vd MT5 tam tra None)
    KHONG duoc lam hong cac khung con lai. Khung loi ghi {"error": "..."} thay vi
    {"swings": [...]}."""
    _ensure_initialized()
    symbol = _resolve_symbol()

    timeframes = {}
    for tf_name, tf, n_bars, n_swings in TF_LADDER:
        try:
            timeframes[tf_name] = _swing_data_for_timeframe(
                symbol, tf, tf_name, n_bars=n_bars, n_swings=n_swings)
        except Exception as e:
            timeframes[tf_name] = {"error": str(e)}

    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "symbol": symbol,
        "timeframes": timeframes,
    }


def main():
    _ensure_initialized()
    symbol = _resolve_symbol()
    for tf_name, tf, n_bars, n_swings in TF_LADDER:
        swings_for_timeframe(symbol, tf, tf_name, n_bars=n_bars, n_swings=n_swings)


if __name__ == "__main__":
    main()
