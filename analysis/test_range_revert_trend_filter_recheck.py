"""Kiem chung NGUOC bo loc NET_DRIFT (them vao mcp/range_revert_watcher.py 2026-07-10
sau khi Mduc bao "chien luoc sai hoan toan" + phat hien 8/9 tin hieu live 2026-07-09
co TP sai phia) vao chinh bai backtest GOC (test_range_revert_scalp_backtest.py).

Cau hoi can tra loi: edge do duoc trong backtest goc (reject=True, n=1995,
avg_R=+0.0776) co SONG SOT khi loai cac giai doan dang TREND THAT (net_drift cua
doan establish vuot qua NET_DRIFT_MAX_FRAC=0.5 cua range_width) hay edge do MOT
PHAN den tu chinh cac giai doan "trend gia dang range" nay?

Neu edge SONG SOT tren subset "ranging that" (khong lat dau, khong giam qua manh,
2 nua split-half van cung dau) -> cung co co so tin edge la that, bo loc NET_DRIFT
o live dang lam DUNG viec (loai tin hieu kem chat luong, khong dung vao edge that).

Neu edge CHET/lat dau tren subset ranging that, hoac song chu yeu nho subset
trending bi loai chiem ty trong lon -> xac nhan nghi ngo cua Mduc la co co so
thong ke, dong thoi giai thich RO tai sao live lai bat thuong nhieu the (8/9 sai
phia): vi phan lon tin hieu (ca live lan trong du lieu backtest) that ra la
"trend gia dang range", khong phai true mean-reversion.

Dong bo NET_DRIFT_MAX_FRAC voi mcp/range_revert_watcher.py — neu doi 1 ben phai
doi ca ben kia.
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

NET_DRIFT_MAX_FRAC = 0.5  # PHAI dong bo voi mcp/range_revert_watcher.py


def run_backtest_with_drift(m1i, tp_frac=TP_FRAC, w_est=W_ESTABLISH, w_conf=W_CONFIRM,
                             min_w=MIN_RANGE_W, max_w=MAX_RANGE_W,
                             drift_frac=NET_DRIFT_MAX_FRAC):
    high = m1i["high"].values
    low = m1i["low"].values
    close = m1i["close"].values
    openp = m1i["open"].values
    n = len(m1i)
    idx = m1i.index
    total_w = w_est + w_conf

    trades = []
    for i in range(total_w, n - MAX_HOLD_MIN - 2, 5):
        est_high = high[i - total_w:i - w_conf]
        est_low = low[i - total_w:i - w_conf]
        est_close = close[i - total_w:i - w_conf]
        range_high = est_high.max()
        range_low = est_low.min()
        range_width = range_high - range_low
        if range_width < min_w or range_width > max_w:
            continue

        net_drift = est_close[-1] - est_close[0]
        is_trending = range_width > 0 and abs(net_drift) > drift_frac * range_width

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
            direction = -1
            entry = openp[i + 1]
            sl = bh + BUFFER
            sl_dist = sl - entry
            if sl_dist <= 0:
                continue
            tp = range_high - tp_frac * range_width
        elif touched_bottom and not touched_top:
            reject = (bc - bl) >= REJECT_FRAC * brange
            direction = 1
            entry = openp[i + 1]
            sl = bl - BUFFER
            sl_dist = entry - sl
            if sl_dist <= 0:
                continue
            tp = range_low + tp_frac * range_width
        else:
            continue

        outcome = "neither"
        for j in range(i + 1, i + 1 + MAX_HOLD_MIN):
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

        tp_dist = abs(tp - entry)
        r_mult = (tp_dist / sl_dist) if outcome == "TP" else (-1.0 if outcome == "SL" else 0.0)
        trades.append({"time": idx[i], "reject": reject, "outcome": outcome,
                        "sl_dist": sl_dist, "r_mult": r_mult, "is_trending": is_trending,
                        "net_drift": net_drift, "range_width": range_width})

    return pd.DataFrame(trades)


def report(df):
    sub_true = df[df.reject == True].copy()
    n_total = len(sub_true)
    n_trending = int(sub_true["is_trending"].sum())
    n_ranging = n_total - n_trending
    print(f"Tong trade reject=True: {n_total}")
    print(f"  -> bi coi la TRENDING (se bi NET_DRIFT loai): {n_trending} ({n_trending/n_total*100:.1f}%)")
    print(f"  -> con lai RANGING THAT: {n_ranging} ({n_ranging/n_total*100:.1f}%)")
    print()

    def line(label, s):
        n_ = len(s)
        if n_ == 0:
            print(f"{label}: n=0")
            return
        vc = s["outcome"].value_counts()
        tp_c, sl_c = vc.get("TP", 0), vc.get("SL", 0)
        resolved = tp_c + sl_c
        wr = tp_c / resolved * 100 if resolved > 0 else float("nan")
        print(f"{label}: n={n_} winrate={wr:.1f}% avg_R={s['r_mult'].mean():+.4f}")

    line("TOAN BO (backtest goc, khong loc trend)", sub_true)
    line("CHI ranging that (sau khi ap NET_DRIFT filter)", sub_true[~sub_true.is_trending])
    line("CHI trending (phan bi NET_DRIFT loai)", sub_true[sub_true.is_trending])
    print()

    sub_ranging = sub_true[~sub_true.is_trending]
    if len(sub_ranging) >= 20:
        n_outlier = max(1, int(len(sub_ranging) * 0.01))
        sorted_r = sub_ranging["r_mult"].sort_values(ascending=False)
        rest = sub_ranging.drop(sorted_r.head(n_outlier).index)
        print(f"[Outlier check - subset ranging that] loai top {n_outlier} lenh thang lon nhat: "
              f"avg_R {sub_ranging['r_mult'].mean():+.4f} -> {rest['r_mult'].mean():+.4f}")

        s = sub_ranging.sort_values("time").reset_index(drop=True)
        half = len(s) // 2
        first, second = s.iloc[:half], s.iloc[half:]
        print(f"[Split-half - subset ranging that] nua dau avg_R={first['r_mult'].mean():+.4f} "
              f"(n={len(first)}), nua sau avg_R={second['r_mult'].mean():+.4f} (n={len(second)})")
    else:
        print(f"[CANH BAO] subset ranging that qua nho (n={len(sub_ranging)}) de outlier/split-half co y nghia.")


if __name__ == "__main__":
    m1i = load_m1()
    print(f"M1 data: {len(m1i)} bar, {m1i.index[0]} -> {m1i.index[-1]}")
    print(f"NET_DRIFT_MAX_FRAC = {NET_DRIFT_MAX_FRAC}")
    print()
    df = run_backtest_with_drift(m1i)
    report(df)
