"""analysis/bingx_cost_gate.py — them 2026-07-12 (candidate 8a, bingx_execution_research.md).

Funding-aware trade gate: tinh minimum gross-R can thiet de bu fee+funding+spread+buffer
theo thoi gian giu du kien, dung lam DIEU KIEN LOC THEM o Giai doan 2 (sau conviction +
risk% theo phase2_conviction_risk_sizing.md) truoc khi thuc thi qua BingX. KHONG phai
tin hieu huong — chi tra loi "gross_R cua lenh nay co du tra chi phi thuc thi BingX o
hold_days nay khong".

PURE FUNCTIONS — khong goi API/doc file ben trong, nhan so lam tham so, test duoc khong
can mang (theo dung phong cach combo_common.py/swing_utils.py).

Cong thuc (muc 8a, da rut gon — moi thanh phan chi phi ty le voi price/sl_distance):
    required_gross_R = target_net_R + fee_R + funding_R + spread_slippage_R + buffer_R
    fee_R     = fee_pct_roundtrip x (price / sl_distance)
    funding_R = periods_held x funding_rate_per_period x (price / sl_distance)
                periods_held = hold_days x 6  (funding moi 4h 1 ky — [EMPIRICAL API,
                muc 5: fundingIntervalHours=4, verify song 2026-07-12])

Doi chieu cheo voi analysis/test_bingx_cost_feasibility.py (bingx_calc): o do
cost_pct = (fee_rate x notional x 2 + rate x periods x notional) / target_risk voi
notional = (target_risk / sl_distance) x price — target_risk TRIET TIEU, con lai dung
(2 x fee_rate + rate x periods) x price / sl_distance: CUNG 1 quan he voi fee_R +
funding_R o day (chi khac hang so funding: file do dung uoc tinh can duoi cu
0.01%/ky x 3 ky/ngay truoc khi co so that; file nay dung so THAT tu 1.000 ky funding).

Hang so funding [EMPIRICAL API, muc 5 — 1.000 ky 2025-12-20 -> 2026-07-11]:
    expected     = median that +0.0050%/ky = 5.0e-05
    conservative = P95    that +0.0190%/ky = 1.9e-04  (mac dinh — gate uu tien KHONG
                   lac quan gia, bai hoc "Sua loi 2026-07-12")
    LUU Y: prompt trien khai 2026-07-12 ghi 2 hang so nay la 0.0000050/0.0000190 —
    lech dung 10 lan so voi chinh muc 5 (+0.0050%/+0.0190%) VA so voi vi du verify tay
    kem theo (funding_R~0.5814 chi khop voi 1.9e-04). Dung gia tri khop muc 5 + vi du
    test, khong dung nguyen van con so trong prompt.

Fee [PROJECT, muc 4 — verify qua contract metadata]: taker 0.05%/chieu = 0.10%
round-trip (gia dinh lenh market, bao thu hon maker). Khuyen mai fee=0% toi 2026-07-31
(UTC+8) — promo_active=True dung 0, nhung LUON tinh duoc ca 2 kich ban de khong lac
quan gia khi khuyen mai het han.

spread_slippage_R = 0.05R: PLACEHOLDER co dinh [CHUA XAC NHAN] — uoc luong tho than
trong, PHAI thay bang so do that tu data/bingx_gold_samples.csv (sampler
mcp/bingx_market_sampler.py) mot khi co >=3-5 ngay du lieu. Khong duoc de =0 vi se lap
lai dung loi lac quan gia da sua o fee/funding.

buffer_R = 0.2R: bien an toan cho sai so uoc luong, khong tinh chinh o ban dau.
"""

# Fee taker 0.05%/chieu x 2 chieu = 0.10% round-trip [PROJECT, muc 4]
FEE_PCT_ROUNDTRIP_STANDARD = 0.0010
FEE_PCT_ROUNDTRIP_PROMO = 0.0  # khuyen mai TradFi futures toi 2026-07-31 (UTC+8)

FUNDING_PERIODS_PER_DAY = 6  # moi 4h 1 ky [EMPIRICAL API, muc 5]
FUNDING_RATE_PER_PERIOD = {
    "expected": 5.0e-05,      # median that +0.0050%/ky [EMPIRICAL API, muc 5]
    "conservative": 1.9e-04,  # P95 that +0.0190%/ky [EMPIRICAL API, muc 5]
}

