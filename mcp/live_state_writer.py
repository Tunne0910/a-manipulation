"""Orchestrator ghi 2 file trang thai JSON tu context_snapshot.py va get_recent_swings.py —
them 2026-07-09 (xem prompt_claude_code_live_state_writer_2026-07-09.md). Muc dich: Cowork
Read truc tiep 2 file JSON thay vi phai nho Mduc relay output console qua chat moi lan can
du lieu song M15/H4/D1 — dung cung pattern watch_levels_state.json cua alert_watcher.py.

Them 2026-07-11: cung tan dung dung 1 chu ky Task Scheduler nay de ghi them 1 dashboard
HTML tinh (system_status.html o goc project) — xem build_dashboard_html(). Dashboard CHI
DOC lai cac file state/CSV/JSON da co (khong tinh toan gi moi, khong goi MT5 them), tu
chua CSS inline de mo duoc offline qua file://. Phan dashboard duoc co lap trong
try/except RIENG o cuoi main(), TACH BACH voi 2 khoi ghi JSON o tren — loi dashboard
khong duoc phep lam hong 2 file JSON quan trong hon.

Them 2026-07-11 (cung ngay, lan 2): du an dung nhanh scalping-mode (sniper_micro +
scalp_bidir + scalp_range_revert), quay lai DUY NHAT swing-mode. sniper_watcher.py +
sniper_watcher_state.json + sniper_watcher_errors.log da MOVE vao archive/ (job Task
Scheduler XAUUSD-SniperWatcher da Disable) — bo hoan toan dong sniper khoi dashboard.

Them 2026-07-11 (lan 3): viet lai hoan toan build_dashboard_html() — dashboard dang
tai-chinh hon, nhieu du lieu hon (nhan dinh thi truong gan nhat, boi canh thi truong,
cau truc theo thoi gian, muc watch dang song ve bang SVG, hoat dong gan day tu
trade_journal.csv + no_trade_log.csv). Cac file/CSV MOI duoc DOC (khong ghi) o day:

Them 2026-07-12 (Viec 4, prompt_claude_code_btc_infra_2026-07-12.md — them ha tang BTC):
them khoi "Theo doi da-asset" MOI trong dashboard — vong lap qua mcp/asset_registry.json
(MOI, doc-only o day) render N khoi freshness, 1 khoi/asset, KHONG hardcode if/elif theo
ten asset. Header/banner/bang "Ha tang he thong" GOC (XAUUSD, dung _freshness_components()
+ 3 bien snapshot/swings/watch_state da co san) GIU NGUYEN 100% KHONG DOI — khoi moi CHI
la 1 <div class="card"> THEM VAO sau, doc truc tiep tung file trong registry (JSON: lay
truong timestamp_field dang "a.b.c", fallback mtime; CSV/khac: luon dung mtime). Loi doc
1 component / 1 asset trong registry duoc co lap rieng (try/except), khong lam hong asset
khac; registry thieu/hong -> khoi nay tu render 1 dong thong bao loi, KHONG raise, KHONG
anh huong 2 file JSON chinh hay khoi XAUUSD goc phia tren.
  - mcp/decision_memos_log.json: file MOI, CHUA TON TAI — se do Cowork tu ghi tay sau
    moi Decision Memo day du (KHONG phai script nay ghi). Schema ky vong (list[dict]):
      [{
        "timestamp_utc": "2026-07-11T10:00:00Z",
        "tang1_ceiling": "...",           # tran Tang 1 (session/vol/spike/round...)
        "tang2_trigger": "...",           # mo ta trigger Tang 2 (session/tin/volume...)
        "hypothesis_a": {"direction": "SHORT", "evidence_for": "...", "evidence_against": "..."},
        "hypothesis_b": {"direction": "LONG",  "evidence_for": "...", "evidence_against": "..."},
        "leaning": "Gia thuyet A (SHORT) vi ...",
        "invalidation": "...",
        # them contract CAL 2026-07-12 (market_analysis_method.md 5a/6):
        "asset": "XAUUSD", "stated_probability": 60, "vol_tercile": "THAP",
        "management_plan": "...", "resolution": {"status": "win|loss|void|pending", ...}
      }, ...]
    Dashboard tu lay entry co timestamp_utc MOI NHAT. Thieu key nao cung khong crash
    (dung .get() voi fallback rong).
  - trade_journal.csv, no_trade_log.csv (goc du an, schema co san — xem phase4_
    forward_log_review.md): CHI DOC de gop vao "Hoat dong gan day", khong sua.
  - watch_levels.csv (goc du an, dung chung voi alert_watcher.py): CHI DOC de ve
    "Muc watch dang song" — dinh nghia "active" LAP LAI DUNG logic alert_watcher.py
    (now <= expires_utc VA chua notified trong watch_levels_state.json), KHONG doi file.
  - mcp/upcoming_events.json (them 2026-07-14, redesign v4): file MOI, do Cowork tu ghi
    tay — list[{event, datetime_utc, impact, note}]. CHI DOC de hien "Su kien sap toi".

Them 2026-07-13 (Mduc quyet): lop QUAN SAT thu THAT RONG nhieu khung — muc "Cau truc thi
truong theo thoi gian" render du ladder D1/H4/H1/M30/M15/M5/M1 (get_recent_swings.py
TF_LADDER), moi khung van 1 dong compact cap 5 diem gan nhat. Ly do BAT BUOC render ra
dashboard: raw JSON qua cau noi remote hay bi torn — dashboard la kenh doc tin cay DUY
NHAT cua Cowork; ghi vao JSON ma khong render thi vo dung. Day KHONG mo lai scalping
(market_analysis_method.md muc 8 van dong), chi bo sung goc nhin timeframe cho doc/quan lenh.

Them 2026-07-14 (redesign v4, prompt_claude_code_dashboard_redesign): viet lai TOAN BO
template + CSS cua build_dashboard_html() theo docs/dashboard_prototype_v4.html — bo cuc
shell (sidebar + topbar + KPI grid + split cau-truc/watch + nhan-dinh + grid-3 hieu-nang),
token crypto light+dark + nut toggle theme inline. Sua 3 van de: (1) nhan-dinh cu co badge
TUOI + callout khi >2h; (2) chu co dau (render html.escape NGUYEN VAN UTF-8, KHONG ASCII-
fold); (3) de doc hon. Them 3 khoi MOI: dong ho phien (tinh tu now UTC), su kien tin
(upcoming_events.json), CAL calibration (loc resolution win/loss/void tu decision_memos_
log.json). Them 2 tham so build_dashboard_html: prev_bid (Δ gia + flash) va upcoming_events.
KHONG them o "huong/trend tu dong" — chi trung cau truc THO, huong luon do nguoi doc (Tang 3).

Kien truc: MOI LAN CHAY la 1 lan kiem tra (khong tu lap vong ben trong) — Task Scheduler
RIENG (XAUUSD-LiveStateWriter, KHONG chung voi XAUUSD-StructuralLevelWatch cua
alert_watcher.py) chiu trach nhiem lap lai moi 5 phut.

CHI DOC — khong goi bat ky ham order_send/order_check nao, khong dat/sua/dong lenh duoi
bat ky hinh thuc nao. KHONG dung/sua watch_levels.csv, watch_levels_state.json,
trade_journal.csv, no_trade_log.csv, alert_watcher.py — file nay CHI ghi 2 file JSON +
1 file HTML cua rieng no; moi file/CSV con lai chi duoc DOC de hien thi trong dashboard.

Chay 1 lan: python live_state_writer.py    (co console, thay print binh thuong)
Chay qua Task Scheduler: pythonw.exe (KHONG console) — Task Scheduler lap lai moi 5 phut.

QUAN TRONG khi chay bang pythonw.exe: sys.stdout/sys.stderr la None (khong co console de
ghi ra) — MOI print() se nem AttributeError neu khong bao ve. Dung _safe_print() (copy y
het pattern alert_watcher.py). Tinh toan cho tung file JSON duoc co lap trong try/except
RIENG — 1 file loi (vd MT5 tam loi khi tinh swing) KHONG lam hong file con lai; loi ghi
vao live_state_writer_errors.log kem traceback + timestamp UTC.
"""
import csv
import html
import json
import os
import sys
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

import MetaTrader5 as mt5

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

from context_snapshot import compute_snapshot
from get_recent_swings import compute_all_swings

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_STATE_FILE = PROJECT_ROOT / "mcp" / "context_snapshot_state.json"
SWINGS_STATE_FILE = PROJECT_ROOT / "mcp" / "recent_swings_state.json"
ERROR_LOG = Path(__file__).resolve().parent / "live_state_writer_errors.log"

# Doc-only (khong ghi) — chi de lay du lieu hien thi tren dashboard.
WATCH_LEVELS_STATE_FILE = PROJECT_ROOT / "mcp" / "watch_levels_state.json"
ALERT_WATCHER_ERRORS_LOG = PROJECT_ROOT / "mcp" / "alert_watcher_errors.log"
DECISION_MEMOS_LOG = PROJECT_ROOT / "mcp" / "decision_memos_log.json"
WATCH_LEVELS_CSV = PROJECT_ROOT / "watch_levels.csv"
TRADE_JOURNAL_CSV = PROJECT_ROOT / "trade_journal.csv"
NO_TRADE_LOG_CSV = PROJECT_ROOT / "no_trade_log.csv"

