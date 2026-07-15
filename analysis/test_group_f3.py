"""F3 (hypotheses_to_test.md): dau cua return (sign, khong phai |return|) co tu tuong
quan duong o lag ngan (1-3) hay khong - tach biet khoi volatility clustering (C1).

NGUONG DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua):
- Du lieu: CA HAI, bao cao rieng - H1 da loc >=2017-02-27 VA D1 (khong loc, da xac
  nhan sach).
- Bien phan tich: sign(return) (+1/-1/0), KHONG phai |return| hay return^2 (da lam o
  C1) - day la phep test khac han C1 ve ban chat.
- Kiem dinh CHINH (pre-register truoc): runs test (Wald-Wolfowitz) so voi H0 "day dau
  la ngau nhien doc lap" - dung scipy khong co san runs test built-in nen tu cai dat
  cong thuc chuan (dem so runs, so sanh voi ky vong/phuong sai ly thuyet duoi H0).
- Kiem dinh PHU (doi chieu): ACF cua sign(return) tai lag 1-5 + Ljung-Box tren chinh
  chuoi sign (khong phai |return|).

Chay: python test_group_f3.py > ../analysis/results_group_f3.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.stattools import acf
from statsmodels.stats.diagnostic import acorr_ljungbox
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
LAGS = [1, 2, 3, 4, 5]


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def runs_test(signs):
    """Wald-Wolfowitz runs test cho chuoi nhi phan (+1/-1). Tra ve (Z, p_two_sided)."""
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


def analyze(name, df):
    section(f"F3 - {name}")
    df = df.copy()
    df["ret"] = np.log(df["close"]).diff()
    df = df.dropna(subset=["ret"]).reset_index(drop=True)
    sign = np.sign(df["ret"].values)
    print(f"n={len(sign)}, dau +: {(sign>0).sum()}, dau -: {(sign<0).sum()}, dau 0: {(sign==0).sum()}")

    runs, mean_runs, z, p, n1, n2 = runs_test(sign)
    print(f"\nRuns test (Wald-Wolfowitz): so runs quan sat={runs}, ky vong duoi H0={mean_runs:.1f}")
    print(f"Z={z:.3f}, p={p:.3e}")
    print(f"Dien giai: {'IT runs hon ky vong -> xu huong TIEP DIEN (momentum, dung huong F3)' if runs < mean_runs else 'NHIEU runs hon ky vong -> xu huong DAO CHIEU (ngua huong F3)'}")

    acf_vals = acf(sign, nlags=max(LAGS), fft=True)
    print(f"\nACF(sign) theo lag:")
    for lag in LAGS:
        print(f"  lag={lag}: ACF={acf_vals[lag]:.4f}")

    lb = acorr_ljungbox(sign, lags=LAGS, return_df=True)
    print(f"\nLjung-Box tren sign(return):")
    print(lb)


def main():
    h1 = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    h1["time"] = pd.to_datetime(h1["time"], utc=True)
    h1 = h1[h1["time"] >= CUTOFF].reset_index(drop=True)
    analyze("H1 (da loc >=2017-02-27)", h1)

    d1 = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
    d1 = d1.sort_values("time").reset_index(drop=True)
    analyze("D1 (khong loc, da xac nhan sach)", d1)


if __name__ == "__main__":
    main()
