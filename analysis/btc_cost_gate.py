"""analysis/btc_cost_gate.py — them 2026-07-12 (Viec 3, prompt_claude_code_btc_infra_2026-07-12.md;
ke thua cong thuc analysis/bingx_cost_gate.py cho GOLD-USDT tren BingX, doi hang so cho BTC-USDT).

Funding-aware trade gate cho BTC-USDT tren BingX Swap V2 perpetual: tinh minimum gross-R
can thiet de bu fee+funding+spread+buffer theo thoi gian giu du kien — dieu kien loc THEM
sau conviction+risk% (Giai doan 2), KHONG phai tin hieu huong. Y HET vai tro
analysis/bingx_cost_gate.py, chi khac hang so domain BTC (xem tung diem KHAC GOLD ben duoi).

PURE FUNCTIONS — khong goi API/doc file ben trong, nhan so lam tham so, test duoc khong
can mang (dung phong cach bingx_cost_gate.py).

Cong thuc (dong dang bingx_execution_research.md muc 8a, hang so doi cho BTC):
    required_gross_R = target_net_R + fee_R + funding_R + spread_slippage_R + buffer_R
    fee_R     = fee_pct_roundtrip x (price / sl_distance)
    funding_R = periods_held x funding_rate_per_period x (price / sl_distance)
                periods_held = hold_days x 3  (funding moi 8h 1 ky — KHAC GOLD x6/ngay.
                Day la cho DE COPY NHAM NHAT khi mirror tu GOLD — da kiem tra ky, BTC
                fundingIntervalHours=8 [EMPIRICAL API, verify song 2026-07-12 tu
                mcp/btc_market_sampler.py va truc tiep premiumIndex?symbol=BTC-USDT])

Khac GOLD (co chu dich):
  - Fee: CHI 1 kich ban (KHONG co bien PROMO_ACTIVE nhu GOLD) — khuyen mai fee 0% la cua
    nhom TradFi futures BingX (GOLD/SILVER/...), BTC-USDT la crypto perp thuong, KHONG
    duoc huong khuyen mai nay [PROJECT, xem system_architecture_multi_asset_plan.md muc 6:
    "khuyen mai 0% la cua nhom TradFi, BTC gan nhu chac KHONG duoc huong [CHUA XAC NHAN]"].
    O day CHOT: khong dua bien promo vao ham, chi tinh taker 0.05%/chieu = 0.10% round-trip
    — tranh rui ro lac quan gia neu lo dua promo=True mac dinh cho asset khong duoc huong.
  - Funding: hang so THAT lay tu 1.000 ky funding that qua GET fundingRate?symbol=BTC-USDT
    (khong phai uoc luong nhu vi du dau tien cua GOLD) — xem bang [EMPIRICAL API] duoi day.
    periods_held = hold_days x 3 (8h/ky), KHAC han GOLD x6 (4h/ky).
  - spread_slippage_R: van la PLACEHOLDER 0.05R [CHUA XAC NHAN] y het GOLD luc moi trien
    khai — PHAI thay bang percentile that tu data/btc_market_samples.csv (Viec 1) mot khi
    co >=3-5 ngay du lieu (cung co che GOLD, bingx_execution_research.md muc 8c).
  - buffer_R = 0.2R, target_net_R = 1.0R: GIU NGUYEN nhu GOLD (chua co ly do doi rieng cho
    BTC — theo dung yeu cau prompt trien khai).

Hang so funding [EMPIRICAL API, tu gọi that GET /openApi/swap/v2/quote/fundingRate?
symbol=BTC-USDT&limit=1000 tu may nay 2026-07-12 — 1.000 ky lien tiep, khoang phu
2025-08-13 08:00 UTC -> 2026-07-12 08:00 UTC, DA XAC NHAN dung 8h giua MOI cap ky lien
tiep (khong co gap/bat thuong)]:
    n = 1000
    mean         = +0.004462%/ky (4.46248e-05)
    median       = +0.006150%/ky (6.15e-05)   -> dung cho funding_mode='expected'
    P05          = -0.008300%/ky (-8.3e-05)
    P95          = +0.010000%/ky (1.0e-04)    -> dung cho funding_mode='conservative' (mac dinh)
    min          = -0.045500%/ky (-4.55e-04)
    max          = +0.010000%/ky (1.0e-04)    -> trung P95 (nhieu ky cham tran/cap funding rate
                   cua san — quan sat, khong phai loi tinh)
    % ky duong   = 80.6%

    LUU Y: P95=max=0.0001 trung KHOP voi so gia dinh trong vi du tinh tay cua prompt trien
    khai (funding conservative = 0.0001/ky) — thuan loi de kiem cong thuc bang chinh so that,
    khong can chinh vi du.

Doi chieu cheo voi analysis/bingx_cost_gate.py: cung 1 cong thuc required_gross_R, chi khac
(a) khong co nhanh promo, (b) FUNDING_PERIODS_PER_DAY=3 thay vi 6, (c) hang so funding rieng
tu du lieu that BTC (khac GOLD).
"""