# Doc-only (them 2026-07-14, redesign v4) — lich su kien tin sap toi, do Cowork ghi tay.
UPCOMING_EVENTS_FILE = PROJECT_ROOT / "mcp" / "upcoming_events.json"

DASHBOARD_FILE = PROJECT_ROOT / "system_status.html"

# Doc-only (them 2026-07-12, Viec 4) — registry N asset cho khoi "Theo doi da-asset".
ASSET_REGISTRY_FILE = PROJECT_ROOT / "mcp" / "asset_registry.json"


def _safe_print(msg: str):
    """In binh thuong khi co console (python.exe); tu bo qua khong crash khi chay qua
    pythonw.exe (sys.stdout la None, khong co console de ghi ra)."""
    try:
        print(msg)
    except Exception:
        pass


def _log_exception(context: str):
    """Ghi traceback DAY DU + timestamp vao live_state_writer_errors.log — goi tu
    try/except quanh tung buoc tinh toan/ghi file."""
    ts = datetime.now(timezone.utc).isoformat()
    with open(ERROR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
        traceback.print_exc(file=f)


def _atomic_write_json(path: Path, data: dict):
    """Ghi ra file .json.tmp roi os.replace() atomic sang file that — copy Y HET
    _save_state() cua alert_watcher.py, tranh file JSON bi hong/do dang neu tien trinh
    bi kill giua chung luc dang ghi (mat dien, Task Scheduler kill, ...)."""
    tmp_path = path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp_path, path)


def _atomic_write_text(path: Path, text: str):
    """Ghi ra file .tmp roi os.replace() atomic sang file that — cung pattern voi
    _atomic_write_json(), chi khac la ghi text tho (HTML) thay vi json.dumps()."""
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(text, encoding="utf-8")
    os.replace(tmp_path, path)


def _read_json_safe(path: Path):
    """Doc 1 file JSON, tra None neu khong ton tai/khong parse duoc — dung cho cac file
    KHONG phai do script nay ghi, khong duoc phep raise lam hong phan con lai cua
    dashboard."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _read_csv_safe(path: Path):
    """Doc 1 file CSV thanh list[dict] (DictReader). None neu file khong ton tai, []
    neu doc loi/rong — dung cho watch_levels.csv/trade_journal.csv/no_trade_log.csv,
    tat ca deu KHONG phai do script nay ghi."""
    if not path.exists():
        return None
    try:
        with path.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []


def _tail_lines(path: Path, n: int = 5):
    """Tra ve n dong cuoi cua 1 file log dang text. None neu file khong ton tai, [] neu
    doc loi (khac voi khong ton tai, de dashboard phan biet 2 truong hop)."""
    if not path.exists():
        return None
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        return lines[-n:]
    except Exception:
        return []


def _parse_iso_ts(ts):
    """Parse '...Z' hoac '...+00:00' thanh datetime UTC-aware. None neu ts rong/sai dinh
    dang."""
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


def _file_mtime_utc(path: Path):
    """Gio sua file cuoi cung (mtime), dung lam fallback timestamp cho file khong co
    truong thoi gian noi bo dang parse duoc."""
    try:
        return datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
    except Exception:
        return None


def _truncate(s, n):
    """Cat ngan 1 chuoi text ve toi da n ky tu, them '…' neu bi cat — dung cho cac
    truong text dai (ly_do_khong_vao, reason cua watch_levels.csv...) tranh vo layout."""
    s = (s or "").strip()
    if len(s) <= n:
        return s
    return s[: max(n - 1, 0)].rstrip() + "…"


# ---------------------------------------------------------------------------------
# Freshness (dung chung cho badge o Header + bang chi tiet o "Ha tang he thong")
# LUU Y DRY: writer_health_watcher.py import _freshness_components() nay — KHONG doi
# chu ky/shape tra ve.
# ---------------------------------------------------------------------------------

def _freshness_components(snapshot, swings, watch_state, now):
    def _component(name, source_label, file_path, last_update, expected_minutes):
        if last_update is None:
            return {
                "name": name, "source": source_label,
                "last_update": None, "minutes_ago": None,
                "expected_minutes": expected_minutes, "fresh": False,
            }
        minutes_ago = (now - last_update).total_seconds() / 60.0
        fresh = 0 <= minutes_ago <= 2 * expected_minutes
        return {
            "name": name, "source": source_label,
            "last_update": last_update, "minutes_ago": minutes_ago,
            "expected_minutes": expected_minutes, "fresh": fresh,
        }

    return [
        _component(
            "context_snapshot_state.json", "live_state_writer.py",
            SNAPSHOT_STATE_FILE,
            _parse_iso_ts((snapshot or {}).get("generated_utc"))
            or _file_mtime_utc(SNAPSHOT_STATE_FILE),
            5,
        ),
        _component(
            "recent_swings_state.json", "live_state_writer.py",
            SWINGS_STATE_FILE,
            _parse_iso_ts((swings or {}).get("generated_utc"))
            or _file_mtime_utc(SWINGS_STATE_FILE),
            5,
        ),
        _component(
            "watch_levels_state.json", "alert_watcher.py",
            WATCH_LEVELS_STATE_FILE,
            _parse_iso_ts(((watch_state or {}).get("_last_poll") or {}).get("utc"))
            or _file_mtime_utc(WATCH_LEVELS_STATE_FILE),
            2,
        ),
    ]


# ---------------------------------------------------------------------------------
# Theo doi da-asset (them 2026-07-12, Viec 4) — registry-driven, KHONG hardcode ten asset.
# Doc lap hoan toan voi _freshness_components() o tren (khong dung chung bien snapshot/
# swings/watch_state) — moi component tu doc file cua no qua duong dan trong registry.
# ---------------------------------------------------------------------------------

def _get_nested_value(d, dotted_path: str):
    """Lay gia tri long nhau tu dict qua duong dan "a.b.c" — None neu thieu key/khong
    phai dict o buoc nao do. Dung cho timestamp_field cua asset_registry.json."""
    if not dotted_path or not isinstance(d, dict):
        return None
    cur = d
    for part in dotted_path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _component_freshness_from_registry(component: dict, now) -> dict:
    """Tinh freshness 1 component tu 1 entry registry {name, source, file, timestamp_field,
    expected_minutes} — file JSON co timestamp_field: doc truong long nhau, fallback mtime
    neu thieu/parse loi; file khac (CSV...) hoac khong co timestamp_field: luon dung mtime.
    Cung shape tra ve voi _component() noi bo cua _freshness_components() de tai dung
    _row()/CSS o Section 7."""
    name = component.get("name", "?")
    source = component.get("source", "?")
    expected_minutes = component.get("expected_minutes", 5)
    file_rel = component.get("file")
    path = PROJECT_ROOT / file_rel if file_rel else None

    last_update = None
    if path is not None and path.suffix == ".json":
        data = _read_json_safe(path)
        ts_field = component.get("timestamp_field")
        if data is not None and ts_field:
            last_update = _parse_iso_ts(_get_nested_value(data, ts_field))
    if last_update is None and path is not None:
        last_update = _file_mtime_utc(path)

    if last_update is None:
        return {"name": name, "source": source, "last_update": None,
                "minutes_ago": None, "expected_minutes": expected_minutes, "fresh": False}

    minutes_ago = (now - last_update).total_seconds() / 60.0
    fresh = 0 <= minutes_ago <= 2 * expected_minutes
    return {"name": name, "source": source, "last_update": last_update,
            "minutes_ago": minutes_ago, "expected_minutes": expected_minutes, "fresh": fresh}


def _render_registry_assets_section(registry) -> str:
    """Vong lap qua asset_registry.json render 1 khoi (badge + bang) / asset — KHONG
    if/elif theo ten asset. Loi 1 component duoc co lap rieng (khong crash ca khoi); loi
    doc registry (thieu file/JSON hong/thieu key 'assets') -> 1 dong thong bao, KHONG raise."""
    now = datetime.now(timezone.utc)

    if not isinstance(registry, dict) or not isinstance(registry.get("assets"), list):
        return ('<div class="empty-state">Không đọc được mcp/asset_registry.json (thiếu file '
                'hoặc sai định dạng) — khối theo dõi đa-asset tạm ẩn, không ảnh hưởng phần '
                'còn lại của dashboard.</div>')

    blocks = []
    for asset_entry in registry["assets"]:
        try:
            asset_name = str(asset_entry.get("display_name") or asset_entry.get("asset") or "?")
            components_cfg = asset_entry.get("components") or []
            rows = []
            for comp_cfg in components_cfg:
                try:
                    rows.append(_component_freshness_from_registry(comp_cfg, now))
                except Exception:
                    rows.append({"name": comp_cfg.get("name", "?"), "source": comp_cfg.get("source", "?"),
                                 "last_update": None, "minutes_ago": None,
                                 "expected_minutes": comp_cfg.get("expected_minutes", 5), "fresh": False})
            all_fresh = bool(rows) and all(r["fresh"] for r in rows)
            badge_class = "ok" if all_fresh else "warn"
            badge_text = "OK" if all_fresh else "WARNING"

            def _mini_row(c):
                if c["last_update"] is None:
                    last_str, ago_str = "—", "không đọc được"
                else:
                    last_str = c["last_update"].strftime("%Y-%m-%d %H:%M:%S UTC")
                    ago_str = f"{c['minutes_ago']:.1f} phút trước"
                status_class = "ok" if c["fresh"] else "warn"
                status_label = "OK" if c["fresh"] else "TRỄ"
                return ("<tr>"
                        f"<td>{html.escape(c['name'])}</td>"
                        f"<td>{html.escape(c['source'])}</td>"
                        f"<td class=\"num\">{html.escape(last_str)}</td>"
                        f"<td class=\"num\">{html.escape(ago_str)}</td>"
                        f"<td>mỗi {c['expected_minutes']} phút</td>"
                        f"<td class=\"status {status_class}\">{status_label}</td>"
                        "</tr>")

            rows_html = "\n".join(_mini_row(c) for c in rows) or '<tr><td colspan="6">(không có component nào khai báo)</td></tr>'
            blocks.append(f"""<div class="registry-asset-block">
  <div class="registry-asset-head">
    <span class="registry-asset-name">{html.escape(asset_name)}</span>
    <span class="badge-pill {badge_class} small"><span class="dot"></span>{badge_text}</span>
  </div>
  <table>
  <thead><tr><th>Thành phần</th><th>Ghi bởi</th><th>Lần cập nhật gần nhất (UTC)</th><th>Cách đây</th><th>Nhịp kỳ vọng</th><th>Trạng thái</th></tr></thead>
  <tbody>
  {rows_html}
  </tbody>
  </table>
