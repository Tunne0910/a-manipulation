"""Hoan thanh viec con do lai o rule_corrections.md (2026-07-03): decluster G1
(equal-highs/lows sweep-and-reverse) - phat hien truoc do: 100% cap entrance event lien
tiep co gap < 500 bar (cua so tim kiem sweep-and-reverse cua G1) -> nguy co cao nhieu
entrance event dang "dung chung" 1 bar phan ung thuc te.

Cach decluster dung cho G1 (khac Nhom H vi co che tim-su-kien-dau-tien, khong phai cua so
co dinh): loai entrance event nao co REACTION_BAR (bar duoc dung de tinh phan ung manh/yeu)
TRUNG hoac qua GAN (< 5 bar, dung REACTION window cua working_rules) voi reaction_bar cua 1
entrance event KHAC da duoc giu truoc do (sap theo thu tu entrance_idx).

Chay: python test_group_g1_declustered.py > results_group_g1_declustered.txt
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
        """Tra ve list (entrance_idx, reaction_bar, is_strong) DA sap xep theo entrance_idx."""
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

    def decluster_by_reaction(events):
        """events: list (entrance_idx, reaction_bar, is_strong). Giu event neu reaction_bar
        cach TAT CA reaction_bar da giu truoc do >= MIN_REACTION_GAP bar."""
        kept = []
        kept_reaction_bars = []
        for entrance_idx, reaction_bar, is_strong in sorted(events, key=lambda x: x[0]):
            if all(abs(reaction_bar - rb) >= MIN_REACTION_GAP for rb in kept_reaction_bars):
                kept.append((entrance_idx, reaction_bar, is_strong))
                kept_reaction_bars.append(reaction_bar)
        return kept

    equal_dc = decluster_by_reaction(equal_all)
    single_dc = decluster_by_reaction(single_all)

    print(f"Equal-highs/lows: truoc decluster n={len(equal_all)}, sau decluster n={len(equal_dc)}")
    print(f"Single-swing: truoc decluster n={len(single_all)}, sau decluster n={len(single_dc)}")

    for label, events_before, events_after in [("Equal-highs/lows", equal_all, equal_dc), ("Single-swing", single_all, single_dc)]:
        for tag, events in [("TRUOC decluster", events_before), ("SAU decluster", events_after)]:
            n_ev = len(events)
            n_strong = sum(e[2] for e in events)
            print(f"  [{label}] {tag}: n={n_ev}, phan ung manh={n_strong} ({100*n_strong/n_ev:.2f}%)" if n_ev else f"  [{label}] {tag}: n=0")

    # Chi-square: equal vs single, TRUOC va SAU decluster
    for tag, eq, sg in [("TRUOC decluster", equal_all, single_all), ("SAU decluster", equal_dc, single_dc)]:
        n_eq = len(eq); n_eq_s = sum(e[2] for e in eq)
        n_sg = len(sg); n_sg_s = sum(e[2] for e in sg)
        table = [[n_eq_s, n_eq - n_eq_s], [n_sg_s, n_sg - n_sg_s]]
        chi2, p, dof, expected = stats.chi2_contingency(table)
        print(f"\n{tag}: Bang 2x2 (equal vs single): {table}, chi2={chi2:.3f}, p={p:.3e}, "
              f"ty le equal={100*n_eq_s/n_eq:.2f}%, single={100*n_sg_s/n_sg:.2f}%")


if __name__ == "__main__":
    main()
