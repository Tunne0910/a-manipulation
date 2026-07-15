"""COMBO TEST 3 (2026-07-10) — OTE viet lai KHONG look-ahead (sua loi phuong phap
luan cua test_ict_ob_fvg_ote_v2.py::test_ote(), ban cu phan loai "deep zone" bang
nhin 200 bar TUONG LAI de biet gia co di sau hon khong truoc khi gan nhan cho 1
lan cham OTE — day la look-ahead that) + muc 3b absorption tai dung vung OTE.

SUA LOOK-AHEAD: ban cu quet ca leg roi MOI chon nhan (deep/OTE/mid) dua tren diem
SAU CUNG gia cham duoc — nghia la biet duoc tuong lai truoc khi gan nhan cho qua
khu. Ban nay: tai MOI bar j quet tuan tu (chi dung o[j..j], KHONG dung thong tin
sau j), ghi nhan "cham OTE" ngay LAN DAU retrace_pct roi vao [61.8%, 78.6%) —
khong quan tam sau do gia co di sau hon hay khong. Phan ung (R) van do BANG cach
nhin ve sau (M=5 bar) — day KHONG phai look-ahead vi la buoc do KET QUA sau khi da
chon entry chi bang thong tin qua khu, dung quy uoc backtest chuan cua toan du an.

Dinh nghia REUSE (nguyen van tu test_ict_ob_fvg_ote_v2.py::test_ote() va
test_effort_vs_result_informed_liquidity.py):
  - Swing/leg: swing_utils.find_fractals + logic "alt" loai swing cung loai lien
    tiep (giu cuc tri hon) — y het ban goc.
  - Fibonacci retracement: retrace_pct tinh tu (idx_b, price_b) la diem cuoi leg,
    (idx_a, price_a) la diem dau — y het ban goc.
  - Absorption (muc 3b): body_ratio thap nhat tercile trong quan the volume-spike
    (mean+2std H1 full-sample) — cong thuc y het
    test_effort_vs_result_informed_liquidity.py, ap dung TREN H1 (khung cua chinh
    test OTE nay, KHAC muc 3b goc validate tren M15 — ghi ro trong bao cao, day la
    ap dung cong thuc sang khung khac, khong phai bang chung da validate rieng).

3 nhom so sanh:
  (a) OTE-touch (lan dau cham 61.8-78.6%) + absorption tai DUNG bar do — huong bet
      = huong leg (tiep dien, dung tinh than OTE goc).
  (b) OTE-touch, KHONG absorption tai bar do — cung huong bet.
  (c) absorption xay ra O NGOAI vung OTE (bat ky diem nao khac trong leg, TRUOC
      hoac SAU OTE-touch, hoac ca leg khong bao gio cham OTE) — CUNG huong bet
      (huong leg) de so sanh cong bang voi (a)/(b) — cau hoi: dung THEM "vi tri
      OTE" co gia tri gi hon la chi dung tin hieu 3b bat ky dau trong leg.

Placebo domain-matched: 1 bar ngau nhien trong PHAM VI da quet cua tung leg (cung
huong leg), khong can la OTE-touch/absorption — dai dien "chi can o trong 1 leg
dang hoi ve, khong can vi tri/tin hieu gi dac biet".

Chay: python test_combo_ote_absorption_nolookahead.py
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals
from combo_common import rigor, permutation_diff

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SEED = 42

M_OTE = 5
LEG_SCAN_WINDOW = 200
SPIKE_STD_MULT = 2
OTE_LO, OTE_HI = 0.618, 0.786


def load_h1():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    return df


def build_alt_swings(h, l):
    is_sh, is_sl = find_fractals(h, l)
    swings = sorted(
        [(i, h[i], "H") for i in np.where(is_sh)[0]] + [(i, l[i], "L") for i in np.where(is_sl)[0]],
        key=lambda x: x[0],
    )
    alt = []
    for s in swings:
        if alt and alt[-1][2] == s[2]:
            if (s[2] == "H" and s[1] > alt[-1][1]) or (s[2] == "L" and s[1] < alt[-1][1]):
                alt[-1] = s
        else:
            alt.append(s)
    return alt


def main():
    df = load_h1()
    o, h, l, c, v = (df[col].values for col in ["open", "high", "low", "close", "tick_volume"])
    n = len(df)
    times_all = df["time"].values.astype("int64")
    print(f"H1 data (>={CUTOFF.date()}): {n} bar")

    # --- absorption (muc 3b), tinh TREN H1 (khac khung M15 da validate goc) ---
    rng_bar = h - l
    body = np.abs(c - o)
    body_ratio = np.where(rng_bar > 0, body / rng_bar, np.nan)
    bar_dir = np.sign(c - o)
    vol_mean, vol_std = v.mean(), v.std(ddof=1)
    spike_threshold = vol_mean + SPIKE_STD_MULT * vol_std
    is_spike_pop = (v > spike_threshold) & (bar_dir != 0) & ~np.isnan(body_ratio)
    low_tercile_thr = np.quantile(body_ratio[is_spike_pop], 1 / 3)
    is_absorption_bar = is_spike_pop & (body_ratio < low_tercile_thr)
    print(f"[H1, ap dung lai cong thuc 3b] spike_threshold={spike_threshold:.1f}, "
          f"quan the spike={is_spike_pop.sum()}, nguong hap thu body_ratio<{low_tercile_thr:.3f}, "
          f"so bar hap thu={is_absorption_bar.sum()}\n")

    alt = build_alt_swings(h, l)
    print(f"So swing luan phien (alt): {len(alt)}")

    grp_a, grp_a_t = [], []   # OTE-touch + absorption dung bar
    grp_b, grp_b_t = [], []   # OTE-touch, khong absorption dung bar
    grp_c, grp_c_t = [], []   # absorption ngoai vung OTE, bat ky dau trong leg
    placebo_pts = []          # (leg_direction, random_idx_trong_leg) cho placebo

    rng = np.random.default_rng(SEED)

    n_legs_scanned = 0
    for k in range(1, len(alt)):
        idx_a, price_a, type_a = alt[k - 1]
        idx_b, price_b, type_b = alt[k]
        if type_a == type_b:
            continue
        leg_range = price_b - price_a
        if leg_range == 0:
            continue
        bullish_leg = leg_range > 0
        direction = 1 if bullish_leg else -1
        start = idx_b + 1
        end = min(idx_b + 1 + LEG_SCAN_WINDOW, n - M_OTE - 1)
        if end - start < 3:
            continue
        n_legs_scanned += 1

        touched_ote_idx = None
        scanned_this_leg = []
        for j in range(start, end):
            price_j = c[j]
            retrace_pct = (price_b - price_j) / leg_range if bullish_leg else (price_j - price_b) / (-leg_range)
            in_ote = OTE_LO <= retrace_pct < OTE_HI
            scanned_this_leg.append(j)

            if touched_ote_idx is None and in_ote:
                touched_ote_idx = j

            if is_absorption_bar[j] and not in_ote:
                r = direction * (c[j + M_OTE] - c[j]) / abs(leg_range) if j + M_OTE < n else None
                if r is not None:
                    grp_c.append(r); grp_c_t.append(times_all[j])

            # invalidation: gia di qua diem dau leg (idx_a) truoc khi hoi du -> dung quet
            if (bullish_leg and price_j < price_a) or (not bullish_leg and price_j > price_a):
                break

        if scanned_this_leg:
            rand_j = int(rng.choice(scanned_this_leg))
            if rand_j + M_OTE < n:
                r_pb = direction * (c[rand_j + M_OTE] - c[rand_j]) / abs(leg_range)
                placebo_pts.append(r_pb)

        if touched_ote_idx is not None and touched_ote_idx + M_OTE < n:
            r = direction * (c[touched_ote_idx + M_OTE] - c[touched_ote_idx]) / abs(leg_range)
            if is_absorption_bar[touched_ote_idx]:
                grp_a.append(r); grp_a_t.append(times_all[touched_ote_idx])
            else:
                grp_b.append(r); grp_b_t.append(times_all[touched_ote_idx])

    print(f"So leg thoa dieu kien quet (>=3 bar cua so): {n_legs_scanned}\n")

    print("=" * 90)
    print("KET QUA 3 NHOM (R chuan hoa theo %leg_range, forward = 5 bar TU diem su kien)")
    print("=" * 90)
    rigor("(a) OTE-touch + absorption dung bar (huong=leg)", grp_a, grp_a_t)
    rigor("(b) OTE-touch, KHONG absorption (huong=leg)", grp_b, grp_b_t)
    rigor("(c) absorption NGOAI vung OTE, bat ky dau trong leg (huong=leg)", grp_c, grp_c_t)

    print("\n--- So sanh giua 3 nhom (permutation test) ---")
    permutation_diff("(a) OTE+absorption vs (b) OTE-khong-absorption", grp_a, grp_b, seed=SEED)
    permutation_diff("(a) OTE+absorption vs (c) absorption-ngoai-OTE", grp_a, grp_c, seed=SEED)
    permutation_diff("(b) OTE-khong-absorption vs (c) absorption-ngoai-OTE", grp_b, grp_c, seed=SEED)

    print("\n--- Placebo domain-matched (1 bar ngau nhien trong pham vi da quet cua tung leg, huong=leg) ---")
    rigor("Placebo (1 diem ngau nhien/leg, n~so leg quet duoc)", placebo_pts)
    permutation_diff("(a) OTE+absorption vs placebo (ngau nhien trong leg)", grp_a, placebo_pts, seed=SEED)
    permutation_diff("(c) absorption-ngoai-OTE vs placebo (ngau nhien trong leg)", grp_c, placebo_pts, seed=SEED)

    print("\n=== TOM TAT n ===")
    print(f"(a) OTE-touch+absorption: n={len(grp_a)}")
    print(f"(b) OTE-touch, khong absorption: n={len(grp_b)}")
    print(f"(c) absorption ngoai OTE: n={len(grp_c)}")
    print(f"placebo: n={len(placebo_pts)}")


if __name__ == "__main__":
    main()