</div>""")
        except Exception:
            blocks.append(
                f'<div class="empty-state">Lỗi đọc asset "{html.escape(str(asset_entry.get("asset", "?")))}" '
                f'trong registry — bỏ qua khối này, không ảnh hưởng asset khác.</div>'
            )

    return "\n".join(blocks) if blocks else '<div class="empty-state">Registry rỗng — không có asset nào khai báo.</div>'


# =================================================================================
# RENDER HELPERS (redesign v4 2026-07-14) — moi ham tra ve 1 doan HTML nho de lap vao
# shell template o build_dashboard_html(). Tat ca text tu du lieu deu qua html.escape
# (NGUYEN VAN UTF-8, KHONG ASCII-fold), so lieu format bang f-string.
# =================================================================================

def _detect_side(text):
    """Nhan dien SHORT/LONG tu 1 chuoi (direction/leaning co the dai 'SHORT / tiep dien...').
    Tra (css_class, tag_label). Khong ro -> ('', '—')."""
    t = (text or "").upper()
    if "SHORT" in t:
        return "short", "SHORT"
    if "LONG" in t:
        return "long", "LONG"
    return "", "—"


def _human_age(delta):
    """delta = timedelta (now - past). Tra (chuoi tuoi, is_old) voi is_old = tuoi > 2 gio."""
    secs = delta.total_seconds()
    if secs < 0:
        return ("vừa cập nhật", False)
    mins = secs / 60.0
    if mins < 60:
        return (f"{int(mins)} phút trước", False)
    hours = mins / 60.0
    if hours < 24:
        return (f"{hours:.1f} giờ trước", hours > 2)
    days = hours / 24.0
    return (f"{days:.1f} ngày trước", True)


def _round_number_bits(snapshot):
    """(muc_tron, mo_ta_khoang_cach) tu round_number cua snapshot."""
    rn = (snapshot or {}).get("round_number") or {}
    if rn.get("near_10") and isinstance(rn.get("nearest_10"), (int, float)):
        return f"${rn.get('nearest_10'):,.0f}", f"cách ${rn.get('dist_10', 0):,.2f}"
    if rn.get("near_50") and isinstance(rn.get("nearest_50"), (int, float)):
        return f"${rn.get('nearest_50'):,.0f}", f"cách ${rn.get('dist_50', 0):,.2f}"
    return "—", "không gần mức tròn"


# ---- Dong ho phien (⑥) — tinh tu now UTC, xap xi khong DST -------------------------
# Á/Tokyo 00:00-08:00Z · London 07:00-16:00Z · New York 12:00-21:00Z. Gio VN = UTC+7.
_SESSIONS = [("Á (Tokyo)", 0, 8), ("London", 7, 16), ("New York", 12, 21)]


def _fmt_countdown(delta):
    total = max(int(delta.total_seconds()), 0)
    h = total // 3600
    m = (total % 3600) // 60
    if h > 0:
        return f"~{h}h{m:02d}"
    return f"~{m}m"


def _render_session_clock(now):
    now_h = now.hour + now.minute / 60.0
    segs = []
    for name, start_h, end_h in _SESSIONS:
        active = start_h <= now_h < end_h
        vn_open = (start_h + 7) % 24
        if active:
            sub = "● đang mở"
        else:
            start_today = now.replace(hour=start_h, minute=0, second=0, microsecond=0)
            nxt = start_today if now < start_today else start_today + timedelta(days=1)
            sub = f"{vn_open:02d}:00 VN · sau {_fmt_countdown(nxt - now)}"
        cls = "seg active" if active else "seg"
        segs.append(f'<div class="{cls}">{html.escape(name)}<span class="st">{html.escape(sub)}</span></div>')
    return "\n".join(segs)


# ---- Su kien tin (②) — mcp/upcoming_events.json ------------------------------------
def _render_events(events, now):
    items = events if isinstance(events, list) else []
    future = []
    for e in items:
        if not isinstance(e, dict):
            continue
        dt = _parse_iso_ts(e.get("datetime_utc"))
        if dt is None or dt <= now:
            continue
        future.append((dt, e))
    if not future:
        return ('<div class="empty-state">Chưa có sự kiện tin nào sắp tới '
                '(mcp/upcoming_events.json rỗng, thiếu file, hoặc chỉ có sự kiện đã qua).</div>')
    future.sort(key=lambda p: p[0])
    dt, e = future[0]
    delta = dt - now
    total = max(int(delta.total_seconds()), 0)
    h = total // 3600
    m = (total % 3600) // 60
    cd = f"~{h}h" if h > 0 else f"~{m}m"
    vn = dt + timedelta(hours=7)
    impact = str(e.get("impact") or "").strip()
    note = str(e.get("note") or "").strip()
    sub = f"{vn.strftime('%H:%M')} VN · {dt.strftime('%H:%M')} UTC"
    if impact:
        sub += f" · tác động {impact}"
    if note:
        sub += f" · {note}"
    return f"""<div class="evt">
  <div class="evt-ic">⚠</div>
  <div class="evt-main"><div class="evt-t">{html.escape(str(e.get('event') or '—'))}</div><div class="evt-sub">{html.escape(sub)}</div></div>
  <div class="evt-cd"><div class="big num">{html.escape(cd)}</div><div class="k">còn</div></div>
