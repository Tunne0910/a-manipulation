"""Range-revert watcher — scalp_range_revert (mode thu 3 sau alert_watcher.py/
sniper_watcher.py), xem prompt_claude_code_range_revert_watcher_2026-07-09.md +
scalping_range_revert_checklist.md + analysis/test_range_revert_scalp_backtest.py
(n=3.491, avg_R=+0,0666, qua du outlier-check/split-half/permutation/placebo).

Khac sniper_watcher.py: vung KHONG doc tu file curated (khong co sniper_zones.csv
tuong duong) — range tinh SONG tu rolling window M1 moi lan chay (hoan toan co
hoc, khong can Cowork phan doan truoc). Mirror TOAN BO pattern da hardened cua
sniper_watcher.py: atomic write, _safe_print, guard sys.stdout is not None, moi
lan chay la 1 lan kiem tra (khong tu lap vong ben trong), try/except co lap logic
chinh (chi co 1 "item" — trang thai range hien tai — moi lan chay, khac sniper_
watcher.py lap qua nhieu dong CSV), error log chi danh cho exception that.

CHI DOC MT5 — KHONG order_send/order_check hay bat ky ham dat/sua/dong lenh nao.
KHONG dung/sua sniper_watcher.py, sniper_zones.csv, watch_levels.csv, hay bat ky
state file nao cua alert_watcher.py/sniper_watcher.py. File/state/log deu ten
rieng biet hoan toan (range_revert_watcher_*).

Tham so LAY DUNG tu analysis/test_range_revert_scalp_backtest.py, KHONG tu doi
(doi ngam se mat lien ket voi bang chung backtest da co).

Chay 1 lan: python range_revert_watcher.py   (co console, thay print binh thuong)
Chay qua Task Scheduler: pythonw.exe (KHONG console) — Task Scheduler lap lai moi
1 phut, giong XAUUSD-SniperWatcher.

QUAN TRONG khi chay bang pythonw.exe: sys.stdout/sys.stderr la None (khong co
console de ghi ra) — MOI print() se nem AttributeError neu khong bao ve. Toan bo
logic chinh boc trong try/except o entry point; loi bat duoc GHI DAY DU traceback
+ timestamp vao mcp/range_revert_watcher_errors.log (append) thay vi hien console.
In thuong (khong phai loi) dung _safe_print().

[Exploratory]: tin hieu da qua backtest nghiem tuc hon sniper_micro (4 lop kiem,
khong lat dau o outlier-check, split-half CA HAI DUONG, permutation p=0.0063,
placebo domain-vat-chat khac biet ro) nhung CHUA du du lieu dai han (~3,5 thang)
de tin day du, CHUA tru spread/slippage that. Script CHI bao dong kem so da tinh
san — KHONG tu dat lenh duoi bat ky hinh thuc nao.

Follow-up 2026-07-09 — sua tautology toan hoc trong range_held: cong thuc GOC
(W=30 bar, range_high/range_low VA range_held deu tinh tu CUNG 1 window) la 1
tautology — vi moi nen hop le co low<=close<=high, close cua BAT KY bar nao trong
window LUON nam trong [range_low,range_high] cua chinh window do (verify bang ca
suy luan toan hoc lan du lieu trending gia lap, ca 2 deu cho held=True du du dinh
test truong hop range da bi pha). Da sua o tang nghien cuu (analysis/test_range_
revert_scalp_backtest.py) — edge SONG SOT sau khi sua (+0,0666 -> +0,0776). Script
nay dong bo theo cong thuc MOI: tach 2 doan TACH BIET —
  - W_ESTABLISH (30 bar, doan CU, xa hon) -> dinh nghia range_high/range_low.
  - W_CONFIRM (15 bar, doan MOI, gan bar hien tai hon nhung KHONG gom chinh no)
    -> kiem tra range_held (close cua doan nay phai nam trong bien da dinh nghia
    o doan CU). Vi 2 tap du lieu KHONG chong lan, day khong con la tautology.
Buoc 5 tro di (cham bien/rejection/M5-confirm/SL-TP/lots/log/dedup) GIU NGUYEN
logic cu, khong doi.
"""
import csv
import json
import math
import os
import sys
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

