"""Nhom H (moi, 2026-07-03): "High-volume breakout continuation" - phan bo sung cho G2.

G2 (Confirmed) da chung minh: swing bi pha voi volume THAP co ty le dao chieu (trong 5
bar) CAO HON volume CAO. Đay la ket qua nhi phan (dao chieu / khong dao chieu), CHUA do
duoc: trong nhom volume CAO (it dao chieu hon), gia co thuc su TIEP TUC chay theo huong
pha (momentum/continuation) nhieu hon binh thuong hay khong - day la cau hoi khac, chua
tung test.

Gia thuyet H1: swing bi pha voi volume CAO co do "chay tiep" (MFE - maximum favorable
excursion, chuan hoa theo ATR) trong N bar sau do LON HON so voi 1 bar volume cao BAT KY
(khong can la swing break) chay theo huong bar do tu di chuyen - day la doi chung PLACEBO
dung nguyen tac domain/pattern/constraint (working_rules.md #5): domain = high-volume bar
co xu huong tiep tuc (momentum chung, neu co); constraint = swing break dac thu co continuation
VUOT TREN muc domain do khong.

Dung lai swing_utils.py (find_fractals, broken_at) - KHONG doi dinh nghia so voi E1/G1/G2.

Chay: python test_group_h_continuation.py > results_group_h.txt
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


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    atr = pd.Series(tr).rolling(period).mean().values
    return atr


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    open_ = df["open"].values
    tick_volume = df["tick_volume"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)

    median_volume = np.median(tick_volume)
    print(f"So bar H1: {n}, median tick_volume: {median_volume:.1f}")

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n:
                breaks.append((i, p, b, direction))
        return breaks

    sh_breaks = collect_breaks(sh_idx, high[sh_idx], "high")
    sl_breaks = collect_breaks(sl_idx, low[sl_idx], "low")
    all_breaks = sh_breaks + sl_breaks
    print(f"Tong so su kien pha: {len(all_breaks)}")

    def mfe_normalized(break_bar, direction, Nn):
        """Maximum favorable excursion trong Nn bar SAU break_bar, huong = direction,
        chuan hoa theo ATR TAI break_bar (khong nhin truoc)."""
        window_end = min(break_bar + Nn + 1, n)
        if window_end <= break_bar + 1 or atr[break_bar] <= 0 or np.isnan(atr[break_bar]):
            return None
        if direction == "high":
            mfe = high[break_bar + 1: window_end].max() - close[break_bar]
        else:
            mfe = close[break_bar] - low[break_bar + 1: window_end].min()
        return mfe / atr[break_bar]

    # nhom REAL: swing break voi volume CAO (>= median) tai bar pha
    real_high_vol = [(b, d) for (i, p, b, d) in all_breaks if tick_volume[b] >= median_volume]
    real_low_vol = [(b, d) for (i, p, b, d) in all_breaks if tick_volume[b] < median_volume]
    print(f"So swing break volume CAO: {len(real_high_vol)}, volume THAP: {len(real_low_vol)}")

    # nhom PLACEBO: MOI bar volume CAO (khong can la swing break), huong = dau cua chinh no
    # (close[t]-close[t-1]) - kiem tra "bar volume cao co tu chay tiep theo huong no khong",
    # KHONG lien quan gi swing.
    placebo_candidates = []
    for t in range(1, n):
        if tick_volume[t] >= median_volume:
            d = "high" if close[t] > close[t - 1] else ("low" if close[t] < close[t - 1] else None)
            if d is not None:
                placebo_candidates.append((t, d))
    print(f"So bar placebo (volume cao, co huong ro rang): {len(placebo_candidates)}")

    rng = np.random.default_rng(42)
    # lay mau placebo SO LUONG BANG voi real_high_vol de so sanh cong bang (khong thien lech co mau)
    placebo_sample_idx = rng.choice(len(placebo_candidates), size=min(len(real_high_vol) * 3, len(placebo_candidates)), replace=False)
    placebo_sample = [placebo_candidates[i] for i in placebo_sample_idx]

    section("H1 - MFE chuan hoa ATR: swing break volume CAO (REAL) vs bar volume cao BAT KY (PLACEBO)")
    for Nn in N_LIST:
        real_vals = [v for (b, d) in real_high_vol if (v := mfe_normalized(b, d, Nn)) is not None]
        placebo_vals = [v for (b, d) in placebo_sample if (v := mfe_normalized(b, d, Nn)) is not None]
        real_vals = np.array(real_vals)
        placebo_vals = np.array(placebo_vals)
        u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
        t_stat, t_p = stats.ttest_ind(real_vals, placebo_vals, equal_var=False, alternative="greater")
        print(f"\nN={Nn}: real n={len(real_vals)}, mean_MFE/ATR={real_vals.mean():.4f}, median={np.median(real_vals):.4f}")
        print(f"       placebo n={len(placebo_vals)}, mean_MFE/ATR={placebo_vals.mean():.4f}, median={np.median(placebo_vals):.4f}")
        print(f"       Mann-Whitney (real > placebo): p={u_p:.3e}   Welch t-test: p={t_p:.3e}")

    section("Doi chieu: swing break volume THAP (tu G2, da biet it 'chay tiep' hon) - lam chuan so sanh")
    for Nn in N_LIST:
        low_vals = [v for (b, d) in real_low_vol if (v := mfe_normalized(b, d, Nn)) is not None]
        low_vals = np.array(low_vals)
        print(f"N={Nn}: swing break volume THAP, n={len(low_vals)}, mean_MFE/ATR={low_vals.mean():.4f}")


if __name__ == "__main__":
    main()
