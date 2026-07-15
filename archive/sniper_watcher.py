"""Sniper watcher — scalping-mode (sniper_micro) auto-detect + auto-calc, xem
prompt_claude_code_sniper_watcher_2026-07-09.md + follow-up 2026-07-09 (doi nguon zone
sang sniper_zones.csv) + follow-up 2 2026-07-09 (canh bao "sap cham" + context_confirmed)
+ scalping_mode_selfexec_checklist.md.

Follow-up 4 (2026-07-09, sau audit cheo tu 1 AI khac) va 2 bug ky thuat, follow-up 5
(2026-07-09, audit cheo lan 2) them 1 lop validate cho tp_hint:
  - Bug 1 (TP): watch_levels.csv chua nhieu loai muc khac nhau (khang cu that, muc cho
    breakdown-xac-nhan, muc tam ly...) — chon TP thuan theo khoang cach gia co the chon
    nham loai, meo R:R hien thi. Sua: them cot tp_hint vao sniper_zones.csv (Cowork tu
    curate thu cong, dung tinh than Tang 3). Thu tu uu tien TP moi: (1) tp_hint hop le VA
    dung phia -> dung truc tiep, tp_source="curated"; (2) tp_hint rong/sai -> fallback
    logic cu tim trong watch_levels.csv, tp_source="structure_auto"; (3) khong co gi ->
    fallback_rr nhu cu.
  - Follow-up 5: tp_hint phai dung PHIA voi direction truoc khi duoc chap nhan lam TP
    (SHORT: tp_hint < entry_ref; LONG: tp_hint > entry_ref) — neu parse loi HOAC sai
    phia, coi nhu khong hop le (fallback nhu tren) VA ghi 1 dong canh bao vao error log
    (loi du lieu con nguoi khi Cowork nhap CSV, can lo ra chu khong am tham bo qua).
  - Bug 2 (entry_ref): SHORT ban o bid, LONG mua o ask — truoc day entry_ref luon dung
    bid ke ca LONG, lam lech sl_distance/tp_distance dung bang spread khi co zone LONG.
    Sua: entry_ref = tick.ask neu LONG, tick.bid neu SHORT. Canh bao "sap cham" (follow-
    up 2) VAN dung bid de do khoang cach toi level_price (chi la uoc luong, khong phai
    entry_ref that).

Follow-up 2 (2026-07-09) them 1 tang canh bao MOI, DOC LAP voi tin hieu full setup
(buoc 1-5 giu nguyen 100%, khong doi logic tin hieu cu). Follow-up 3 (2026-07-09) sua
1 lo hong dac ta trong follow-up 2 (xem chi tiet trong comment o buoc lien quan):
  - "Canh bao sap cham": chi dung bid hien tai (khong can nen M1), bat ky luc nao gia
    vao trong PROXIMITY_ALERT_DISTANCE ($7) quanh 1 vung active — ban toast 1 LAN DUY
    NHAT trong doi song dong do (state key rieng namespace "proximity|...").
  - Khi tin hieu full setup thuc su ban (rejection xac nhan qua buoc 1-4), kiem tra
    trang thai canh bao sap cham SAU KHI DA CAP NHAT trong chinh luot chay nay (khong
    phai truoc luot chay — sua o follow-up 3, vi TOUCH_TOLERANCE < PROXIMITY_ALERT_
    DISTANCE nen fired_utc luon ton tai vao luc nay): so sanh last_confirmed_utc (doc
    tuoi tu sniper_zones.csv) voi fired_utc do — neu Cowork da cap nhat sau do ->
    confirmed=True; neu chua ai cap nhat gi (ke ca truong hop vua ban trong chinh luot
    nay, vd gia gap thang vao thang cham+reject) -> van ban tin hieu binh thuong
    (KHONG chan) nhung them 1 dong canh bao dau message + context_confirmed=False.
  - Script CHI DOC cot last_confirmed_utc cua sniper_zones.csv, KHONG BAO GIO tu ghi/sua.

Watcher THU 2 song song alert_watcher.py, cung nguyen tac: CHI DOC MT5, KHONG goi
order_send/order_check hay bat ky ham dat/sua/dong lenh nao. Script nay PHAT HIEN
rejection tai cac vung trong sniper_zones.csv (bang cach nhin nen M1 + loc nhieu bang
nen M5 tong hop) roi TINH SAN SL/TP/size cho ca 3 Muc conviction — Mduc tu doc thong
bao va tu bam lenh neu dong y.

2 nguon du lieu TACH BACH (follow-up 2026-07-09, sau khi phat hien watch_levels.csv
viet tuong thuat cho nguoi doc, khong parse duoc huong may moc — 12/14 dong "huong mo
ho" khi con doc truc tiep watch_levels.csv):
  - sniper_zones.csv (goc project, Cowork duy tri): vung TRIGGER — cot 'direction' la
    literal "SHORT"/"LONG" (khong con suy doan tu van ban), thuong chi 1-3 dong da qua
    Tang 3 xac nhan. Day la nguon DUY NHAT cho buoc 1-4 (cham vung/rejection/loc nhieu).
  - watch_levels.csv (dung chung voi alert_watcher.py, CHI DOC, khong sua): nguon rong
    hon cho TP (buoc 5) — tim muc cau truc gan nhat theo huong co loi, chi dung cot
    level_price, khong dung direction_note.

Kien truc dung dung pattern alert_watcher.py: moi lan chay la 1 lan kiem tra (khong tu
lap vong ben trong) — Task Scheduler XAUUSD-SniperWatcher lap lai moi 1 phut.

CHI DOC: sniper_zones.csv, watch_levels.csv, mcp/context_snapshot_state.json (chi doc
field volatility_regime.tercile, khong sua). KHONG dung watch_levels_state.json cua
alert_watcher.py — state rieng: mcp/sniper_watcher_state.json.

Chay 1 lan: python sniper_watcher.py       (co console, thay print binh thuong)
Chay qua Task Scheduler: pythonw.exe (KHONG console) — Task Scheduler lap lai moi 1 phut.

QUAN TRONG khi chay bang pythonw.exe: sys.stdout/sys.stderr la None (khong co console de
ghi ra) — MOI print() se nem AttributeError neu khong bao ve. Toan bo logic chinh boc
trong try/except o entry point; loi bat duoc GHI DAY DU traceback + timestamp vao
mcp/sniper_watcher_errors.log (append) thay vi hien console. In thuong (khong phai loi)
dung _safe_print() — tu bo qua neu khong co console, khong crash. Error log CHI danh cho
exception that (khong ghi tung dong "huong khong hop le" moi lan chay — dem vao summary
print cuoi, tranh log phinh to vi du lieu tinh lap lai moi phut).
"""
import csv
import json
import math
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
SNIPER_ZONES_CSV = PROJECT_ROOT / "sniper_zones.csv"
WATCH_LEVELS_CSV = PROJECT_ROOT / "watch_levels.csv"
CONTEXT_SNAPSHOT_STATE = PROJECT_ROOT / "mcp" / "context_snapshot_state.json"
STATE_FILE = PROJECT_ROOT / "mcp" / "sniper_watcher_state.json"
SIGNALS_LOG = PROJECT_ROOT / "sniper_watcher_signals_log.csv"
ERROR_LOG = Path(__file__).resolve().parent / "sniper_watcher_errors.log"
SYMBOL = "XAUUSDm"
# Topic ntfy.sh dung chung voi alert_watcher.py (Mduc subscribe qua app ntfy, khong
# doi tru khi bi lo).
NTFY_TOPIC = "xauusd-mduc-6mrziuzdypj1"