import MetaTrader5 as mt5
import requests

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONTEXT_SNAPSHOT_STATE = PROJECT_ROOT / "mcp" / "context_snapshot_state.json"
STATE_FILE = PROJECT_ROOT / "mcp" / "range_revert_watcher_state.json"
SIGNALS_LOG = PROJECT_ROOT / "range_revert_watcher_signals_log.csv"
ERROR_LOG = Path(__file__).resolve().parent / "range_revert_watcher_errors.log"
SYMBOL = "XAUUSDm"
# Topic ntfy.sh dung chung voi alert_watcher.py/sniper_watcher.py (Mduc subscribe
# qua app ntfy, khong doi tru khi bi lo).
NTFY_TOPIC = "xauusd-mduc-6mrziuzdypj1"

# Tham so LAY DUNG tu analysis/test_range_revert_scalp_backtest.py — KHONG tu doi.
W_ESTABLISH = 30        # so bar M1 - doan CU, thiet lap bien range (~30 phut)
W_CONFIRM = 15          # so bar M1 - doan MOI, PHAI nam trong bien da thiet lap
MIN_RANGE_W = 3.0       # USD
MAX_RANGE_W = 15.0      # USD
TOL = 1.5               # USD - dung sai cham bien
REJECT_FRAC = 0.4
BUFFER = 0.3
TP_FRAC = 0.25          # TP = 25% duong vao range - DA TEST, KHONG doi
MAX_HOLD_MIN = 60       # chi de tham khao/bao trong message, script khong tu dong lenh
RISK_TIERS = [(2, "Muc 1"), (4, "Muc 2"), (6, "Muc 3")]
M1_BARS_NEEDED = W_ESTABLISH + W_CONFIRM + 10  # dung DUNG cong thuc prompt

# Va 2026-07-10 (SAU KHI kiem chung nguoc bang 2 script analysis/test_range_revert_
# trend_filter_recheck.py + analysis/test_range_revert_execution_lag_recheck.py):
# subset "co du khoang cach de vao lenh that" (dung tieu chuan MIN_TP_DISTANCE_LIVE
# giong watcher nay) cho winrate 24-33% va avg_R AM hoac gan 0 o hau het cac muc do
# tre (0-5 phut) — KHAC HAN avg_R=+0.0776 cua backtest goc (backtest goc dem ca cac
# lenh TP cham gan nhu ngay lap tuc, khoang cach qua nho de thuc su vao lenh, lam
# phinh winrate). Ket luan: phien ban CO THE THUC CHIEN cua scalp_range_revert
# (bat buoc co du khoang cach entry-TP) KHONG con Confirmed — tam DUNG ban thong
# bao live, CHI ghi log de tiep tuc nghien cuu, xem scalping_range_revert_checklist.md.
LIVE_ALERTS_ENABLED = False  # False = van chay/tinh/ghi log binh thuong, CHI tat
                              # buoc goi _notify() (toast/ntfy) - dung de dung ban
                              # tin hieu ra may Mduc trong luc cho danh gia lai.

# --- Vá 2026-07-09 (bug bắn lặp liên tục + SL/TP qua sat, xem CHANGELOG duoi) ---
COOLDOWN_MIN = 30          # phut - 1 bien gia chi duoc bao lai sau khi cach lan
                            # truoc >= tung nay phut, du bar rejection moi la bar nao
MIN_SL_DISTANCE_LIVE = 2.5  # USD - LOC CHI DE THUC CHIEN (khong doi cong thuc SL/TP
                            # cua backtest), bo qua tin hieu neu SL < nguong nay vi
                            # spread that (~0.2-0.5) se an qua nhieu % SL de co the
                            # thuc thi hop ly. Backtest van tinh tren toan bo populat-
NET_DRIFT_MAX_FRAC = 0.5    # Va 2026-07-10: sau khi Mduc bao "chien luoc sai hoan
                            # toan", doi chieu 9 tin hieu 14:00-17:34 UTC 2026-07-09
                            # (sau khi da co loc SL) qua bo loc TP moi ben duoi -> 8/9
                            # co TP SAI PHIA (gia da chay qua muc tieu gan nhu ngay khi
                            # ban). Nguyen nhan goc: thi truong dang trend that (khop
                            # voi nhan dinh "da len rat manh" cua Mduc cung ngay) - cong
                            # thuc "range chua bi pha" (establish/confirm) van co the
                            # thoa toan hoc ke ca khi gia dang di 1 duong tuong doi
                            # thang (trend), khong that su dao dong qua lai. Them loc
                            # MOI: neu do dich chuyen NET (dau-cuoi establish_bars) vuot
                            # qua ty le nay cua range_width, coi la dang TREND chu khong
                            # phai RANGING, bo qua. [Exploratory - loc them post-hoc
                            # dua tren quan sat thuc te 2026-07-10, CHUA qua backtest
                            # rieng - can kiem chung lai sau khi co du forward-log].
