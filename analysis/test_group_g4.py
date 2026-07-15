"""G4 (hypotheses_to_test.md, mo rong Market Profile): Initial Balance (IB) hep co di
kem bien do phan con lai cua ngay RONG hon IB rong hay khong.

NGUONG DAT TRUOC (COPY NGUYEN VAN tu hypotheses_to_test.md):
IB = bien do (high-low) trong gio DAU TIEN cua khung overlap London-NY (12:00-13:00
GMT), do A1/A3 da xac nhan day la khung hoat dong chinh cua XAUUSD (khong suy dien tu
phien A nhu ban nhap Cowork o phase5_method_filter.md muc 4 - sua lai cho dung chuan
IB hon: IB gan voi gio mo phien hoat dong chinh, khong phai dau ngay lich). "Phan con
lai cua ngay" = bien do high-low tu 13:00 GMT den het ngay do. Chia nhom IB hep/rong
theo trung vi toan mau (ngay loc >=2017-02-27).
Kiem dinh: Welch t-test + Mann-Whitney so sanh bien do phan con lai ngay giua nhom IB
hep vs IB rong.

Du lieu: data/xauusd_h1.csv, loc >=2017-02-27.

Chay: python test_group_g4.py > ../analysis/results_group_g4.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
IB_HOUR = 12  # bar 12:00-13:00 GMT


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    df["hour"] = df["time"].dt.hour
    df["date"] = df["time"].dt.date

    print(f"So bar H1: {len(df)}")

    ib_rows = df[df["hour"] == IB_HOUR][["date", "high", "low"]].copy()
    ib_rows["ib_range"] = ib_rows["high"] - ib_rows["low"]
    ib_by_date = ib_rows.set_index("date")["ib_range"]

    rest = df[df["hour"] >= IB_HOUR + 1]
    rest_agg = rest.groupby("date").agg(rest_high=("high", "max"), rest_low=("low", "min"), n_bars=("high", "count"))
    rest_agg["rest_range"] = rest_agg["rest_high"] - rest_agg["rest_low"]

    merged = pd.DataFrame({"ib_range": ib_by_date}).join(rest_agg[["rest_range", "n_bars"]], how="inner")
    merged = merged.dropna()
    print(f"So ngay co du lieu IB va phan con lai ngay: {len(merged)}")
    print(f"Phan bo so bar 'phan con lai' moi ngay: min={merged['n_bars'].min()}, "
          f"median={merged['n_bars'].median()}, max={merged['n_bars'].max()}")

    median_ib = merged["ib_range"].median()
    print(f"Median IB range toan mau: {median_ib:.4f}")

    narrow = merged[merged["ib_range"] < median_ib]
    wide = merged[merged["ib_range"] >= median_ib]

    section("G4 - Bien do phan con lai ngay: IB hep vs IB rong")
    print(f"Nhom IB hep: n={len(narrow)}, rest_range TB={narrow['rest_range'].mean():.4f}")
    print(f"Nhom IB rong: n={len(wide)}, rest_range TB={wide['rest_range'].mean():.4f}")
    print(f"Ty le (hep/rong): {narrow['rest_range'].mean()/wide['rest_range'].mean():.3f}x")

    t_stat, t_p = stats.ttest_ind(narrow["rest_range"], wide["rest_range"], equal_var=False)
    u_stat, u_p = stats.mannwhitneyu(narrow["rest_range"], wide["rest_range"], alternative="two-sided")
    print(f"\nWelch t-test (2 phia): t={t_stat:.3f}, p={t_p:.3e}")
    print(f"Mann-Whitney (2 phia): U={u_stat:.0f}, p={u_p:.3e}")
    print(f"Ket luan huong: {'IB hep -> rest range RONG HON (dung huong Market Profile)' if narrow['rest_range'].mean() > wide['rest_range'].mean() else 'IB rong -> rest range RONG HON (nguoc huong)'}")


if __name__ == "__main__":
    main()
