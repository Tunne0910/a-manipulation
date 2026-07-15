"""
Nhom Z7 (2026-07-07) - Huong NGUOC cua G2: DI THEO breakout (continuation) thay vi fade.
Y tuong sinh ra tu chinh phat hien Z6: "filter volume-thap dang chon dung nhung cu pha vo
co xu huong DI TIEP manh hon trung binh" (fade nam percentile 0/200 duoi placebo).

Giu NGUYEN moi thu cua test_group_z6_g2_placebo_check.py (cung entry set: swing bi pha +
tick_volume < median; cung SL_MULT=2.0xATR; cung cua so 5 bar; cung placebo N=200 giu dung
ty le long/short; cung seed) - CHI doi 2 cho:
1. Huong: cont_dir = +1 neu swing HIGH bi pha (long theo breakout), -1 neu swing LOW bi pha
   (short theo breakout) - NGUOC voi fade_dir goc.
2. Y nghia "reversed_now" (close quay lai qua muc swing da pha): voi continuation day la
   THESIS THAT BAI (breakout khong tiep dien) -> THOAT SOM tai close hien tai (khong phai
   chot loi nhu ban fade). PnL = (exit - entry) * cont_dir cho MOI truong hop de nhat quan dau.
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
REVERSAL_WINDOW = 5
ATR_PERIOD = 14
SL_MULT = 2.0
RANDOM_SEED = 42
N_DRAWS = 200


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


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

    def simulate_continuation(break_bar, price, direction, atr_val, sl_mult):
        """DOI CHO 1: cont_dir nguoc fade_dir goc. DOI CHO 2: reversed_now = thesis that bai
        -> thoat som tai close (voi fade goc do la chot loi). Con lai giu nguyen Z6."""
        if break_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        cont_dir = 1 if direction == "high" else -1
        entry_price = close[break_bar]
        sl_dist = sl_mult * atr_val
        sl_price = entry_price - cont_dir * sl_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        for j in range(break_bar + 1, window_end + 1):
            if cont_dir == 1:
                if low[j] <= sl_price:
                    return (sl_price - entry_price) * cont_dir
            else:
                if high[j] >= sl_price:
                    return (sl_price - entry_price) * cont_dir
            # close quay lai qua muc swing da pha = breakout that bai -> thoat som
            reversed_now = (close[j] < price) if direction == "high" else (close[j] > price)
            if reversed_now:
                return (close[j] - entry_price) * cont_dir
        exit_price = close[window_end]
        return (exit_price - entry_price) * cont_dir

    records_full = []
    for i, p, b, direction in all_breaks:
        vol = tick_volume[b]
        if b + 1 >= n or atr[b] <= 0 or np.isnan(atr[b]):
            continue
        if vol >= median_volume:
            continue
        records_full.append((p, b, direction, atr[b]))

    n_events = len(records_full)
    n_long = sum(1 for r in records_full if r[2] == "high")   # long = DI THEO swing-high bi pha
    n_short = n_events - n_long
    print(f"G2-continuation (volume thap): n={n_events}  "
          f"long(theo swing-high bi pha)={n_long}  short(theo swing-low bi pha)={n_short}")

    Rs_real = []
    for p, b, direction, atr_val in records_full:
        pnl = simulate_continuation(b, p, direction, atr_val, SL_MULT)
        if pnl is not None:
            Rs_real.append(pnl / (SL_MULT * atr_val))
    Rs_real = np.array(Rs_real)
    print(f"Continuation THAT (SL_MULT=2.0): R gop TB={Rs_real.mean():+.4f}R  "
          f"win={100*(Rs_real>0).mean():.1f}%\n")

    # Placebo y het Z6: random bar, giu dung ty le long/short cua chien luoc continuation,
    # ref_price = entry (khong co swing that), cung co che thoat continuation.
    valid_idx = np.where((atr > 0) & ~np.isnan(atr))[0]
    valid_idx = valid_idx[valid_idx + REVERSAL_WINDOW + 1 < n]

    def simulate_continuation_random(break_bar, direction, atr_val):
        cont_dir = 1 if direction == "high" else -1
        entry_price = close[break_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - cont_dir * sl_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        ref_price = entry_price  # placebo: khong co "gia swing" that, dung entry lam moc
        for j in range(break_bar + 1, window_end + 1):
            if cont_dir == 1:
                if low[j] <= sl_price:
                    return (sl_price - entry_price) * cont_dir / sl_dist
            else:
                if high[j] >= sl_price:
                    return (sl_price - entry_price) * cont_dir / sl_dist
            reversed_now = (close[j] < ref_price) if direction == "high" else (close[j] > ref_price)
            if reversed_now:
                return (close[j] - entry_price) * cont_dir / sl_dist
        exit_price = close[window_end]
        return (exit_price - entry_price) * cont_dir / sl_dist

    means = []
    rng_master = np.random.default_rng(2026)
    seeds = rng_master.integers(0, 10_000_000, size=N_DRAWS)
    for sd in seeds:
        rng = np.random.default_rng(int(sd))
        idx = rng.choice(valid_idx, size=n_events, replace=False)
        directions = ["high"] * n_long + ["low"] * n_short
        rng.shuffle(directions)
        Rs = []
        for i, d in zip(idx, directions):
            r = simulate_continuation_random(i, d, atr[i])
            if r is not None:
                Rs.append(r)
        means.append(np.mean(Rs))
    means = np.array(means)

    percentile = (means <= Rs_real.mean()).mean() * 100
    print(f"Phan phoi null (N={N_DRAWS}, random bar, DUNG ty le long/short {n_long}/{n_short}):")
    print(f"  Mean: {means.mean():+.4f}R  Median: {np.median(means):+.4f}R  Std: {means.std():.4f}R")
    print(f"  Percentile 5/25/50/75/95: {np.percentile(means,[5,25,50,75,95])}")
    print(f"\nContinuation THAT nam o percentile {percentile:.1f} trong phan phoi null nay")
    print(f"(Doi chieu Z6: FADE cung entry set nam o percentile 0.0/200 — te nhat co the)")
    if percentile < 50:
        print("  -> Continuation THAP HON hoac bang trung vi random")
    else:
        print("  -> Continuation CAO HON trung vi random")


if __name__ == "__main__":
    main()