MIN_TP_DISTANCE_LIVE = 2.0  # USD - Va 2026-07-10: TP tinh tu bien range CO DINH tai
                            # luc phat hien, con entry_ref la gia LIVE tai luc ban (co
                            # do tre 1-2 phut). Neu gia da chay gan het duong toi TP
                            # trong luc cho, TP co the tut lai SAU LUNG entry (sai
                            # PHIA so voi huong) hoac con qua sat de dang gia tri. Bat
                            # buoc TP dung phia (LONG: tp>entry; SHORT: tp<entry) VA
                            # cach entry >= nguong nay, neu khong bo qua tin hieu (con
                            # duong da chay gan het, khong con canh de bao).
                            # ion (khong loc nguong nay) - forward-log qua watcher se
                            # LECH ve phia setup rong/sach hon so voi backtest gop, ghi
                            # chu ro khi danh gia sau nay.

# CHANGELOG 2026-07-09 (sau khi Mduc bao "setup lien tuc, entry/tp/sl qua sat"):
# 1) dedup_key GOC = f"{boundary}|{rejection_bar_time_utc}" - vi rejection_bar_time_utc
#    doi MOI PHUT (nen M1 vua dong), cung 1 bien gia dang bi test lien tuc trong luc
#    gia dap denh gan do se tao dedup_key MOI moi phut -> ban lai lien tuc (xac nhan
#    tu range_revert_watcher_signals_log.csv: 4 tin hieu 11:49-11:52 UTC cung range_
#    high=4107.354, cach dung 1 phut). Sua: dedup_key CHI con boundary+direction (bo
#    bar time), cong voi co-che cooldown theo thoi gian (COOLDOWN_MIN) trong main().
# 2) SL/TP tinh dung cong thuc backtest (KHONG doi BUFFER/TP_FRAC - giu lien ket bang
#    chung), nhung them 1 lop loc CHI o watcher (khong o backtest): bo qua neu sl_
#    distance < MIN_SL_DISTANCE_LIVE. Ly do: backtest khong tru spread/slippage, SL
#    trung binh ~1.6-1.7 nen ve mat R-multiple van duong, nhung SL <$2.5 khong thuc
#    chien hop ly voi spread Exness that (~0.2-0.5, an 10-100% SL). Tin hieu bi loc
#    o day KHONG bi coi la sai/negative - chi la khong du "rong" de bao dong that.

SIGNALS_LOG_HEADER = [
    "fired_utc", "direction", "range_high", "range_low", "range_width", "entry_ref",
    "sl_price", "sl_distance", "tp_price", "tp_distance", "lots_muc1", "lots_muc2",
    "lots_muc3", "m5_confirm", "rejection_bar_time_utc", "regime_tercile",
]


def _safe_print(msg: str):
    """In binh thuong khi co console (python.exe); tu bo qua khong crash khi chay qua
    pythonw.exe (sys.stdout la None, khong co console de ghi ra)."""
    try:
        print(msg)
    except Exception:
        pass


def _log_line(line: str):
    """Ghi 1 dong co timestamp vao range_revert_watcher_errors.log — dung cho canh
    bao khong fatal (vd ntfy that bai, du lieu bat thuong) de khong bi mat hoan toan
    khi chay pythonw."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {line}\n")


def _log_exception(context: str):
    """Ghi traceback DAY DU + timestamp vao range_revert_watcher_errors.log — goi tu
    try/except o entry point khi co loi bat ky trong logic chinh."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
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


def _load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def _save_state(state: dict):
    """Ghi ra file tam roi os.replace() atomic sang file that — tranh file state bi
    hong/do dang neu tien trinh bi kill giua chung luc dang ghi. os.replace() la
    atomic o cap OS tren ca Windows va POSIX."""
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


