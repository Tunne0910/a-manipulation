"""G3 (hypotheses_to_test.md, mo rong F3): momentum o khung TUAN thay vi gio/ngay -
dau cua return TUAN co tu tuong quan duong o lag 1-4 tuan hay khong (dung quy mo
Wyckoff markup phase).

NGUONG DAT TRUOC (COPY NGUYEN VAN tu hypotheses_to_test.md):
Dung dung runs test (Wald-Wolfowitz) + ACF/Ljung-Box nhu F3, lag 1,2,3,4 tuan thay vi
1-5 ngay/gio. Khong doi phuong phap, chi doi khung thoi gian.
Kiem dinh: runs test la chinh, ACF/Ljung-Box doi chieu phu - y het cau truc F3.

Du lieu: resample data/xauusd_d1.csv (khong loc, da xac nhan sach 2014-2026) thanh
return tuan (dong cua bar cuoi tuan).

Ham runs_test() COPY NGUYEN VAN tu analysis/test_group_f3.py de nhat quan cong thuc.

Chay: python test_group_g3.py > ../analysis/results_group_g3.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.stattools import acf
from statsmodels.stats.diagnostic import acorr_ljungbox
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LAGS = [1, 2, 3, 4]


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def runs_test(signs):
    """Nguyen van tu analysis/test_group_f3.py."""
    s = signs[signs != 0]
    n1 = (s == 1).sum()
    n2 = (s == -1).sum()
    n = n1 + n2
    runs = 1 + np.sum(s[1:] != s[:-1])
    mean_runs = (2 * n1 * n2) / n + 1
    var_runs = (2 * n1 * n2 * (2 * n1 * n2 - n)) / (n ** 2 * (n - 1))
    z = (runs - mean_runs) / np.sqrt(var_runs)
    p = 2 * (1 - stats.norm.cdf(abs(z)))
    return runs, mean_runs, z, p, n1, n2


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.sort_values("time").set_index("time")

    weekly = df["close"].resample("W-FRI").last().dropna()
    print(f"So tuan sau resample (W-FRI, dong cua bar cuoi tuan): {len(weekly)}")
    print(f"Pham vi: {weekly.index.min().date()} -> {weekly.index.max().date()}")

    ret = np.log(weekly).diff().dropna()
    sign = np.sign(ret.values)

    section("G3 - Momentum o khung TUAN")
    print(f"n={len(sign)}, dau +: {(sign>0).sum()}, dau -: {(sign<0).sum()}, dau 0: {(sign==0).sum()}")

    runs, mean_runs, z, p, n1, n2 = runs_test(sign)
    print(f"\nRuns test (Wald-Wolfowitz): so runs quan sat={runs}, ky vong duoi H0={mean_runs:.1f}")
    print(f"Z={z:.3f}, p={p:.3e}")
    print(f"Dien giai: {'IT runs hon ky vong -> xu huong TIEP DIEN (momentum, dung huong G3)' if runs < mean_runs else 'NHIEU runs hon ky vong -> xu huong DAO CHIEU (nguoc huong G3, giong F3)'}")

    acf_vals = acf(sign, nlags=max(LAGS), fft=True)
    print(f"\nACF(sign) theo lag tuan:")
    for lag in LAGS:
        print(f"  lag={lag}: ACF={acf_vals[lag]:.4f}")

    lb = acorr_ljungbox(sign, lags=LAGS, return_df=True)
    print(f"\nLjung-Box tren sign(return tuan):")
    print(lb)


if __name__ == "__main__":
    main()
