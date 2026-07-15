"""Phan thu 2 de dong no G1 that su chac chan (khong chi decluster don thuan).

Ly do can them buoc nay (working_rules.md rule 5 - tach domain/pattern/constraint):
`test_group_g1_sweep_vs_control_declustered.py` da decluster xong phan "sweep-and-reverse gop
vs VUNG TRONG (bar ngau nhien, khong lien quan gi den co che break-roi-dao)" - hieu ung SONG
SOT (+3.07 diem %, p=6e-9). NHUNG doi chung "vung trong" kieu nay khong kiem soat duoc
volatility clustering (C1/C2, da Confirmed): BAT KY bar nao trai qua "vuot qua muc roi dao
nguoc" deu la 1 dang whipsaw/mean-reversion sau cu duoi gia - ban than hien tuong nay da la
bieu hien cua C1/C2, khong rieng gi cho "equal-highs/lows that su la vung thanh khoan cu".
confirmed_mechanisms_catalog.md da tung ghi nhan (truoc decluster): "~2/3 la artifact cua
volatility clustering" dua tren so sanh voi 1 doi chung gia lap "muc gia ngau nhien cho qua
CUNG 1 pipeline phat hien break-roi-dao" (khong phai bar ngau nhien don thuan) - nhung so sanh
do CHUA bao gio duoc decluster.

Script nay dung 1 doi chung dung dan hon: LAY DUNG cac entrance_idx va direction cua tap su
kien sweep-and-reverse THAT (equal+single gop), nhung THAY muc gia bang 1 muc gia NGAU NHIEN
gan do (+-2%, khong phai swing that) - giu nguyen thoi diem/huong (khong doi thoi gian giao
dich, tranh confound theo mua/phien), chi doi cai "day co phai la 1 diem swing that hay khong".
Neu muc gia ngau nhien nay CUNG cho ra ty le phan ung manh tuong tu real swing SAU KHI CA HAI
BEN DEU DA DECLUSTER -> hieu ung That Su thuoc ve co che break-roi-dao noi chung (C1/C2), khong
dac thu cho equal-highs/lows. Neu real swing van cao hon ro ret placebo -> co bang chung that
rieng cho cau truc swing, khong chi la volatility clustering doi lot.

Chay: python test_group_g1_placebo_declustered.py > results_group_g1_placebo_declustered.txt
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
MIN_REACTION_GAP = 5
PLACEBO_OFFSET_PCT = 0.02  # +-2%: muc gia ngau nhien "gan do" nhung khong phai swing that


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
        return confirm_bar + 1
    return None


def decluster_by_reaction(events):
    kept = []
    kept_reaction_bars = []
    for entrance_idx, reaction_bar, is_strong in events:
        if all(abs(reaction_bar - rb) >= MIN_REACTION_GAP for rb in kept_reaction_bars):
            kept.append((entrance_idx, reaction_bar, is_strong))
            kept_reaction_bars.append(reaction_bar)
    return kept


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
        equal_events, single_events = [], []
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
                    equal_events.append((i2, entrance_price, direction))
            if not has_partner:
                single_events.append((i2, p2, direction))
        return equal_events, single_events

    sh_equal, sh_single = process_side(sh_idx, high[sh_idx], "high")
    sl_equal, sl_single = process_side(sl_idx, low[sl_idx], "low")
    real_events = sh_equal + sh_single + sl_equal + sl_single  # (entrance_idx, entrance_price, direction)

    def collect_real(events):
        results = []
        for entrance_idx, entrance_price, direction in sorted(events, key=lambda x: x[0]):
            search_start = entrance_idx + 1
            search_end = min(entrance_idx + 1 + 500, n)
            rb = find_sweep_and_reverse(entrance_price, direction, high, low, close, search_start, search_end)
            if rb is not None and rb < len(ret):
                is_strong = 1 if abs(ret[rb]) > threshold else 0
                results.append((entrance_idx, rb, is_strong))
        return results

    real_all = collect_real(real_events)
    real_dc = decluster_by_reaction(real_all)

    # Placebo: DUNG DUNG entrance_idx + direction cua real_events (giu nguyen phan bo thoi
    # gian/huong that), CHI thay entrance_price bang 1 muc gia ngau nhien +-2% quanh close
    # tai thoi diem do (khong phai swing that).
    rng = np.random.default_rng(RANDOM_SEED)
    placebo_events = []
    for entrance_idx, _real_price, direction in real_events:
        offset = rng.uniform(-PLACEBO_OFFSET_PCT, PLACEBO_OFFSET_PCT)
        placebo_price = close[entrance_idx] * (1 + offset)
        placebo_events.append((entrance_idx, placebo_price, direction))

    def collect_placebo(events):
        results = []
        for entrance_idx, entrance_price, direction in sorted(events, key=lambda x: x[0]):
            search_start = entrance_idx + 1
            search_end = min(entrance_idx + 1 + 500, n)
            rb = find_sweep_and_reverse(entrance_price, direction, high, low, close, search_start, search_end)
            if rb is not None and rb < len(ret):
                is_strong = 1 if abs(ret[rb]) > threshold else 0
                results.append((entrance_idx, rb, is_strong))
        return results

    placebo_all = collect_placebo(placebo_events)
    placebo_dc = decluster_by_reaction(placebo_all)

    print(f"So bar H1: {n}")
    print(f"So co hoi (real events, tong equal+single): {len(real_events)}")
    print(f"Real: hoan thanh sweep-and-reverse TRUOC decluster: n={len(real_all)}, SAU decluster: n={len(real_dc)}")
    print(f"Placebo (muc gia ngau nhien +-{PLACEBO_OFFSET_PCT*100:.0f}%, cung thoi diem/huong): "
          f"TRUOC decluster: n={len(placebo_all)}, SAU decluster: n={len(placebo_dc)}")

    def rate(events):
        ns = sum(e[2] for e in events)
        return ns, len(events), 100 * ns / len(events) if events else float("nan")

    section("TRUOC decluster: real swing (gop) vs placebo (muc gia ngau nhien, cung pipeline)")
    rs, rn, rr = rate(real_all)
    ps, pn, pr = rate(placebo_all)
    table1 = [[rs, rn - rs], [ps, pn - ps]]
    chi2_1, p_1, dof_1, _ = stats.chi2_contingency(table1)
    print(f"Bang 2x2: {table1}")
    print(f"chi2={chi2_1:.3f}, p={p_1:.3e}")
    print(f"Ty le phan ung manh: real={rr:.2f}% vs placebo={pr:.2f}% (chenh lech {rr-pr:+.2f} diem %)")

    section("SAU decluster: real swing (gop) vs placebo (muc gia ngau nhien, cung pipeline) - KET QUA CHINH")
    rs2, rn2, rr2 = rate(real_dc)
    ps2, pn2, pr2 = rate(placebo_dc)
    table2 = [[rs2, rn2 - rs2], [ps2, pn2 - ps2]]
    chi2_2, p_2, dof_2, _ = stats.chi2_contingency(table2)
    print(f"Bang 2x2: {table2}")
    print(f"chi2={chi2_2:.3f}, p={p_2:.3e}")
    print(f"Ty le phan ung manh: real={rr2:.2f}% vs placebo={pr2:.2f}% (chenh lech {rr2-pr2:+.2f} diem %)")

    section("KET LUAN (placebo dong domain - kiem soat volatility clustering C1/C2)")
    if p_2 < 0.05 and rr2 > pr2:
        print(f"-> Sau khi ca 2 ben deu decluster, real swing VAN cao hon placebo co y nghia thong ke")
        print(f"   (+{rr2-pr2:.2f} diem %, p={p_2:.2e}) -> co bang chung rieng cho cau truc equal-swing,")
        print(f"   KHONG chi la volatility clustering doi lot.")
    else:
        print(f"-> Sau khi ca 2 ben deu decluster, KHONG con khac biet co y nghia (hoac doi huong)")
        print(f"   giua real swing va placebo muc gia ngau nhien -> hieu ung con lai o script")
        print(f"   'vs vung trong' (+3.07 diem %) that ra la volatility clustering (C1/C2) doi lot,")
        print(f"   khong dac thu cho equal-highs/lows -> Reject dut diem toan bo G1.")


if __name__ == "__main__":
    main()
