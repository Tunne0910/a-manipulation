"""Dong no G1 con lai tu rule_corrections.md ([2026-07-03] "Hoan thanh ra G1 bang decluster"):
phan "sweep-and-reverse gop (equal+single) vs vung trong" trong test_group_g1.py (dong 201-210)
CHUA tung duoc decluster - chi co phan equal-vs-single la da lam (test_group_g1_declustered.py).

Nguy co giong het cai da ha guc Nhom H va da sua cho equal-vs-single: cua so tim kiem
sweep-and-reverse la 500 bar, neu 2 entrance event lien tiep co reaction_bar gan nhau (< 5 bar)
thi ban chat dang dem 2 lan cung 1 phan ung gia thi truong that (khong phai 2 bang chung doc lap).
Ap dung dung phuong phap decluster da dung o test_group_g1_declustered.py (decluster theo
reaction_bar, gap<5 bar loai), lan nay cho NHOM GOP (equal+single) thay vi tach rieng.

Methodology giu nguyen 100% so voi test_group_g1.py (cung EQUAL_BAND_PCT, BREAK_MIN_PCT,
REACTION_STD_MULT, RANDOM_SEED, cung cach lay control_pool loai touched_bars, cung ty le
sample control = 5x nhom sweep) - CHI khac o buoc decluster them cho nhom sweep gop truoc khi
dua vao chi-square.

Chay: python test_group_g1_sweep_vs_control_declustered.py > results_group_g1_sweep_vs_control_declustered.txt
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")

EQUAL_BAND_PCT = 0.0015
BREAK_MIN_PCT = 0.0005
REACTION_STD_MULT = 1.5
RANDOM_SEED = 42
MIN_REACTION_GAP = 5  # decluster: loai event neu reaction_bar cach reaction_bar da giu < 5 bar


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def find_sweep_and_reverse(entrance_price, direction, high, low, close, search_start, search_end):
    for j in range(search_start, search_end):
        if j + 1 >= len(close):
            break
        if direction == "high":
            broke = high[j] >= entrance_price * (1 + BREAK_MIN_PCT)
        else:
            broke = low[j] <= entrance_price * (1 - BREAK_MIN_PCT)
        if not broke:
            continue
        if direction == "high":
            back_same = close[j] < entrance_price
            back_next = (j + 1 < len(close)) and close[j + 1] < entrance_price
        else:
            back_same = close[j] > entrance_price
            back_next = (j + 1 < len(close)) and close[j + 1] > entrance_price
        if back_same:
            confirm_bar = j
        elif back_next:
            confirm_bar = j + 1
        else:
            continue
        return confirm_bar + 1  # reaction_bar
    return None


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    df["ret"] = np.log(df["close"]).diff()

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    ret = df["ret"].values
    n = len(df)
    abs_ret_std = df["ret"].abs().std()
    threshold = REACTION_STD_MULT * abs_ret_std
    print(f"So bar H1: {n}, nguong phan ung manh (1.5 std |return|): {threshold:.5f}")

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]

    def process_side(swing_idx, price_arr, direction):
        broken = np.array([broken_at(i, price_arr[k], direction, close) for k, i in enumerate(swing_idx)])
        equal_events = []
        single_events = []
        for k2, (i2, p2, b2) in enumerate(zip(swing_idx, price_arr, broken)):
            has_partner = False
            for k1 in range(k2):
                i1, p1, b1 = swing_idx[k1], price_arr[k1], broken[k1]
                if b1 <= i2:
                    continue
                rel_diff = abs(p1 - p2) / ((p1 + p2) / 2)
                if rel_diff <= EQUAL_BAND_PCT:
                    has_partner = True
                    entrance_price = max(p1, p2) if direction == "high" else min(p1, p2)
                    equal_events.append((i2, entrance_price))
            if not has_partner:
                single_events.append((i2, p2))
        return equal_events, single_events

    sh_equal, sh_single = process_side(sh_idx, high[sh_idx], "high")
    sl_equal, sl_single = process_side(sl_idx, low[sl_idx], "low")

    def collect_reactions(events, direction):
        """Tra ve list (entrance_idx, reaction_bar, is_strong), sap theo entrance_idx."""
        results = []
        for entrance_idx, entrance_price in sorted(events, key=lambda x: x[0]):
            search_start = entrance_idx + 1
            search_end = min(entrance_idx + 1 + 500, n)
            reaction_bar = find_sweep_and_reverse(entrance_price, direction, high, low, close, search_start, search_end)
            if reaction_bar is not None and reaction_bar < len(ret):
                is_strong = 1 if abs(ret[reaction_bar]) > threshold else 0
                results.append((entrance_idx, reaction_bar, is_strong))
        return results

    equal_all = collect_reactions(sh_equal, "high") + collect_reactions(sl_equal, "low")
    single_all = collect_reactions(sh_single, "high") + collect_reactions(sl_single, "low")

    # "Gop" dung nhu ten goi trong test_group_g1.py dong 201: equal + single lam 1 nhom
    sweep_all = sorted(equal_all + single_all, key=lambda x: x[0])

    print(f"\nSo su kien sweep-and-reverse (gop equal+single) TRUOC decluster: n={len(sweep_all)}")

    def decluster_by_reaction(events):
        """Giu event neu reaction_bar cach TAT CA reaction_bar da giu truoc do >= MIN_REACTION_GAP bar.
        Duyet theo thu tu entrance_idx (nhu test_group_g1_declustered.py) de nhat quan voi
        cach da lam cho phan equal-vs-single."""
        kept = []
        kept_reaction_bars = []
        for entrance_idx, reaction_bar, is_strong in events:
            if all(abs(reaction_bar - rb) >= MIN_REACTION_GAP for rb in kept_reaction_bars):
                kept.append((entrance_idx, reaction_bar, is_strong))
                kept_reaction_bars.append(reaction_bar)
        return kept

    sweep_dc = decluster_by_reaction(sweep_all)
    print(f"So su kien sweep-and-reverse (gop) SAU decluster (gap>={MIN_REACTION_GAP} bar): n={len(sweep_dc)}")
    print(f"-> Loai {len(sweep_all) - len(sweep_dc)} su kien ({100*(len(sweep_all)-len(sweep_dc))/len(sweep_all):.1f}%) vi trung/qua gan reaction_bar cua su kien khac.")

    n_sweep_before = len(sweep_all)
    n_sweep_before_strong = sum(e[2] for e in sweep_all)
    n_sweep_after = len(sweep_dc)
    n_sweep_after_strong = sum(e[2] for e in sweep_dc)
    print(f"\nTy le phan ung manh TRUOC decluster: {n_sweep_before_strong}/{n_sweep_before} ({100*n_sweep_before_strong/n_sweep_before:.2f}%)")
    print(f"Ty le phan ung manh SAU decluster:  {n_sweep_after_strong}/{n_sweep_after} ({100*n_sweep_after_strong/n_sweep_after:.2f}%)")

    # Control pool: giu dung quy uoc cua test_group_g1.py - loai TOAN BO reaction_bar da
    # quan sat duoc (truoc decluster, vi day la cac bar THAT SU da bi dung de tinh phan ung,
    # khong lien quan gi den viec co giu lai trong nhom decluster hay khong).
    all_sweep_bars = {e[1] for e in sweep_all}
    control_pool = np.array([j for j in range(1, n) if j not in all_sweep_bars])
    rng = np.random.default_rng(RANDOM_SEED)

    section("G1 sweep-and-reverse (gop) vs vung trong - TRUOC decluster (doi chieu voi test_group_g1.py goc)")
    sample_size_before = min(len(control_pool), max(n_sweep_before, 1) * 5)
    control_idx_before = rng.choice(control_pool, size=sample_size_before, replace=False)
    control_react_before = [1 if abs(ret[j]) > threshold else 0 for j in control_idx_before]
    n_control_before = len(control_react_before)
    n_control_before_strong = sum(control_react_before)
    table_before = [[n_sweep_before_strong, n_sweep_before - n_sweep_before_strong],
                    [n_control_before_strong, n_control_before - n_control_before_strong]]
    chi2_b, p_b, dof_b, _ = stats.chi2_contingency(table_before)
    print(f"Bang 2x2: {table_before}")
    print(f"chi2={chi2_b:.3f}, p={p_b:.3e}")
    print(f"Ty le: sweep(gop)={100*n_sweep_before_strong/n_sweep_before:.2f}% vs vung trong={100*n_control_before_strong/n_control_before:.2f}%")

    section("G1 sweep-and-reverse (gop) vs vung trong - SAU decluster (ket qua chinh cua viec dong no)")
    rng2 = np.random.default_rng(RANDOM_SEED)  # reset seed de doc lap voi lan sample o tren
    sample_size_after = min(len(control_pool), max(n_sweep_after, 1) * 5)
    control_idx_after = rng2.choice(control_pool, size=sample_size_after, replace=False)
    control_react_after = [1 if abs(ret[j]) > threshold else 0 for j in control_idx_after]
    n_control_after = len(control_react_after)
    n_control_after_strong = sum(control_react_after)
    table_after = [[n_sweep_after_strong, n_sweep_after - n_sweep_after_strong],
                   [n_control_after_strong, n_control_after - n_control_after_strong]]
    chi2_a, p_a, dof_a, _ = stats.chi2_contingency(table_after)
    print(f"Bang 2x2: {table_after}")
    print(f"chi2={chi2_a:.3f}, p={p_a:.3e}")
    rate_sweep_after = 100*n_sweep_after_strong/n_sweep_after
    rate_control_after = 100*n_control_after_strong/n_control_after
    print(f"Ty le: sweep(gop)={rate_sweep_after:.2f}% vs vung trong={rate_control_after:.2f}%")
    print(f"Chenh lech diem %: {rate_sweep_after - rate_control_after:+.2f}")

    section("KET LUAN")
    if p_a < 0.05 and rate_sweep_after > rate_control_after:
        print("-> Hieu ung SONG SOT sau decluster (p<0.05, dung huong) -> co the Confirm.")
    else:
        print("-> Hieu ung KHONG con y nghia thong ke (hoac doi huong) sau decluster")
        print("   -> Reject, khop voi toan bo cac phat hien tuong tu da bi decluster ha guc trong du an nay")
        print("   (Nhom H, va phan equal-vs-single cua chinh G1).")


if __name__ == "__main__":
    main()
