"""setup_enumerator.py — Menu setup KHẢ THI cho XAUUSD (v1, 2026-07-12).

VAI TRÒ (đọc kỹ trước khi dùng — market_analysis_method.md mục 6):
  Liệt kê mọi tổ hợp setup (LONG/SHORT x SL cấu trúc x TP cấu trúc) từ swing sống,
  rồi lọc/xếp hạng CHỈ theo những thứ ĐÃ ĐO ĐƯỢC: sizing $200 (Exness/BingX),
  sàn chi phí (bingx_cost_gate), trần Tầng 1. KHÔNG chứa bất kỳ thông tin HƯỚNG nào —
  hướng + xác suất đến từ Decision Memo (Nhóm CAL đang đo calibration).
  Xếp hạng theo biên chi phí (gross_R / required_gross_R) KHÔNG phải kỳ vọng lợi nhuận
  (không có P(thắng) đã kiểm chứng — xếp theo R:R đơn thuần = chọn vé số, cấm).

NGUỒN GỐC & QUYỀN SỬA (ngoại lệ có kỷ luật của quy ước "chỉ Claude Code sửa .py"):
  Viết + test bởi Cowork trong sandbox 2026-07-12 trên state file THẬT — hợp lệ vì:
  (1) thuần đọc (không MT5, không scheduler, không ghi file nào), (2) chạy on-demand
  lúc viết memo, Cowork tự chạy được trong sandbox. Claude Code có thể re-verify khi tiện.

ĐẦU VÀO: mcp/context_snapshot_state.json + mcp/recent_swings_state.json (đọc phòng thủ —
  strip NUL bytes: 2026-07-12 quan sát thấy bản mount sandbox có 10 byte NUL cuối file
  context, chưa rõ artifact mount hay file thật — cần verify trên máy Mduc khi tiện).

CHẠY: python analysis/setup_enumerator.py  (từ gốc dự án; --hold N để đổi hold_days BingX)
"""
import json
import os
import re
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# --- Hằng số dự án (nguồn ghi rõ, không tự chế) ---------------------------------
BUDGETS = {"Muc1": 2.0, "Muc2": 4.0, "Muc3": 6.0}  # phase2_conviction_risk_sizing.md mục 4 (1%/2%/3% của $200)
EXNESS_MIN_LOT_OZ = 1.0        # 0,01 lot = 1 oz -> risk tối thiểu = SL_distance ($/oz)
BINGX_MIN_QTY = 0.0005         # GOLD-USDT tradeMinQuantity [EMPIRICAL API, bingx_execution_research.md mục 1]
BINGX_LEVERAGE = 20            # giả định vừa phải, khớp test_bingx_cost_feasibility.py
MARGIN_FLAG_USD = 100.0        # cờ vàng nếu margin > 1/2 vốn $200
STALE_WARN_MIN = 20            # cảnh báo nếu state cũ hơn 20 phút


def _salvage_context(text):
    """Salvage regex khi context_snapshot_state.json bị torn mid-string (mount artifact,
    Task 5 2026-07-15: native sạch 100%, chỉ méo khi đọc qua mount). Trích đúng các field
    mà main() cần, string dùng "[^"]+" (KHÔNG \\w+ — giá trị có dấu cách/tiếng Việt).
    Field không cứu được -> giá trị an toàn, KHÔNG crash."""
    def _s(pattern, default=None):
        m = re.search(pattern, text, re.DOTALL)
        return m.group(1) if m else default

    bid = _s(r'"bid"\s*:\s*([0-9.eE+-]+)')
    present = _s(r'"volume_spike"\s*:\s*\{.*?"present"\s*:\s*(true|false)')
    ratio = _s(r'"volatility_regime"\s*:\s*\{.*?"ratio"\s*:\s*([0-9.eE+-]+)')
    return {
        "_salvaged": True,
        "generated_utc": _s(r'"generated_utc"\s*:\s*"([^"]+)"', ""),
        "bid": float(bid) if bid is not None else None,
        "session": {"code": _s(r'"session"\s*:\s*\{.*?"code"\s*:\s*"([^"]+)"', "?")},
        "volume_spike": {"present": present == "true"},
        "volatility_regime": {
            "tercile": _s(r'"tercile"\s*:\s*"([^"]+)"', "?"),
            "ratio": float(ratio) if ratio is not None else 0.0,
        },
        "round_number": {"note": _s(r'"round_number"\s*:\s*\{.*?"note"\s*:\s*"([^"]*)"',
                                    "khong doc duoc (state torn)")},
    }


