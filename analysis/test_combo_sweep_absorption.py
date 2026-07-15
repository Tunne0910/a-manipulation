"""COMBO TEST 1 (2026-07-10) — Sweep (VI TRI, tu E1/G1) + muc 3b absorption (CO
THAT KHONG, tu test_effort_vs_result_informed_liquidity.py). Cau hoi cua Mduc: 2
manh Reject/Confirmed rieng le co gia tri gi khi dung CANH NHAU khong (khong phai
Constraint #6 — 2 manh co VAI TRO khac nhau that: sweep tra loi O DAU, 3b tra loi
CO THAT KHONG).

Dinh nghia REUSE nguyen van, khong sua:
  - Swing/fractal + broken_at: swing_utils.py (dung boi E1/G1/G2/OB/FVG/OTE).
  - Sweep confirm: giong het process_swings() trong
    test_ict_combined_sequence_strategy_v2.py (BREAK_MIN_PCT=0.0005, cua dong lai
    trong bar cham hoac bar ke tiep, window tim 500 bar).
  - Absorption (muc 3b): body_ratio = |c-o|/(h-l), volume-spike = tick_volume >
    mean+2*std (full-sample), nguong "hap thu" = tercile THAP NHAT cua body_ratio
    trong quan the volume-spike — dung nguyen cong thuc
    test_effort_vs_result_informed_liquidity.py, KHONG doi.

Du lieu: data/xauusd_m15.csv (~100k bar, 2022-2026) — cung khung muc 3b da validate
(FORWARD_BARS=4 = 1 gio, giu nguyen).

3 nhom so sanh (dung yeu cau cua Mduc):
  (a) sweep CO absorption di kem tai dung bar sweep — huong bet = huong sweep-ham-y
      (structural, tu ICT: quet high -> ky vong dao chieu xuong, va nguoc lai).
  (b) sweep KHONG co absorption — cung huong bet nhu (a), khac o cho khong co
      chu ky hap thu tai bar sweep.
  (c) absorption XAY RA O NOI KHONG PHAI sweep (baseline muc 3b thuong, dung dung
      dan xuat tu formula goc) — huong bet = dao chieu cua CHINH bar do (bar_dir
      nguoc lai), dung dung thiet ke goc cua 3b (khong co "huong sweep" o day).

Placebo domain-matched: bar M15 ngau nhien (khong phai sweep/absorption that),
huong gan ngau nhien theo ty le +1/-1 cua nhom (a), R tinh giong het cach do R
that (chuan hoa ATR14, cung forward window).

Chay: python test_combo_sweep_absorption.py
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at
from combo_common import atr14, rigor, permutation_diff

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SEED = 42

BREAK_MIN_PCT = 0.0005
SWEEP_SEARCH_WINDOW = 500
FORWARD_BARS = 4          # 1 gio tren M15, giong het test_effort_vs_result_informed_liquidity.py
SPIKE_STD_MULT = 2


def load_m15():
    df = pd.read_csv(DATA_DIR / "xauusd_m15.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    return df.reset_index(drop=True)


def find_sweep_events(h, l, c, is_sh, is_sl, sh_idx, sl_idx, sh_price, sl_price, sh_broken, sl_broken, n):
    """Y het logic process_swings() cua test_ict_combined_sequence_strategy_v2.py,
    RUT GON: chi can (sweep_conf_idx, direction), khong can displacement/OB/TP o day."""
    events = {}  # idx -> direction (dedupe theo bar, giu su kien dau tien gap tai bar do)

    def scan(swing_idx, swing_price, broken, kind):
        for s_idx, s_price, s_broken in zip(swing_idx, swing_price, broken):
            search_end = min(s_idx + 1 + SWEEP_SEARCH_WINDOW, n)
            for j in range(s_idx + 1, search_end):
                if j + 1 >= n:
                    break
                if kind == "high":
                    broke = h[j] >= s_price * (1 + BREAK_MIN_PCT)
                else:
                    broke = l[j] <= s_price * (1 - BREAK_MIN_PCT)
                if not broke:
                    continue
                if kind == "high":
                    back_same, back_next = c[j] < s_price, c[j + 1] < s_price
                else:
                    back_same, back_next = c[j] > s_price, c[j + 1] > s_price
                sweep_conf = j if back_same else (j + 1 if back_next else None)
                if sweep_conf is None:
                    continue
                direction = -1 if kind == "high" else 1
                if sweep_conf not in events:
                    events[sweep_conf] = direction
                break

    scan(sh_idx, sh_price, sh_broken, "high")
    scan(sl_idx, sl_price, sl_broken, "low")
    return events


def main():
    m15 = load_m15()
    o, h, l, c, v = (m15[col].values for col in ["open", "high", "low", "close", "tick_volume"])
    n = len(m15)
    times_all = m15["time"].values.astype("int64")
    print(f"M15 data: {n} bar, {m15['time'].iloc[0]} -> {m15['time'].iloc[-1]}")

    atr = atr14(o, h, l, c)

    # --- mo ta absorption (muc 3b), dung nguyen cong thuc goc ---
    rng_bar = h - l
    body = np.abs(c - o)
    body_ratio = np.where(rng_bar > 0, body / rng_bar, np.nan)
    bar_dir = np.sign(c - o)
    vol_mean, vol_std = v.mean(), v.std(ddof=1)
    spike_threshold = vol_mean + SPIKE_STD_MULT * vol_std
    print(f"Volume spike threshold (mean+2std, full M15 sample): {spike_threshold:.1f}")

    is_spike_pop = (v > spike_threshold) & (bar_dir != 0) & ~np.isnan(body_ratio)
    body_ratio_pop = body_ratio[is_spike_pop]
    low_tercile_thr = np.quantile(body_ratio_pop, 1 / 3)
    print(f"So bar 'quan the 3b' (volume-spike + bar_dir!=0): {is_spike_pop.sum()}, "
          f"nguong tercile THAP (hap thu): body_ratio < {low_tercile_thr:.3f}\n")

    is_absorption_bar = is_spike_pop & (body_ratio < low_tercile_thr)

    # --- sweep events ---
    is_sh, is_sl = find_fractals(h, l)
    sh_idx, sl_idx = np.where(is_sh)[0], np.where(is_sl)[0]
    sh_price, sl_price = h[sh_idx], l[sl_idx]
    sh_broken = np.array([broken_at(i, p, "high", c) for i, p in zip(sh_idx, sh_price)])
    sl_broken = np.array([broken_at(i, p, "low", c) for i, p in zip(sl_idx, sl_price)])

    sweep_events = find_sweep_events(h, l, c, is_sh, is_sl, sh_idx, sl_idx, sh_price, sl_price,
                                      sh_broken, sl_broken, n)
    print(f"So su kien sweep xac nhan (M15, dedupe theo bar): {len(sweep_events)}\n")

    def compute_r_sweep(idx, direction):
        if idx + FORWARD_BARS >= n or np.isnan(atr[idx]) or atr[idx] <= 0:
            return None
        return direction * (c[idx + FORWARD_BARS] - c[idx]) / atr[idx]

    def compute_r_3b(idx):
        if idx + FORWARD_BARS >= n or np.isnan(atr[idx]) or atr[idx] <= 0:
            return None
        return -bar_dir[idx] * (c[idx + FORWARD_BARS] - c[idx]) / atr[idx]

    grp_a_R, grp_a_t, grp_a_dir = [], [], []  # sweep + absorption
    grp_b_R, grp_b_t = [], []                  # sweep, khong absorption
    for idx, direction in sweep_events.items():
        r = compute_r_sweep(idx, direction)
        if r is None:
            continue
        if is_absorption_bar[idx]:
            grp_a_R.append(r); grp_a_t.append(times_all[idx]); grp_a_dir.append(direction)
        else:
            grp_b_R.append(r); grp_b_t.append(times_all[idx])

    sweep_idx_set = set(sweep_events.keys())
    grp_c_R, grp_c_t = [], []  # absorption o noi KHONG phai sweep (baseline 3b thuong)
    for idx in np.where(is_absorption_bar)[0]:
        if idx in sweep_idx_set:
            continue
        r = compute_r_3b(int(idx))
        if r is not None:
            grp_c_R.append(r); grp_c_t.append(times_all[idx])

    print("=" * 90)
    print("KET QUA 3 NHOM")
    print("=" * 90)
    res_a = rigor("(a) sweep + absorption (huong = sweep-ham-y)", grp_a_R, grp_a_t)
    res_b = rigor("(b) sweep, KHONG absorption (huong = sweep-ham-y)", grp_b_R, grp_b_t)
    res_c = rigor("(c) absorption NGOAI sweep (baseline 3b, huong = dao chieu bar)", grp_c_R, grp_c_t)

    print("\n--- So sanh giua 3 nhom (permutation test) ---")
    permutation_diff("(a) sweep+absorption vs (b) sweep khong absorption", grp_a_R, grp_b_R, seed=SEED)
    permutation_diff("(a) sweep+absorption vs (c) absorption-ngoai-sweep", grp_a_R, grp_c_R, seed=SEED)
    permutation_diff("(b) sweep-khong-absorption vs (c) absorption-ngoai-sweep", grp_b_R, grp_c_R, seed=SEED)

    # --- placebo domain-matched: bar M15 ngau nhien, huong ngau nhien theo ty le nhom (a) ---
    print("\n--- Placebo domain-matched (bar ngau nhien, huong ngau nhien) ---")
    rng = np.random.default_rng(SEED)
    excluded = sweep_idx_set | set(np.where(is_absorption_bar)[0].tolist())
    pool = np.array([j for j in range(20, n - FORWARD_BARS - 1) if j not in excluded])
    frac_pos_dir = float(np.mean(np.array(grp_a_dir) > 0)) if grp_a_dir else 0.5

    def gen_placebo(n_needed, dir_prob_pos):
        chosen = rng.choice(pool, size=min(n_needed, len(pool)), replace=False)
        dirs = rng.choice([1, -1], size=len(chosen), p=[dir_prob_pos, 1 - dir_prob_pos])
        out = []
        for idx, d in zip(chosen, dirs):
            r = compute_r_sweep(int(idx), int(d))
            if r is not None:
                out.append(r)
        return out

    placebo_a = gen_placebo(len(grp_a_R), frac_pos_dir)
    placebo_c = gen_placebo(len(grp_c_R), 0.5)
    rigor("Placebo (n khop nhom a)", placebo_a)
    rigor("Placebo (n khop nhom c)", placebo_c)
    permutation_diff("(a) sweep+absorption vs placebo domain-matched", grp_a_R, placebo_a, seed=SEED)
    permutation_diff("(c) absorption-ngoai-sweep vs placebo domain-matched", grp_c_R, placebo_c, seed=SEED)

    print("\n=== TOM TAT n ===")
    print(f"(a) sweep+absorption: n={len(grp_a_R)}")
    print(f"(b) sweep khong absorption: n={len(grp_b_R)}")
    print(f"(c) absorption ngoai sweep: n={len(grp_c_R)}")


if __name__ == "__main__":
    main()
