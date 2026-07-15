"""
Nhom X1 (2026-07-06) - Test cau hoi cu the tu idea "EA tu nhan dien market + da chien
luoc" cua Mduc: 2 tin hieu huong DUY NHAT tung tim duoc trong toan bo du an (G2 - fade
false-break volume thap; wick_ratio_down - continuation, Nhom S/U) co THAT SU bo sung
cho nhau qua cac regime bien dong khac nhau khong? (VD: G2 manh hon o vol cao, wick_ratio
manh hon o vol thap, hoac nguoc lai)

Day la phien ban CO CAN CU nhat de test idea "market regime switching" - dung DUNG 2
mieng ghep da Confirmed thay vi hinh dung 1 he thong nhieu chien luoc chua ton tai.

PRE-REGISTERED:
- Regime bien dong: ATR(14) hien tai / median ATR(14) rolling 200-bar truoc do - chia
  3 tercile (thap/trung/cao) dua tren PHAN VI cua ty le nay (khong phai ATR tuyet doi,
  vi ATR tuyet doi thay doi rat nhieu qua 9,5 nam - dung ty le tuong doi de so sanh cong
  bang qua thoi gian).
- G2: NGUYEN VAN logic tu test_group_q1_g2_narrow_sl.py (fade break, entry universe loc
  volume thap, SL=2xATR, exit 5-bar/dao chieu xac nhan).
- wick_ratio_down: NGUYEN VAN logic tu test_group_s1_wick_gulf_evaluation.py (quintile
  top 20%, SL=2xATR, exit 5-bar).
- Bao cao R gop TUNG tin hieu, TRONG TUNG tercile rieng - xem co dao nguoc/bo sung khong,
  KHONG tune lai bat ky tham so nao.
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(".") / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
QUINTILE = 0.20
REGIME_ROLLING = 200
N_PERMUTATION = 2000
RANDOM_SEED = 42

def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1); prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values

def permutation_p_mean(vals, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    vals = np.array(vals)
    if len(vals) < 5:
        return np.nan
    real_sum = vals.sum(); abs_vals = np.abs(vals)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(vals)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()

def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    vol_tick = df["tick_volume"].values
    n = len(df)
    atr = compute_atr(h, l, c, ATR_PERIOD)

    # Regime: ty le ATR hien tai / median ATR rolling 200-bar TRUOC do (khong look-ahead)
    atr_roll_median = pd.Series(atr).rolling(REGIME_ROLLING).median().shift(1).values
    regime_ratio = atr / atr_roll_median
    valid_regime = ~np.isnan(regime_ratio) & (atr_roll_median > 0)
    terciles = np.full(n, -1)
    q33, q66 = np.nanquantile(regime_ratio[valid_regime], [1/3, 2/3])
    terciles[valid_regime & (regime_ratio <= q33)] = 0  # thap
    terciles[valid_regime & (regime_ratio > q33) & (regime_ratio <= q66)] = 1  # trung
    terciles[valid_regime & (regime_ratio > q66)] = 2  # cao
    print(f"Nguong tercile ty le ATR/median200: q33={q33:.3f}  q66={q66:.3f}\n")

    def simulate_fade(entry_bar, fade_dir, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if fade_dir == 1:
                if l[j] <= sl_price: return -1.0
            else:
                if h[j] >= sl_price: return -1.0
        exit_price = c[window_end]
        return (exit_price - entry_price) * fade_dir / sl_dist

    # --- G2: swing break + volume thap ---
    is_sh, is_sl = find_fractals(h, l)
    sh_idx = np.where(is_sh)[0]; sl_idx = np.where(is_sl)[0]
    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, c)
            if b < n:
                breaks.append((b, direction))
        return breaks
    all_breaks = collect_breaks(sh_idx, h[sh_idx], "high") + collect_breaks(sl_idx, l[sl_idx], "low")
    median_vol = np.median(vol_tick)
    g2_events = []  # (bar, fade_dir, tercile)
    for b, direction in all_breaks:
        if b >= n or atr[b] <= 0 or np.isnan(atr[b]) or vol_tick[b] >= median_vol or terciles[b] == -1:
            continue
        fade_dir = -1 if direction == "high" else 1
        g2_events.append((b, fade_dir, terciles[b]))

    # --- wick_ratio_down: quintile top 20% ---
    total_range = h - l
    valid_range = total_range > 1e-9
    lower_wick = np.minimum(o, c) - l
    wick_down = np.where(valid_range, lower_wick / np.where(valid_range, total_range, 1), np.nan)
    q_down_thresh = np.nanquantile(wick_down[valid_range], 1 - QUINTILE)
    wick_events = []
    for b in range(n):
        if not valid_range[b] or np.isnan(wick_down[b]) or atr[b] <= 0 or np.isnan(atr[b]) or terciles[b] == -1:
            continue
        if wick_down[b] < q_down_thresh:
            continue
        wick_events.append((b, 1, terciles[b]))

    tercile_names = {0: "THAP (regime tinh)", 1: "TRUNG BINH", 2: "CAO (regime bien dong manh)"}

    for label, events in [("G2 (fade break, volume thap)", g2_events),
                          ("wick_ratio_down (continuation quintile)", wick_events)]:
        print(f"=== {label} ===")
        for t in [0, 1, 2]:
            sub = [(b, fd) for b, fd, tc in events if tc == t]
            Rs = []
            for b, fd in sub:
                r = simulate_fade(b, fd, atr[b])
                if r is not None:
                    Rs.append(r)
            Rs = np.array(Rs)
            if len(Rs) < 5:
                print(f"  Tercile {tercile_names[t]}: n={len(Rs)} qua it")
                continue
            p = permutation_p_mean(Rs)
            flag = " <-- p<0.05" if p < 0.05 else ""
            print(f"  Tercile {tercile_names[t]}: n={len(Rs)}  R gop TB={Rs.mean():+.4f}R  "
                  f"win={100*(Rs>0).mean():.1f}%  p={p:.4f}{flag}")
        print()

if __name__ == "__main__":
    main()
