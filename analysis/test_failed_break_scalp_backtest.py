"""Backtest failed-break scalp (gia PHA QUA bien 1 range roi RUT LAI vao trong)
— mode thu 3 trong bo "mode-selection scalping", theo de xuat Mduc 2026-07-09.
GAN VOI G2 nhat trong 4 mode de xuat (G2 = fade SAU KHI swing bi pha, da
Reject dut diem percentile 0/200) — vi vay ap muc nghi ngo cao nhat.

KET LUAN: KHONG du bang chung, CHUA dua vao forward-log. Mau qua nho (n=221
so voi 3.491 cua range-revert), khong co y nghia thong ke (permutation
p=0,21), va DE VO truoc outlier (chi can loai 2 lenh thang lon nhat, avg_R
tu +0,0111 xuong -0,0011) — dung dang canh bao da thay o Z7.

PHAT HIEN PHU CO GIA TRI (du mode chinh khong dat): so sanh "M1 reclaim
THO (khong loc M5)" avg_R=-0,1599 (rat te, dung "wick folklore" da canh
bao) vs "M1 reclaim + M5-confirm" avg_R=+0,0111 (van khong du manh, nhung
CHIEU CAI THIEN ro rang va nhat quan) — xac nhan dinh luong gia tri cua
buoc loc M5 (rule 3b) da dung o sniper_micro, dang cho thay tac dung o
ca mode khac. Dang cho: co the them M5-confirm nay vao range-revert (chua
test rieng o do) de xem co cai thien them khong.

Epistemic label: [Rejected/chua du bang chung — KHONG dua vao live].
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

REJECT_FRAC = 0.4
BUFFER = 0.3
MAX_HOLD_MIN = 60
W = 30
MIN_RANGE_W, MAX_RANGE_W = 3, 15
TP_FRAC = 0.25
TOL = 1.5


def load_m1():
    m1 = pd.read_csv(DATA_DIR / "xauusd_m1.csv", parse_dates=["time"])
    m1["time"] = pd.to_datetime(m1["time"], utc=True)
    return m1.set_index("time")


def run_backtest(m1i):
    high = m1i["high"].values
    low = m1i["low"].values
    close = m1i["close"].values
    openp = m1i["open"].values
    n = len(m1i)
    idx = m1i.index

    trades = []
    for i in range(W + 5, n - MAX_HOLD_MIN - 2, 5):
        window_high = high[i - W:i]
        window_low = low[i - W:i]
        range_high = window_high.max()
        range_low = window_low.min()
        range_width = range_high - range_low
        if range_width < MIN_RANGE_W or range_width > MAX_RANGE_W:
            continue
        window_close = close[i - W:i]
        range_held = np.all(window_close <= range_high + TOL) and np.all(window_close >= range_low - TOL)
        if not range_held:
            continue

        bh, bl, bc = high[i], low[i], close[i]
        break_top = bh > range_high
        break_bottom = bl < range_low
        m5_high = high[i - 4:i + 1].max()
        m5_low = low[i - 4:i + 1].min()
        m5_close = close[i]
        m5_range = m5_high - m5_low

        if break_top and not break_bottom:
            reclaim = bc <= range_high
            m5_reject = (m5_high - m5_close) >= REJECT_FRAC * m5_range if m5_range > 0 else False
            failed_break = reclaim and m5_reject
            direction = -1
            entry = openp[i + 1]
            sl = bh + BUFFER
            sl_dist = sl - entry
            if sl_dist <= 0:
                continue
            tp = range_high - TP_FRAC * range_width
        elif break_bottom and not break_top:
            reclaim = bc >= range_low
            m5_reject = (m5_close - m5_low) >= REJECT_FRAC * m5_range if m5_range > 0 else False
            failed_break = reclaim and m5_reject
            direction = 1
            entry = openp[i + 1]
            sl = bl - BUFFER
            sl_dist = entry - sl
            if sl_dist <= 0:
                continue
            tp = range_low + TP_FRAC * range_width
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
        trades.append({"time": idx[i], "failed_break": failed_break, "reclaim_only": reclaim,
                        "outcome": outcome, "r_mult": r_mult})

    return pd.DataFrame(trades)


if __name__ == "__main__":
    m1i = load_m1()
    df = run_backtest(m1i)
    sub_true = df[df["failed_break"] == True].reset_index(drop=True)
    sub_false = df[df["failed_break"] == False]
    sub_reclaim_no_m5 = df[df["reclaim_only"] & ~df["failed_break"]]

    n_ = len(sub_true)
    mean_r = sub_true["r_mult"].mean()
    se_r = sub_true["r_mult"].std() / np.sqrt(n_)
    print(f"failed_break=True: n={n_} avg_R={mean_r:+.4f} SE={se_r:.4f} (t~{mean_r/se_r:.2f})")
    print(f"reclaim tho, KHONG M5-confirm: n={len(sub_reclaim_no_m5)} avg_R={sub_reclaim_no_m5['r_mult'].mean():+.4f}")

    n_outlier = max(1, int(n_ * 0.01))
    sorted_r = sub_true["r_mult"].sort_values(ascending=False)
    rest = sub_true.drop(sorted_r.head(n_outlier).index)
    print(f"[Outlier] loai top {n_outlier} lenh: avg_R {mean_r:+.4f} -> {rest['r_mult'].mean():+.4f}")

    s = sub_true.sort_values("time").reset_index(drop=True)
    half = len(s) // 2
    print(f"[Split-half] nua dau avg_R={s.iloc[:half]['r_mult'].mean():+.4f}, "
          f"nua sau avg_R={s.iloc[half:]['r_mult'].mean():+.4f}")

    rng = np.random.default_rng(42)
    observed = sub_true["r_mult"].mean() - sub_false["r_mult"].mean()
    all_r = pd.concat([sub_true["r_mult"], sub_false["r_mult"]]).values
    n_true = len(sub_true)
    diffs = np.array([(lambda p: p[:n_true].mean() - p[n_true:].mean())(rng.permutation(all_r))
                       for _ in range(3000)])
    p_value = (diffs >= observed).mean()
    print(f"[Permutation] observed diff={observed:+.4f}, p={p_value:.4f}")
