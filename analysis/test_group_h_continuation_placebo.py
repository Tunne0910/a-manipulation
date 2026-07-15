"""Nhom H - placebo dung chuan G1 (random price levels qua DUNG pipeline broken_at + MFE),
thay vi placebo yeu (bar volume cao bat ky) da dung o ban dau test_group_h_continuation.py.

Ly do lam lai: ket qua ban dau (real swing-break volume cao > placebo "bar volume cao tu
chay theo huong no") co the bi loi domain/pattern/constraint kieu G1 - "vua bi pha 1 muc
da ton tai truoc" tu no da la 1 dang bien co bat thuong (gia vua di qua 1 vung cu), khac
voi "bat ky bar volume cao nao". Placebo dung chuan phai la: NGAU NHIEN 1 muc gia THAM
CHIEU (khong phai swing that), roi ap dung CHINH XAC logic broken_at() + loc volume cao +
do MFE - neu hieu ung con SAU KHI so voi placebo nay, moi la constraint dac thu cho SWING
that (khong phai chi la "vua bi pha 1 muc gia bat ky").

Dung lai swing_utils.py (broken_at) - KHONG doi dinh nghia.

Chay: python test_group_h_continuation_placebo.py > results_group_h_placebo.txt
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
ATR_PERIOD = 14
N_LIST = [1, 3, 5, 10]
N_RANDOM_LEVELS = 15000  # dung so luong giong G1 (rule_corrections.md) de nhat quan
RANDOM_SEED = 42


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def mfe_normalized(break_bar, direction, Nn, high, low, close, atr, n):
    window_end = min(break_bar + Nn + 1, n)
    if window_end <= break_bar + 1 or atr[break_bar] <= 0 or np.isnan(atr[break_bar]):
        return None
    if direction == "high":
        mfe = high[break_bar + 1: window_end].max() - close[break_bar]
    else:
        mfe = close[break_bar] - low[break_bar + 1: window_end].min()
    return mfe / atr[break_bar]


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    tick_volume = df["tick_volume"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    median_volume = np.median(tick_volume)
    price_min, price_max = close.min(), close.max()

    print(f"So bar H1: {n}, median tick_volume: {median_volume:.1f}, khoang gia: [{price_min:.1f}, {price_max:.1f}]")

    # --- REAL: swing break volume cao (giong ban dau) ---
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

    real_events = collect_breaks(sh_idx, high[sh_idx], "high") + collect_breaks(sl_idx, low[sl_idx], "low")
    print(f"So swing break volume CAO (REAL): {len(real_events)}")

    # --- PLACEBO: N_RANDOM_LEVELS muc gia ngau nhien, moi muc gan 1 thoi diem "entrance"
    # ngau nhien (nhu G1), ap dung CHINH XAC broken_at(), chi giu su kien co bi pha THAT
    # va volume tai bar pha >= median (dung dieu kien loc giong REAL) ---
    rng = np.random.default_rng(RANDOM_SEED)
    entrance_indices = rng.integers(0, n - 50, size=N_RANDOM_LEVELS)  # chua bi pha ngay, con it nhat 50 bar de test
    placebo_events = []
    for idx in entrance_indices:
        ref_price = float(rng.uniform(price_min, price_max))
        direction = rng.choice(["high", "low"])
        b = broken_at(idx, ref_price, direction, close)
        if b < n and tick_volume[b] >= median_volume:
            placebo_events.append((b, direction))
    print(f"So muc gia ngau nhien thuc su bi pha VA volume cao tai bar pha (PLACEBO): {len(placebo_events)} "
          f"(tren tong {N_RANDOM_LEVELS} muc thu)")

    section("H1 (placebo dung chuan G1) - MFE chuan hoa ATR: swing that (REAL) vs muc gia ngau nhien (PLACEBO)")
    for Nn in N_LIST:
        real_vals = np.array([v for (b, d) in real_events if (v := mfe_normalized(b, d, Nn, high, low, close, atr, n)) is not None])
        placebo_vals = np.array([v for (b, d) in placebo_events if (v := mfe_normalized(b, d, Nn, high, low, close, atr, n)) is not None])
        u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
        t_stat, t_p = stats.ttest_ind(real_vals, placebo_vals, equal_var=False, alternative="greater")
        print(f"\nN={Nn}: REAL (swing that) n={len(real_vals)}, mean_MFE/ATR={real_vals.mean():.4f}, median={np.median(real_vals):.4f}")
        print(f"       PLACEBO (muc ngau nhien) n={len(placebo_vals)}, mean_MFE/ATR={placebo_vals.mean():.4f}, median={np.median(placebo_vals):.4f}")
        print(f"       Chenh lech: {real_vals.mean() - placebo_vals.mean():+.4f} ATR")
        print(f"       Mann-Whitney (REAL > PLACEBO): p={u_p:.3e}   Welch t-test: p={t_p:.3e}")


if __name__ == "__main__":
    main()