# Hang so phat hien/tinh toan (xem prompt_claude_code_sniper_watcher_2026-07-09.md muc 3/5)
TOUCH_TOLERANCE = 1.5   # USD — vung quanh level_price tinh la "cham vung"
REJECT_FRAC = 0.4       # nen dong lai xa khoi vung >= 40% range cua no
BUFFER = 0.3            # USD — dem ngoai dinh/day nen rejection khi dat SL
FALLBACK_RR = 1.5       # dung khi khong tim duoc muc cau truc gan nhat lam TP
STRUCTURE_TP_MAX_MULT = 3.0  # muc cau truc lam TP phai nam trong X lan SL_distance
RISK_TIERS = [(2, "Muc 1"), (4, "Muc 2"), (6, "Muc 3")]
M1_BARS_NEEDED = 30  # du de dung ca nen M1 le lan nen M5 tong hop (5 nen M1 gan nhat)
PROXIMITY_ALERT_DISTANCE = 7.0  # USD — canh bao "sap cham" doc lap, chi dung bid

SIGNALS_LOG_HEADER = [
    "fired_utc", "level_price", "direction", "entry_ref", "sl_price", "sl_distance",
    "tp_price", "tp_distance", "tp_source", "regime_tercile", "lots_muc1", "lots_muc2",
    "lots_muc3", "rejection_bar_time_utc", "m5_synth_reject", "context_confirmed",
]