</div>"""


# ---- Cau truc thi truong theo thoi gian (Tang 2, 7 khung) --------------------------
# Moi khung 1 dong compact, cap 5 diem gan nhat. Khung D1/H4 hien ngay; khung intraday
# hien gio de phan biet cac swing cung ngay.
_STRUCTURE_TFS = [
    ("D1", "%d/%m"), ("H4", "%d/%m"), ("H1", "%H:%M"), ("M30", "%H:%M"),
    ("M15", "%H:%M"), ("M5", "%H:%M"), ("M1", "%H:%M"),
]
_STRUCTURE_MAX_POINTS = 5


def _render_structure_pills(swings):
    tfs = (swings or {}).get("timeframes") or {}
    rows = []
    for tf, tfmt in _STRUCTURE_TFS:
        pts = []
        for s in ((tfs.get(tf) or {}).get("swings") or []):
            ts = _parse_iso_ts(s.get("time_utc"))
            price = s.get("price")
            if ts is None or not isinstance(price, (int, float)):
                continue
            is_high = str(s.get("type", "")).upper() == "SWING HIGH"
            pts.append((ts, price, is_high))
        pts = pts[-_STRUCTURE_MAX_POINTS:]
        if not pts:
            seq = '<span class="pt-empty">chưa có dữ liệu</span>'
        else:
            chunks = []
            for i, (ts, price, is_high) in enumerate(pts):
                last = " last" if i == len(pts) - 1 else ""
                cls = "up" if is_high else "dn"
                ar = "▲" if is_high else "▼"
                chunks.append(
                    f'<span class="pt {cls}{last}"><span class="ar">{ar}</span>'
                    f'{price:,.2f}<span class="t">{ts.strftime(tfmt)}</span></span>'
                )
            seq = '<span class="arrow">→</span>'.join(chunks)
        rows.append(f'<div class="tf-row"><div class="tf-name">{tf}</div><div class="tf-seq">{seq}</div></div>')
    return "\n".join(rows)


# ---- Muc watch dang song (watch_levels.csv + watch_levels_state.json) ---------------
def _active_watch_levels(watch_levels_rows, watch_state, now):
    """Lap lai DUNG dinh nghia 'active' cua alert_watcher.py: now <= expires_utc VA
    chua tung notified trong watch_levels_state.json. Moi dong loi (gia tri thieu/sai
    dinh dang) bi BO QUA rieng le, khong lam hong ca danh sach."""
    rows = watch_levels_rows or []
    state = watch_state or {}
    active = []
    for row in rows:
        try:
            exp = _parse_iso_ts(row.get("expires_utc"))
            if exp is None or now > exp:
                continue
            key = f"{row['level_price']}|{row['created_utc']}"
            if (state.get(key) or {}).get("notified"):
                continue
            price = float(row["level_price"])
            active.append({
                "price": price,
                "direction_note": row.get("direction_note", ""),
                "reason": row.get("reason", ""),
            })
        except Exception:
            continue
    return active


def _render_watch_list(watch_levels_rows, watch_state, current_price, now):
    active = _active_watch_levels(watch_levels_rows, watch_state, now)
    if not active:
        return '<div class="empty-state">Không có mức nào đang theo dõi.</div>'
    active_sorted = sorted(active, key=lambda lvl: lvl["price"], reverse=True)
    has_price = isinstance(current_price, (int, float))
    items = []
    for lvl in active_sorted:
        price = lvl["price"]
        if has_price:
            dist = price - current_price
            dist_str = f"{dist:+,.2f}"
        else:
            dist_str = "—"
        label = _truncate(lvl.get("direction_note") or lvl.get("reason") or "", 44)
        items.append(
            f'<div class="wl-item"><span class="wl-lvl num">${price:,.2f}</span>'
            f'<span class="wl-meta">cách <span class="wl-dist num">{dist_str}</span>'
            f'<br>{html.escape(label)}</span></div>'
        )
    cur = (f'<div class="wl-cur"><span>◆ Hiện tại</span><span class="num">${current_price:,.2f}</span></div>'
           if has_price else '')
    return '<div class="wl">' + "\n".join(items) + cur + '</div>'


# ---- Nhan dinh thi truong gan nhat (decision_memos_log.json) ------------------------
def _latest_memo(decision_memos):
    memos = decision_memos if isinstance(decision_memos, list) else []
    if not memos:
        return None
    dated = [(m, _parse_iso_ts((m or {}).get("timestamp_utc"))) for m in memos if isinstance(m, dict)]
    dated = [(m, ts) for m, ts in dated if ts is not None]
    if not dated:
        return memos[-1] if isinstance(memos[-1], dict) else None
    dated.sort(key=lambda pair: pair[1])
    return dated[-1][0]


def _render_memo_v4(decision_memos, now):
    """Tra dict {badge, callout, body}. Badge TUOI: >2h -> do 'CŨ' + callout canh bao;
    <=2h -> xanh, an callout. Field dung DUNG ten thuc te (tang1_ceiling/invalidation),
    co fallback ten cu (tang1_muc/invalidate_if)."""
    memo = _latest_memo(decision_memos)
    if not memo:
        return {
            "badge": '<span class="badge wait">chưa có nhận định</span>',
            "callout": "",
            "body": ('<div class="empty-state">Chưa có nhận định nào được lưu — sẽ xuất hiện '
                     'sau Decision Memo đầy đủ tiếp theo.</div>'),
        }

    ts = _parse_iso_ts(memo.get("timestamp_utc"))
    if ts is not None:
        age_str, is_old = _human_age(now - ts)
        ts_str = ts.strftime("%H:%M UTC %d-%m")
    else:
        age_str, is_old, ts_str = "không rõ tuổi", True, "—"

    badge_cls = "age-old" if is_old else "age-fresh"
    badge = f'<span class="badge {badge_cls}">● {html.escape(age_str)}{" — CŨ" if is_old else ""}</span>'
    if is_old:
        callout = (f'<div class="callout">⚠ Nhận định lúc {html.escape(ts_str)} — đã {html.escape(age_str)}. '
                   'Đọc cấu trúc tươi ở trên TRƯỚC; memo chỉ để tham chiếu logic, giá có thể đã đi xa '
                   'kể từ đó.</div>')
    else:
        callout = ""

    tang1 = html.escape(str(memo.get("tang1_ceiling") or memo.get("tang1_muc") or "—"))
    tang2 = html.escape(str(memo.get("tang2_trigger") or "—"))

    def _hypo(label, hypo):
        hypo = hypo if isinstance(hypo, dict) else {}
        direction = str(hypo.get("direction") or "—")
        side_cls, side_tag = _detect_side(direction)
        rem = direction.split("/", 1)[1].strip() if "/" in direction else direction
        ef = html.escape(str(hypo.get("evidence_for") or "—"))
        ea = html.escape(str(hypo.get("evidence_against") or "—"))
        return f"""<div class="hypo {side_cls}">
  <div class="hypo-head"><span class="tag {side_cls}">{html.escape(side_tag)}</span><span class="lbl">{html.escape(label)} — {html.escape(rem)}</span></div>
  <p><span class="k">Ủng hộ</span>{ef}</p>
  <p><span class="k">Phản bác</span>{ea}</p>
</div>"""

    col_a = _hypo("Giả thuyết A", memo.get("hypothesis_a"))
    col_b = _hypo("Giả thuyết B", memo.get("hypothesis_b"))
    leaning = html.escape(str(memo.get("leaning") or "—"))
    invalidation = html.escape(str(memo.get("invalidation") or memo.get("invalidate_if") or "—"))

    body = f"""<div class="tang-row">
  <div class="tang"><b>Tầng 1 · trần</b><span>{tang1}</span></div>
  <div class="tang"><b>Tầng 2 · trigger</b><span>{tang2}</span></div>
</div>
<div class="hypo-grid">
{col_a}
{col_b}
</div>
<div class="conclusion"><span class="lean">Nghiêng về</span> {leaning}<span class="inval">Vô hiệu hoá nếu: {invalidation}</span></div>"""
    return {"badge": badge, "callout": callout, "body": body}


# ---- Hoat dong gan day (trade_journal.csv + no_trade_log.csv) -----------------------
def _render_activity_v4(trade_rows, no_trade_rows):
    trades = trade_rows or []
    no_trades = no_trade_rows or []

    closed = [r for r in trades if (r.get("exit_time_utc") or "").strip()]
    wins = 0
    r_vals = []
    for r in closed:
        try:
            rm = float(r.get("realized_r_multiple") or "")
        except Exception:
            continue
        r_vals.append(rm)
        if rm > 0:
            wins += 1
    n_closed = len(closed)
    win_rate = (wins / n_closed * 100) if n_closed else 0.0
    total_r = sum(r_vals)
    total_r_color = "var(--green)" if total_r >= 0 else "var(--red)"
    wr_color = "var(--green)" if win_rate >= 50 else "var(--red)"

    stats = f"""<div class="act-top">
  <div class="act-stat"><div class="v num">{n_closed}</div><div class="k">Lệnh đóng</div></div>
  <div class="act-stat"><div class="v num" style="color:{wr_color}">{win_rate:.0f}%</div><div class="k">Win rate</div></div>
  <div class="act-stat"><div class="v num" style="color:{total_r_color}">{total_r:+.2f}R</div><div class="k">Tổng R</div></div>
  <div class="act-stat"><div class="v num">{len(no_trades)}</div><div class="k">No-trade</div></div>
