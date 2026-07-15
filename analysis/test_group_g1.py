"""G1 (hypotheses_to_test.md, mo rong E1): "equal highs/lows" dung nghia ICT - sweep va
dao chieu tai cum >=2 swing gan bang nhau, so voi swing don le va vung trong.

NGUONG DAT TRUOC (COPY NGUYEN VAN tu hypotheses_to_test.md, khong tu dien giai lai):
"equal highs/lows" = >=2 swing high (hoac low, dung lai dinh nghia fractal 5-bar tu E1)
co gia nam trong band +-0.15% cua nhau (rong hon band cham 0.1% cua E1 vi day la so 2
muc voi nhau, khong phai so 1 bar voi 1 muc), ca 2 deu chua bi pha tai thoi diem xet.
"Vuot qua roi quay lai" = co it nhat 1 bar ma high (hoac low) vuot qua muc entrance
>=0.05% NHUNG close cua bar do hoac bar ke tiep quay lai phia trong muc - day la diem
khac biet cot loi so voi E1 (E1 dung "cham trong band", G1 dung "vuot qua roi dao").
"Phan ung manh" = |return| bar sau vuot 1.5 std toan mau (giu nguyen tu E1 de so sanh
duoc). Doi chung: swing don le bi "vuot qua roi quay lai" tuong tu (khong phai
equal-highs) + vung trong, ca 2 deu lay mau ngau nhien cung kich thuoc.
Kiem dinh: chi-square 3 nhom (equal-highs sweep vs swing don le sweep vs vung trong) x
(phan ung manh vs khong).

Du lieu: data/xauusd_h1.csv, loc >=2017-02-27.
Dung lai swing_utils.py (find_fractals, broken_at) - KHONG viet lai dinh nghia swing.

Chay: python test_group_g1.py > ../analysis/results_group_g1.txt
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at, MIN_AGE_BARS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")

EQUAL_BAND_PCT = 0.0015     # +-0.15%
BREAK_MIN_PCT = 0.0005      # vuot qua >=0.05%
REACTION_STD_MULT = 1.5
RANDOM_SEED = 42


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def find_sweep_and_reverse(entrance_idx, entrance_price, direction, high, low, close, ret,
                            search_start, search_end, threshold):
    """Tu search_start den search_end (exclusive), tim bar DAU TIEN ma:
    - high[j] (direction='high') vuot entrance_price*(1+BREAK_MIN_PCT), HOAC
      low[j] (direction='low') vuot entrance_price*(1-BREAK_MIN_PCT)
    VA close[j] hoac close[j+1] quay lai phia trong muc.
    Tra ve (reaction_bar_index, reaction_value) hoac None neu khong co su kien.
    reaction_bar_index = bar SAU bar xac nhan quay lai (j hoac j+1)."""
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
        reaction_bar = confirm_bar + 1
        if reaction_bar >= len(ret):
            return None
        return reaction_bar, (1 if abs(ret[reaction_bar]) > threshold else 0)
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
    print(f"So swing high: {len(sh_idx)}, swing low: {len(sl_idx)}")

    def process_side(swing_idx, price_arr, direction):
        broken = np.array([broken_at(i, price_arr[k], direction, close) for k, i in enumerate(swing_idx)])
        equal_events = []   # (entrance_idx, entrance_price)
        single_events = []  # (entrance_idx, entrance_price) - swing khong co partner "equal"
        for k2, (i2, p2, b2) in enumerate(zip(swing_idx, price_arr, broken)):
            has_partner = False
            for k1 in range(k2):
                i1, p1, b1 = swing_idx[k1], price_arr[k1], broken[k1]
                if b1 <= i2:  # da bi pha truoc khi i2 hinh thanh -> khong con la pool song
                    continue
                rel_diff = abs(p1 - p2) / ((p1 + p2) / 2)
                if rel_diff <= EQUAL_BAND_PCT:
                    has_partner = True
                    entrance_price = max(p1, p2) if direction == "high" else min(p1, p2)
                    equal_events.append((i2, entrance_price))
            if not has_partner:
                single_events.append((i2, p2))
        return equal_events, single_events, broken

    sh_equal, sh_single, sh_broken = process_side(sh_idx, high[sh_idx], "high")
    sl_equal, sl_single, sl_broken = process_side(sl_idx, low[sl_idx], "low")

    print(f"So 'equal highs' event (cap swing gan bang nhau): {len(sh_equal)}")
    print(f"So 'equal lows' event: {len(sl_equal)}")
    print(f"So swing high don le (khong co partner): {len(sh_single)}")
    print(f"So swing low don le: {len(sl_single)}")

    def collect_sweep_reactions(events, direction):
        results = []
        touched_bars = set()
        for entrance_idx, entrance_price in events:
            search_start = entrance_idx + 1
            search_end = min(entrance_idx + 1 + 500, n)  # gioi han tim kiem hop ly (~3 tuan)
            res = find_sweep_and_reverse(entrance_idx, entrance_price, direction,
                                          high, low, close, ret, search_start, search_end, threshold)
            if res is not None:
                reaction_bar, is_strong = res
                results.append(is_strong)
                touched_bars.add(reaction_bar)
        return results, touched_bars

    equal_high_react, equal_high_bars = collect_sweep_reactions(sh_equal, "high")
    equal_low_react, equal_low_bars = collect_sweep_reactions(sl_equal, "low")
    equal_react = equal_high_react + equal_low_react
    equal_bars = equal_high_bars | equal_low_bars

    single_high_react, single_high_bars = collect_sweep_reactions(sh_single, "high")
    single_low_react, single_low_bars = collect_sweep_reactions(sl_single, "low")
    single_react = single_high_react + single_low_react
    single_bars = single_high_bars | single_low_bars

    n_equal = len(equal_react)
    n_equal_strong = sum(equal_react)
    n_single = len(single_react)
    n_single_strong = sum(single_react)
    print(f"\nSo su kien equal-highs/lows sweep-and-reverse THUC SU xay ra: {n_equal} "
          f"(trong {len(sh_equal)+len(sl_equal)} co hoi)")
    print(f"  Phan ung manh: {n_equal_strong} ({n_equal_strong/n_equal*100:.2f}%)" if n_equal else "  (khong co su kien)")
    print(f"So su kien swing don le sweep-and-reverse: {n_single} "
          f"(trong {len(sh_single)+len(sl_single)} co hoi)")
    print(f"  Phan ung manh: {n_single_strong} ({n_single_strong/n_single*100:.2f}%)" if n_single else "  (khong co su kien)")

    all_sweep_bars = equal_bars | single_bars
    control_pool = np.array([j for j in range(1, n) if j not in all_sweep_bars])
    rng = np.random.default_rng(RANDOM_SEED)
    sample_size = min(len(control_pool), max(n_equal, 1) * 5)
    control_idx = rng.choice(control_pool, size=sample_size, replace=False)
    control_react = [1 if abs(ret[j]) > threshold else 0 for j in control_idx]
    n_control = len(control_react)
    n_control_strong = sum(control_react)
    print(f"\nSo bar doi chung (vung trong, seed={RANDOM_SEED}): {n_control}")
    print(f"  Phan ung manh: {n_control_strong} ({n_control_strong/n_control*100:.2f}%)")

    section("G1 - Chi-square 3 nhom (equal-highs sweep vs swing don le sweep vs vung trong) x (phan ung manh vs khong)")
    if n_equal == 0 or n_single == 0:
        print("KHONG DU DU LIEU o mot trong cac nhom - khong the chay chi-square 3 nhom day du.")
        print(f"n_equal={n_equal}, n_single={n_single}, n_control={n_control}")
    else:
        table = [
            [n_equal_strong, n_equal - n_equal_strong],
            [n_single_strong, n_single - n_single_strong],
            [n_control_strong, n_control - n_control_strong],
        ]
        chi2, p, dof, expected = stats.chi2_contingency(table)
        print(f"Bang 3x2: {table}")
        print(f"chi2={chi2:.3f}, p={p:.3e}, dof={dof}")
        print(f"Ty le phan ung manh: equal-highs={n_equal_strong/n_equal*100:.2f}% | "
              f"single-swing={n_single_strong/n_single*100:.2f}% | "
              f"vung trong={n_control_strong/n_control*100:.2f}%")

        section("G1 (dien giai chi tiet omnibus 3 nhom) - Pairwise: equal-highs vs single-swing (dung cau hoi ICT cu the)")
        table_pair = [[n_equal_strong, n_equal - n_equal_strong],
                      [n_single_strong, n_single - n_single_strong]]
        chi2_pair, p_pair, dof_pair, _ = stats.chi2_contingency(table_pair)
        print(f"Bang 2x2 (equal-highs vs single-swing): {table_pair}")
        print(f"chi2={chi2_pair:.3f}, p={p_pair:.3e}")
        print(f"-> {'equal-highs CAO HON single-swing co y nghia' if p_pair < 0.05 and n_equal_strong/n_equal > n_single_strong/n_single else 'KHONG co khac biet co y nghia giua equal-highs va single-swing (bac bo claim rieng cua ICT ve equal-highs)' if p_pair >= 0.05 else 'single-swing CAO HON equal-highs (nguoc huong ICT)'}")

        section("G1 (dien giai chi tiet) - Pairwise: sweep-and-reverse (gop equal+single) vs vung trong")
        n_sweep_all = n_equal + n_single
        n_sweep_all_strong = n_equal_strong + n_single_strong
        table_sweep_vs_control = [[n_sweep_all_strong, n_sweep_all - n_sweep_all_strong],
                                   [n_control_strong, n_control - n_control_strong]]
        chi2_s, p_s, dof_s, _ = stats.chi2_contingency(table_sweep_vs_control)
        print(f"Bang 2x2 (sweep-and-reverse gop vs vung trong): {table_sweep_vs_control}")
        print(f"chi2={chi2_s:.3f}, p={p_s:.3e}")
        print(f"Ty le: sweep-and-reverse (gop)={n_sweep_all_strong/n_sweep_all*100:.2f}% vs "
              f"vung trong={n_control_strong/n_control*100:.2f}%")


if __name__ == "__main__":
    main()