def _safe_print(msg: str):
    """In binh thuong khi co console (python.exe); tu bo qua khong crash khi chay qua
    pythonw.exe (sys.stdout la None, khong co console de ghi ra)."""
    try:
        print(msg)
    except Exception:
        pass


def _log_line(line: str):
    """Ghi 1 dong co timestamp vao sniper_watcher_errors.log — dung cho canh bao khong
    fatal (vd ntfy that bai, dong bi bo qua) de khong bi mat hoan toan khi chay pythonw."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {line}\n")


def _log_exception(context: str):
    """Ghi traceback DAY DU + timestamp vao sniper_watcher_errors.log — goi tu try/except
    o entry point hoac quanh tung dong watch_levels khi co loi bat ky."""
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
    hong/do dang neu tien trinh bi kill giua chung luc dang ghi. os.replace() la atomic
    o cap OS tren ca Windows va POSIX."""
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
    """Chi doc field volatility_regime.tercile tu context_snapshot_state.json (file cua
    live_state_writer.py, KHONG sua). Neu khong doc duoc, tra None (khong chan tin hieu,
    chi thieu ghi chu regime trong thong bao)."""
    try:
        if not CONTEXT_SNAPSHOT_STATE.exists():
            _log_line("CANH BAO: khong tim thay context_snapshot_state.json — bo qua regime.")
            return None
        data = json.loads(CONTEXT_SNAPSHOT_STATE.read_text(encoding="utf-8"))
        return data.get("volatility_regime", {}).get("tercile")
    except Exception:
        _log_exception("_read_regime_tercile")
        return None


def _parse_direction(direction_raw: str):
    """sniper_zones.csv cot 'direction' phai la literal 'SHORT'/'LONG' — tra None neu
    gia tri khac (du lieu loi), KHONG suy doan. Cho phep khoang trang/hoa-thuong tuy y."""
    d = direction_raw.strip().upper()
    if d in ("SHORT", "LONG"):
        return d
    return None


def _make_m5_synthetic(m1_bars, end_index):
    """Gop 5 nen M1 gan nhat KET THUC tai end_index (bao gom end_index) thanh 1 nen M5
    tong hop OHLC chuan. m1_bars phai o thu tu tang dan theo thoi gian."""
    if end_index - 4 < 0:
        return None
    window = m1_bars[end_index - 4: end_index + 1]
    return {
        "open": window[0]["open"],
        "close": window[-1]["close"],
        "high": max(b["high"] for b in window),
        "low": min(b["low"] for b in window),
    }


def _is_rejection(direction, o, h, l, c):
    rng = h - l
    if rng <= 0:
        return False
    if direction == "SHORT":
        return (h - c) >= REJECT_FRAC * rng
    else:
        return (c - l) >= REJECT_FRAC * rng


