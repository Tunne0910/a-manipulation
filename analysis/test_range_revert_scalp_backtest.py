"""Backtest range-revert scalp (fade tai bien 1 RANGE CHUA TUNG BI PHA) — mode
thu 2 trong bo "mode-selection scalping" (sau sniper_micro/scalp_bidir), theo
de xuat cua Mduc 2026-07-09. KHAC G2 (da Reject dut diem, percentile 0/200):
G2 la fade SAU KHI 1 swing DA bi pha; day la fade TAI bien 1 range CON
NGUYEN VEN (chua tung bi pha trong window nhin lai).

SUA LOI QUAN TRONG (2026-07-09, phat hien boi Claude Code khi build
mcp/range_revert_watcher.py): ban dau `range_held` tinh range_high/range_low
VA kiem tra close deu tu CUNG 1 window — day la TAUTOLOGY TOAN HOC (close cua
bat ky bar nao trong window LUON nam trong [min(low), max(high)] cua chinh
window do, ke ca voi du lieu trending manh khong phai range that — da verify
bang vi du cu the). Nghia la dieu kien "range chua bi pha" KHONG thuc su loc
duoc gi ca trong ban dau.

DA SUA: tach window thanh 2 nua DOC LAP — W_ESTABLISH (nua cu, dinh nghia
range_high/range_low) VA W_CONFIRM (nua moi hon, PHAI co close nam trong
bien da dinh nghia boi nua cu) — het tautology vi 2 tap du lieu khac nhau.

Da qua du 4 lop kiem theo dung bai hoc Z7 (khong chi 1 backtest dep la du):
1. Backtest chinh + do nhay tham so (W_est/W_conf, TP fraction).
2. Outlier-dependency: loai top 1% lenh thang lon nhat.
3. Split-half theo thoi gian (CANH BAO: chi ~3,5 thang du lieu M1 hien co,
   YEU HON NHIEU so voi split-half da bat duoc Z7 chet).
4. Permutation test reject=True vs reject=False.
5. Placebo domain-vat-chat (chua re-run sau khi sua bug — TODO).

Ket qua SAU KHI SUA (2026-07-09, W_ESTABLISH=30 bar/~30min, W_CONFIRM=15
bar/~15min, range $3-15, TP=25% vao range):
  reject=True (n=1995): winrate=62.1% avg_R=+0.0776
  reject=False (n=1516): winrate=26.3% avg_R=-0.1402
  Outlier check: loai top 1% (19 lenh) -> avg_R=+0.0389 (giam ~50% nhung
    KHONG lat dau)
  Split-half: nua dau avg_R=+0.0297, nua sau avg_R=+0.1255 (CA HAI DUONG)
  Permutation reject=True vs False: observed diff=+0.2178, p=0.0000

Ket qua truoc khi sua (de doi chieu, KHONG con dung — GIU LAI DE BIET DA
TUNG SAI GI): W=30 bar (tautology), avg_R=+0.0666, n=3491.

GIOI HAN MOI phat hien khi sua: thu W_ESTABLISH=60/W_CONFIRM=30 (~90 phut
thay vi ~45 phut) -> avg_R=+0.0053, KHONG con y nghia (t~0.11). Ket qua
NHAY VOI LUA CHON KICH THUOC CUA SO — them 1 lop rui ro do-tim-tham-so
(parameter mining) ngoai TP_FRAC da biet truoc do.

Epistemic label: [Exploratory — edge SONG SOT sau khi sua bug tautology,
nhung nhay voi ca 2 tham so (TP_FRAC va window-split-size) — can them cau
hinh/du lieu truoc khi tin day du. CHUA tru spread/slippage that. CHUA
re-run placebo domain-vat-chat voi cong thuc moi].
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

TOL = 1.5
REJECT_FRAC = 0.4
BUFFER = 0.3
MAX_HOLD_MIN = 60
W_ESTABLISH = 30
W_CONFIRM = 15
MIN_RANGE_W = 3
MAX_RANGE_W = 15
TP_FRAC = 0.25


def load_m1():
    m1 = pd.read_csv(DATA_DIR / "xauusd_m1.csv", parse_dates=["time"])
    m1["time"] = pd.to_datetime(m1["time"], utc=True)
    return m1.set_index("time")


def run_backtest(m1i, tp_frac=TP_FRAC, w_est=W_ESTABLISH, w_conf=W_CONFIRM,
                  min_w=MIN_RANGE_W, max_w=MAX_RANGE_W):
    high = m1i["high"].values
    low = m1i["low"].values
    close = m1i["close"].values
    openp = m1i["open"].values
    n = len(m1i)
    idx = m1i.index
    total_w = w_est + w_conf

    trades = []
    for i in range(total_w, n - MAX_HOLD_MIN - 2, 5):
        # Nua CU (thiet lap range) va nua MOI (xac nhan giu duoc) la 2 tap
        # DOC LAP — het tautology so voi ban dau (dung chung 1 window).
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
                        "sl_dist": sl_dist, "r_mult": r_mult})

    return pd.DataFrame(trades)


def summarize(df):
    for rej_val in [True, False]:
        sub = df[df.reject == rej_val]
        n_ = len(sub)
        if n_ == 0:
            print(f"reject={rej_val}: n=0")
            continue
        vc = sub["outcome"].value_counts()
        tp_c = vc.get("TP", 0)
        sl_c = vc.get("SL", 0)
        resolved = tp_c + sl_c
        wr = tp_c / resolved * 100 if resolved > 0 else float("nan")
        print(f"reject={rej_val}: n={n_} winrate={wr:.1f}% avg_R={sub['r_mult'].mean():+.4f}")


def outlier_check(sub_true):
    n_outlier = max(1, int(len(sub_true) * 0.01))
    sorted_r = sub_true["r_mult"].sort_values(ascending=False)
    rest = sub_true.drop(sorted_r.head(n_outlier).index)
    print(f"[Outlier check] loai top {n_outlier} lenh thang lon nhat: "
          f"avg_R {sub_true['r_mult'].mean():+.4f} -> {rest['r_mult'].mean():+.4f}")


def split_half_check(sub_true):
    s = sub_true.sort_values("time").reset_index(drop=True)
    half = len(s) // 2
    first, second = s.iloc[:half], s.iloc[half:]
    print(f"[Split-half — CANH BAO chi ~3.5 thang du lieu] "
          f"nua dau avg_R={first['r_mult'].mean():+.4f} (n={len(first)}), "
          f"nua sau avg_R={second['r_mult'].mean():+.4f} (n={len(second)})")


def permutation_check(df, seed=42, n_perm=3000):
    sub_true = df[df.reject == True]["r_mult"]
    sub_false = df[df.reject == False]["r_mult"]
    observed = sub_true.mean() - sub_false.mean()
    all_r = pd.concat([sub_true, sub_false]).values
    n_true = len(sub_true)
    rng = np.random.default_rng(seed)
    diffs = np.array([
        (lambda p: p[:n_true].mean() - p[n_true:].mean())(rng.permutation(all_r))
        for _ in range(n_perm)
    ])
    p_value = (diffs >= observed).mean()
    print(f"[Permutation reject=True vs False] observed diff avg_R={observed:+.4f}, p={p_value:.4f}")


if __name__ == "__main__":
    m1i = load_m1()
    print(f"M1 data: {len(m1i)} bar, {m1i.index[0]} -> {m1i.index[-1]}")
    print()
    df = run_backtest(m1i)
    print(f"Tong trade: {len(df)}")
    summarize(df)
    print()
    outlier_check(df[df.reject == True])
    split_half_check(df[df.reject == True])
    permutation_check(df)
    print()
    print("--- Do nhay tham so window (canh bao rui ro do-tim-tham-so) ---")
    df2 = run_backtest(m1i, w_est=60, w_conf=30)
    summarize(df2)
