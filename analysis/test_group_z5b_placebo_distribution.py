"""
Nhom Z5b (2026-07-07) - Xay phan phoi null DAY DU (200 lan random, khong phai 6 mau) cho
"long ngau nhien, n khop wick_ratio_down, cung 5-bar window" - tra loi ro: R gop that cua
wick_ratio_down (+0.0152R) nam o percentile nao trong phan phoi nay? Neu no nam o phia
THAP (gan hoac duoi trung vi), day la bang chung wick_ratio_down KHONG co gia tri dac thu
gi ca so voi chi can long ngau nhien - phai xem lai toan bo "Confirmed" status cua no.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(".") / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
N_DRAWS = 200
N_SIGNAL = 11005


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    n = len(df)
    atr = compute_atr(h, l, c, ATR_PERIOD)

    def simulate(entry_bar, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if l[j] <= sl_price:
                return -1.0
        return (c[window_end] - entry_price) / sl_dist

    valid_idx = np.where((atr > 0) & ~np.isnan(atr))[0]
    valid_idx = valid_idx[valid_idx + REVERSAL_WINDOW + 1 < n]

    means = []
    rng_master = np.random.default_rng(2026)
    seeds = rng_master.integers(0, 10_000_000, size=N_DRAWS)
    for sd in seeds:
        rng = np.random.default_rng(int(sd))
        idx = rng.choice(valid_idx, size=N_SIGNAL, replace=False)
        Rs = [simulate(i, atr[i]) for i in idx]
        Rs = [r for r in Rs if r is not None]
        means.append(np.mean(Rs))
    means = np.array(means)

    real_signal_R = 0.0152  # tu bao cao goc Nhom S/U, da xac nhan lai o Z5
    percentile = (means <= real_signal_R).mean() * 100

    print(f"Phan phoi null (N={N_DRAWS} lan random long, n khop={N_SIGNAL}, 5-bar window):")
    print(f"  Mean cua phan phoi: {means.mean():+.4f}R")
    print(f"  Median: {np.median(means):+.4f}R")
    print(f"  Std: {means.std():.4f}R")
    print(f"  Min/Max: {means.min():+.4f}R / {means.max():+.4f}R")
    print(f"  Percentile 5/25/50/75/95: {np.percentile(means,[5,25,50,75,95])}")
    print()
    print(f"wick_ratio_down THAT: R gop = {real_signal_R:+.4f}R")
    print(f"  -> nam o percentile {percentile:.1f} trong phan phoi null nay")
    print(f"  -> ty le lan random CO R THAP HON HOAC BANG tin hieu that: {percentile:.1f}%")
    if percentile < 50:
        print(f"  CANH BAO: tin hieu that THAP HON trung vi cua random -> khong co gia tri dac thu, co the con TE HON random")

if __name__ == "__main__":
    main()
