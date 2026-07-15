"""Ban DA KHUNG (multi-timeframe) cua chuoi ICT/SMC - Mduc chi ra dung: ban H1-only
truoc (test_ict_combined_sequence_strategy_v2.py) la PHIEN BAN DON GIAN HOA, chua
dung ban chat phuong phap (ICT nguyen ban la top-down: HTF xac dinh bias + danh
dau liquidity pool + sweep, LTF moi xac nhan displacement/CHoCH va vao lenh).

Thiet ke MTF that:
  - HTF = H4 (resample tu H1 CUTOFF>=2017-02-27) -> xac dinh swing/liquidity pool,
    phat hien SWEEP, va la nguon TP (target = pool HTF doi dien, dung tinh than
    "target la pool thanh khoan lon hon" cua ICT).
  - LTF = M15 (du lieu rieng, 2022-04-11 -> 2026-07-06, ~4.25 nam) -> xac nhan
    DISPLACEMENT/Market Structure Shift NGAY SAU sweep H4, tim ORDER BLOCK tren
    M15, cho gia HOI VE (retest) M15 moi la diem VAO LENH. SL = ngay ngoai diem
    cuc tri sweep H4 (+ buffer theo ATR M15, vi thuc thi tren M15).
  - Chi xet cac sweep H4 xay ra TRONG khoang du lieu M15 co (2022-04-11 tro di) -
    han che thuc: mau nho hon ban H1-only (do M15 chi co ~4.25/9 nam), ghi ro.

Du lieu: data/xauusd_h1.csv (resample H4), data/xauusd_m15.csv.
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
DISPLACEMENT_WINDOW_M15 = 96   # 24h tren M15 de xac nhan displacement sau sweep H4
IMPULSE_K = 3                    # tinh theo bar M15 (~45 phut)
IMPULSE_ATR_MULT = 1.5
OB_LOOKBACK = 5                  # bar M15
RETEST_WINDOW_M15 = 200          # ~50h tren M15
MAX_HOLD_M15 = 600               # ~150h (~6 ngay) gioi han giu lenh tren M15
SL_BUFFER_ATR = 0.1


def load_h4():
    h1 = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    h1["time"] = pd.to_datetime(h1["time"], utc=True)
    h1 = h1[h1["time"] >= CUTOFF].reset_index(drop=True).set_index("time")
    h4 = h1.resample("4h").agg({"open": "first", "high": "max", "low": "min",
                                 "close": "last", "tick_volume": "sum"}).dropna()
    h4 = h4.reset_index()
    return h4


def load_m15():
    m15 = pd.read_csv(DATA_DIR / "xauusd_m15.csv", parse_dates=["time"])
    m15["time"] = pd.to_datetime(m15["time"], utc=True)
    return m15.reset_index(drop=True)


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


def find_nearest_unbroken_target(entry_time_ns, entry_price, direction, sh_idx, sh_price,
                                  sl_idx, sl_price, sh_broken_time, sl_broken_time, h4_time_ns):
    """TP = pool HTF (H4) doi dien gan nhat, da HINH THANH truoc entry_time_ns va
    CHUA bi pha tai entry_time_ns (so sanh theo THOI GIAN thuc, khong phai index,
    vi H4/M15 khac truc index)."""
    if direction == 1:
        cands = [(p, t) for t, p, bt in zip(h4_time_ns[sh_idx], sh_price, sh_broken_time)
                 if t < entry_time_ns and p > entry_price and bt > entry_time_ns]
        if not cands:
            return None
        return min(cands, key=lambda x: x[0])[0]
    else:
        cands = [(p, t) for t, p, bt in zip(h4_time_ns[sl_idx], sl_price, sl_broken_time)
                 if t < entry_time_ns and p < entry_price and bt > entry_time_ns]
        if not cands:
            return None
        return max(cands, key=lambda x: x[0])[0]


def simulate_trade_m15(entry_idx_m15, entry_price, sl_price, tp_price, direction, h, l, c, n):
    risk = abs(entry_price - sl_price)
    if risk <= 0:
        return None
    reward = abs(tp_price - entry_price)
    for j in range(entry_idx_m15 + 1, min(entry_idx_m15 + 1 + MAX_HOLD_M15, n)):
        if direction == 1:
            hit_sl, hit_tp = l[j] <= sl_price, h[j] >= tp_price
        else:
            hit_sl, hit_tp = h[j] >= sl_price, l[j] <= tp_price
        if hit_sl:
            return -1.0
        if hit_tp:
            return reward / risk
    j_cap = min(entry_idx_m15 + MAX_HOLD_M15, n - 1)
    return direction * (c[j_cap] - entry_price) / risk


def main():
    h4 = load_h4()
    m15 = load_m15()
    print(f"H4 (resample tu H1, >={CUTOFF.date()}): {len(h4)} bar, {h4['time'].iloc[0]} -> {h4['time'].iloc[-1]}")
    print(f"M15: {len(m15)} bar, {m15['time'].iloc[0]} -> {m15['time'].iloc[-1]}")

    h4o, h4h, h4l, h4c = (h4[col].values for col in ["open", "high", "low", "close"])
    h4_time_ns = h4["time"].values.astype("int64")
    n_h4 = len(h4)

    m15o, m15h, m15l, m15c = (m15[col].values for col in ["open", "high", "low", "close"])
    m15_time_ns = m15["time"].values.astype("int64")
    n_m15 = len(m15)
    atr_m15 = atr14(m15o, m15h, m15l, m15c)

    is_sh, is_sl = find_fractals(h4h, h4l)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]
    sh_price, sl_price = h4h[sh_idx], h4l[sl_idx]
    sh_broken = np.array([broken_at(i, p, "high", h4c) for i, p in zip(sh_idx, sh_price)])
    sl_broken = np.array([broken_at(i, p, "low", h4c) for i, p in zip(sl_idx, sl_price)])
    sh_broken_time = np.where(sh_broken < n_h4, h4_time_ns[np.clip(sh_broken, 0, n_h4 - 1)], np.iinfo(np.int64).max)
    sl_broken_time = np.where(sl_broken < n_h4, h4_time_ns[np.clip(sl_broken, 0, n_h4 - 1)], np.iinfo(np.int64).max)

    m15_start_time = m15_time_ns[0]

    trades = []
    used_entry_bars = set()

    def process_swings(swing_idx, swing_price, kind):
        for s_idx, s_price in zip(swing_idx, swing_price):
            search_end = min(s_idx + 1 + 200, n_h4)  # ~200 bar H4 (~33 ngay)
            sweep_conf, sweep_extreme = None, None
            for j in range(s_idx + 1, search_end):
                if j + 1 >= n_h4:
                    break
                if kind == "high":
                    broke = h4h[j] >= s_price * (1 + BREAK_MIN_PCT)
                else:
                    broke = h4l[j] <= s_price * (1 - BREAK_MIN_PCT)
                if not broke:
                    continue
                if kind == "high":
                    back_same, back_next = h4c[j] < s_price, h4c[j + 1] < s_price
                else:
                    back_same, back_next = h4c[j] > s_price, h4c[j + 1] > s_price
                if back_same:
                    sweep_conf = j
                elif back_next:
                    sweep_conf = j + 1
                else:
                    continue
                sweep_extreme = h4h[j] if kind == "high" else h4l[j]
                break
            if sweep_conf is None:
                continue

            sweep_time = h4_time_ns[sweep_conf]
            if sweep_time < m15_start_time:
                continue  # ngoai pham vi du lieu M15 - khong xac nhan LTF duoc

            # tim vi tri bat dau tren M15 tuong ung thoi gian sweep H4 xac nhan
            m15_start_idx = np.searchsorted(m15_time_ns, sweep_time, side="left")
            if m15_start_idx >= n_m15 - IMPULSE_K - 1:
                continue

            direction = -1 if kind == "high" else 1

            # DISPLACEMENT tren M15 (LTF xac nhan)
            disp_idx = None
            for i in range(m15_start_idx, min(m15_start_idx + DISPLACEMENT_WINDOW_M15, n_m15 - IMPULSE_K - 1)):
                if np.isnan(atr_m15[i]) or atr_m15[i] <= 0:
                    continue
                net_move = m15c[i + IMPULSE_K] - m15c[i]
                if direction == 1 and net_move >= IMPULSE_ATR_MULT * atr_m15[i]:
                    disp_idx = i
                    break
                if direction == -1 and net_move <= -IMPULSE_ATR_MULT * atr_m15[i]:
                    disp_idx = i
                    break
            if disp_idx is None:
                continue

            # ORDER BLOCK tren M15
            ob_idx = None
            for b in range(disp_idx, max(disp_idx - OB_LOOKBACK, -1), -1):
                bar_color = 1 if m15c[b] > m15o[b] else (-1 if m15c[b] < m15o[b] else 0)
                if bar_color == -direction:
                    ob_idx = b
                    break
            if ob_idx is None:
                continue
            ob_hi, ob_lo = m15h[ob_idx], m15l[ob_idx]

            # RETEST -> ENTRY tren M15
            entry_idx = None
            for j in range(disp_idx + IMPULSE_K + 1, min(disp_idx + IMPULSE_K + 1 + RETEST_WINDOW_M15, n_m15)):
                if m15l[j] <= ob_hi and m15h[j] >= ob_lo:
                    entry_idx = j
                    break
            if entry_idx is None or entry_idx in used_entry_bars:
                continue
            entry_price = m15c[entry_idx]
            entry_time = m15_time_ns[entry_idx]

            if np.isnan(atr_m15[entry_idx]) or atr_m15[entry_idx] <= 0:
                continue
            buffer = SL_BUFFER_ATR * atr_m15[entry_idx]
            stop_price = sweep_extreme + buffer if direction == -1 else sweep_extreme - buffer

            tp_price = find_nearest_unbroken_target(entry_time, entry_price, direction,
                                                      sh_idx, sh_price, sl_idx, sl_price,
                                                      sh_broken_time, sl_broken_time, h4_time_ns)
            if tp_price is None:
                continue

            r = simulate_trade_m15(entry_idx, entry_price, stop_price, tp_price, direction,
                                    m15h, m15l, m15c, n_m15)
            if r is None:
                continue
            trades.append((entry_idx, r, direction))
            used_entry_bars.add(entry_idx)

    process_swings(sh_idx, sh_price, "high")
    process_swings(sl_idx, sl_price, "low")

    if not trades:
        print("KHONG co trade nao thoa chuoi MTF.")
        return
    entry_idxs = np.array([t[0] for t in trades])
    real_R = np.array([t[1] for t in trades])
    dirs = np.array([t[2] for t in trades])
    times = m15_time_ns[entry_idxs]

    print(f"\nSo trade MTF (sweep H4 -> displacement/OB/retest M15 -> SL(H4 sweep)/TP(H4 pool)): n={len(trades)}")
    print(f"  (LONG: {(dirs==1).sum()}, SHORT: {(dirs==-1).sum()})")
    rigor("ICT MTF combined-sequence strategy (R-multiple that)", real_R, times)

    rng = np.random.default_rng(SEED)
    pool = np.array([j for j in range(20, n_m15 - MAX_HOLD_M15 - 1) if j not in used_entry_bars])
    n_placebo = min(len(trades), len(pool))
    chosen = rng.choice(pool, size=n_placebo, replace=False)
    placebo_dirs = rng.choice([1, -1], size=n_placebo, p=[(dirs == 1).mean(), (dirs == -1).mean()])
    placebo_R = []
    for eidx, pdir in zip(chosen, placebo_dirs):
        if np.isnan(atr_m15[eidx]) or atr_m15[eidx] <= 0:
            continue
        entry_price = m15c[eidx]
        entry_time = m15_time_ns[eidx]
        sl_dist = atr_m15[eidx] * rng.uniform(0.5, 3.0)
        stop_price_pb = entry_price - pdir * sl_dist
        tp_price = find_nearest_unbroken_target(entry_time, entry_price, pdir, sh_idx, sh_price,
                                                  sl_idx, sl_price, sh_broken_time, sl_broken_time, h4_time_ns)
        if tp_price is None:
            continue
        r = simulate_trade_m15(eidx, entry_price, stop_price_pb, tp_price, pdir, m15h, m15l, m15c, n_m15)
        if r is not None:
            placebo_R.append(r)
    placebo_R = np.array(placebo_R)
    rigor("Placebo (bar+huong ngau nhien tren M15, CUNG thuat toan tim TP H4)", placebo_R)

    if len(placebo_R) > 0:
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