# Fee taker 0.05%/chieu x 2 chieu = 0.10% round-trip [EMPIRICAL API, contract metadata
# BTC-USDT: takerFeeRate=0.0005, verify song 2026-07-12] — KHONG co kich ban promo cho BTC.
FEE_PCT_ROUNDTRIP = 0.0010

FUNDING_PERIODS_PER_DAY = 3  # moi 8h 1 ky [EMPIRICAL API, fundingIntervalHours=8] — KHAC GOLD (6)
FUNDING_RATE_PER_PERIOD = {
    "expected": 6.15e-05,      # median that (n=1000) [EMPIRICAL API, 2026-07-12]
    "conservative": 1.0e-04,   # P95 that (n=1000) [EMPIRICAL API, 2026-07-12]
}

SPREAD_SLIPPAGE_R = 0.05  # PLACEHOLDER [CHUA XAC NHAN] — xem docstring dau file
BUFFER_R = 0.2


def required_gross_R(price, sl_distance, hold_days, target_net_R=1.0,
                     funding_mode="conservative") -> dict:
    """Minimum gross-R (TP_distance/SL_distance) can thiet de lenh con lai
    >= target_net_R SAU khi tru toan bo chi phi thuc thi BingX BTC-USDT.

    Tham so:
        price          — gia hien tai (USD), dung quy doi chi phi %-notional sang R
        sl_distance    — khoang cach SL ($) cua chinh lenh do (1R)
        hold_days      — so ngay giu du kien (funding tang theo so ky x hold_days x 3)
        target_net_R   — R rong toi thieu chap nhan duoc sau chi phi (mac dinh 1.0R)
        funding_mode   — 'conservative' (P95 that, mac dinh) hoac 'expected' (median that)

    KHONG co tham so promo_active (khac bingx_cost_gate.py GOLD) — BTC khong duoc huong
    khuyen mai fee TradFi, chi 1 kich ban fee chuan.

    Tra ve dict breakdown DAY DU:
        {fee_R, funding_R, spread_slippage_R, buffer_R, target_net_R, required_gross_R}
    """
    if sl_distance <= 0:
        raise ValueError(f"sl_distance phai > 0, nhan duoc {sl_distance}")
    if funding_mode not in FUNDING_RATE_PER_PERIOD:
        raise ValueError(f"funding_mode phai la mot trong {sorted(FUNDING_RATE_PER_PERIOD)}, "
                         f"nhan duoc {funding_mode!r}")

    price_per_R = price / sl_distance

    fee_R = FEE_PCT_ROUNDTRIP * price_per_R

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

    kwargs chuyen thang cho required_gross_R (target_net_R/funding_mode).
    Tra ve (bool, dict) — dict la breakdown cua required_gross_R cong them
    'gross_R_offered' va 'margin_R' (du/thieu bao nhieu R so voi nguong)."""
    breakdown = required_gross_R(price, sl_distance, hold_days, **kwargs)
    passed = gross_R_offered >= breakdown["required_gross_R"]
    breakdown["gross_R_offered"] = gross_R_offered
    breakdown["margin_R"] = gross_R_offered - breakdown["required_gross_R"]
    return passed, breakdown


if __name__ == "__main__":
    # Vi du verify tay (prompt trien khai 2026-07-12, Viec 3) — chay: python btc_cost_gate.py
    # price=67000, sl_distance=670 (ratio=100), hold_days=3 -> 9 ky; funding conservative
    # (P95 that=0.0001/ky, TRUNG so gia dinh trong prompt) -> fee_R=0.10, funding_R=0.09
    # -> required_gross_R = 1.0+0.10+0.05+0.09+0.2 = 1.44R (ky vong)
    print("Vi du verify tay: price=67000, sl_distance=670, hold_days=3, "
          "target_net_R=1.0, funding_mode='conservative'")
    b = required_gross_R(67000, 670, 3, target_net_R=1.0, funding_mode="conservative")
    print(f"  required_gross_R={b['required_gross_R']:.4f}  (fee_R={b['fee_R']:.4f}, "
          f"funding_R={b['funding_R']:.4f}, spread={b['spread_slippage_R']:.2f}, "
          f"buffer={b['buffer_R']:.2f})")
    expected = 1.44
    assert abs(b["required_gross_R"] - expected) < 1e-9, (
        f"LOI: required_gross_R={b['required_gross_R']} khong khop 1.44R ky vong")
    print(f"  KHOP dung {expected}R ky vong.")

    for gross_offered in (2.0, 1.2):
        ok, bd = gate_check(gross_offered, 67000, 670, 3, funding_mode="conservative")
        print(f"  gate_check(gross_R_offered={gross_offered}): "
              f"{'PASS' if ok else 'FAIL'}  (margin_R={bd['margin_R']:+.4f})")