def _find_tp(direction, entry_ref, sl_distance, watch_rows, now, exclude_level_price, tp_hint_raw):
    """Thu tu uu tien (follow-up 4 2026-07-09, validate phia them o follow-up 5):
    1. tp_hint (Cowork tu curate trong sniper_zones.csv) hop le VA dung PHIA voi
       direction (SHORT: tp_hint < entry_ref; LONG: tp_hint > entry_ref) -> dung truc
       tiep, tp_source='curated'.
    2. tp_hint rong/khong parse duoc/sai phia -> tim muc active KHAC trong watch_levels.
       csv (khong trung level_price voi vung trigger dang xet), dung huong co loi, gan
       entry nhat, phai nam trong STRUCTURE_TP_MAX_MULT * sl_distance -> tp_source=
       'structure_auto'.
    3. Khong co gi ca -> fallback RR co dinh, tp_source='fallback_rr'.
    tp_hint sai (parse loi HOAC sai phia) la LOI DU LIEU CON NGUOI (Cowork nhap CSV) —
    ghi canh bao vao error log de lo ra, KHONG am tham fallback."""
    if tp_hint_raw is not None and tp_hint_raw.strip():
        hint_str = tp_hint_raw.strip()
        try:
            tp = float(hint_str)
            side_ok = (direction == "SHORT" and tp < entry_ref) or (direction == "LONG" and tp > entry_ref)
            if side_ok:
                return tp, abs(tp - entry_ref), "curated"
            _log_line(f"CANH BAO: tp_hint SAI PHIA voi direction — level_price={exclude_level_price} "
                      f"direction={direction} tp_hint={hint_str} entry_ref={entry_ref}. "
                      f"Bo qua tp_hint, fallback ve structure_auto/fallback_rr. Kiem tra lai sniper_zones.csv.")
        except ValueError:
            _log_line(f"CANH BAO: tp_hint khong parse duoc thanh so — level_price={exclude_level_price} "
                      f"tp_hint={hint_str!r}. Bo qua tp_hint, fallback ve structure_auto/fallback_rr. "
                      f"Kiem tra lai sniper_zones.csv.")

    best_price = None
    best_dist = None
    for row in watch_rows:
        try:
            lvl = float(row["level_price"])
            if abs(lvl - exclude_level_price) < 0.01:
                continue
            expires_utc = _parse_utc(row["expires_utc"])
            if now > expires_utc:
                continue
            if direction == "SHORT" and lvl < entry_ref:
                dist = entry_ref - lvl
            elif direction == "LONG" and lvl > entry_ref:
                dist = lvl - entry_ref
            else:
                continue
            if best_dist is None or dist < best_dist:
                best_dist = dist
                best_price = lvl
        except Exception:
            continue

    if best_price is not None and best_dist is not None and best_dist <= STRUCTURE_TP_MAX_MULT * sl_distance:
        return best_price, best_dist, "structure_auto"

    if direction == "SHORT":
        tp = entry_ref - FALLBACK_RR * sl_distance
    else:
        tp = entry_ref + FALLBACK_RR * sl_distance
    return tp, abs(tp - entry_ref), "fallback_rr"