</div>"""

    entries = []
    for r in trades:
        ts = _parse_iso_ts(r.get("entry_time_utc"))
        if ts is None:
            continue
        side_cls, side_tag = _detect_side(r.get("direction"))
        entry_price = (r.get("entry_price") or "").strip()
        exit_time = (r.get("exit_time_utc") or "").strip()
        if exit_time:
            reason = (r.get("exit_reason") or "").strip() or "đã đóng"
            desc = f"@ ${entry_price} → {_truncate(reason, 68)}"
        else:
            desc = f"@ ${entry_price} — đang mở"
        entries.append((ts, side_cls or "skip", side_tag if side_tag != "—" else "LỆNH", desc))
    for r in no_trades:
        ts = _parse_iso_ts(r.get("timestamp_utc"))
        if ts is None:
            continue
        desc = _truncate(r.get("ly_do_khong_vao", ""), 90)
        entries.append((ts, "skip", "BỎ QUA", desc))

    entries.sort(key=lambda e: e[0], reverse=True)
    entries = entries[:5]
    if entries:
        rows_html = "\n".join(
            f'<div class="act-item"><span class="tag {cls}">{html.escape(tag)}</span>'
            f'<span class="when">{ts.strftime("%d-%m %H:%M")}</span>'
            f'<span>{html.escape(desc)}</span></div>'
            for ts, cls, tag, desc in entries
        )
    else:
        rows_html = '<div class="empty-state">Chưa có hoạt động nào được ghi nhận.</div>'
    return stats + rows_html


# ---- CAL calibration (decision_memos_log.json, resolution win/loss/void) ------------
def _render_cal(decision_memos, now):
    memos = decision_memos if isinstance(decision_memos, list) else []
    resolved = []
    for m in memos:
        if not isinstance(m, dict):
            continue
        res = m.get("resolution") or {}
        status = str(res.get("status") or "").strip().lower()
        if status not in ("win", "loss", "void"):
            continue
        ts = _parse_iso_ts(m.get("timestamp_utc")) or datetime.min.replace(tzinfo=timezone.utc)
        resolved.append((ts, m, status))
    if not resolved:
        return '<div class="empty-state">Chưa có memo nào được chấm kết quả (win/loss/void).</div>'

    resolved.sort(key=lambda p: p[0], reverse=True)
    n_w = sum(1 for _, _, s in resolved if s == "win")
    n_l = sum(1 for _, _, s in resolved if s == "loss")
    n_v = sum(1 for _, _, s in resolved if s == "void")

    items = []
    for ts, m, status in resolved[:5]:
        prob = m.get("stated_probability")
        prob_str = f"{int(prob)}%" if isinstance(prob, (int, float)) else "—"
        lean = _truncate(str(m.get("leaning") or m.get("confidence_label") or "—"), 62)
        date_str = ts.strftime("%d-%m %H:%M") if ts.year > 1 else "—"
        items.append(
            f'<div class="cal-item"><span class="cal-prob num">{html.escape(prob_str)}</span>'
            f'<span>{html.escape(date_str)} · {html.escape(lean)}</span>'
            f'<span class="res {status}">{status.upper()}</span></div>'
        )

    note = (f'{len(resolved)} memo chấm · {n_w}W/{n_l}L/{n_v}V · '
            '<b>n nhỏ → CHƯA kết luận calibration</b>. Một số memo là thực thi của call trước '
            '(không đếm độc lập — tránh double-count).')
    return f'<div class="cal-list">{"".join(items)}</div><div class="note">{note}</div>'


# ---- Ha tang he thong (freshness table + error tail) -------------------------------
def _render_infra_v4(components, errors_tail):
    def _row(c):
        if c["last_update"] is None:
            last_str, ago_str = "—", "—"
        else:
            last_str = c["last_update"].strftime("%H:%M:%S")
            ago_str = f"{c['minutes_ago']:.1f}'"
        st_cls = "ok" if c["fresh"] else "late"
        st_lbl = "OK" if c["fresh"] else "TRỄ"
        name_short = c["name"].replace("_state.json", "").replace(".json", "")
        return ("<tr>"
                f"<td>{html.escape(name_short)}</td>"
                f'<td class="r num">{html.escape(last_str)}</td>'
                f'<td class="r num">{html.escape(ago_str)}</td>'
                f'<td class="r"><span class="st {st_cls}">{st_lbl}</span></td>'
                "</tr>")

    rows_html = "\n".join(_row(c) for c in components)

    def _error_block(log_name, lines):
        if lines is None:
            body = '<p class="empty-state">(file chưa tồn tại)</p>'
        elif not lines:
            body = '<p class="empty-state">(rỗng)</p>'
        else:
            body = "<pre>" + html.escape("\n".join(lines)) + "</pre>"
        return f'<div class="error-block"><h3>{html.escape(log_name)}</h3>{body}</div>'

    errors_html = "\n".join(_error_block(name, lines) for name, lines in errors_tail.items())

    return f"""<table class="infra">
<tr><th>Thành phần</th><th class="r">Cập nhật</th><th class="r">Trễ</th><th class="r">TT</th></tr>
{rows_html}
</table>
<details class="infra-errors"><summary>Error log (5 dòng cuối)</summary>
{errors_html}
</details>"""


# ---------------------------------------------------------------------------------
# CSS (redesign v4 2026-07-14) — port gan verbatim tu docs/dashboard_prototype_v4.html
# (token crypto light+dark, shell layout) + vai class bo sung cho registry/error/flash-up.
# Self-contained, KHONG asset ngoai.
# ---------------------------------------------------------------------------------

CSS = """
:root{
  --bg:#f5f6f8; --surface:rgba(255,255,255,.92); --surface-2:#eef0f3; --surface-solid:#fff;
  --text:#161a1e; --muted:#5b636e; --faint:#8b929c;
  --line:rgba(16,20,30,.10); --line-strong:rgba(16,20,30,.16);
  --accent:#1667d9; --accent-soft:rgba(22,103,217,.10);
  --gold:#b8860b; --gold-soft:rgba(184,134,11,.12);
  --green:#0e9f6e; --green-soft:rgba(14,159,110,.11);
  --orange:#b96500; --orange-soft:rgba(185,101,0,.12);
  --red:#e02424; --red-soft:rgba(224,36,36,.09);
  --shadow:0 16px 45px rgba(23,25,35,.08); --radius:18px; --radius-sm:12px;
}
html[data-theme="dark"]{
  --bg:#0b0e11; --surface:rgba(24,26,32,.94); --surface-2:#23262e; --surface-solid:#181a20;
  --text:#eaecef; --muted:#a6adba; --faint:#79828e;
  --line:rgba(255,255,255,.08); --line-strong:rgba(255,255,255,.16);
  --accent:#69a8ff; --accent-soft:rgba(105,168,255,.13);
  --gold:#f0b90b; --gold-soft:rgba(240,185,11,.13);
  --green:#2ebd85; --green-soft:rgba(46,189,133,.14);
  --orange:#f1a84a; --orange-soft:rgba(241,168,74,.13);
  --red:#f6465d; --red-soft:rgba(246,70,93,.14);
  --shadow:0 18px 55px rgba(0,0,0,.34);
}
*{box-sizing:border-box}
body{margin:0;color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Segoe UI",system-ui,sans-serif;
  background:radial-gradient(circle at 88% -12%,rgba(240,185,11,.06),transparent 34rem),radial-gradient(circle at -4% 108%,rgba(105,168,255,.06),transparent 32rem),var(--bg);min-height:100vh;-webkit-font-smoothing:antialiased}
.num{font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1}
a{color:inherit;text-decoration:none}

/* ---- SHELL ---- */
.app-shell{display:grid;grid-template-columns:256px minmax(0,1fr);min-height:100vh}
.sidebar{position:fixed;inset:0 auto 0 0;width:256px;padding:22px 16px;display:flex;flex-direction:column;
  border-right:1px solid var(--line);background:color-mix(in srgb,var(--surface-solid) 84%,transparent);backdrop-filter:blur(22px);z-index:20}
.brand{display:flex;align-items:center;gap:11px;padding:4px 8px 20px}
.brand-mark{width:38px;height:38px;border-radius:11px;display:grid;place-items:center;background:linear-gradient(145deg,var(--gold),#d99a06);color:#1a1400;font-weight:900;font-size:17px;box-shadow:0 8px 22px rgba(240,185,11,.28)}
.brand-title{font-weight:800;letter-spacing:-.01em;font-size:15px}
.brand-sub{color:var(--muted);font-size:11px;margin-top:1px}
.nav-label{color:var(--faint);font-size:10px;text-transform:uppercase;letter-spacing:.13em;padding:14px 10px 6px}
.nav-btn{display:flex;align-items:center;gap:10px;padding:9px 11px;border-radius:10px;color:var(--muted);font-size:13.5px;font-weight:600;cursor:pointer}
.nav-btn:hover{background:var(--surface-2);color:var(--text)}
.nav-btn.active{background:var(--accent-soft);color:var(--accent);font-weight:700}
.nav-ic{width:20px;text-align:center}
.side-summary{margin-top:auto;padding:14px;border:1px solid var(--line);border-radius:14px;background:var(--surface-2)}
.side-summary .sp{font-size:22px;font-weight:800;letter-spacing:-.02em}
.side-summary .sd{font-size:12.5px;font-weight:800;margin-top:1px}
.side-summary .sd.dn{color:var(--red)}.side-summary .sd.up{color:var(--green)}
.side-summary .srow{display:flex;justify-content:space-between;font-size:12px;color:var(--muted);margin-top:9px}
.side-summary .srow b{color:var(--text);font-weight:700}

.main{grid-column:2;min-width:0}
.topbar{height:64px;position:sticky;top:0;z-index:15;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:0 28px;
  border-bottom:1px solid var(--line);background:color-mix(in srgb,var(--bg) 80%,transparent);backdrop-filter:blur(22px)}
.breadcrumb{font-size:13.5px;font-weight:700}
.top-context{font-size:12px;color:var(--faint);margin-top:2px}
.top-actions{display:flex;align-items:center;gap:9px}
.pill{display:inline-flex;align-items:center;gap:7px;padding:7px 12px;border-radius:999px;font-size:12.5px;font-weight:700}
.pill .dot{width:8px;height:8px;border-radius:50%;box-shadow:0 0 0 3px var(--green-soft)}
.pill.ok{background:var(--green-soft);color:var(--green)}.pill.ok .dot{background:var(--green)}
.pill.warn{background:var(--red-soft);color:var(--red)}.pill.warn .dot{background:var(--red);box-shadow:0 0 0 3px var(--red-soft)}
.icon-btn{width:36px;height:36px;border-radius:10px;border:1px solid var(--line);background:var(--surface);cursor:pointer;font-size:15px;color:inherit}
.app-content{max-width:1240px;padding:26px 28px 70px}

/* ---- GRID + cards ---- */
.grid{display:grid;gap:16px}
.grid-4{grid-template-columns:repeat(4,minmax(0,1fr))}
.split{grid-template-columns:minmax(0,1.8fr) minmax(280px,1fr)}
.grid-2{grid-template-columns:repeat(2,minmax(0,1fr))}
@media(max-width:1080px){.grid-4{grid-template-columns:repeat(2,1fr)}.split,.grid-2{grid-template-columns:1fr}}
@media(max-width:860px){.app-shell{grid-template-columns:1fr}.sidebar{display:none}.main{grid-column:1}}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);backdrop-filter:blur(16px);padding:19px 20px}
.card.pad0{padding:0}
.card-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:14px}
.card h2{font-size:16.5px;letter-spacing:-.02em;margin:0}
.eyebrow{font-size:10px;font-weight:800;letter-spacing:.13em;text-transform:uppercase;display:block;margin-bottom:3px}
.eyebrow.live{color:var(--green)}.eyebrow.manual{color:var(--orange)}.eyebrow.ref{color:var(--accent)}
.section-title{margin:26px 4px 12px;font-size:12px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--faint)}
.section-title:first-of-type{margin-top:6px}