def _read_regime_tercile():
    """Chi doc field volatility_regime.tercile tu context_snapshot_state.json (file
    cua live_state_writer.py, KHONG sua). Neu khong doc duoc, tra None (khong chan
    tin hieu, chi thieu ghi chu regime trong thong bao)."""
    try:
        if not CONTEXT_SNAPSHOT_STATE.exists():
            _log_line("CANH BAO: khong tim thay context_snapshot_state.json — bo qua regime.")
            return None
        data = json.loads(CONTEXT_SNAPSHOT_STATE.read_text(encoding="utf-8"))
        return data.get("volatility_regime", {}).get("tercile")
    except Exception:
        _log_exception("_read_regime_tercile")
        return None


def _is_rejection(direction, h, l, c):
    rng = h - l
    if rng <= 0:
        return False
    if direction == "SHORT":
        return (h - c) >= REJECT_FRAC * rng
    else:
        return (c - l) >= REJECT_FRAC * rng


def _make_m5_synthetic(m1_bars, end_index):
    """Gop 5 nen M1 gan nhat KET THUC tai end_index (bao gom end_index) thanh 1 nen
    M5 tong hop OHLC chuan. m1_bars phai o thu tu tang dan theo thoi gian."""
    if end_index - 4 < 0:
        return None
    window = m1_bars[end_index - 4: end_index + 1]
    return {
        "open": window[0]["open"],
        "close": window[-1]["close"],
        "high": max(b["high"] for b in window),
        "low": min(b["low"] for b in window),
    }


