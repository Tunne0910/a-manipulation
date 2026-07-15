"""G2 (hypotheses_to_test.md, mo rong E1): Wyckoff Spring/Upthrust - swing bi pha voi
volume THAP co xac suat dao chieu tro lai cao hon swing bi pha voi volume CAO khong.

NGUONG DAT TRUOC (COPY NGUYEN VAN tu hypotheses_to_test.md):
Dung lai toan bo swing/broken_at logic tu E1; chia 2 nhom theo tick_volume tai chinh
bar lam close vuot qua muc (bar "pha"): thap hon median toan mau vs cao hon. "Dao
chieu tro lai" = trong 5 bar sau bar pha, co it nhat 1 bar ma close quay lai phia
TRONG muc da pha (tuc dao nguoc breakout). So sanh ty le dao chieu giua 2 nhom volume,
chi-square hoac Fisher exact neu n nho.
Kiem dinh: chi-square 2x2 (volume thap/cao) x (dao chieu/khong).

Du lieu: data/xauusd_h1.csv, loc >=2017-02-27.
Dung lai swing_utils.py (find_fractals, broken_at) - KHONG viet lai dinh nghia swing.

Chay: python test_group_g2.py > ../analysis/results_group_g2.txt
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
REVERSAL_WINDOW = 5


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    tick_volume = df["tick_volume"].values
    n = len(df)

    median_volume = np.median(tick_volume)
    print(f"So bar H1: {n}, median tick_volume toan mau: {median_volume:.1f}")

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]
    print(f"So swing high: {len(sh_idx)}, swing low: {len(sl_idx)}")

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n:  # thuc su bi pha trong mau (khong phai "khong bao gio bi pha")
                breaks.append((i, p, b))
        return breaks

    sh_breaks = collect_breaks(sh_idx, high[sh_idx], "high")
    sl_breaks = collect_breaks(sl_idx, low[sl_idx], "low")
    print(f"So swing high bi pha thuc su trong mau: {len(sh_breaks)}")
    print(f"So swing low bi pha thuc su trong mau: {len(sl_breaks)}")

    def reversed_within_window(break_bar, price, direction):
        window_end = min(break_bar + REVERSAL_WINDOW + 1, n)
        window_close = close[break_bar + 1: window_end]
        if len(window_close) == 0:
            return False
        if direction == "high":
            return np.any(window_close < price)
        else:
            return np.any(window_close > price)

    records = []  # (volume_at_break, is_reversed)
    for i, p, b in sh_breaks:
        vol = tick_volume[b]
        rev = reversed_within_window(b, p, "high")
        records.append((vol, rev))
    for i, p, b in sl_breaks:
        vol = tick_volume[b]
        rev = reversed_within_window(b, p, "low")
        records.append((vol, rev))

    records = np.array(records, dtype=[("vol", "f8"), ("rev", "bool")])
    print(f"\nTong so su kien pha (swing high + low): {len(records)}")

    low_vol_mask = records["vol"] < median_volume
    high_vol_mask = ~low_vol_mask

    n_low = low_vol_mask.sum()
    n_high = high_vol_mask.sum()
    n_low_rev = records["rev"][low_vol_mask].sum()
    n_high_rev = records["rev"][high_vol_mask].sum()

    print(f"Nhom volume THAP (< median): n={n_low}, dao chieu={n_low_rev} ({n_low_rev/n_low*100:.2f}%)")
    print(f"Nhom volume CAO (>= median): n={n_high}, dao chieu={n_high_rev} ({n_high_rev/n_high*100:.2f}%)")

    section("G2 - Chi-square 2x2 (volume thap/cao luc pha) x (dao chieu trong 5 bar sau vs khong)")
    table = [[n_low_rev, n_low - n_low_rev], [n_high_rev, n_high - n_high_rev]]
    chi2, p, dof, expected = stats.chi2_contingency(table)
    print(f"Bang 2x2: {table}")
    print(f"chi2={chi2:.3f}, p={p:.3e}")
    if (expected < 5).any():
        odds_ratio, p_fisher = stats.fisher_exact(table)
        print(f"CANH BAO: co o ky vong <5, chay them Fisher exact: odds_ratio={odds_ratio:.3f}, p={p_fisher:.3e}")
    print(f"Chenh lech ty le dao chieu: {n_low_rev/n_low*100 - n_high_rev/n_high*100:+.2f} diem %")
    print(f"Ket luan huong: {'volume THAP -> dao chieu nhieu hon (dung huong Wyckoff)' if n_low_rev/n_low > n_high_rev/n_high else 'volume CAO -> dao chieu nhieu hon (nguoc huong Wyckoff)'}")


if __name__ == "__main__":
    main()