/* KPI metric tiles */
.metric{padding:18px 19px}
.metric .k{color:var(--muted);font-size:12px;font-weight:600}
.metric .big{font-size:33px;font-weight:800;letter-spacing:-.03em;line-height:1;margin:9px 0 4px;border-radius:8px}
.metric .sub{font-size:13px;font-weight:800}
.metric .sub.dn{color:var(--red)}.metric .sub.up{color:var(--green)}.metric .sub.muted{color:var(--faint)}
.metric .muted{color:var(--faint);font-size:12px}
.metric.b-gold{border-top:3px solid var(--gold)}
.metric .v2{font-size:22px;font-weight:800;letter-spacing:-.02em;margin:9px 0 2px}
.metric .v2.hi{color:var(--orange)}
.badge{display:inline-flex;align-items:center;gap:5px;padding:4px 10px;border-radius:999px;font-size:11.5px;font-weight:700}
.badge.age-old{background:var(--red-soft);color:var(--red)}
.badge.age-fresh{background:var(--green-soft);color:var(--green)}
.badge.wait{background:var(--gold-soft);color:var(--gold)}

/* structure */
.tf-row{display:grid;grid-template-columns:44px 1fr;gap:11px;align-items:center;padding:9px 0;border-top:1px solid var(--line)}
.tf-row:first-child{border-top:0}
.tf-name{font-weight:800;font-size:12px;color:var(--muted)}
.tf-seq{display:flex;flex-wrap:wrap;gap:5px 6px;align-items:center;font-size:12px}
.pt{display:inline-flex;align-items:center;gap:4px;padding:3px 8px;border-radius:7px;background:var(--surface-2);border:1px solid var(--line);font-weight:700}
.pt.up{color:var(--green)}.pt.dn{color:var(--red)}.pt .ar{font-size:9px}
.pt.last{border-color:var(--gold);box-shadow:0 0 0 1px var(--gold) inset}
.pt .t{color:var(--faint);font-size:9.5px;font-weight:600}
.pt-empty{color:var(--faint);font-size:11.5px}
.arrow{color:var(--faint)}
.note{color:var(--faint);font-size:11.5px;margin-top:10px;line-height:1.5}

/* watch aside */
.wl{display:flex;flex-direction:column;gap:8px}
.wl-item{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 13px;border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface-2)}
.wl-lvl{font-weight:800;font-size:14.5px}
.wl-meta{text-align:right;color:var(--faint);font-size:11px}
.wl-dist{font-weight:800;color:var(--muted)}
.wl-cur{display:flex;align-items:center;justify-content:space-between;padding:11px 13px;border-radius:var(--radius-sm);background:var(--gold-soft);color:var(--gold);font-weight:800;margin-top:2px}

/* memo */
.callout{padding:13px 15px;border-radius:var(--radius-sm);border-left:3px solid var(--orange);background:var(--orange-soft);margin-bottom:15px;font-size:13px;color:var(--orange);line-height:1.5}
.tang-row{display:flex;flex-direction:column;gap:8px;margin-bottom:15px}
.tang{display:grid;grid-template-columns:100px 1fr;gap:10px;font-size:13px;line-height:1.55}
.tang b{color:var(--accent);font-weight:700}
.hypo-grid{display:grid;grid-template-columns:1fr 1fr;gap:13px}
@media(max-width:640px){.hypo-grid{grid-template-columns:1fr}.tang{grid-template-columns:1fr}}
.hypo{border:1px solid var(--line);border-left:3px solid var(--muted);border-radius:var(--radius-sm);padding:14px 15px;background:var(--surface-2)}
.hypo.short{border-left-color:var(--red)}.hypo.long{border-left-color:var(--green)}
.hypo-head{display:flex;align-items:center;gap:8px;margin-bottom:10px;flex-wrap:wrap}
.hypo-head .lbl{font-weight:700;font-size:13px}
.tag{padding:3px 8px;border-radius:6px;font-size:10.5px;font-weight:800;letter-spacing:.03em}
.tag.short{background:var(--red-soft);color:var(--red)}.tag.long{background:var(--green-soft);color:var(--green)}
.tag.skip{background:var(--surface-2);color:var(--muted);border:1px solid var(--line)}
.hypo p{margin:0 0 8px;font-size:12px;line-height:1.55}.hypo p:last-child{margin:0}
.hypo .k{color:var(--faint);font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;display:block;margin-bottom:2px}
.conclusion{margin-top:13px;padding:13px 15px;border-radius:var(--radius-sm);background:var(--accent-soft);font-size:13.5px;line-height:1.55}
.conclusion .lean{font-weight:800;color:var(--accent)}
.conclusion .inval{display:block;margin-top:6px;font-size:12px;color:var(--muted)}

/* activity + infra */
.act-top{display:flex;gap:20px;flex-wrap:wrap;margin-bottom:12px}
.act-stat .v{font-size:20px;font-weight:800}
.act-stat .k{color:var(--faint);font-size:10.5px;text-transform:uppercase;letter-spacing:.06em}
.act-item{display:grid;grid-template-columns:auto auto 1fr;gap:9px;align-items:baseline;font-size:12px;padding:8px 0;border-top:1px solid var(--line)}
.act-item .tag{align-self:center}
.act-item .when{color:var(--faint);font-size:11px;white-space:nowrap}
table.infra{width:100%;border-collapse:collapse;font-size:12px}
table.infra th{text-align:left;color:var(--faint);font-weight:700;font-size:10.5px;text-transform:uppercase;letter-spacing:.05em;padding:6px 8px;border-bottom:1px solid var(--line)}
table.infra th.r,table.infra td.r{text-align:right}
table.infra td{padding:8px;border-bottom:1px solid var(--line)}
.st{display:inline-flex;align-items:center;gap:4px;padding:3px 8px;border-radius:999px;font-size:10.5px;font-weight:800}
.st.ok{background:var(--green-soft);color:var(--green)}.st.late{background:var(--red-soft);color:var(--red)}
.infra-errors{margin-top:12px}
.infra-errors>summary{cursor:pointer;color:var(--faint);font-size:11px;font-weight:700;letter-spacing:.04em}
.error-block{margin-top:8px}
.error-block h3{font-size:11px;color:var(--muted);margin:6px 0 4px}
.error-block pre{background:var(--surface-2);border:1px solid var(--line);border-radius:8px;padding:8px;font-size:10.5px;overflow-x:auto;white-space:pre-wrap;word-break:break-word;color:var(--muted);margin:0}
.foot{color:var(--faint);font-size:11.5px;margin-top:22px;line-height:1.6}
.grid-3{grid-template-columns:repeat(3,minmax(0,1fr))}
@media(max-width:1080px){.grid-3{grid-template-columns:1fr}}

/* session clock */
.sesbar{display:flex;gap:6px}
.seg{flex:1;padding:9px 11px;border-radius:10px;background:var(--surface-2);border:1px solid var(--line);font-size:12.5px;font-weight:700}
.seg.active{background:var(--green-soft);border-color:transparent;color:var(--green)}
.seg .st{display:block;font-size:10px;color:var(--faint);font-weight:600;margin-top:2px}
.seg.active .st{color:var(--green)}