# Swing object hoàn chỉnh — chỉ object nguyên vẹn mới match, object bị cắt giữa chừng
# tự rớt (salvage per-object theo yêu cầu Task 6 2026-07-15).
_SWING_RE = re.compile(
    r'\{\s*"type"\s*:\s*"([^"]+)"\s*,\s*"price"\s*:\s*([0-9.eE+-]+)\s*,'
    r'\s*"time_utc"\s*:\s*"([^"]+)"\s*,\s*"bars_ago"\s*:\s*(-?\d+)\s*\}')
_TF_HEAD_RE = re.compile(r'"([A-Z][A-Z0-9]{1,3})"\s*:\s*\{\s*"n_bars"')
_RANGE_RE = re.compile(r'"data_range_utc"\s*:\s*\[\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\]')


def _salvage_swings(text):
    """Salvage recent_swings_state.json torn: tìm header từng timeframe ("D1": {"n_bars"...),
    cắt text thành đoạn theo TF, trong mỗi đoạn nhặt các swing object NGUYÊN VẸN +
    data_range_utc. TF bị cắt mất data_range vẫn giữ (fallback range từ swing cuối)."""
    heads = list(_TF_HEAD_RE.finditer(text))
    timeframes = {}
    for i, h in enumerate(heads):
        seg = text[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        swings = [{"type": t, "price": float(p), "time_utc": ts, "bars_ago": int(b)}
                  for t, p, ts, b in _SWING_RE.findall(seg)]
        rm = _RANGE_RE.search(seg)
        if rm:
            data_range = [rm.group(1), rm.group(2)]
        elif swings:
            data_range = ["", max(s["time_utc"] for s in swings)]
        else:
            continue
        timeframes[h.group(1)] = {"swings": swings, "data_range_utc": data_range}
    m = re.search(r'"generated_utc"\s*:\s*"([^"]+)"', text)
    return {"_salvaged": True,
            "generated_utc": m.group(1) if m else "",
            "timeframes": timeframes}


def read_json_defensive(path):
    """Đọc JSON chịu được cả NUL đuôi lẫn TRUNCATE mid-string khi đọc qua mount
    (Task 5+6 2026-07-15: writer atomic đã verify native sạch 100%/720 lần đọc — méo là
    artifact mount, vá ở phía READER). 3 tầng: json.loads -> raw_decode (rác đuôi) ->
    salvage regex theo loại file. KHÔNG bao giờ raise vì state torn."""
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.rstrip(b"\x00\r\n\t ").decode("utf-8", errors="replace")
    try:
        return json.loads(text)
    except Exception:
        pass
    try:
        obj, _ = json.JSONDecoder().raw_decode(text)
        return obj
    except Exception:
        pass
    name = os.path.basename(path)
    salvaged = _salvage_swings(text) if "swings" in name else _salvage_context(text)
    print(f"!! {name}: JSON torn (mount artifact) — da salvage bang regex, "
          f"kiem tra ky truoc khi tin so lieu")
    return salvaged


def load_states(root):
    ctx = read_json_defensive(os.path.join(root, "mcp", "context_snapshot_state.json"))
    sw = read_json_defensive(os.path.join(root, "mcp", "recent_swings_state.json"))
    return ctx, sw


def staleness_note(generated_utc):
    try:
        ts = datetime.fromisoformat(generated_utc)
        age_min = (datetime.now(timezone.utc) - ts).total_seconds() / 60
        if age_min > STALE_WARN_MIN:
            return f"!! DU LIEU CU {age_min:.0f} PHUT (co the thi truong dong cua) — kiem tra truoc khi tin la 'hien tai'"
        return f"du lieu {age_min:.0f} phut tuoi — OK"
    except Exception:
        return "!! khong doc duoc generated_utc"


def tang1_ceiling(ctx):
    """Trần Mức theo phase2 mục 4: ngoài overlap (không trigger mạnh) -> trần Mức 2."""
    code = ctx.get("session", {}).get("code", "?")
    spike = ctx.get("volume_spike", {}).get("present", False)
    if code == "OVERLAP":
        return 3, f"session {code} -> tran Muc 3"
    if spike:
        return 2, f"session {code} + co volume spike -> tran Muc 2 (trigger giup giu tran 2, khong nang len 3)"
    return 2, f"session {code}, khong trigger -> tran Muc 2 (phase2 muc 4)"


def enumerate_setups(ctx, sw):
    """SL theo TUNG khung (khung SL = khung y tuong, rule 3f). TP: cau truc tu MOI khung
    (target khung lon cho y tuong khung nho la binh thuong) — TP mang nhan khung rieng."""
    price = float(ctx["bid"])
    all_lows, all_highs = [], []
    for tf, tfdata in sw["timeframes"].items():
        for s in tfdata["swings"]:
            (all_lows if s["type"] == "SWING LOW" else all_highs).append({**s, "tf": tf})
    tp_for_long = [s for s in all_highs if s["price"] > price]
    tp_for_short = [s for s in all_lows if s["price"] < price]
    rows = []
    for tf, tfdata in sw["timeframes"].items():
        lows = [s for s in tfdata["swings"] if s["type"] == "SWING LOW" and s["price"] < price]
        highs = [s for s in tfdata["swings"] if s["type"] == "SWING HIGH" and s["price"] > price]
        for slv in lows:
            for tpv in tp_for_long:
                rows.append(("LONG", tf, slv, tpv, price))
        for slv in highs:
            for tpv in tp_for_short:
                rows.append(("SHORT", tf, slv, tpv, price))
    return rows


def evaluate(rows, hold_days):
    try:
        from bingx_cost_gate import required_gross_R
        have_gate = True
    except Exception as e:
        have_gate, gate_err = False, e
    out = []
    for direction, tf, slv, tpv, price in rows:
        sl_dist = abs(price - slv["price"])
        tp_dist = abs(tpv["price"] - price)
        if sl_dist <= 0 or tp_dist <= 0:
            continue
        gross_R = tp_dist / sl_dist
        # Exness: risk toi thieu = sl_dist ($/oz o 0,01 lot). Kha thi theo Muc neu sl_dist <= budget
        exness = {m: sl_dist <= b for m, b in BUDGETS.items()}
        # BingX: qty theo budget Muc2 lam dai dien (bao cao margin)
        qty = max(BINGX_MIN_QTY, round((BUDGETS["Muc2"] / sl_dist) / BINGX_MIN_QTY) * BINGX_MIN_QTY)
        margin = qty * price / BINGX_LEVERAGE
        if have_gate:
            try:
                br = required_gross_R(price=price, sl_distance=sl_dist, hold_days=hold_days)
                req = br["required_gross_R"] if isinstance(br, dict) else float(br)
            except TypeError:  # phong truong hop signature khac (promo_active...)
                br = required_gross_R(price, sl_dist, hold_days)
                req = br["required_gross_R"] if isinstance(br, dict) else float(br)
        else:
            req = None
        out.append({
            "dir": direction, "tf": tf,
            "sl": slv["price"], "sl_time": slv["time_utc"][:16], "sl_dist": sl_dist,
            "tp": tpv["price"], "tp_tf": tpv.get("tf", "?"), "tp_dist": tp_dist, "gross_R": gross_R,
            "req_R": req, "cost_margin": (gross_R / req) if req else None,
            "exness": exness, "bingx_margin20x": margin,
        })
    if not have_gate:
        print(f"!! Khong import duoc bingx_cost_gate ({gate_err}) — cot required_R se trong")
    return out


def fmt_row(r):
    ex = "/".join(m[-1] for m, ok in r["exness"].items() if ok) or "-"
    flag = " !MARGIN" if r["bingx_margin20x"] > MARGIN_FLAG_USD else ""
    cm = f"{r['cost_margin']:.2f}x" if r["cost_margin"] else "?"
    return (f"  {r['dir']:5s} [SL {r['tf']:3s}] {r['sl']:.2f} (cach ${r['sl_dist']:.2f}, {r['sl_time']}) "
            f"TP[{r['tp_tf']}] {r['tp']:.2f} | gross {r['gross_R']:.2f}R / can {r['req_R']:.2f}R = bien {cm} | "
            f"Exness Muc:{ex} | BingX margin@20x ${r['bingx_margin20x']:.0f}{flag}")


def main():
    hold_days = 1
    if "--hold" in sys.argv:
        hold_days = float(sys.argv[sys.argv.index("--hold") + 1])
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ctx, sw = load_states(root)

    print("=" * 100)
    print("MENU SETUP KHA THI — chi loc RANG BUOC (sizing/chi phi/tran Tang 1). "
          "KHONG phai tin hieu huong.")
    print("Huong + xac suat: tu Decision Memo (Nhom CAL). Chon setup = chap nhan y tuong cua KHUNG sinh SL (rule 3f).")
    print("=" * 100)
    tfs = sw.get("timeframes") or {}
    last_bar = max((tf.get("data_range_utc") or ["", "?"])[1] for tf in tfs.values()) if tfs else "?"
    print(f"Gia (bid): {ctx.get('bid')}  |  state ghi: {staleness_note(ctx.get('generated_utc',''))}  "
          f"|  BAR CUOI cua du lieu: {last_bar[:16]} — writer chay ca luc dong cua, "
          f"generated_utc tuoi KHONG co nghia du lieu la live; tu doi chieu bar cuoi vs gio hien tai")
    ceil_muc, ceil_note = tang1_ceiling(ctx)
    vr = ctx.get("volatility_regime") or {}
    rn_note = (ctx.get("round_number") or {}).get("note") or "?"
    print(f"Tang 1: {ceil_note}  |  tercile {vr.get('tercile', '?')} "
          f"(ratio {vr.get('ratio') or 0:.2f})  |  round-number: {rn_note[:60]}")
    print(f"BingX hold gia dinh: {hold_days} ngay (--hold de doi). Budget dai dien BingX: Muc2 $4.")
    print("-" * 100)

    if not isinstance(ctx.get("bid"), (int, float)) or not tfs:
        print("\n!! State torn qua nang (mat bid hoac mat toan bo timeframes) — khong the "
              "liet ke setup an toan. Doi writer ghi chu ky ke tiep (5') roi chay lai.")
        return

    rows = evaluate(enumerate_setups(ctx, sw), hold_days)
    passing = sorted([r for r in rows if r["cost_margin"] and r["cost_margin"] >= 1.0],
                     key=lambda r: -r["cost_margin"])
    failing = [r for r in rows if not r["cost_margin"] or r["cost_margin"] < 1.0]

    print(f"\nPASS san chi phi ({len(passing)}/{len(rows)}):")
    for r in passing:
        print(fmt_row(r))
    print(f"\nFAIL san chi phi ({len(failing)}) — gross_R < required_R, vao lenh la ky vong am sau chi phi:")
    for r in sorted(failing, key=lambda r: -(r["cost_margin"] or 0))[:8]:
        print(fmt_row(r))
    if len(failing) > 8:
        print(f"  ... va {len(failing)-8} setup FAIL khac (an bot)")
    print("\nLuu y co dinh: (1) SL phai la diem invalidation cua Y TUONG — chon row khung nao la nhan y tuong khung do;")
    print("(2) bang nay KHONG biet huong nao dung — memo + Mduc quyet; (3) tran Tang 1 hien tai: Muc", ceil_muc)


if __name__ == "__main__":
    main()
