"""
Nhom Z7b (2026-07-07) - 3 kiem tra bat buoc truoc khi tin Z7 (G2-continuation +0.0336R,
percentile 100/200) — dung 3 loai kiem tra da tung bat duoc 3 false positive cua du an
(Nhom R ML, Z4 extend-if-momentum, wick_ratio_down):
1. Tap trung theo thoi gian: R gop theo NAM + loai giai doan ATH-crash 2026-01-25..2026-03-15.
2. Outlier/tail: top 10 lenh thang lon nhat; R gop sau khi loai top 1% / top 5% lenh thang.
3. Split-half theo thoi gian: moc giua khoang du lieu, moi nua tinh R gop + placebo N=200
   RIENG (giu ty le long/short RIENG cua tung nua, bar placebo rut trong DUNG nua do).

Entry set + logic exit lay NGUYEN tu test_group_z7_g2_continuation.py — khong doi gi.
Chi R GOP (chua chi phi) — muc dich: edge co THAT va ON DINH khong, chi phi tinh sau.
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
N_DRAWS = 200
# tz-naive vi tr_time dung tu df["time"].values (numpy datetime64, mat tz)
CRASH_START = pd.Timestamp("2026-01-25")
CRASH_END = pd.Timestamp("2026-03-15")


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
    times = df["time"].values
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

    all_breaks = (collect_breaks(sh_idx, high[sh_idx], "high")
                  + collect_breaks(sl_idx, low[sl_idx], "low"))

    def simulate_continuation(break_bar, price, direction, atr_val, sl_mult):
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

    # R tung lenh + thoi gian break bar
    trades = []  # (time, direction, R)
    for p, b, direction, atr_val in records_full:
        pnl = simulate_continuation(b, p, direction, atr_val, SL_MULT)
        if pnl is not None:
            trades.append((pd.Timestamp(times[b]), b, direction, pnl / (SL_MULT * atr_val)))
    tr_time = np.array([t[0] for t in trades])
    tr_bar = np.array([t[1] for t in trades])
    tr_dir = np.array([t[2] for t in trades])
    tr_R = np.array([t[3] for t in trades])
    print(f"Tong: n={len(tr_R)}  R gop TB={tr_R.mean():+.4f}R  win={100*(tr_R>0).mean():.1f}% "
          f"(doi chieu Z7: +0.0336R)\n")

    # ============ 1. TAP TRUNG THEO THOI GIAN ============
    print("=== 1. R gop theo NAM ===")
    years = np.array([t.year for t in tr_time])
    for y in sorted(set(years)):
        m = years == y
        print(f"  {y}: n={m.sum():4d}  R gop TB={tr_R[m].mean():+.4f}R  "
              f"win={100*(tr_R[m]>0).mean():.1f}%")
    in_crash = (tr_time >= CRASH_START) & (tr_time <= CRASH_END)
    ex = ~in_crash
    print(f"\n  Giai doan ATH-crash 2026-01-25..2026-03-15: n={in_crash.sum()} trade, "
          f"R gop TB={tr_R[in_crash].mean():+.4f}R" if in_crash.sum() else
          "\n  Khong co trade nao trong giai doan ATH-crash")
    print(f"  LOAI BO giai doan crash: n={ex.sum()}  R gop TB={tr_R[ex].mean():+.4f}R  "
          f"(toan mau: {tr_R.mean():+.4f}R)")

    # ============ 2. OUTLIER / TAIL ============
    print("\n=== 2. Outlier / tail ===")
    order = np.argsort(tr_R)[::-1]
    print("  Top 10 lenh thang lon nhat (R):",
          np.round(tr_R[order[:10]], 3).tolist())
    for pct in (0.01, 0.05):
        k = int(np.ceil(len(tr_R) * pct))
        trimmed = tr_R[order[k:]]  # bo k lenh R lon nhat
        print(f"  Loai top {int(pct*100)}% ({k} lenh) thang lon nhat: "
              f"R gop TB={trimmed.mean():+.4f}R  (con {'DUONG' if trimmed.mean() > 0 else 'AM'})")

    # ============ 3. SPLIT-HALF THEO THOI GIAN ============
    print("\n=== 3. Split-half theo thoi gian (placebo rieng tung nua) ===")
    mid_time = pd.Timestamp(times[0]) + (pd.Timestamp(times[-1]) - pd.Timestamp(times[0])) / 2
    print(f"  Moc giua khoang du lieu: {mid_time}")
    mid_bar = np.searchsorted(times, np.datetime64(mid_time))

    valid_idx_all = np.where((atr > 0) & ~np.isnan(atr))[0]
    valid_idx_all = valid_idx_all[valid_idx_all + REVERSAL_WINDOW + 1 < n]

    def simulate_continuation_random(break_bar, direction, atr_val):
        cont_dir = 1 if direction == "high" else -1
        entry_price = close[break_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - cont_dir * sl_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        ref_price = entry_price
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

    rng_master = np.random.default_rng(2026)
    for half_name, mask_half, idx_lo, idx_hi in [
        ("Nua DAU  (2017-02-27 -> moc giua)", tr_bar < mid_bar, 0, mid_bar),
        ("Nua SAU  (moc giua -> 2026-07)", tr_bar >= mid_bar, mid_bar, n),
    ]:
        R_half = tr_R[mask_half]
        dir_half = tr_dir[mask_half]
        n_half = len(R_half)
        n_long_h = int((dir_half == "high").sum())
        n_short_h = n_half - n_long_h
        real_mean = R_half.mean()

        pool = valid_idx_all[(valid_idx_all >= idx_lo) & (valid_idx_all < idx_hi)]
        means = []
        seeds = rng_master.integers(0, 10_000_000, size=N_DRAWS)
        for sd in seeds:
            rng = np.random.default_rng(int(sd))
            idx = rng.choice(pool, size=n_half, replace=False)
            directions = ["high"] * n_long_h + ["low"] * n_short_h
            rng.shuffle(directions)
            Rs = [simulate_continuation_random(i, d, atr[i]) for i, d in zip(idx, directions)]
            Rs = [r for r in Rs if r is not None]
            means.append(np.mean(Rs))
        means = np.array(means)
        percentile = (means <= real_mean).mean() * 100
        print(f"\n  {half_name}: n={n_half} (long/short={n_long_h}/{n_short_h})")
        print(f"    R gop TB={real_mean:+.4f}R  win={100*(R_half>0).mean():.1f}%")
        print(f"    Null (N={N_DRAWS}, bar trong dung nua nay): mean={means.mean():+.4f}R  "
              f"std={means.std():.4f}R  p95={np.percentile(means,95):+.4f}R")
        print(f"    -> percentile {percentile:.1f}/200")


if __name__ == "__main__":
    main()
