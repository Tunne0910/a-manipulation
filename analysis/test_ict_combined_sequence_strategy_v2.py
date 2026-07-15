"""Test ICT/SMC nhu 1 CHUOI LAP RAP that (khong phai tung manh doc lap - Mduc chi ra
dung: lan truoc test OB/FVG/OTE roi ket luan rieng le la SAI CACH, vi ICT/SMC day
nhu 1 trinh tu lien ket. Da research lai dung trinh tu qua web 2026-07-10:

  1. Xac dinh liquidity pool (swing high/low chua bi pha).
  2. Cho SWEEP: gia xuyen qua pool (wick), dong cua quay lai trong (dung lai dinh
     nghia + code E1/G1 - KHONG doi).
  3. Sau sweep, cho DISPLACEMENT: di chuyen manh (impulsive) NGUOC huong sweep
     (vd sweep high -> ky vong displacement giam) - day la Market Structure
     Shift/CHoCH.
  4. Trong displacement, xac dinh ORDER BLOCK (nen doi nghich cuoi truoc
     displacement, dung lai dinh nghia OB da test rieng).
  5. Cho gia HOI VE lai vung OB do (retest) - day moi la diem VAO LENH.
  6. SL: ngay sau muc cuc tri cua chinh cu sweep (dung ICT: "invalidate neu gia
     quay lai vuot qua diem sweep") + buffer nho.
  7. TP: LIQUIDITY POOL DOI DIEN gan nhat (swing nguoc huong chua bi pha, gan
     nhat tinh tu entry) - dung ICT: "target la pool thanh khoan phia doi dien".
  8. Sizing: KHONG test rieng (ICT dung fixed 1-2% chuan nganh, khong phai phat
     minh rieng cua ICT - khong can test, day la sizing chung da co trong
     phase2_conviction_risk_sizing.md).

(v2: viet lai qua bash heredoc, sua bug bien "sl_price" bi trung ten voi bien SL
cua tung lenh gay TypeError - da doi ten thanh stop_price/stop_price_pb.)

Du lieu: data/xauusd_h1.csv, loc >=2017-02-27 (dong bo E1/G1/G2/OB/FVG/OTE).
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SEED = 42

BREAK_MIN_PCT = 0.0005
DISPLACEMENT_WINDOW = 30
IMPULSE_K = 3
IMPULSE_ATR_MULT = 1.5
OB_LOOKBACK = 5
RETEST_WINDOW = 200
MAX_HOLD = 300
SL_BUFFER_ATR = 0.1


def load_h1():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    return df


def atr14(o, h, l, c):
    tr = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    atr = np.full(len(c), np.nan)
    roll = pd.Series(tr).rolling(14).mean().values
    atr[14:] = roll[13:]
    return atr


def rigor(label, arr, times=None):
    arr = np.asarray(arr, dtype=float)
    n = len(arr)
    if n == 0:
        print(f"{label}: n=0")
        return
    mean_ = arr.mean()
    win_rate = (arr > 0).mean() * 100
    n_out = max(1, int(n * 0.01))
    order = np.argsort(arr)[::-1]
    rest = np.delete(arr, order[:n_out])
    line = f"{label}: n={n}  mean_R={mean_:+.4f}  win%={win_rate:.1f}  [outlier-check top {n_out}]->{rest.mean():+.4f}"
    if times is not None:
        order_t = np.argsort(times)
        arr_t = arr[order_t]
        half = n // 2
        line += f"  [split-half] {arr_t[:half].mean():+.4f}/{arr_t[half:].mean():+.4f}"
    print(line)


def find_nearest_unbroken_target(entry_idx, entry_price, direction, sh_idx, sh_price,
                                  sl_idx, sl_price, sh_broken, sl_broken, close):
    if direction == 1:
        candidates = [(p, i) for i, p, b in zip(sh_idx, sh_price, sh_broken)
                      if i < entry_idx and p > entry_price and b > entry_idx]
        if not candidates:
            return None
        return min(candidates, key=lambda x: x[0])[0]
    else:
        candidates = [(p, i) for i, p, b in zip(sl_idx, sl_price, sl_broken)
                      if i < entry_idx and p < entry_price and b > entry_idx]
        if not candidates:
            return None
        return max(candidates, key=lambda x: x[0])[0]


def simulate_trade(entry_idx, entry_price, sl_price, tp_price, direction, high, low, close, n):
    risk = abs(entry_price - sl_price)
    if risk <= 0:
        return None
    reward = abs(tp_price - entry_price)
    for j in range(entry_idx + 1, min(entry_idx + 1 + MAX_HOLD, n)):
        if direction == 1:
            hit_sl = low[j] <= sl_price
            hit_tp = high[j] >= tp_price
        else:
            hit_sl = high[j] >= sl_price
            hit_tp = low[j] <= tp_price
        if hit_sl and hit_tp:
            return -1.0
        if hit_sl:
            return -1.0
        if hit_tp:
            return reward / risk
    j_cap = min(entry_idx + MAX_HOLD, n - 1)
    mtm = direction * (close[j_cap] - entry_price)
    return mtm / risk


def main():
    df = load_h1()
    o, h, l, c = (df[col].values for col in ["open", "high", "low", "close"])
    n = len(df)
    atr = atr14(o, h, l, c)
    times_all = df["time"].values.astype("int64")
    print(f"H1 data (>={CUTOFF.date()}): {n} bar")

    is_sh, is_sl = find_fractals(h, l)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]
    sh_price = h[sh_idx]
    sl_price = l[sl_idx]
    sh_broken = np.array([broken_at(i, p, "high", c) for i, p in zip(sh_idx, sh_price)])
    sl_broken = np.array([broken_at(i, p, "low", c) for i, p in zip(sl_idx, sl_price)])

    trades = []
    used_entry_bars = set()

    def process_swings(swing_idx, swing_price, broken, kind):
        for k, (s_idx, s_price, s_broken) in enumerate(zip(swing_idx, swing_price, broken)):
            search_end = min(s_idx + 1 + 500, n)
            sweep_conf, sweep_extreme = None, None
            for j in range(s_idx + 1, search_end):
                if j + 1 >= n:
                    break
                if kind == "high":
                    broke = h[j] >= s_price * (1 + BREAK_MIN_PCT)
                else:
                    broke = l[j] <= s_price * (1 - BREAK_MIN_PCT)
                if not broke:
                    continue
                if kind == "high":
                    back_same, back_next = c[j] < s_price, c[j + 1] < s_price
                else:
                    back_same, back_next = c[j] > s_price, c[j + 1] > s_price
                if back_same:
                    sweep_conf = j
                elif back_next:
                    sweep_conf = j + 1
                else:
                    continue
                sweep_extreme = h[j] if kind == "high" else l[j]
                break
            if sweep_conf is None:
                continue
            direction = -1 if kind == "high" else 1

            disp_idx = None
            for i in range(sweep_conf, min(sweep_conf + DISPLACEMENT_WINDOW, n - IMPULSE_K - 1)):
                if np.isnan(atr[i]) or atr[i] <= 0:
                    continue
                net_move = c[i + IMPULSE_K] - c[i]
                if direction == 1 and net_move >= IMPULSE_ATR_MULT * atr[i]:
                    disp_idx = i
                    break
                if direction == -1 and net_move <= -IMPULSE_ATR_MULT * atr[i]:
                    disp_idx = i
                    break
            if disp_idx is None:
                continue

            ob_idx = None
            for b in range(disp_idx, max(disp_idx - OB_LOOKBACK, -1), -1):
                bar_color = 1 if c[b] > o[b] else (-1 if c[b] < o[b] else 0)
                if bar_color == -direction:
                    ob_idx = b
                    break
            if ob_idx is None:
                continue
            ob_hi, ob_lo = h[ob_idx], l[ob_idx]

            entry_idx = None
            for j in range(disp_idx + IMPULSE_K + 1, min(disp_idx + IMPULSE_K + 1 + RETEST_WINDOW, n)):
                if l[j] <= ob_hi and h[j] >= ob_lo:
                    entry_idx = j
                    break
            if entry_idx is None or entry_idx in used_entry_bars:
                continue
            entry_price = c[entry_idx]

            if np.isnan(atr[entry_idx]) or atr[entry_idx] <= 0:
                continue
            buffer = SL_BUFFER_ATR * atr[entry_idx]
            stop_price = sweep_extreme + buffer if direction == -1 else sweep_extreme - buffer

            tp_price = find_nearest_unbroken_target(entry_idx, entry_price, direction,
                                                      sh_idx, sh_price, sl_idx, sl_price,
                                                      sh_broken, sl_broken, c)
            if tp_price is None:
                continue

            r = simulate_trade(entry_idx, entry_price, stop_price, tp_price, direction, h, l, c, n)
            if r is None:
                continue
            trades.append((entry_idx, r, direction))
            used_entry_bars.add(entry_idx)

    process_swings(sh_idx, sh_price, sh_broken, "high")
    process_swings(sl_idx, sl_price, sl_broken, "low")

    if not trades:
        print("KHONG co trade nao thoa toan bo chuoi dieu kien.")
        return
    entry_idxs = np.array([t[0] for t in trades])
    real_R = np.array([t[1] for t in trades])
    dirs = np.array([t[2] for t in trades])
    times = times_all[entry_idxs]

    print(f"\nSo trade THOA DU CA CHUOI (sweep->displacement->OB->retest->SL/TP tu lieu che): n={len(trades)}")
    print(f"  (LONG: {(dirs==1).sum()}, SHORT: {(dirs==-1).sum()})")
    rigor("ICT combined-sequence strategy (R-multiple that)", real_R, times)

    rng = np.random.default_rng(SEED)
    pool = np.array([j for j in range(20, n - MAX_HOLD - 1) if j not in used_entry_bars])
    n_placebo = min(len(trades), len(pool))
    chosen = rng.choice(pool, size=n_placebo, replace=False)
    placebo_dirs = rng.choice([1, -1], size=n_placebo, p=[(dirs == 1).mean(), (dirs == -1).mean()])
    placebo_R = []
    for eidx, pdir in zip(chosen, placebo_dirs):
        if np.isnan(atr[eidx]) or atr[eidx] <= 0:
            continue
        entry_price = c[eidx]
        sl_dist = atr[eidx] * rng.uniform(0.5, 3.0)
        stop_price_pb = entry_price - pdir * sl_dist
        tp_price = find_nearest_unbroken_target(eidx, entry_price, pdir, sh_idx, sh_price,
                                                  sl_idx, sl_price, sh_broken, sl_broken, c)
        if tp_price is None:
            continue
        r = simulate_trade(eidx, entry_price, stop_price_pb, tp_price, pdir, h, l, c, n)
        if r is not None:
            placebo_R.append(r)
    placebo_R = np.array(placebo_R)
    rigor("Placebo (bar+huong ngau nhien, CUNG thuat toan tim TP)", placebo_R)

    observed = real_R.mean() - placebo_R.mean()
    allv = np.concatenate([real_R, placebo_R])
    n_real = len(real_R)
    diffs = np.array([
        (lambda p: p[:n_real].mean() - p[n_real:].mean())(rng.permutation(allv))
        for _ in range(3000)
    ])
    p_value = min((diffs >= observed).mean(), (diffs <= observed).mean()) * 2
    print(f"\n  [Permutation real vs placebo] observed diff={observed:+.4f}, p={p_value:.4f}")


if __name__ == "__main__":
    main()
