"""
Nhom Z6 (2026-07-07) - Ap dung DUNG bai hoc Z5/Z5b cho G2 (manh huong con lai). G2 la
chien luoc FADE CAN BANG long/short (short sau khi swing high bi pha, long sau khi swing
low bi pha) - khac han wick_ratio_down (100% long mot chieu) - nen it de bi loi "drift dai
han cua gold" hon VE MAT LY THUYET. Kiem tra THAT bang placebo dung huong (khong dieu kien
volume thap, chi giu dung ty le long/short va n, cung co che thoat) truoc khi tin dieu do.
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

    def simulate_fade(break_bar, price, direction, atr_val, sl_mult):
        if break_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        fade_dir = -1 if direction == "high" else 1
        entry_price = close[break_bar]
        sl_dist = sl_mult * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        for j in range(break_bar + 1, window_end + 1):
            if fade_dir == 1:
                if low[j] <= sl_price:
                    return sl_price - entry_price
            else:
                if high[j] >= sl_price:
                    return entry_price - sl_price
            reversed_now = (close[j] < price) if direction == "high" else (close[j] > price)
            if reversed_now:
                return (close[j] - entry_price) * fade_dir
        exit_price = close[window_end]
        return (exit_price - entry_price) * fade_dir

    records_full = []
    for i, p, b, direction in all_breaks:
        vol = tick_volume[b]
        if b + 1 >= n or atr[b] <= 0 or np.isnan(atr[b]):
            continue
        if vol >= median_volume:
            continue
        records_full.append((p, b, direction, atr[b]))

    n_events = len(records_full)
    n_long = sum(1 for r in records_full if r[2] == "low")
    n_short = n_events - n_long
    print(f"G2 (volume thap): n={n_events}  long(fade sau swing-low)={n_long}  short(fade sau swing-high)={n_short}")

    Rs_real = []
    for p, b, direction, atr_val in records_full:
        pnl = simulate_fade(b, p, direction, atr_val, SL_MULT)
        if pnl is not None:
            Rs_real.append(pnl / (SL_MULT * atr_val))
    Rs_real = np.array(Rs_real)
    print(f"G2 THAT (SL_MULT=2.0): R gop TB={Rs_real.mean():+.4f}R  win={100*(Rs_real>0).mean():.1f}%\n")

    # Placebo: random bar lam "break_bar", GIU DUNG ty le long/short (khong dieu kien volume,
    # khong dieu kien la swing break that) - dung "gia tham chieu" = gia dong cua CHINH bar do
    # (thay vi gia swing that) de dinh nghia "reversed_now" mot cach tuong tu cong bang.
    valid_idx = np.where((atr > 0) & ~np.isnan(atr))[0]
    valid_idx = valid_idx[valid_idx + REVERSAL_WINDOW + 1 < n]

    def simulate_fade_random(break_bar, direction, atr_val):
        fade_dir = -1 if direction == "high" else 1
        entry_price = close[break_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        ref_price = entry_price  # placebo: khong co "gia swing" that, dung entry lam moc
        for j in range(break_bar + 1, window_end + 1):
            if fade_dir == 1:
                if low[j] <= sl_price:
                    return (sl_price - entry_price) / sl_dist
            else:
                if high[j] >= sl_price:
                    return (entry_price - sl_price) / sl_dist
            reversed_now = (close[j] < ref_price) if direction == "high" else (close[j] > ref_price)
            if reversed_now:
                return (close[j] - entry_price) * fade_dir / sl_dist
        exit_price = close[window_end]
        return (exit_price - entry_price) * fade_dir / sl_dist

    means = []
    rng_master = np.random.default_rng(2026)
    seeds = rng_master.integers(0, 10_000_000, size=N_DRAWS)
    for sd in seeds:
        rng = np.random.default_rng(int(sd))
        idx = rng.choice(valid_idx, size=n_events, replace=False)
        directions = ["low"] * n_long + ["high"] * n_short
        rng.shuffle(directions)
        Rs = []
        for i, d in zip(idx, directions):
            r = simulate_fade_random(i, d, atr[i])
            if r is not None:
                Rs.append(r)
        means.append(np.mean(Rs))
    means = np.array(means)

    percentile = (means <= Rs_real.mean()).mean() * 100
    print(f"Phan phoi null (N={N_DRAWS}, random bar, DUNG ty le long/short {n_long}/{n_short}):")
    print(f"  Mean: {means.mean():+.4f}R  Median: {np.median(means):+.4f}R  Std: {means.std():.4f}R")
    print(f"  Percentile 5/25/50/75/95: {np.percentile(means,[5,25,50,75,95])}")
    print(f"\nG2 THAT nam o percentile {percentile:.1f} trong phan phoi null nay")
    if percentile < 50:
        print("  -> G2 THAP HON hoac bang trung vi random - can xem lai")
    else:
        print("  -> G2 CAO HON trung vi random - it nhat khong bi drift lam gia mao hoan toan")

if __name__ == "__main__":
    main()