def _ensure_signals_log():
    if not SIGNALS_LOG.exists():
        with open(SIGNALS_LOG, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(SIGNALS_LOG_HEADER)


def _append_signal_log(row: dict):
    _ensure_signals_log()
    with open(SIGNALS_LOG, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=SIGNALS_LOG_HEADER).writerow(row)


def main():
    if not SNIPER_ZONES_CSV.exists():
        _safe_print(f"Khong co {SNIPER_ZONES_CSV} — khong co vung nao de theo doi.")
        return

    _ensure_initialized()
    symbol = _resolve_symbol()
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise RuntimeError(f"symbol_info_tick({symbol!r}) tra None: {mt5.last_error()}")
    bid = tick.bid
    ask = tick.ask
    now = datetime.now(timezone.utc)

    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, M1_BARS_NEEDED)
    if rates is None or len(rates) < 6:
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
    # Nen dong gan nhat = phan tu ap chot (copy_rates_from_pos tra ve theo thu tu tang
    # dan theo thoi gian, phan tu cuoi la nen gan hien tai nhat DA DONG khi dung pos>=0
    # tru nen dang chay — MT5 tra ca nen dang hinh thanh o vi tri 0 khi lay tu pos=0,
    # nen bo qua phan tu cuoi cung (dang chay), dung phan tu ap chot lam "nen M1 gan
    # nhat da dong").
    last_closed_index = len(m1_bars) - 2
    last_closed = m1_bars[last_closed_index]

    regime_tercile = _read_regime_tercile()

    state = _load_state()
    n_active = n_expired = n_no_touch = n_no_reject_m1 = n_noise_m5 = 0
    n_bad_direction = n_bad_sl = n_dup = n_fired = n_proximity_fired = 0

    with open(SNIPER_ZONES_CSV, newline="", encoding="utf-8") as f:
        zone_rows = list(csv.DictReader(f))

    if WATCH_LEVELS_CSV.exists():
        with open(WATCH_LEVELS_CSV, newline="", encoding="utf-8") as f:
            watch_rows = list(csv.DictReader(f))
    else:
        watch_rows = []
        _log_line(f"CANH BAO: khong tim thay {WATCH_LEVELS_CSV} — TP se luon dung fallback_rr.")

    for row in zone_rows:
        try:
            level_price = float(row["level_price"])
            expires_utc = _parse_utc(row["expires_utc"])
            if now > expires_utc:
                n_expired += 1
                continue
            n_active += 1

            # Canh bao "sap cham" (doc lap voi tin hieu full setup, khong can direction/
            # nen M1 — chi dung bid). Sua 2026-07-09 (follow-up 3): TINH/CAP NHAT truoc,
            # roi dung gia tri SAU cap nhat (state[proximity_key]) cho context_confirmed
            # ben duoi — KHONG dung gia tri truoc luot chay nay nua. Ly do: TOUCH_TOLERANCE
            # (1.5) < PROXIMITY_ALERT_DISTANCE (7), nen bat ky luc nao full setup ban (gia
            # trong 1.5) thi gia cung dang trong 7 — sau buoc nay, fired_utc LUON ton tai
            # (kha nang gap thang vao thang cham+reject cung phai qua "da tung bao" trong
            # chinh luot nay, khong con duoc mien canh bao vi "chua kip bao truoc do").
            proximity_key = f"proximity|{row['level_price']}|{row['created_utc']}"
            proximity_distance = abs(bid - level_price)
            if proximity_key not in state and proximity_distance <= PROXIMITY_ALERT_DISTANCE:
                prox_title = f"SNIPER sap cham vung ${level_price:,.2f}"
                prox_message = (f"Gia hien tai ${bid:,.3f} (cach ${proximity_distance:.2f}). "
                                 f"Kiem tra lai boi canh truoc khi tin hieu that xuat hien.")
                _notify(prox_title, prox_message)
                state[proximity_key] = {"fired_utc": now.isoformat(), "level_price": level_price}
                n_proximity_fired += 1
                _safe_print(f"[BAN TOAST - SAP CHAM] {prox_title} — {prox_message}")
            effective_proximity = state.get(proximity_key)

            direction = _parse_direction(row["direction"])
            if direction is None:
                n_bad_direction += 1
                continue

            # Buoc 1 — cham vung tren nen M1 gan nhat da dong
            if not (last_closed["high"] >= level_price - TOUCH_TOLERANCE
                    and last_closed["low"] <= level_price + TOUCH_TOLERANCE):
                n_no_touch += 1
                continue

            # Buoc 3 — rejection M1
            if not _is_rejection(direction, last_closed["open"], last_closed["high"],
                                  last_closed["low"], last_closed["close"]):
                n_no_reject_m1 += 1
                continue

            # Buoc 4 — loc nhieu bang nen M5 tong hop
            m5 = _make_m5_synthetic(m1_bars, last_closed_index)
            if m5 is None:
                n_noise_m5 += 1
                _log_line(f"BO QUA (khong du 5 nen M1 de dung M5 tong hop): level_price={level_price}")
                continue
            m5_reject = _is_rejection(direction, m5["open"], m5["high"], m5["low"], m5["close"])
            if not m5_reject:
                n_noise_m5 += 1
                continue

            # Chong ban trung
            rejection_bar_time_utc = datetime.fromtimestamp(last_closed["time"], tz=timezone.utc).isoformat()
            key = f"{row['level_price']}|{row['created_utc']}|{rejection_bar_time_utc}"
            if key in state:
                n_dup += 1
                continue

            # Buoc 5 — tinh SL/TP/size. SHORT ban o bid, LONG mua o ask (follow-up 4
            # 2026-07-09 — truoc day luon dung bid ke ca LONG, lech dung 1 khoang spread).
            entry_ref = ask if direction == "LONG" else bid
            if direction == "SHORT":
                sl_price = last_closed["high"] + BUFFER
                sl_distance = sl_price - entry_ref
            else:
                sl_price = last_closed["low"] - BUFFER
                sl_distance = entry_ref - sl_price

            if sl_distance <= 0:
                n_bad_sl += 1
                _log_line(f"BO QUA (sl_distance <= 0, entry da vuot qua SL): level_price={level_price} "
                          f"direction={direction} entry_ref={entry_ref} sl_price={sl_price}")
                continue

            tp_price, tp_distance, tp_source = _find_tp(direction, entry_ref, sl_distance, watch_rows, now, level_price, row.get("tp_hint"))

            lots_by_tier = {}
            for risk_dollars, tier_name in RISK_TIERS:
                lots = math.floor((0.01 * risk_dollars / sl_distance) / 0.01) * 0.01
                lots_by_tier[tier_name] = round(lots, 2)

            regime_canh_bao = (regime_tercile == "CAO")

            # context_confirmed: dung effective_proximity (SAU cap nhat o tren, co the
            # vua duoc ghi trong chinh luot nay) — khong con truong hop None o day nua
            # (xem giai thich o buoc canh bao sap cham phia tren), nhung van giu fallback
            # True neu vi ly do nao do khong co (phong thu, khong nen xay ra thuc te).
            context_confirmed = True
            if effective_proximity is not None:
                fired_utc = _parse_utc(effective_proximity["fired_utc"])
                last_confirmed_raw = row.get("last_confirmed_utc") or row["created_utc"]
                last_confirmed_utc = _parse_utc(last_confirmed_raw)
                context_confirmed = last_confirmed_utc > fired_utc

            title = f"SNIPER {direction} tai ${level_price:,.2f}"
            regime_note = f"regime: {regime_tercile or 'khong ro'}" + (" — CANH BAO CAO" if regime_canh_bao else "")
            warning_note = ""
            if not context_confirmed:
                warning_note = (f"⚠️ Boi canh CHUA duoc xac nhan lai ke tu luc canh bao sap cham "
                                 f"({effective_proximity['fired_utc']}) — can nhac ky hon binh thuong. ")
            message = (
                f"{warning_note}"
                f"Gia hien tai ${bid:,.3f}. "
                f"SL ${sl_price:,.3f} (cach ${sl_distance:.2f}). "
                f"TP ${tp_price:,.3f} (cach ${tp_distance:.2f}, nguon={tp_source}). "
                f"Lots — Muc1={lots_by_tier['Muc 1']:.2f} Muc2={lots_by_tier['Muc 2']:.2f} Muc3={lots_by_tier['Muc 3']:.2f}. "
                f"{regime_note}. CHI THAM KHAO, tu xac nhan truoc khi vao lenh."
            )
            _notify(title, message)

            state[key] = {
                "fired_utc": now.isoformat(),
                "level_price": level_price,
                "direction": direction,
            }
            n_fired += 1
            _safe_print(f"[BAN TOAST] {title} — {message}")

            _append_signal_log({
                "fired_utc": now.isoformat(),
                "level_price": level_price,
                "direction": direction,
                "entry_ref": entry_ref,
                "sl_price": sl_price,
                "sl_distance": sl_distance,
                "tp_price": tp_price,
                "tp_distance": tp_distance,
                "tp_source": tp_source,
                "regime_tercile": regime_tercile or "",
                "lots_muc1": lots_by_tier["Muc 1"],
                "lots_muc2": lots_by_tier["Muc 2"],
                "lots_muc3": lots_by_tier["Muc 3"],
                "rejection_bar_time_utc": rejection_bar_time_utc,
                "m5_synth_reject": m5_reject,
                "context_confirmed": context_confirmed,
            })
        except Exception:
            _log_line(f"LOI xu ly 1 dong sniper_zones.csv, BO QUA dong nay, cac dong khac van tiep tuc: {row!r}")
            _log_exception(f"LOI xu ly dong: {row!r}")

    _save_state(state)
    _safe_print(f"[{now.isoformat()}] bid={bid:.3f}  dong active={n_active}  het han={n_expired}  "
                f"huong khong hop le={n_bad_direction}  khong cham vung={n_no_touch}  "
                f"khong reject M1={n_no_reject_m1}  nhieu M1(loc boi M5)={n_noise_m5}  "
                f"sl khong hop le={n_bad_sl}  da ban truoc do={n_dup}  vua ban toast={n_fired}  "
                f"canh bao sap cham={n_proximity_fired}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log_exception("LOI trong main()")
