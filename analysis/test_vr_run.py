"""File nay va test_variance_ratio_regime_classifier.py TRUNG NOI DUNG (cung 1
logic) - sinh ra do loi dong bo bash-mount tam thoi luc chay (file .py chinh bi
cache cu tren shell, phai ghi truc tiep qua heredoc de chay dung). Khong xoa
duoc do quy dinh thu muc D:\\A manipulation. Xem test_variance_ratio_regime_
classifier.py la ban CHINH THUC/co docstring day du - file nay chi la ban da
CHAY THAT de lay ket qua (2026-07-10), giu lai de truy vet, khong dung tiep.
"""
import sys
from pathlib import Path
sys.path.insert(0, "/sessions/loving-eager-ptolemy/mnt/A manipulation/analysis")
import numpy as np
import pandas as pd
from test_range_revert_scalp_backtest import (
    load_m1, TOL, REJECT_FRAC, BUFFER, MAX_HOLD_MIN, W_ESTABLISH, W_CONFIRM,
    MIN_RANGE_W, MAX_RANGE_W, TP_FRAC,
)

MIN_TP_DISTANCE_LIVE = 2.0
LAG_MIN = 2
VR_Q = 5

def variance_ratio(returns, q):
    n = len(returns)
    if n < q * 4:
        return None
    mu = returns.mean()
    var_1 = ((returns - mu) ** 2).sum() / (n - 1)
    if var_1 <= 0:
        return None
    cumsum = np.concatenate([[0], np.cumsum(returns - mu)])
    q_sums = cumsum[q:] - cumsum[:-q]
    m = n - q + 1
    var_q = (q_sums ** 2).sum() / (m * q)
    return var_q / var_1

def run(m1i, lag_min=LAG_MIN, vr_q=VR_Q):
    high = m1i["high"].values
    low = m1i["low"].values
    close = m1i["close"].values
    openp = m1i["open"].values
    log_close = np.log(close)
    n = len(m1i)
    idx = m1i.index
    total_w = W_ESTABLISH + W_CONFIRM
    trades = []
    for i in range(total_w, n - MAX_HOLD_MIN - lag_min - 2, 5):
        est_high = high[i - total_w:i - W_CONFIRM]
        est_low = low[i - total_w:i - W_CONFIRM]
        range_high = est_high.max()
        range_low = est_low.min()
        range_width = range_high - range_low
        if range_width < MIN_RANGE_W or range_width > MAX_RANGE_W:
            continue
        conf_close = close[i - W_CONFIRM:i]
        range_held = np.all(conf_close <= range_high + TOL) and np.all(conf_close >= range_low - TOL)
        if not range_held:
            continue
        bh, bl, bc = high[i], low[i], close[i]
        brange = bh - bl
        if brange <= 0:
            continue
        touched_top = bh >= range_high - TOL
        touched_bottom = bl <= range_low + TOL
        if touched_top and not touched_bottom:
            reject = (bh - bc) >= REJECT_FRAC * brange
            if not reject:
                continue
            direction = -1
            sl = bh + BUFFER
            tp = range_high - TP_FRAC * range_width
        elif touched_bottom and not touched_top:
            reject = (bc - bl) >= REJECT_FRAC * brange
            if not reject:
                continue
            direction = 1
            sl = bl - BUFFER
            tp = range_low + TP_FRAC * range_width
        else:
            continue
        est_log_close = log_close[i - total_w:i - W_CONFIRM]
        est_returns = np.diff(est_log_close)
        vr = variance_ratio(est_returns, vr_q)
        if vr is None:
            continue
        entry_idx = i + 1 + lag_min
        entry = openp[entry_idx]
        if direction == -1:
            sl_dist = sl - entry
            tp_dist_signed = entry - tp
        else:
            sl_dist = entry - sl
            tp_dist_signed = tp - entry
        if sl_dist <= 0:
            continue
        tp_side_ok = tp_dist_signed > 0
        would_fire_live = tp_side_ok and tp_dist_signed > MIN_TP_DISTANCE_LIVE
        if not would_fire_live:
            continue
        outcome = "neither"
        hold_end = min(n - 1, i + 1 + MAX_HOLD_MIN)
        for j in range(entry_idx, hold_end):
            h, l = high[j], low[j]
            if direction == -1:
                hit_sl, hit_tp = h >= sl, l <= tp
            else:
                hit_sl, hit_tp = l <= sl, h >= tp
            if hit_sl and hit_tp:
                outcome = "both_same_bar"
                break
            elif hit_sl:
                outcome = "SL"
                break
            elif hit_tp:
                outcome = "TP"
                break
        r_mult = (tp_dist_signed / sl_dist) if outcome == "TP" else (-1.0 if outcome == "SL" else 0.0)
        trades.append({"time": idx[i], "vr": vr, "outcome": outcome, "r_mult": r_mult})
    return pd.DataFrame(trades)

