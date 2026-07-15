"""Ra lai G2 (Confirmed truoc do) voi decluster (gap>=REVERSAL_WINDOW=5 bar giua 2 su
kien lien tiep duoc giu) - kiem tra ket luan G2 co con dung sau khi loai overlap khong,
theo dung phat hien rui ro moi ghi trong rule_corrections.md (2026-07-03).

Chay: python test_group_g2_declustered.py > results_group_g2_declustered.txt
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

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n:
                breaks.append((b, p, direction))
        return breaks

    sh_breaks = collect_breaks(sh_idx, high[sh_idx], "high")
    sl_breaks = collect_breaks(sl_idx, low[sl_idx], "low")
    all_breaks = sh_breaks + sl_breaks
    print(f"Tong so su kien pha (truoc decluster): {len(all_breaks)}")

    bars_sorted = sorted(b for b, p, d in all_breaks)
    gaps = np.diff(np.array(bars_sorted))
    print(f"Gap giua su kien lien tiep: median={np.median(gaps):.1f}, mean={gaps.mean():.2f}, "
          f"frac<{REVERSAL_WINDOW}: {(gaps < REVERSAL_WINDOW).mean():.3f}")

    # decluster: sap theo bar, giu su kien cach su kien GIU gan nhat >= REVERSAL_WINDOW
    all_breaks_sorted = sorted(all_breaks, key=lambda x: x[0])
    kept = []
    last_bar = -10**9
    for b, p, d in all_breaks_sorted:
        if b - last_bar >= REVERSAL_WINDOW:
            kept.append((b, p, d))
            last_bar = b
    print(f"Tong so su kien SAU decluster (gap>={REVERSAL_WINDOW}): {len(kept)}")

    def reversed_within_window(break_bar, price, direction):
        window_end = min(break_bar + REVERSAL_WINDOW + 1, n)
        window_close = close[break_bar + 1: window_end]
        if len(window_close) == 0:
            return False
        if direction == "high":
            return np.any(window_close < price)
        else:
            return np.any(window_close > price)

    for label, events in [("TRUOC decluster", all_breaks), ("SAU decluster", kept)]:
        records = []
        for b, p, d in events:
            vol = tick_volume[b]
            rev = reversed_within_window(b, p, d)
            records.append((vol, rev))
        records = np.array(records, dtype=[("vol", "f8"), ("rev", "bool")])
        low_vol_mask = records["vol"] < median_volume
        high_vol_mask = ~low_vol_mask
        n_low = low_vol_mask.sum(); n_high = high_vol_mask.sum()
        n_low_rev = records["rev"][low_vol_mask].sum(); n_high_rev = records["rev"][high_vol_mask].sum()
        print(f"\n--- {label} ---")
        print(f"Volume THAP: n={n_low}, dao chieu={n_low_rev} ({n_low_rev/n_low*100:.2f}%)")
        print(f"Volume CAO:  n={n_high}, dao chieu={n_high_rev} ({n_high_rev/n_high*100:.2f}%)")
        table = [[n_low_rev, n_low - n_low_rev], [n_high_rev, n_high - n_high_rev]]
        chi2, p_val, dof, expected = stats.chi2_contingency(table)
        print(f"chi2={chi2:.3f}, p={p_val:.3e}, chenh lech={n_low_rev/n_low*100 - n_high_rev/n_high*100:+.2f} diem %")


if __name__ == "__main__":
    main()