def _detect(m1_bars, last_closed_index, bid, ask):
    """Tinh toan THUAN (khong side-effect) — tra ve (skip_reason, info). skip_reason
    la None khi tin hieu hop le (info chua day du du lieu de fire); nguoc lai info
    la None (tru truong hop skip_reason='bad_calc', giu lai info de log canh bao).

    Follow-up 2026-07-09: tach 2 doan TACH BIET (khong chong lan) de tranh tautology
    toan hoc cua cong thuc goc (xem docstring dau file) — establish_bars (doan CU,
    W_ESTABLISH bar, xa hon) dinh nghia range_high/range_low; confirm_bars (doan MOI,
    W_CONFIRM bar, gan bar hien tai hon nhung KHONG gom chinh no) kiem tra range_held."""
    confirm_start = last_closed_index - W_CONFIRM
    establish_start = confirm_start - W_ESTABLISH
    if establish_start < 0:
        return "khong_du_bar", None
    establish_bars = m1_bars[establish_start:confirm_start]
    confirm_bars = m1_bars[confirm_start:last_closed_index]

    range_high = max(b["high"] for b in establish_bars)
    range_low = min(b["low"] for b in establish_bars)
    range_width = range_high - range_low

    if range_width < MIN_RANGE_W or range_width > MAX_RANGE_W:
        return "no_range", None

    # Va 2026-07-10 (xem NET_DRIFT_MAX_FRAC o dau file): loai truong hop dang TREND
    # chu khong phai RANGING du toan hoc van thoa "range chua bi pha" ben duoi.
    net_drift = establish_bars[-1]["close"] - establish_bars[0]["close"]
    if range_width > 0 and abs(net_drift) > NET_DRIFT_MAX_FRAC * range_width:
        return "trending_not_ranging", None

    # Buoc 4 — range_held: close cua doan MOI (confirm_bars, TACH BIET voi doan dung
    # de dinh nghia range_high/range_low) phai nam trong dung sai TOL.
    range_held = all(range_low - TOL <= b["close"] <= range_high + TOL for b in confirm_bars)
    if not range_held:
        return "range_broken", None

    # Buoc 5 — bar hien tai (da dong) co cham DUNG 1 bien khong (ca 2 hoac khong cham
    # gi deu bo qua).
    last_closed = m1_bars[last_closed_index]
    bh, bl, bc = last_closed["high"], last_closed["low"], last_closed["close"]
    touched_top = bh >= range_high - TOL
    touched_bottom = bl <= range_low + TOL

    if touched_top and not touched_bottom:
        direction, boundary_price = "SHORT", range_high
    elif touched_bottom and not touched_top:
        direction, boundary_price = "LONG", range_low
    else:
        return "no_touch", None

    # Buoc 6 — rejection tai bien. Huong LUON tu VI TRI BIEN (tren=SHORT, duoi=LONG),
    # nen rejection CHI dung de xac nhan TIMING, khong tu suy huong khac.
    if not _is_rejection(direction, bh, bl, bc):
        return "no_reject", None

    # Buoc 7 — M5-confirm: tinh/log, KHONG dung de chan tin hieu (chua co bang chung
    # rieng cho range-revert, chi la flag thong tin).
    m5 = _make_m5_synthetic(m1_bars, last_closed_index)
    m5_confirm = m5 is not None and _is_rejection(direction, m5["high"], m5["low"], m5["close"])

    # Buoc 8 — SL/TP/entry_ref (SHORT ban o bid, LONG mua o ask — dung bai hoc bug 2
    # cua sniper_watcher.py).
    entry_ref = ask if direction == "LONG" else bid
    if direction == "SHORT":
        sl_price = bh + BUFFER
        tp_price = range_high - TP_FRAC * range_width
    else:
        sl_price = bl - BUFFER
        tp_price = range_low + TP_FRAC * range_width
    sl_distance = abs(sl_price - entry_ref)
    tp_distance = abs(tp_price - entry_ref)

    if sl_distance <= 0 or tp_distance <= 0:
        return "bad_calc", {
            "direction": direction, "entry_ref": entry_ref, "sl_price": sl_price,
            "tp_price": tp_price, "sl_distance": sl_distance, "tp_distance": tp_distance,
        }

    # Vá 2026-07-09: loc CHI thuc chien - SL qua sat spread that thi khong bao (xem
    # CHANGELOG dau file). Khong doi cong thuc SL/TP, chi khong alert khi qua sat.
    if sl_distance < MIN_SL_DISTANCE_LIVE:
        return "sl_too_tight_live", {
            "direction": direction, "sl_distance": sl_distance, "tp_distance": tp_distance,
            "boundary_price": boundary_price,
        }

    # Va 2026-07-10: TP phai dung PHIA voi huong VA cach entry_ref du xa (xem giai
    # thich MIN_TP_DISTANCE_LIVE o dau file) - neu khong, gia da chay gan het duong
    # trong luc cho, bao luc nay se gay hieu lam (TP hien "sau lung" entry, trong nhu
    # sai huong).
    tp_side_ok = (direction == "LONG" and tp_price > entry_ref) or \
                 (direction == "SHORT" and tp_price < entry_ref)
    if not tp_side_ok or tp_distance < MIN_TP_DISTANCE_LIVE:
        return "tp_stale_or_too_close", {
            "direction": direction, "sl_distance": sl_distance, "tp_distance": tp_distance,
            "tp_price": tp_price, "entry_ref": entry_ref, "boundary_price": boundary_price,
        }

    rejection_bar_time_utc = datetime.fromtimestamp(last_closed["time"], tz=timezone.utc).isoformat()
    # Vá 2026-07-09: dedup_key CHI con boundary+direction (bo bar-time) - cooldown
    # theo thoi gian xu ly o main() de tranh ban lai lien tuc khi gia dap denh gan
    # cung 1 bien nhieu phut lien tiep (xem CHANGELOG dau file).
    dedup_key = f"{round(boundary_price, 1)}|{direction}"

    return None, {
        "direction": direction, "boundary_price": boundary_price,
        "range_high": range_high, "range_low": range_low, "range_width": range_width,
        "entry_ref": entry_ref, "sl_price": sl_price, "tp_price": tp_price,
        "sl_distance": sl_distance, "tp_distance": tp_distance,
        "m5_confirm": m5_confirm, "rejection_bar_time_utc": rejection_bar_time_utc,
        "dedup_key": dedup_key,
    }