def line(label, sub):
    n_ = len(sub)
    if n_ == 0:
        print(f"{label}: n=0")
        return
    vc = sub["outcome"].value_counts()
    tp_c, sl_c = vc.get("TP", 0), vc.get("SL", 0)
    resolved = tp_c + sl_c
    wr = tp_c / resolved * 100 if resolved > 0 else float("nan")
    print(f"{label}: n={n_} winrate={wr:.1f}% avg_R={sub['r_mult'].mean():+.4f}")

def rigor_checks(sub, label):
    print(f"\n=== Kiem chung cho subset '{label}' (n={len(sub)}) ===")
    if len(sub) < 20:
        print("[CANH BAO] n qua nho.")
        return
    n_outlier = max(1, int(len(sub) * 0.01))
    sorted_r = sub["r_mult"].sort_values(ascending=False)
    rest = sub.drop(sorted_r.head(n_outlier).index)
    print(f"[Outlier check] loai top {n_outlier}: avg_R {sub['r_mult'].mean():+.4f} -> {rest['r_mult'].mean():+.4f}")
    s = sub.sort_values("time").reset_index(drop=True)
    half = len(s) // 2
    first, second = s.iloc[:half], s.iloc[half:]
    print(f"[Split-half] dau avg_R={first['r_mult'].mean():+.4f} (n={len(first)}), sau avg_R={second['r_mult'].mean():+.4f} (n={len(second)})")
    rng = np.random.default_rng(42)
    observed = sub["r_mult"].mean()
    boot = np.array([rng.choice(sub["r_mult"].values, size=len(sub), replace=True).mean() for _ in range(3000)])
    p_le_zero = (boot <= 0).mean()
    print(f"[Bootstrap] avg_R={observed:+.4f}, ty le resample <=0: {p_le_zero*100:.1f}%")

m1i = load_m1()
print(f"M1 data: {len(m1i)} bar, {m1i.index[0]} -> {m1i.index[-1]}")
print(f"LAG_MIN={LAG_MIN}, VR_Q={VR_Q}\n")
df = run(m1i)
print(f"Tong tin hieu would_fire_live: {len(df)}")
print(f"VR distribution: min={df.vr.min():.3f} p25={df.vr.quantile(.25):.3f} median={df.vr.median():.3f} p75={df.vr.quantile(.75):.3f} max={df.vr.max():.3f}\n")
line("TOAN BO", df)
print()
terciles = df["vr"].quantile([1/3, 2/3]).values
line(f"VR THAP (<{terciles[0]:.3f})", df[df.vr < terciles[0]])
line("VR TRUNG BINH", df[(df.vr >= terciles[0]) & (df.vr < terciles[1])])
line(f"VR CAO (>={terciles[1]:.3f})", df[df.vr >= terciles[1]])
print()
line("VR < 1.0", df[df.vr < 1.0])
line("VR >= 1.0", df[df.vr >= 1.0])
print()
line("VR < 0.8", df[df.vr < 0.8])
line("VR >= 0.8", df[df.vr >= 0.8])
rigor_checks(df[df.vr >= 0.8], "VR >= 0.8")
rigor_checks(df[df.vr >= 1.0], "VR >= 1.0")
