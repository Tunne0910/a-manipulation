"""Kiem chung DO TRE THUC THI (execution lag) — buoc 2 sau khi test_range_revert_
trend_filter_recheck.py bac bo gia thuyet "trend gia dang range" (subset trending
KHONG te hon subset ranging trong backtest goc, avg_R gan nhu bang nhau).

Cau hoi that: backtest goc gia dinh vao lenh NGAY (entry = gia mo cua nen KE TIEP
sau tin hieu, i+1). Live thuc te: watcher chi quet moi 1 phut, tinh toan+ban thong
bao mat them vai chuc giay, roi Mduc can doc thong bao + quyet dinh + dat lenh tay —
tong do tre thuc te co the 1-3 phut ke tu luc nen rejection dong. Day moi la nghi
pham chinh cho hien tuong "8/9 tin hieu TP sai phia" quan sat duoc ngay 2026-07-09,
KHONG phai do "trend" nhu gia thuyet truoc.

Cach test: giu SL/TP CO DINH (tinh dung nhu backtest goc, tu bien range + nen
rejection tai thoi diem tin hieu i), nhung doi entry sang gia mo cua nen i+1+LAG
(LAG phut sau), roi tinh lai r_mult dua tren SL_dist/TP_dist THAT tu entry moi nay
(giong het cach mcp/range_revert_watcher.py dang lam voi entry_ref = gia live tai
luc ban). Neu ty le "TP sai phia" trong backtest o LAG=1-3 phut khop voi ty le quan
sat duoc live (~8/9 = 89%), day la bang chung manh do tre la nguyen nhan chinh.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_range_revert_scalp_backtest import (
    load_m1, TOL, REJECT_FRAC, BUFFER, MAX_HOLD_MIN, W_ESTABLISH, W_CONFIRM,
    MIN_RANGE_W, MAX_RANGE_W, TP_FRAC,
)

MIN_TP_DISTANCE_LIVE = 2.0  # dong bo voi mcp/range_revert_watcher.py


def run_backtest_with_lag(m1i, lag_min, tp_frac=TP_FRAC, w_est=W_ESTABLISH,
                           w_conf=W_CONFIRM, min_w=MIN_RANGE_W, max_w=MAX_RANGE_W):
    high = m1i["high"].values
    low = m1i["low"].values
    close = m1i["close"].values
    openp = m1i["open"].values
    n = len(m1i)
    idx = m1i.index
    total_w = w_est + w_conf

    trades = []
    for i in range(total_w, n - MAX_HOLD_MIN - lag_min - 2, 5):
        est_high = high[i - total_w:i - w_conf]
        est_low = low[i - total_w:i - w_conf]
        range_high = est_high.max()
        range_low = est_low.min()
        range_width = range_high - range_low
        if range_width < min_w or range_width > max_w:
            continue

        conf_close = close[i - w_conf:i]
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
            tp = range_high - tp_frac * range_width
        elif touched_bottom and not touched_top:
            reject = (bc - bl) >= REJECT_FRAC * brange
            if not reject:
                continue
            direction = 1
            sl = bl - BUFFER
            tp = range_low + tp_frac * range_width
        else:
            continue

        # Entry TRE lag_min phut (thay vi ngay lap tuc nhu backtest goc) — dung gia
        # mo cua nen i+1+lag_min, khop voi cach entry_ref = gia live tai luc THAT SU
        # ban thong bao trong mcp/range_revert_watcher.py.
        entry_idx = i + 1 + lag_min
        entry = openp[entry_idx]

        if direction == -1:
            sl_dist = sl - entry
            tp_dist_signed = entry - tp  # duong neu tp dung phia (duoi entry)
        else:
            sl_dist = entry - sl
            tp_dist_signed = tp - entry  # duong neu tp dung phia (tren entry)

        if sl_dist <= 0:
            continue  # gia da vuot SL truoc khi kip vao lenh

        tp_side_ok = tp_dist_signed > 0
        tp_too_close = tp_dist_signed <= MIN_TP_DISTANCE_LIVE if tp_side_ok else True
        would_fire_live = tp_side_ok and not tp_too_close

        outcome = "neither"
        hold_start = entry_idx
        hold_end = min(n - 1, i + 1 + MAX_HOLD_MIN)
        for j in range(hold_start, hold_end):
            h, l = high[j], low[j]
            if direction == -1:
                hit_sl = h >= sl
                hit_tp = l <= tp
            else:
                hit_sl = l <= sl
                hit_tp = h >= tp
            if hit_sl and hit_tp:
                outcome = "both_same_bar"
                break
            elif hit_sl:
                outcome = "SL"
                break
            elif hit_tp:
                outcome = "TP"
                break

        tp_dist_abs = abs(tp_dist_signed)
        r_mult = (tp_dist_abs / sl_dist) if outcome == "TP" else (-1.0 if outcome == "SL" else 0.0)
        trades.append({
            "time": idx[i], "outcome": outcome, "sl_dist": sl_dist, "r_mult": r_mult,
            "tp_side_ok": tp_side_ok, "would_fire_live": would_fire_live,
        })

    return pd.DataFrame(trades)


def report(lag_min, df):
    n_total = len(df)
    n_wrong_side = int((~df["tp_side_ok"]).sum())
    n_would_fire = int(df["would_fire_live"].sum())
    print(f"--- LAG = {lag_min} phut --- (n tong = {n_total})")
    print(f"  TP sai phia (nhu hien tuong live 2026-07-09): {n_wrong_side} "
          f"({n_wrong_side/n_total*100:.1f}%)")
    print(f"  Se DUOC ban thong bao (qua het loc TP-side+MIN_TP_DISTANCE_LIVE): "
          f"{n_would_fire} ({n_would_fire/n_total*100:.1f}%)")
    fired = df[df.would_fire_live]
    if len(fired) > 0:
        vc = fired["outcome"].value_counts()
        tp_c, sl_c = vc.get("TP", 0), vc.get("SL", 0)
        resolved = tp_c + sl_c
        wr = tp_c / resolved * 100 if resolved > 0 else float("nan")
        print(f"  Trong so DUOC ban: winrate={wr:.1f}% avg_R={fired['r_mult'].mean():+.4f}")
    print()


if __name__ == "__main__":
    m1i = load_m1()
    print(f"M1 data: {len(m1i)} bar, {m1i.index[0]} -> {m1i.index[-1]}")
    print(f"MIN_TP_DISTANCE_LIVE = {MIN_TP_DISTANCE_LIVE}")
    print()
    for lag in [0, 1, 2, 3, 5]:
        df = run_backtest_with_lag(m1i, lag)
        report(lag, df)
