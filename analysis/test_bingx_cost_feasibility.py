"""analysis/test_bingx_cost_feasibility.py

KHONG test edge/huong. CHI kiem tra tinh kha thi + chi phi thuc thi tren BingX
GOLD-USDT futures (min order 0.001 contract, 1 contract = 1oz vang) so voi
Exness Standard XAUUSD (min lot 0.01, ty le 1:1 da verify — 1 lot 0.01 di chuyen
$1 gia = $1 lai/lo that, xem phase2_conviction_risk_sizing.md muc 1) — tren
DIEN RONG dung SL cau truc that (swing-based, khong look-ahead), khong phai
vai case tay nhu no_trade_log.csv.

UOC TINH CAN DUOI cho funding BingX: dung base_rate 0.01%/ky (8h/lan, 3 ky/ngay),
CHUA gom phan premium bien dong thuc te vi chua co du lieu funding rate that —
xem bingx_execution_research.md muc 5 va 7 (diem con thieu).

Tai su dung nguyen van (khong dinh nghia lai): swing_utils.find_fractals(),
swing_utils.broken_at() — dung y het logic _liquidity_pool() trong
mcp/ict_evidence_snapshot.py (swing GAN NHAT CHUA bi pha), combo_common.rigor()
de in mean/outlier-trimmed/split-half cho de doc.

Toi uu hoa hieu suat (khong doi ket qua): thay vi goi lai find_fractals()/
broken_at() tren du lieu cat rieng cho tung bar dang xet (O(n) moi lan, qua
cham voi n~100k), ham find_fractals() duoc goi 1 LAN DUY NHAT tren toan bo mang
(hop le vi 1 bar co phai fractal hay khong CHI phu thuoc 2 bar truoc + 2 bar sau
no, khong phu thuoc "hien tai" dang o dau), va broken_at() duoc goi 1 lan cho
MOI swing tren toan bo mang close de lay break_idx that (thoi diem swing do bi
pha trong LICH SU THAT). Sau do, "swing GAN NHAT CHUA bi pha tinh den bar t" chi
can kiem tra break_idx > t — tuong duong toan hoc voi goi broken_at() tren du
lieu da cat den bar t (vi day la 1 su that lich su co dinh, chi hoi "da xay ra
truoc thoi diem t hay chua"), nen KHONG ro ri thong tin tuong lai vao quyet dinh
tai bar t.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from swing_utils import find_fractals, broken_at
from combo_common import rigor

CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "xauusd_m15.csv")

SAMPLE_EVERY = 20  # 1/20 bar theo yeu cau giam compute — n cuoi in ra ben duoi
BACKWARD_SCAN_CAP = 5000  # gioi han tim nguoc toi da (bar) cho 1 truy van swing

TARGET_RISKS = [2, 4, 6, 15]
MUC_LABEL = {2: "Muc 1 - Tham do ($2)", 4: "Muc 2 - Da khung ($4)",
             6: "Muc 3 - Full confluence ($6)", 15: "Ngan sach thu nghiem ($15)"}

EXNESS_MIN_LOT = 0.01
EXNESS_COST_PER_MIN_LOT = 0.24  # $ tai 0.01 lot, da verify (spread 240 diem)

BINGX_MIN_CONTRACT = 0.001
BINGX_FEE_SCENARIOS = {"fee=0% (khuyen mai den 2026-07-31)": 0.0,
                        "fee=0.003% (TradFi base sau khuyen mai)": 0.00003}
BINGX_FUNDING_RATE_PER_PERIOD = 0.0001  # 0.01%/ky — UOC TINH CAN DUOI, xem docstring
BINGX_PERIODS_PER_DAY = 3  # funding 8h/lan
FUNDING_HOLD_DAYS = [1, 3, 5, 10]


def load_m15():
    df = pd.read_csv(DATA_PATH)
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    return df


def precompute_break_idx(is_swing, level_arr, close, direction):
    """Goi broken_at() nguyen van 1 lan cho moi swing, tren TOAN BO mang close
    that (khong phai du lieu cat) — chi de lay su that lich su "bi pha luc nao",
    dung de so sanh > t sau nay (xem docstring dau file)."""
    n = len(close)
    break_idx = np.full(n, n, dtype=np.int64)
    for i in np.where(is_swing)[0]:
        break_idx[i] = broken_at(i, level_arr[i], direction, close)
    return break_idx


def nearest_unbroken(t, is_swing, break_idx, cap=BACKWARD_SCAN_CAP):
    """Swing GAN NHAT (idx lon nhat) voi i <= t-2 (da confirm — dung dieu kien
    y het find_fractals: window i-2..i+2 phai ton tai) VA chua bi pha tinh den
    bar t (break_idx[i] > t). Y HET dinh nghia _liquidity_pool()."""
    lo = max(0, t - 2 - cap)
    for i in range(t - 2, lo - 1, -1):
        if is_swing[i] and break_idx[i] > t:
            return i
    return None


def build_samples(df):
    h = df["high"].astype(float).values
    l = df["low"].astype(float).values
    c = df["close"].astype(float).values
    n = len(df)

    is_sh, is_sl = find_fractals(h, l)
    break_idx_h = precompute_break_idx(is_sh, h, c, "high")
    break_idx_l = precompute_break_idx(is_sl, l, c, "low")

    sample_t = np.arange(2, n, SAMPLE_EVERY)
    rows = []
    n_no_swing = 0
    for t in sample_t:
        i_high = nearest_unbroken(t, is_sh, break_idx_h)
        i_low = nearest_unbroken(t, is_sl, break_idx_l)
        if i_high is None or i_low is None:
            n_no_swing += 1
            continue
        price_now = c[t]
        sl_short = abs(price_now - h[i_high])
        sl_long = abs(price_now - l[i_low])
        if sl_short <= 0 or sl_long <= 0:
            n_no_swing += 1
            continue
        rows.append({"t": t, "side": "SHORT", "sl_distance": sl_short, "price": price_now})
        rows.append({"t": t, "side": "LONG", "sl_distance": sl_long, "price": price_now})

    print(f"So bar M15 sau loc >= {CUTOFF.date()}: {n}")
    print(f"Sample rate dung: 1/{SAMPLE_EVERY} bar -> {len(sample_t)} bar ung vien")
    print(f"So bar bi bo qua (khong tim du ca 2 swing trong cap {BACKWARD_SCAN_CAP} bar "
          f"nguoc, hoac SL_distance=0): {n_no_swing}")
    samples = pd.DataFrame(rows)
    n_short = (samples["side"] == "SHORT").sum()
    n_long = (samples["side"] == "LONG").sum()
    print(f"So mau cuoi cung dung (SHORT+LONG): {len(samples)}  (SHORT={n_short}, LONG={n_long})")
    return samples


def exness_calc(sl_distance, target_risk):
    lots_can_dat = EXNESS_MIN_LOT * (target_risk / sl_distance)
    feasible = lots_can_dat >= EXNESS_MIN_LOT  # tuc SL_distance <= target_risk
    lots_thuc_te = np.where(feasible, np.floor(lots_can_dat / EXNESS_MIN_LOT) * EXNESS_MIN_LOT, np.nan)
    risk_thuc_te = (lots_thuc_te / EXNESS_MIN_LOT) * sl_distance
    cost = EXNESS_COST_PER_MIN_LOT * (lots_thuc_te / EXNESS_MIN_LOT)
    cost_pct = cost / risk_thuc_te
    return feasible, cost_pct


def bingx_calc(sl_distance, price, target_risk, fee_rate, hold_days):
    contracts_needed = target_risk / sl_distance
    feasible = contracts_needed >= BINGX_MIN_CONTRACT
    notional = contracts_needed * price
    fee_cost = fee_rate * notional * 2  # taker ca vao + ra, xau nhat
    periods = BINGX_PERIODS_PER_DAY * hold_days
    funding_cost = BINGX_FUNDING_RATE_PER_PERIOD * periods * notional
    cost_pct = (fee_cost + funding_cost) / target_risk
    return feasible, cost_pct, notional


def main():
    df = load_m15()
    samples = build_samples(df)
    sl = samples["sl_distance"].values
    price = samples["price"].values

    print("\n" + "=" * 78)
    print("BANG 2 - % mau BI CHAN tren Exness vs % mau feasible tren BingX")
    print("=" * 78)
    for tr in TARGET_RISKS:
        ex_feasible, _ = exness_calc(sl, tr)
        bx_feasible, _, _ = bingx_calc(sl, price, tr, 0.0, 1)
        pct_blocked_ex = (~ex_feasible).mean() * 100
        pct_feasible_bx = bx_feasible.mean() * 100
        print(f"{MUC_LABEL[tr]:38s} | Exness BI CHAN: {pct_blocked_ex:5.1f}%  |  "
              f"BingX feasible: {pct_feasible_bx:5.1f}%")

    print("\n" + "=" * 78)
    print("BANG 3 - cost_pct_cua_risk (chi phi / risk muc tieu) - BANG CHI PHI,")
    print("KHONG PHAI bang R-multiple loi nhuan")
    print("=" * 78)
    exness_cost_by_tr = {}
    for tr in TARGET_RISKS:
        ex_feasible, ex_cost_pct = exness_calc(sl, tr)
        arr = ex_cost_pct[ex_feasible]
        exness_cost_by_tr[tr] = (ex_feasible, ex_cost_pct)
        print(f"\n--- {MUC_LABEL[tr]} ---")
        r = rigor(f"  Exness (n feasible={ex_feasible.sum()})", arr)
        if len(arr):
            print(f"    median cost_pct = {np.median(arr):.4f}")
        for fee_label, fee_rate in BINGX_FEE_SCENARIOS.items():
            for days in FUNDING_HOLD_DAYS:
                bx_feasible, bx_cost_pct, _ = bingx_calc(sl, price, tr, fee_rate, days)
                arrb = bx_cost_pct[bx_feasible]
                rigor(f"  BingX {fee_label}, giu {days} ngay", arrb)
                if len(arrb):
                    print(f"    median cost_pct = {np.median(arrb):.4f}")

    print("\n" + "=" * 78)
    print("BANG 4 - trong nhom Exness CHAN, BingX lam feasible duoc bao nhieu %")
    print("(day la con so quan trong nhat)")
    print("=" * 78)
    blocked_bingx_feasible_pairs = []  # (index_in_samples, target_risk) cho Bang 5
    for tr in TARGET_RISKS:
        ex_feasible, _ = exness_calc(sl, tr)
        bx_feasible, _, _ = bingx_calc(sl, price, tr, 0.0, 1)
        blocked_mask = ~ex_feasible
        n_blocked = blocked_mask.sum()
        n_blocked_bx_feasible = (blocked_mask & bx_feasible).sum()
        pct = (n_blocked_bx_feasible / n_blocked * 100) if n_blocked else float("nan")
        print(f"{MUC_LABEL[tr]:38s} | n Exness-chan={n_blocked:6d}  | "
              f"BingX feasible trong so do={n_blocked_bx_feasible:6d} ({pct:5.1f}%)")
        idxs = np.where(blocked_mask & bx_feasible)[0]
        for idx in idxs:
            blocked_bingx_feasible_pairs.append((idx, tr))

    print("\n" + "=" * 78)
    print("BANG 5 - 5-10 vi du cu the (seed=42) tu nhom 'Exness chan nhung BingX")
    print("feasible', de doi chieu bang tay")
    print("=" * 78)
    rng = np.random.default_rng(42)
    if blocked_bingx_feasible_pairs:
        n_pick = min(10, max(5, min(10, len(blocked_bingx_feasible_pairs))))
        n_pick = min(n_pick, len(blocked_bingx_feasible_pairs))
        chosen = rng.choice(len(blocked_bingx_feasible_pairs), size=n_pick, replace=False)
        for c_i in chosen:
            idx, tr = blocked_bingx_feasible_pairs[c_i]
            row = samples.iloc[idx]
            t_bar = int(row["t"])
            time_str = df["time"].iloc[t_bar].isoformat()
            contracts_needed = tr / row["sl_distance"]
            notional = contracts_needed * row["price"]
            lots_can_dat = EXNESS_MIN_LOT * (tr / row["sl_distance"])
            print(f"  time={time_str}  side={row['side']}  target_risk=${tr}  "
                  f"price={row['price']:.3f}  SL_distance=${row['sl_distance']:.3f}")
            print(f"    Exness: lots_can_dat={lots_can_dat:.5f} (< 0.01 -> BI CHAN)")
            print(f"    BingX : contracts_needed={contracts_needed:.5f}  notional=${notional:.2f}")
    else:
        print("  (khong co mau nao trong nhom nay)")


if __name__ == "__main__":
    main()
