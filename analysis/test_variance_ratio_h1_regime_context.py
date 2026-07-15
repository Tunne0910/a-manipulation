"""Variance Ratio Test o khung H1/H4 - MUC DICH KHAC voi test_variance_ratio_
regime_classifier.py (M1, phuc vu scalp). O day: tra loi cau hoi cho TANG 1
(market_analysis_method.md) - H1 XAUUSD hien tai dang PERSISTENT (trending that,
momentum co co so) hay MEAN-REVERTING (dao chieu, khop F3 da Confirmed truoc do)?

Boi canh: F3 (Confirmed) da tim thay dao chieu NHE, nhat quan 10/10 nam o H1 lag
1-3 gio - dung 1 phep do khac (tuong quan return qua khu vs return tuong lai).
VR la 1 phep do TONG QUAT hon (dua tren ty le phuong sai, khong chi tuong quan
don) - dung o day de: (1) doi chieu cheo xem co xac nhan lai F3 khong (2 phuong
phap doc lap cung ra ket luan -> tang do tin cay), (2) quan trong hon: kiem tra
xem hieu ung dao chieu F3 co MANH HON khi VR cuc bo dang THAP (xac nhan dang
mean-reverting that) hay dong deu bat ke VR - neu co dieu kien hoa duoc, day la
1 lop ngu canh MOI cho Tang 1 (giong ATR-tercile nhung do "persistent vs
reverting" thay vi "bien dong cao/thap").

Du lieu: data/xauusd_h1.csv, CUTOFF=2017-02-27 (dung chuan toan du an).
"""
import numpy as np
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CUTOFF = "2017-02-27"


def load_h1():
    h1 = pd.read_csv(PROJECT_ROOT / "data" / "xauusd_h1.csv", parse_dates=["time"])
    h1["time"] = pd.to_datetime(h1["time"], utc=True)
    h1 = h1[h1["time"] >= CUTOFF].reset_index(drop=True)
    return h1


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


def unconditional_vr_scan(log_ret):
    print("--- VR(q) khong dieu kien, toan mau H1 sau CUTOFF (doi chieu F3) ---")
    for q in [1, 2, 3, 4, 6, 8, 12, 24]:
        vr = variance_ratio(log_ret.values, q)
        print(f"  q={q:>2}h: VR={vr:.4f}  ({'tiep dien (>1)' if vr>1 else 'dao chieu (<1)' if vr<1 else '=1'})")
    print()


def rolling_vr(log_ret, window):
    """VR(q=3) cuc bo, tinh tren cua so TRUOT window bar KET THUC truoc bar hien
    tai (khong nhin truoc). Tra ve Series cung index voi log_ret."""
    vals = log_ret.values
    n = len(vals)
    out = np.full(n, np.nan)
    for i in range(window, n):
        seg = vals[i - window:i]
        vr = variance_ratio(seg, 3)
        if vr is not None:
            out[i] = vr
    return pd.Series(out, index=log_ret.index)


def reversal_test(df, label, lag=3):
    """Tuong quan return qua khu (lag bar) vs return tuong lai (lag bar) - dung
    dinh nghia gan voi F3 (dao chieu nhe H1). Tra ve (corr, n)."""
    back = df["close"].diff(lag)
    fwd = df["close"].shift(-lag) - df["close"]
    sub = pd.DataFrame({"back": back, "fwd": fwd}).dropna()
    if len(sub) < 30:
        return None, 0
    corr = sub["back"].corr(sub["fwd"])
    print(f"  {label}: n={len(sub)} corr(back,fwd)={corr:+.4f} "
          f"({'DAO CHIEU' if corr<0 else 'TIEP DIEN' if corr>0 else 'trung tinh'})")
    return corr, len(sub)


if __name__ == "__main__":
    h1 = load_h1()
    print(f"H1 data (sau CUTOFF {CUTOFF}): {len(h1)} bar, {h1['time'].iloc[0]} -> {h1['time'].iloc[-1]}")
    print()
    log_close = np.log(h1["close"])
    log_ret = log_close.diff().dropna()
    unconditional_vr_scan(log_ret)

    ROLL_WINDOW = 60  # ~2.5 ngay H1
    h1["vr_local"] = rolling_vr(log_ret, ROLL_WINDOW).reindex(h1.index)

    print(f"--- Kiem tra F3 (dao chieu H1 lag=3h) co MANH HON khi VR cuc bo THAP khong "
          f"(cua so {ROLL_WINDOW} bar) ---")
    print("Toan mau (khong dieu kien VR):")
    reversal_test(h1, "TOAN BO")
    print()

    valid = h1.dropna(subset=["vr_local"])
    terciles = valid["vr_local"].quantile([1/3, 2/3]).values
    low_vr = h1[h1["vr_local"] < terciles[0]]
    mid_vr = h1[(h1["vr_local"] >= terciles[0]) & (h1["vr_local"] < terciles[1])]
    high_vr = h1[h1["vr_local"] >= terciles[1]]
    print(f"Nguong tercile VR cuc bo: thap<{terciles[0]:.3f}, cao>={terciles[1]:.3f}")
    reversal_test(low_vr, f"VR THAP (<{terciles[0]:.3f}, mean-reverting cuc bo)")
    reversal_test(mid_vr, "VR TRUNG BINH")
    reversal_test(high_vr, f"VR CAO (>={terciles[1]:.3f}, persistent cuc bo)")
    print()

    # Split-half theo thoi gian de kiem on dinh
    half = len(h1) // 2
    print("--- Split-half theo thoi gian (kiem on dinh ket qua khong dieu kien) ---")
    reversal_test(h1.iloc[:half], "Nua dau")
    reversal_test(h1.iloc[half:], "Nua sau")
