"""leverage_guard.py — Chọn đòn bẩy/size BingX AN TOÀN cho 1 setup cụ thể (v2, 2026-07-13).

NGUYÊN TẮC (thống nhất với Mduc 2026-07-12): đòn bẩy là OUTPUT tính từ setup, không phải
con số chọn trước. Risk thật = qty x SL_distance (không đổi theo leverage).

*** SỬA v2 2026-07-13 (khớp phase2 mục 9 "BỔ SUNG 2026-07-13" + rule_corrections 2026-07-13):
    Bản v1 CHỈ tính theo ISOLATED margin (liq ≈ 1/lev − MMR) — SAI cho cách Mduc trade CROSS.
    Chế độ margin quyết định NỀN của liq (bài học margin-mode-determines-liquidation):
      - ISOLATED: collateral = margin cấp riêng cho lệnh → liq ≈ (1/lev − MMR); ở đòn bẩy cao
        liq ép TRƯỚC SL → trần leverage là ràng buộc sống còn.
      - CROSS: collateral = TOÀN BỘ equity tài khoản → liq ≈ (equity/notional − MMR), thường
        RẤT XA. Trần đòn bẩy KHÔNG còn là ràng buộc; ràng buộc thật là (a) NOTIONAL đủ nhỏ để
        cross-liq nằm ngoài SL, và (b) GAP-SURVIVABILITY: qty × gap-xấu-nhất còn sống so với equity
        (CROSS bỏ trần cứng loss/lệnh — 1 gap lớn ăn thẳng vào equity, không bị cap ở margin).

MMR (maintenance margin rate) BingX theo tier notional: [CHƯA XÁC NHẬN — mặc định 0,5%
thận trọng; PHẢI verify bằng Demo/ảnh Liq.Price thật trước khi tin số liq tuyệt đối.]

CHẠY:  python analysis/leverage_guard.py <price> <sl_distance> <risk_usd> [--mmr 0.005] [--capital 200] [--gap 40] [--mode cross|isolated]
VD:    python analysis/leverage_guard.py 4084 14.61 4 --gap 40
Viết + test bởi Cowork trong sandbox (thuần hàm, không API, không ghi file) — cùng ngoại lệ
có kỷ luật như setup_enumerator.py (system_architecture.md mục 4f).
"""
import sys

MMR_DEFAULT = 0.005      # [CHƯA XÁC NHẬN] — thay bằng tier thật sau khi verify demo/Liq.Price
LIQ_BUFFER = 0.30        # thanh lý phải xa hơn SL ít nhất 30%
MARGIN_CAP_PCT = 0.25    # không khoá quá 25% vốn vào margin 1 lệnh
GAP_WARN_PCT = 0.20      # cảnh báo nếu 1 gap-xấu-nhất ăn > 20% equity (CROSS không có trần cứng)
QTY_STEP = 0.0005        # GOLD-USDT tradeMinQuantity [EMPIRICAL API]; BTC-USDT: 0.0001
DEFAULT_WORST_GAP = 40.0 # $ gap cuối tuần cỡ Iran/Hormuz 13/7 (~-38) làm mặc định thận trọng


def leverage_plan(price, sl_distance, risk_usd, capital=200.0, mmr=MMR_DEFAULT,
                  qty_step=QTY_STEP, worst_gap=DEFAULT_WORST_GAP):
    sl_pct = sl_distance / price
    qty = max(qty_step, round((risk_usd / sl_distance) / qty_step) * qty_step)
    notional = qty * price
    risk_real = qty * sl_distance
    margin_cap = capital * MARGIN_CAP_PCT
    lev_min_fit = notional / margin_cap                       # để margin <= 25% vốn
    need_pct = sl_pct * (1 + LIQ_BUFFER) + mmr                 # khoảng liq tối thiểu cần

    # --- ISOLATED (tham chiếu / cảnh báo) ---
    lev_max_safe_iso = 1.0 / need_pct                         # trần lev để iso-liq ngoài SL+buffer

    # --- CROSS (mặc định của Mduc) ---
    # cross-liq_dist_pct ≈ equity/notional − MMR (1 vị thế, cả tài khoản làm collateral)
    liq_dist_pct_cross = (capital / notional) - mmr if notional > 0 else 0.0
    notional_cap_cross = capital / need_pct                   # notional tối đa để cross-liq ngoài SL+buffer
    cross_liq_ok = notional <= notional_cap_cross

    # --- Gap survivability (quan trọng cho CROSS: loss/lệnh không bị cap) ---
    gap_loss = qty * worst_gap
    gap_pct_equity = gap_loss / capital

    # margin gọn (khoá ít nhất mà vẫn <=25% vốn, sàn 5x cho gọn)
    lev_rec_cross = max(lev_min_fit, 5.0)
    return {
        "sl_pct": sl_pct, "qty": qty, "notional": notional, "risk_usd_real": risk_real,
        "lev_min_fit": lev_min_fit,
        # isolated
        "lev_max_safe_iso": lev_max_safe_iso,
        "iso_feasible": lev_min_fit <= lev_max_safe_iso,
        # cross
        "liq_dist_pct_cross": liq_dist_pct_cross,
        "liq_price_cross_up": price * (1 + liq_dist_pct_cross),
        "liq_price_cross_dn": price * (1 - liq_dist_pct_cross),
        "notional_cap_cross": notional_cap_cross,
        "cross_liq_ok": cross_liq_ok,
        "lev_rec_cross": lev_rec_cross,
        "margin_at_rec_cross": notional / lev_rec_cross if lev_rec_cross > 0 else float("inf"),
        # gap
        "worst_gap": worst_gap, "gap_loss": gap_loss, "gap_pct_equity": gap_pct_equity,
        "gap_ok": gap_pct_equity <= GAP_WARN_PCT,
    }