/* event */
.evt{display:flex;align-items:center;gap:13px}
.evt-ic{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;background:var(--red-soft);color:var(--red);font-size:19px;flex:0 0 42px}
.evt-main{flex:1;min-width:0}
.evt-t{font-weight:800;font-size:14.5px}
.evt-sub{color:var(--muted);font-size:12px;margin-top:2px;line-height:1.4}
.evt-cd{text-align:right}
.evt-cd .big{font-size:21px;font-weight:800;color:var(--red);letter-spacing:-.02em}
.evt-cd .k{font-size:10px;color:var(--faint);text-transform:uppercase;letter-spacing:.06em}

/* CAL */
.cal-list{display:flex;flex-direction:column}
.cal-item{display:grid;grid-template-columns:38px 1fr auto;gap:9px;align-items:center;font-size:12px;padding:8px 0;border-top:1px solid var(--line)}
.cal-item:first-child{border-top:0}
.cal-prob{font-weight:800;color:var(--muted)}
.res{padding:2px 8px;border-radius:999px;font-size:10px;font-weight:800}
.res.win{background:var(--green-soft);color:var(--green)}.res.loss{background:var(--red-soft);color:var(--red)}.res.void{background:var(--surface-2);color:var(--faint)}

/* registry (theo doi da-asset) */
.reg-details{margin-top:16px}
.reg-details>summary{cursor:pointer;font-weight:800;font-size:13px;color:var(--muted)}
.reg-details[open]>summary{margin-bottom:14px}
.registry-asset-block{margin-bottom:16px}
.registry-asset-block:last-child{margin-bottom:0}
.registry-asset-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px}
.registry-asset-name{font-size:13px;font-weight:700}
.registry-asset-block table{width:100%;border-collapse:collapse;font-size:11.5px}
.registry-asset-block th{text-align:left;color:var(--faint);font-weight:700;font-size:10px;text-transform:uppercase;padding:5px 6px;border-bottom:1px solid var(--line)}
.registry-asset-block td{padding:6px;border-bottom:1px solid var(--line)}
.registry-asset-block td.status.ok{color:var(--green);font-weight:700}
.registry-asset-block td.status.warn{color:var(--red);font-weight:700}
.badge-pill{display:inline-flex;align-items:center;gap:6px;padding:5px 11px;border-radius:999px;font-size:11.5px;font-weight:700}
.badge-pill.ok{background:var(--green-soft);color:var(--green)}
.badge-pill.warn{background:var(--red-soft);color:var(--red)}
.badge-pill.small{padding:3px 9px;font-size:10.5px}
.badge-pill .dot{width:7px;height:7px;border-radius:50%;background:currentColor}

.empty-state{color:var(--faint);font-size:12.5px;font-style:italic;padding:6px 0}

@keyframes flashdn{0%{background:var(--red-soft)}100%{background:transparent}}
@keyframes flashup{0%{background:var(--green-soft)}100%{background:transparent}}
.flash-dn{animation:flashdn 1.2s ease-out 1}
.flash-up{animation:flashup 1.2s ease-out 1}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""


# ---------------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------------

def build_dashboard_html(
    *, snapshot, swings, watch_state, watch_levels_rows,
    decision_memos, trade_journal_rows, no_trade_rows, errors_tail,
    asset_registry=None, prev_bid=None, upcoming_events=None,
) -> str:
    """Tra ve 1 chuoi HTML tu chua (inline CSS, khong load asset ngoai) — dashboard bo cuc
    shell (sidebar + topbar + KPI grid + split cau-truc/watch + nhan-dinh + grid-3 hieu-nang)
    theo docs/dashboard_prototype_v4.html. Trung: gia + Δ (so voi prev_bid) + flash, boi canh
    phien, dong ho phien (tinh tu now), su kien tin (upcoming_events), cau truc 7 khung,
    muc watch dang song, nhan dinh gan nhat + badge tuoi/callout, hoat dong gan day, CAL
    calibration, ha tang he thong, theo doi da-asset.

    KHONG tinh toan/goi MT5 gi moi — chi doc lai cac dict/list da co san (tham so dau vao la
    du lieu DA PARSE, khong phai duong dan file). KHONG co o 'huong/trend tu dong' — huong
    luon do nguoi doc (Tang 3), dashboard chi trung cau truc THO."""
    now = datetime.now(timezone.utc)

    components = _freshness_components(snapshot, swings, watch_state, now)
    n_ok = sum(1 for c in components if c["fresh"])
    n_tot = len(components)
    all_fresh = n_ok == n_tot
    pill_cls = "ok" if all_fresh else "warn"
    pill_txt = "Dữ liệu tươi" if all_fresh else f"Trễ {n_tot - n_ok}/{n_tot}"
    writer_str = f"{n_ok}/{n_tot} OK"
    writer_color = "var(--green)" if all_fresh else "var(--red)"

    symbol = (snapshot or {}).get("symbol") or "XAUUSDm"
    bid = (snapshot or {}).get("bid")
    price_str = f"${bid:,.2f}" if isinstance(bid, (int, float)) else "—"

    # Δ gia + flash so voi lan chay truoc (prev_bid). First-run / thieu -> khong Δ/flash.
    if isinstance(bid, (int, float)) and isinstance(prev_bid, (int, float)) and prev_bid != 0:
        d = bid - prev_bid
        pct = d / prev_bid * 100
        if d > 0:
            flash, arrow, side_cls = "flash-up", "▲", "up"
        elif d < 0:
            flash, arrow, side_cls = "flash-dn", "▼", "dn"
        else:
            flash, arrow, side_cls = "", "•", ""
        kpi_sub = (f'<div class="sub {side_cls} num">{arrow} {d:+,.2f} '
                   f'<span style="font-weight:700">({pct:+.2f}%)</span></div>')
        side_sub = f'<div class="sd {side_cls} num">{arrow} {d:+,.2f} ({pct:+.2f}%)</div>'
    else:
        flash = ""
        kpi_sub = '<div class="sub muted num">— (chưa có Δ)</div>'
        side_sub = '<div class="sd num" style="color:var(--faint)">—</div>'

    # Boi canh phien (KPI 2)
    session_code = html.escape(str(((snapshot or {}).get("session") or {}).get("code", "—")))
    vol = (snapshot or {}).get("volatility_regime") or {}
    tercile = html.escape(str(vol.get("tercile", "—")))
    atr14 = vol.get("atr14")
    atr_str = f"${atr14:,.2f}" if isinstance(atr14, (int, float)) else "—"
    vspike = ((snapshot or {}).get("volume_spike") or {}).get("present")
    vspike_str = "CÓ" if vspike else "KHÔNG"
    round_near, round_dist = _round_number_bits(snapshot)

    # Thoi gian topbar
    snap_ts = _parse_iso_ts((snapshot or {}).get("generated_utc"))
    as_of = snap_ts.strftime("%H:%M") if snap_ts else "—"
    build_str = now.strftime("%H:%M:%S")
    vn_now = (now + timedelta(hours=7)).strftime("%H:%M %d-%m")
    clock_time = f"{now.strftime('%H:%M')} UTC · {(now + timedelta(hours=7)).strftime('%H:%M')} VN"

    # Cac khoi
    session_clock_html = _render_session_clock(now)
    events_html = _render_events(upcoming_events, now)
    structure_html = _render_structure_pills(swings)
    watch_html = _render_watch_list(watch_levels_rows, watch_state, bid, now)
    memo = _render_memo_v4(decision_memos, now)
    activity_html = _render_activity_v4(trade_journal_rows, no_trade_rows)
    cal_html = _render_cal(decision_memos, now)
    infra_html = _render_infra_v4(components, errors_tail)
    registry_html = _render_registry_assets_section(asset_registry)

    return f"""<!DOCTYPE html>
<html lang="vi" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="60">
<title>XAUUSD Live — Dashboard</title>
<style>{CSS}</style>
</head>
<body>
<div class="app-shell">

  <aside class="sidebar">
    <div class="brand">
      <div class="brand-mark">◆</div>
      <div><div class="brand-title">XAUUSD Live</div><div class="brand-sub">swing-mode · MT5/Exness</div></div>
    </div>
    <div class="nav-label">Bảng</div>
    <a class="nav-btn active" href="#top"><span class="nav-ic">▦</span>Tổng quan</a>
    <a class="nav-btn" href="#struct"><span class="nav-ic">📈</span>Cấu trúc</a>
    <a class="nav-btn" href="#watch"><span class="nav-ic">◎</span>Mức watch</a>
    <a class="nav-btn" href="#memo"><span class="nav-ic">✎</span>Nhận định</a>
    <a class="nav-btn" href="#act"><span class="nav-ic">≣</span>Nhật ký</a>
    <a class="nav-btn" href="#infra"><span class="nav-ic">⚙</span>Hạ tầng</a>
    <div class="side-summary">
      <div class="sp num">{price_str}</div>
      {side_sub}
      <div class="srow"><span>Phiên</span><b>{session_code} · {tercile}</b></div>
      <div class="srow"><span>Biến động</span><b class="num">{atr_str}</b></div>
      <div class="srow"><span>Writer</span><b style="color:{writer_color}">{writer_str}</b></div>
    </div>
  </aside>

  <main class="main">
    <header class="topbar">
      <div>
        <div class="breadcrumb">{html.escape(symbol)} · swing-mode</div>
        <div class="top-context num">as of {as_of} UTC · build {build_str} · {vn_now} VN · tự làm mới 60s</div>
      </div>
      <div class="top-actions">
        <span class="pill {pill_cls}"><span class="dot"></span>{html.escape(pill_txt)}</span>
        <button class="icon-btn" onclick="var h=document.documentElement;h.dataset.theme=h.dataset.theme==='dark'?'light':'dark'" title="Đổi sáng/tối">◐</button>
      </div>
    </header>

    <div class="app-content">

      <!-- KPI ROW -->
      <div class="section-title" id="top">Tổng quan</div>
      <div class="grid grid-4">
        <div class="card metric b-gold">
          <div class="k">◆ Giá {html.escape(symbol)}</div>
          <div class="big num {flash}">{price_str}</div>
          {kpi_sub}
        </div>
        <div class="card metric">
          <div class="k">Bối cảnh phiên</div>
          <div class="v2">{session_code}</div>
          <div class="muted">Biến động <b class="num" style="color:var(--orange)">{tercile} ({atr_str})</b> · spike {vspike_str}</div>
        </div>
        <div class="card metric">
          <div class="k">Mức tròn gần nhất</div>
          <div class="v2 num">{round_near}</div>
          <div class="muted num">{round_dist}</div>
        </div>
        <div class="card metric">
          <div class="k">Hệ thống</div>
          <div class="v2" style="color:{writer_color}">{writer_str}</div>
          <div class="muted num">writer tươi {as_of}</div>
        </div>
      </div>

      <!-- TIME + EVENTS -->
      <div class="section-title">Thời gian &amp; sự kiện</div>
      <div class="grid split">
        <div class="card">
          <div class="card-head"><div><span class="eyebrow live">● Đồng hồ phiên</span><h2>Phiên giao dịch</h2></div><span class="num" style="color:var(--faint);font-size:12px">{clock_time}</span></div>
          <div class="sesbar">
            {session_clock_html}
          </div>
          <div class="note">Cửa sổ setup chính = London (14:00 VN) / NY (19:00 VN). Phiên Á thường trầm, chủ yếu chờ.</div>
        </div>
        <div class="card">
          <div class="card-head"><div><span class="eyebrow manual">● Lịch tin</span><h2>Sự kiện sắp tới</h2></div></div>
          {events_html}
        </div>
      </div>

      <!-- STRUCTURE + WATCH -->
      <div class="section-title">Thị trường</div>
      <div class="grid split">
        <div class="card" id="struct">
          <div class="card-head"><div><span class="eyebrow live">● Tầng 2 · tự cập nhật 5'</span><h2>Cấu trúc thị trường theo thời gian</h2></div></div>
          {structure_html}
          <div class="note">▲ đỉnh · ▼ đáy · viền vàng = mới nhất. Hướng do người đọc (Tầng 3), không phải công thức.</div>
        </div>
        <div class="card" id="watch">
          <div class="card-head"><div><span class="eyebrow ref">● alert_watcher</span><h2>Mức watch</h2></div></div>
          {watch_html}
        </div>
      </div>

      <!-- MEMO -->
      <div class="section-title">Nhận định (thủ công)</div>
      <div class="card" id="memo">
        <div class="card-head">
          <div><span class="eyebrow manual">● Tầng 3 · nhận định THỦ CÔNG (không tự cập nhật)</span><h2>Nhận định thị trường gần nhất</h2></div>
          {memo["badge"]}
        </div>
        {memo["callout"]}
        {memo["body"]}
      </div>

      <!-- ACTIVITY + CAL + INFRA -->
      <div class="section-title">Hiệu năng &amp; hạ tầng</div>
      <div class="grid grid-3">
        <div class="card" id="act">
          <div class="card-head"><div><span class="eyebrow ref">● Nhật ký</span><h2>Hoạt động gần đây</h2></div></div>
          {activity_html}
        </div>
        <div class="card" id="cal">
          <div class="card-head"><div><span class="eyebrow ref">● Cược thật của dự án</span><h2>CAL · calibration</h2></div></div>
          {cal_html}
        </div>
        <div class="card" id="infra">
          <div class="card-head"><div><span class="eyebrow ref">● Hệ giám sát</span><h2>Hạ tầng · {writer_str}</h2></div></div>
          {infra_html}
        </div>
      </div>

      <details class="reg-details card">
        <summary>Theo dõi đa-asset (registry)</summary>
        {registry_html}
      </details>

      <div class="foot">Build lúc {now.strftime("%Y-%m-%d %H:%M:%S UTC")} · Tự làm mới mỗi 60s · Ghi bởi live_state_writer.py mỗi 5 phút · self-contained file:// · bố cục shell v4</div>

    </div>
  </main>
</div>
</body>
</html>
"""


