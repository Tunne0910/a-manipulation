"""COMBO TEST 2 (2026-07-10) — Order Block (VI TRI, tu test_ict_ob_fvg_ote_v2.py) +
E3 volume spike / session overlap London-NY (THOI DIEM/CO CHE, da Confirmed A1/A3/E3).
Cau hoi: OB (Reject rieng le, p=0,712 o test truoc) co gia tri gi khi trung dung
luc co trigger THAT (volume spike hoac overlap) khong, hay van vo dung du co trigger?

Dinh nghia REUSE nguyen van, khong sua:
  - Order Block: y het test_order_block() trong test_ict_ob_fvg_ote_v2.py
    (IMPULSE_K=3, IMPULSE_ATR_MULT=1.5, OB_LOOKBACK=5, RETEST_WINDOW=500).
  - E3 volume spike: tick_volume > mean+2*std FULL-SAMPLE H1 — y het
    test_group_e3.py.
  - Session overlap (A1/A3): hour GMT trong [12,13,14,15] — y het
    test_group_a_filtered.py.

Du lieu: data/xauusd_h1.csv, loc >=2017-02-27 (dong bo E1/G1/G2/OB/FVG/OTE).

3 nhom so sanh:
  (i)   OB retest + CO trigger that (spike HOAC overlap) tai dung bar retest.
  (ii)  OB retest + KHONG co trigger.
  (iii) Placebo domain-matched — 2 ban rieng: placebo cung ty le trigger nhu (i)
        (bar ngau nhien NHUNG cung co trigger that) va placebo khong-trigger nhu
        (ii) (bar ngau nhien KHONG co trigger) — "cung phan phoi regime" theo
        dung nghia trigger-presence, khong phai OB that.

Chay: python test_combo_ob_trigger.py
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from combo_common import atr14, rigor, permutation_diff

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SEED = 42

IMPULSE_K = 3
IMPULSE_ATR_MULT = 1.5
OB_LOOKBACK = 5
RETEST_WINDOW = 500
M_REACTION = 3
SPIKE_STD_MULT = 2
OVERLAP_HOURS = {12, 13, 14, 15}


def load_h1():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    return df


def find_ob_events(o, h, l, c, atr, n):
    """Y het test_order_block() cua test_ict_ob_fvg_ote_v2.py — chi tra ve
    (retest_idx, direction) thay vi tinh R ngay (de gan trigger o day)."""
    events = []
    for i in range(15, n - IMPULSE_K - RETEST_WINDOW - M_REACTION - 1):
        if np.isnan(atr[i]) or atr[i] <= 0:
            continue
        net_move = c[i + IMPULSE_K] - c[i]
        if abs(net_move) < IMPULSE_ATR_MULT * atr[i]:
            continue
        direction = 1 if net_move > 0 else -1
        ob_idx = None
        for b in range(i, max(i - OB_LOOKBACK, -1), -1):
            bar_color = 1 if c[b] > o[b] else (-1 if c[b] < o[b] else 0)
            if bar_color == -direction:
                ob_idx = b
                break
        if ob_idx is None:
            continue
        ob_hi, ob_lo = h[ob_idx], l[ob_idx]
        retest_idx = None
        for j in range(i + IMPULSE_K + 1, min(i + IMPULSE_K + 1 + RETEST_WINDOW, n - M_REACTION - 1)):
            if l[j] <= ob_hi and h[j] >= ob_lo:
                retest_idx = j
                break
        if retest_idx is None:
            continue
        events.append((retest_idx, direction))
    return events


def main():
    df = load_h1()
    o, h, l, c, v = (df[col].values for col in ["open", "high", "low", "close", "tick_volume"])
    n = len(df)
    times_all = df["time"].values.astype("int64")
    hours = df["time"].dt.hour.values
    atr = atr14(o, h, l, c)
    print(f"H1 data (>={CUTOFF.date()}): {n} bar")

    vol_mean, vol_std = v.mean(), v.std(ddof=1)
    spike_threshold = vol_mean + SPIKE_STD_MULT * vol_std
    is_spike = v > spike_threshold
    is_overlap = np.isin(hours, list(OVERLAP_HOURS))
    has_trigger = is_spike | is_overlap
    print(f"E3 spike threshold (mean+2std H1 full-sample): {spike_threshold:.1f}  "
          f"({is_spike.sum()} bar spike, {is_spike.mean()*100:.2f}%)")
    print(f"Session overlap [12-15h GMT]: {is_overlap.sum()} bar ({is_overlap.mean()*100:.2f}%)")
    print(f"Co it nhat 1 trigger (spike HOAC overlap): {has_trigger.sum()} bar "
          f"({has_trigger.mean()*100:.2f}%)\n")

    events = find_ob_events(o, h, l, c, atr, n)
    print(f"So su kien OB (impulsive+retest, truoc loc trigger): n={len(events)}")

    def compute_r(idx, direction):
        if idx + M_REACTION >= n or np.isnan(atr[idx]) or atr[idx] <= 0:
            return None
        return direction * (c[idx + M_REACTION] - c[idx]) / atr[idx]

    grp_i_R, grp_i_t, grp_i_dir = [], [], []      # OB + trigger
    grp_ii_R, grp_ii_t, grp_ii_dir = [], [], []   # OB, khong trigger
    grp_spike_only_R, grp_overlap_only_R = [], []
    used_idx = set()
    for idx, direction in events:
        r = compute_r(idx, direction)
        if r is None:
            continue
        used_idx.add(idx)
        if has_trigger[idx]:
            grp_i_R.append(r); grp_i_t.append(times_all[idx]); grp_i_dir.append(direction)
            if is_spike[idx]:
                grp_spike_only_R.append(r)
            if is_overlap[idx]:
                grp_overlap_only_R.append(r)
        else:
            grp_ii_R.append(r); grp_ii_t.append(times_all[idx]); grp_ii_dir.append(direction)

    print("\n" + "=" * 90)
    print("KET QUA")
    print("=" * 90)
    rigor("(i) OB + CO trigger that (spike hoac overlap)", grp_i_R, grp_i_t)
    rigor("     -- subset co E3 spike (co the trung overlap)", grp_spike_only_R)
    rigor("     -- subset co session overlap (co the trung spike)", grp_overlap_only_R)
    rigor("(ii) OB, KHONG trigger", grp_ii_R, grp_ii_t)

    print("\n--- So sanh (i) vs (ii) ---")
    permutation_diff("(i) OB+trigger vs (ii) OB-khong-trigger", grp_i_R, grp_ii_R, seed=SEED)

    print("\n--- Placebo domain-matched (bar ngau nhien CUNG trang thai trigger, huong ngau nhien) ---")
    rng = np.random.default_rng(SEED)
    trigger_pool = np.array([j for j in range(20, n - M_REACTION - 1)
                              if has_trigger[j] and j not in used_idx])
    notrigger_pool = np.array([j for j in range(20, n - M_REACTION - 1)
                                if not has_trigger[j] and j not in used_idx])

    def gen_placebo(pool, n_needed, dirs_real):
        if len(pool) == 0 or n_needed == 0:
            return []
        frac_pos = float(np.mean(np.array(dirs_real) > 0)) if dirs_real else 0.5
        chosen = rng.choice(pool, size=min(n_needed, len(pool)), replace=False)
        dirs = rng.choice([1, -1], size=len(chosen), p=[frac_pos, 1 - frac_pos])
        out = []
        for idx, d in zip(chosen, dirs):
            r = compute_r(int(idx), int(d))
            if r is not None:
                out.append(r)
        return out

    placebo_i = gen_placebo(trigger_pool, len(grp_i_R), grp_i_dir)
    placebo_ii = gen_placebo(notrigger_pool, len(grp_ii_R), grp_ii_dir)
    rigor("Placebo trigger-matched (n khop nhom i)", placebo_i)
    rigor("Placebo no-trigger-matched (n khop nhom ii)", placebo_ii)
    permutation_diff("(i) OB+trigger vs placebo trigger-matched", grp_i_R, placebo_i, seed=SEED)
    permutation_diff("(ii) OB-khong-trigger vs placebo no-trigger-matched", grp_ii_R, placebo_ii, seed=SEED)

    print("\n=== TOM TAT n ===")
    print(f"(i) OB+trigger: n={len(grp_i_R)}  (spike-subset n={len(grp_spike_only_R)}, "
          f"overlap-subset n={len(grp_overlap_only_R)})")
    print(f"(ii) OB khong trigger: n={len(grp_ii_R)}")


if __name__ == "__main__":
    main()