def _fmt(p, price, sl_distance, risk_usd, capital, mmr, mode):
    out = []
    out.append(f"Setup: price={price} SL_distance=${sl_distance} ({p['sl_pct']*100:.3f}%) "
               f"risk=${risk_usd} equity=${capital} MMR={mmr*100:.2f}% [CHUA XAC NHAN neu mac dinh]")
    out.append(f"  qty={p['qty']} contract | notional=${p['notional']:.0f} | risk thuc=${p['risk_usd_real']:.2f}")
    out.append("")
    if mode in ("cross", "both"):
        out.append(f"  [CROSS — che do Mduc mac dinh]")
        out.append(f"    Cross-liq ~{p['liq_dist_pct_cross']*100:.2f}% khoi entry (~{p['liq_price_cross_dn']:.1f} neu SHORT-nguoc-len {p['liq_price_cross_up']:.1f}) "
                   f"vs SL {p['sl_pct']*100:.3f}% -> " + ("OK, liq NGOAI SL" if p['cross_liq_ok'] else "!! liq co the trong SL — GIAM notional"))
        out.append(f"    Notional cap (de cross-liq ngoai SL+{LIQ_BUFFER*100:.0f}%): ${p['notional_cap_cross']:.0f} "
                   f"(dang dung ${p['notional']:.0f})")
        out.append(f"    Gap-survivability: gap ${p['worst_gap']:.0f} x qty = ${p['gap_loss']:.1f} = {p['gap_pct_equity']*100:.1f}% equity -> "
                   + ("OK" if p['gap_ok'] else f"!! > {GAP_WARN_PCT*100:.0f}% equity, GIAM qty"))
        out.append(f"    >> Leverage la BIEN GON MARGIN, khong doi liq: chon ~{p['lev_rec_cross']:.0f}x (margin ${p['margin_at_rec_cross']:.0f}); "
                   f"lev cao hon chi khoa it margin hon, KHONG keo liq lai gan (equity moi quyet dinh liq).")
    if mode in ("isolated", "both"):
        out.append("")
        out.append(f"  [ISOLATED — tham chieu; chi dung neu chu dong chon isolated]")
        out.append(f"    Tran lev an toan (iso-liq ngoai SL+{LIQ_BUFFER*100:.0f}%): {p['lev_max_safe_iso']:.0f}x "
                   + ("(margin fit OK)" if p['iso_feasible'] else "(!! can lev > tran de vua margin — bo/siet SL)"))
        out.append(f"    Canh bao: o isolated, lev cao (vd 200x) se cho iso-liq ep TRUOC SL -> SL vo nghia. "
                   f"Tran = {p['lev_max_safe_iso']:.0f}x cho setup nay.")
    out.append("")
    out.append("  Nhac: risk=qty x SL (co dinh, khong doi theo leverage). CROSS+vol nho = kiem soat bang QTY "
               "(notional cap + gap), KHONG bang tran leverage. Tran leverage chi rang buoc o ISOLATED.")
    return "\n".join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 3:
        print(__doc__); return
    price, sl_distance, risk_usd = map(float, args[:3])
    def opt(name, default):
        return float(sys.argv[sys.argv.index(name)+1]) if name in sys.argv else default
    mmr = opt("--mmr", MMR_DEFAULT); capital = opt("--capital", 200.0); gap = opt("--gap", DEFAULT_WORST_GAP)
    mode = sys.argv[sys.argv.index("--mode")+1] if "--mode" in sys.argv else "both"
    p = leverage_plan(price, sl_distance, risk_usd, capital=capital, mmr=mmr, worst_gap=gap)
    print(_fmt(p, price, sl_distance, risk_usd, capital, mmr, mode))


if __name__ == "__main__":
    main()