def _ensure_initialized():
    if mt5.account_info() is not None:
        return
    if not mt5.initialize():
        raise RuntimeError(f"mt5.initialize() that bai: {mt5.last_error()}")


def main():
    try:
        _ensure_initialized()
    except Exception:
        _safe_print("[LOI] mt5.initialize() that bai — khong the tiep tuc lan chay nay. "
                    "Xem live_state_writer_errors.log")
        _log_exception("_ensure_initialized")
        return

    # prev_bid: doc gia bid tu context_snapshot_state.json CU (lan chay truoc) TRUOC khi
    # ghi de o duoi — de dashboard tinh Δ gia + flash. First-run (file chua co) -> None.
    prev_snapshot = _read_json_safe(SNAPSHOT_STATE_FILE)
    prev_bid = (prev_snapshot or {}).get("bid") if isinstance(prev_snapshot, dict) else None

    try:
        snap = compute_snapshot()
        _atomic_write_json(SNAPSHOT_STATE_FILE, snap)
        _safe_print(f"[OK] context_snapshot -> {SNAPSHOT_STATE_FILE.name} "
                    f"(generated_utc={snap['generated_utc']})")
    except Exception:
        _safe_print("[LOI] compute_snapshot() that bai — xem live_state_writer_errors.log")
        _log_exception("compute_snapshot")

    try:
        swings = compute_all_swings()
        _atomic_write_json(SWINGS_STATE_FILE, swings)
        _safe_print(f"[OK] get_recent_swings -> {SWINGS_STATE_FILE.name} "
                    f"(generated_utc={swings['generated_utc']})")
    except Exception:
        _safe_print("[LOI] compute_all_swings() that bai — xem live_state_writer_errors.log")
        _log_exception("compute_all_swings")

    # Dashboard HTML — CO LAP HOAN TOAN voi 2 khoi ghi JSON o tren: doc lai state tu dia
    # (khong dung bien snap/swings trong bo nho, vi 1 trong 2 co the chua duoc gan neu
    # khoi try/except tuong ung o tren vua that bai) roi build+ghi. Loi o day CHI duoc
    # log, KHONG duoc phep lam hong 2 file JSON da ghi thanh cong o tren.
    try:
        snapshot_for_dashboard = _read_json_safe(SNAPSHOT_STATE_FILE)
        swings_for_dashboard = _read_json_safe(SWINGS_STATE_FILE)
        watch_state_for_dashboard = _read_json_safe(WATCH_LEVELS_STATE_FILE)
        decision_memos_for_dashboard = _read_json_safe(DECISION_MEMOS_LOG)
        watch_levels_rows_for_dashboard = _read_csv_safe(WATCH_LEVELS_CSV)
        trade_journal_rows_for_dashboard = _read_csv_safe(TRADE_JOURNAL_CSV)
        no_trade_rows_for_dashboard = _read_csv_safe(NO_TRADE_LOG_CSV)
        asset_registry_for_dashboard = _read_json_safe(ASSET_REGISTRY_FILE)
        upcoming_events_for_dashboard = _read_json_safe(UPCOMING_EVENTS_FILE)
        errors_tail = {
            "alert_watcher_errors.log": _tail_lines(ALERT_WATCHER_ERRORS_LOG),
            "live_state_writer_errors.log": _tail_lines(ERROR_LOG),
        }
        dashboard_html = build_dashboard_html(
            snapshot=snapshot_for_dashboard,
            swings=swings_for_dashboard,
            watch_state=watch_state_for_dashboard,
            watch_levels_rows=watch_levels_rows_for_dashboard,
            decision_memos=decision_memos_for_dashboard,
            trade_journal_rows=trade_journal_rows_for_dashboard,
            no_trade_rows=no_trade_rows_for_dashboard,
            errors_tail=errors_tail,
            asset_registry=asset_registry_for_dashboard,
            prev_bid=prev_bid,
            upcoming_events=upcoming_events_for_dashboard,
        )
        _atomic_write_text(DASHBOARD_FILE, dashboard_html)
        _safe_print(f"[OK] dashboard -> {DASHBOARD_FILE.name}")
    except Exception:
        _safe_print("[LOI] build_dashboard_html() that bai — xem live_state_writer_errors.log")
        _log_exception("build_dashboard_html")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log_exception("main()")