SPREAD_SLIPPAGE_R = 0.05  # PLACEHOLDER [CHUA XAC NHAN] — xem docstring dau file
BUFFER_R = 0.2


def required_gross_R(price, sl_distance, hold_days, target_net_R=1.0,
                     funding_mode="conservative", promo_active=True) -> dict:
    """Minimum gross-R (TP_distance/SL_distance) can thiet de lenh con lai
    >= target_net_R SAU khi tru toan bo chi phi thuc thi BingX.

    Tham so:
        price          — gia hien tai (USD/oz), dung quy doi chi phi %-notional sang R
        sl_distance    — khoang cach SL ($) cua chinh lenh do (1R)
        hold_days      — so ngay giu du kien (funding tang tuyen tinh theo ngay)
        target_net_R   — R rong toi thieu chap nhan duoc sau chi phi (mac dinh 1.0R,
                         theo phase2_conviction_risk_sizing.md, KHONG tu dat so moi)
        funding_mode   — 'conservative' (P95, mac dinh) hoac 'expected' (median)
        promo_active   — True: fee 0% (khuyen mai toi 2026-07-31); False: taker chuan

    Tra ve dict breakdown DAY DU (khong chi 1 so) de biet vi sao pass/fail:
        {fee_R, funding_R, spread_slippage_R, buffer_R, target_net_R, required_gross_R}
    """
    if sl_distance <= 0:
        raise ValueError(f"sl_distance phai > 0, nhan duoc {sl_distance}")
    if funding_mode not in FUNDING_RATE_PER_PERIOD:
        raise ValueError(f"funding_mode phai la mot trong {sorted(FUNDING_RATE_PER_PERIOD)}, "
                         f"nhan duoc {funding_mode!r}")

    price_per_R = price / sl_distance

    fee_pct = FEE_PCT_ROUNDTRIP_PROMO if promo_active else FEE_PCT_ROUNDTRIP_STANDARD
    fee_R = fee_pct * price_per_R

    periods_held = hold_days * FUNDING_PERIODS_PER_DAY
    funding_R = periods_held * FUNDING_RATE_PER_PERIOD[funding_mode] * price_per_R

    return {
        "fee_R": fee_R,
        "funding_R": funding_R,
        "spread_slippage_R": SPREAD_SLIPPAGE_R,
        "buffer_R": BUFFER_R,
        "target_net_R": target_net_R,
        "required_gross_R": target_net_R + fee_R + funding_R + SPREAD_SLIPPAGE_R + BUFFER_R,
    }


def gate_check(gross_R_offered, price, sl_distance, hold_days, **kwargs):
    """True neu gross_R thuc te cua lenh (TP_distance/SL_distance, doc tu Tang 3)
    >= required_gross_R — kem breakdown de biet vi sao pass/fail.

    kwargs chuyen thang cho required_gross_R (target_net_R/funding_mode/promo_active).
    Tra ve (bool, dict) — dict la breakdown cua required_gross_R cong them
    'gross_R_offered' va 'margin_R' (du/thieu bao nhieu R so voi nguong)."""
    breakdown = required_gross_R(price, sl_distance, hold_days, **kwargs)
    passed = gross_R_offered >= breakdown["required_gross_R"]
    breakdown["gross_R_offered"] = gross_R_offered
    breakdown["margin_R"] = gross_R_offered - breakdown["required_gross_R"]
    return passed, breakdown


if __name__ == "__main__":
    # Vi du verify tay (prompt trien khai 2026-07-12) — chay: python bingx_cost_gate.py
    print("Vi du verify tay: price=3400, sl_distance=20, hold_days=3, "
          "target_net_R=1.0, funding_mode='conservative'")
    for promo in (True, False):
        b = required_gross_R(3400, 20, 3, target_net_R=1.0,
                             funding_mode="conservative", promo_active=promo)
        print(f"  promo_active={promo}: required_gross_R={b['required_gross_R']:.4f}  "
              f"(fee_R={b['fee_R']:.4f}, funding_R={b['funding_R']:.4f}, "
              f"spread={b['spread_slippage_R']:.2f}, buffer={b['buffer_R']:.2f})")
    for promo in (True, False):
        ok, b = gate_check(2.0, 3400, 20, 3, funding_mode="conservative",
                           promo_active=promo)
        print(f"  gate_check(gross_R_offered=2.0, promo_active={promo}): "
              f"{'PASS' if ok else 'FAIL'}  (margin_R={b['margin_R']:+.4f})")