def _ensure_signals_log():
    if not SIGNALS_LOG.exists():
        with open(SIGNALS_LOG, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(SIGNALS_LOG_HEADER)


def _append_signal_log(row: dict):
    _ensure_signals_log()
    with open(SIGNALS_LOG, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=SIGNALS_LOG_HEADER).writerow(row)


def main():
    _ensure_initialized()
    symbol = _resolve_symbol()
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise RuntimeError(f"symbol_info_tick({symbol!r}) tra None: {mt5.last_error()}")
    bid = tick.bid
    ask = tick.ask
    now = datetime.now(timezone.utc)

    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, M1_BARS_NEEDED)
    if rates is None or len(rates) < W_ESTABLISH + W_CONFIRM + 6:
        raise RuntimeError(f"copy_rates_from_pos M1 khong du du lieu: {mt5.last_error()}")
    m1_bars = [
        {
            "time": int(r["time"]),
            "open": float(r["open"]),
            "high": float(r["high"]),
            "low": float(r["low"]),
            "close": float(r["close"]),
        }
        for r in rates
    ]
    # Nen dong gan nhat = phan tu ap chot (giong sniper_watcher.py: copy_rates_from_pos
    # tra ca nen dang hinh thanh o vi tri 0 khi lay tu pos=0, nen bo qua phan tu cuoi
    # cung (dang chay), dung phan tu ap chot lam "nen M1 gan nhat da dong").
    last_closed_index = len(m1_bars) - 2

    regime_tercile = _read_regime_tercile()
    state = _load_state()

    n_no_range = n_range_broken = n_no_touch = n_no_reject = n_bad_calc = n_dup = n_fired = 0
    n_sl_too_tight = n_tp_stale = n_trending = 0

    try:
        skip_reason, info = _detect(m1_bars, last_closed_index, bid, ask)

        if skip_reason == "khong_du_bar":
            raise RuntimeError("Khong du bar de dung window W_ESTABLISH+W_CONFIRM — tang M1_BARS_NEEDED.")
        elif skip_reason == "no_range":
            n_no_range += 1
            _safe_print(f"[{now.isoformat()}] Khong co range hop le luc nay "
                        f"(can range_width trong [{MIN_RANGE_W},{MAX_RANGE_W}]).")
        elif skip_reason == "range_broken":
            n_range_broken += 1
            _safe_print(f"[{now.isoformat()}] Range vua bi pha trong window — day la dia ban "
                        f"failed-break, CHUA co bang chung, bo qua.")
        elif skip_reason == "trending_not_ranging":
            n_trending += 1
            _safe_print(f"[{now.isoformat()}] Do dich chuyen NET trong window vuot qua "
                        f"{NET_DRIFT_MAX_FRAC*100:.0f}% range_width — dang TREND chu khong phai "
                        f"RANGING, bo qua.")
        elif skip_reason == "no_touch":
            n_no_touch += 1
            _safe_print(f"[{now.isoformat()}] Bar hien tai khong cham dung 1 bien — bo qua.")
        elif skip_reason == "no_reject":
            n_no_reject += 1
            _safe_print(f"[{now.isoformat()}] Cham bien nhung khong rejection ro — bo qua.")
        elif skip_reason == "bad_calc":
            n_bad_calc += 1
            _log_line(f"BO QUA (sl_distance/tp_distance <= 0, du lieu bat thuong): {info!r}")
        elif skip_reason == "sl_too_tight_live":
            n_sl_too_tight += 1
            _safe_print(f"[{now.isoformat()}] Cham bien ${info['boundary_price']:,.2f}, co reject, "
                        f"nhung SL chi cach ${info['sl_distance']:.2f} (< ${MIN_SL_DISTANCE_LIVE:.2f}) "
                        f"— qua sat spread that, bo qua khong bao dong.")
        elif skip_reason == "tp_stale_or_too_close":
            n_tp_stale += 1
            _safe_print(f"[{now.isoformat()}] Cham bien ${info['boundary_price']:,.2f}, co reject, "
                        f"nhung TP ${info['tp_price']:,.3f} sai phia hoac qua sat entry "
                        f"${info['entry_ref']:,.3f} (cach ${info['tp_distance']:.2f}) — gia da chay "
                        f"gan het duong trong luc cho, bo qua khong bao dong.")
        else:
            dedup_key = info["dedup_key"]
            # Vá 2026-07-09: cooldown theo thoi gian thay vi khoa vinh vien theo bar-
            # time (xem CHANGELOG dau file) - cung 1 bien gia chi duoc bao lai sau khi
            # cach lan bao truoc >= COOLDOWN_MIN phut.
            is_dup = False
            prior = state.get(dedup_key)
            if prior:
                try:
                    last_fired = datetime.fromisoformat(prior["fired_utc"])
                    if (now - last_fired) < timedelta(minutes=COOLDOWN_MIN):
                        is_dup = True
                except Exception:
                    is_dup = False
            if is_dup:
                n_dup += 1
                _safe_print(f"[{now.isoformat()}] Da ban tin hieu cho bien nay trong vong "
                            f"{COOLDOWN_MIN} phut gan day ({dedup_key}) — bo qua.")
            else:
                lots_by_tier = {}
                for risk_dollars, tier_name in RISK_TIERS:
                    lots = math.floor((0.01 * risk_dollars / info["sl_distance"]) / 0.01) * 0.01
                    lots_by_tier[tier_name] = round(lots, 2)

                direction = info["direction"]
                # Va 2026-07-10: rut gon + xuong dong cho de doc (Mduc bao format cu
                # 1 doan van dai kho doc). Them dong Entry ro rang (truoc day thieu,
                # chi co "gia hien tai" = bid, sai cho LONG vi entry phai la ask).
                title = f"RANGE-REVERT {direction} @ ${info['boundary_price']:,.2f}"
                message = (
                    f"Entry ~${info['entry_ref']:,.3f}\n"
                    f"SL ${info['sl_price']:,.3f} (-{info['sl_distance']:.2f})\n"
                    f"TP ${info['tp_price']:,.3f} (+{info['tp_distance']:.2f})\n"
                    f"Lots M1={lots_by_tier['Muc 1']:.2f} M2={lots_by_tier['Muc 2']:.2f} "
                    f"M3={lots_by_tier['Muc 3']:.2f}\n"
                    f"Range ${info['range_low']:,.2f}-${info['range_high']:,.2f} "
                    f"(rong {info['range_width']:.1f}) | M5-confirm={'co' if info['m5_confirm'] else 'khong'} "
                    f"| regime={regime_tercile or '?'}\n"
                    f"[Exploratory] Tu xac nhan truoc khi vao lenh."
                )
                # Va 2026-07-10: TAM DUNG ban thong bao that (xem LIVE_ALERTS_ENABLED
                # dau file - kiem chung nguoc cho thay phien ban thuc chien duoc
                # KHONG con edge duong ro rang). Van tinh toan + ghi log day du de
                # tiep tuc nghien cuu, chi khong day toast/ntfy ra may Mduc nua.
                if LIVE_ALERTS_ENABLED:
                    _notify(title, message)
                else:
                    _safe_print(f"[LIVE_ALERTS_ENABLED=False - KHONG ban toast] {title} — {message}")

                state[dedup_key] = {
                    "fired_utc": now.isoformat(),
                    "direction": direction,
                    "boundary_price": info["boundary_price"],
                }
                n_fired += 1
                _safe_print(f"[BAN TOAST] {title} — {message}")

                _append_signal_log({
                    "fired_utc": now.isoformat(),
                    "direction": direction,
                    "range_high": info["range_high"],
                    "range_low": info["range_low"],
                    "range_width": info["range_width"],
                    "entry_ref": info["entry_ref"],
                    "sl_price": info["sl_price"],
                    "sl_distance": info["sl_distance"],
                    "tp_price": info["tp_price"],
                    "tp_distance": info["tp_distance"],
                    "lots_muc1": lots_by_tier["Muc 1"],
                    "lots_muc2": lots_by_tier["Muc 2"],
                    "lots_muc3": lots_by_tier["Muc 3"],
                    "m5_confirm": info["m5_confirm"],
                    "rejection_bar_time_utc": info["rejection_bar_time_utc"],
                    "regime_tercile": regime_tercile or "",
                })
    except Exception:
        _log_line("LOI xu ly logic range-revert luot nay, se thu lai luot sau.")
        _log_exception("LOI xu ly logic chinh")

    _save_state(state)
    _safe_print(f"[{now.isoformat()}] bid={bid:.3f}  khong co range hop le={n_no_range}  "
                f"range da bi pha={n_range_broken}  khong cham bien={n_no_touch}  "
                f"khong reject={n_no_reject}  tinh toan bat thuong={n_bad_calc}  "
                f"SL qua sat(<{MIN_SL_DISTANCE_LIVE})={n_sl_too_tight}  "
                f"TP sai phia/qua sat(<{MIN_TP_DISTANCE_LIVE})={n_tp_stale}  "
                f"dang trend khong ranging={n_trending}  "
                f"da ban trong {COOLDOWN_MIN}p gan day={n_dup}  vua ban toast={n_fired}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log_exception("LOI trong main()")
