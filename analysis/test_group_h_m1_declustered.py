"""Kiem tra do vung chac cua tin hieu M1 realized-exit (H3) khi loai overlap giua cac
su kien: median gap giua 2 swing-break lien tiep tren M1 chi la 1 bar (da kiem tra rieng),
trong khi cua so do N len toi 20 bar - tuc ~93% cap su kien lien tiep co cua so CHONG LAP
nhau cho N=20. Mann-Whitney/Welch gia dinh mau doc lap - vi pham gia dinh nay co the thoi
phong gia tri p. Test lai CHI voi tap con "declustered" (khoang cach >= N giua 2 su kien
lien tiep duoc giu), so sanh REAL (da declustered) vs PLACEBO (cung random-level pipeline,
cung declustered) - neu hieu ung con sau khi giam mau xuong con so thuc su doc lap, moi dang tin.

Chay: python test_group_h_m1_declustered.py > results_group_h_m1_declustered.txt
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ATR_PERIOD = 14
N_LIST = [3, 5, 10, 20]
N_RANDOM_LEVELS = 15000
RANDOM_SEED = 42
LIVE_SPREAD_DOLLAR = 0.24


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def realized_return_normalized(break_bar, direction, Nn, close, atr, n):
    exit_bar = break_bar + Nn
    if exit_bar >= n or atr[break_bar] <= 0 or np.isnan(atr[break_bar]):
        return None
    if direction == "high":
        r = close[exit_bar] - close[break_bar]
    else:
        r = close[break_bar] - close[exit_bar]
    return r / atr[break_bar]


def decluster(events, min_gap):
    """events: list of (bar, direction) da sap xep theo bar tang dan. Giu su kien dau tien,
    bo qua moi su kien tiep theo cach su kien GIU GAN NHAT < min_gap bar."""
    events_sorted = sorted(events, key=lambda x: x[0])
    kept = []
    last_bar = -10**9
    for b, d in events_sorted:
        if b - last_bar >= min_gap:
            kept.append((b, d))
            last_bar = b
    return kept


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_m1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.sort_values("time").reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    tick_volume = df["tick_volume"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    median_volume = np.median(tick_volume)
    price_min, price_max = close.min(), close.max()
    atr_mean = np.nanmean(atr)

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n and tick_volume[b] >= median_volume:
                breaks.append((b, direction))
        return breaks

    real_events_all = collect_breaks(sh_idx, high[sh_idx], "high") + collect_breaks(sl_idx, low[sl_idx], "low")

    rng = np.random.default_rng(RANDOM_SEED)
    entrance_indices = rng.integers(0, max(n - 50, 1), size=N_RANDOM_LEVELS)
    placebo_events_all = []
    for idx in entrance_indices:
        ref_price = float(rng.uniform(price_min, price_max))
        direction = rng.choice(["high", "low"])
        b = broken_at(idx, ref_price, direction, close)
        if b < n and tick_volume[b] >= median_volume:
            placebo_events_all.append((b, direction))

    print(f"M1: n bar={n}, ATR(14) TB=${atr_mean:.4f}, tong su kien REAL (chua decluster)={len(real_events_all)}, "
          f"PLACEBO (chua decluster)={len(placebo_events_all)}")

    for Nn in N_LIST:
        real_dc = decluster(real_events_all, Nn)
        placebo_dc = decluster(placebo_events_all, Nn)
        real_vals = np.array([v for (b, d) in real_dc if (v := realized_return_normalized(b, d, Nn, close, atr, n)) is not None])
        placebo_vals = np.array([v for (b, d) in placebo_dc if (v := realized_return_normalized(b, d, Nn, close, atr, n)) is not None])
        print(f"\n--- N={Nn}: sau decluster (gap>={Nn} bar giua su kien lien tiep) ---")
        print(f"    REAL: n={len(real_vals)} (tu {len(real_events_all)}), PLACEBO: n={len(placebo_vals)} (tu {len(placebo_events_all)})")
        if len(real_vals) < 10 or len(placebo_vals) < 10:
            print("    KHONG DU DU LIEU sau decluster")
            continue
        u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
        t_stat, t_p = stats.ttest_ind(real_vals, placebo_vals, equal_var=False, alternative="greater")
        edge_atr = real_vals.mean() - placebo_vals.mean()
        edge_dollar = edge_atr * atr_mean
        ratio = edge_dollar / LIVE_SPREAD_DOLLAR
        verdict = "EDGE > SPREAD" if edge_dollar > LIVE_SPREAD_DOLLAR else "spread > edge"
        print(f"    REAL mean={real_vals.mean():+.4f} ATR | PLACEBO mean={placebo_vals.mean():+.4f} ATR | "
              f"chenh lech={edge_atr:+.4f} ATR = ${edge_dollar:+.4f}")
        print(f"    Mann-Whitney p={u_p:.4f}   Welch t-test p={t_p:.4f}")
        print(f"    So voi spread that ${LIVE_SPREAD_DOLLAR}: ratio={ratio:+.2f}x -> {verdict}")


if __name__ == "__main__":
    main()
