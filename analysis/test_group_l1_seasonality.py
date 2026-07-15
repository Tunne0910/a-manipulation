"""
Nhom L1 - Seasonality (day-of-week, month-of-year) tren XAUUSD D1 that (2014-2026, 12.5 nam).
Domain HOAN TOAN MOI - chua tung test trong du an (chi co session-hour A1-A4, chua co
calendar-day/month). Nguon claim (da web-search, xem quyet dinh_log): Monday thuong am
(chot vi the truoc cuoi tuan), Friday thuong duong; Thang 1 tang manh (Tet Trung Quoc +
tai co cau danh muc dau nam), thang 9 giam manh.

Phuong phap: dung dung permutation test (shuffle nhan ngay/thang, KHONG shuffle chuoi gia)
giong het cach du an da lam cho C1/C2/E3 - tranh gia dinh phan phoi chuan cho daily return.
"""
import pandas as pd
import numpy as np

np.random.seed(42)
N_PERM = 20000

df = pd.read_csv("/sessions/zealous-hopeful-goldberg/mnt/A manipulation/data/xauusd_d1.csv", parse_dates=["time"])
df = df.sort_values("time").reset_index(drop=True)
df["ret"] = df["close"].pct_change() * 100  # % return close-to-close
df = df.dropna(subset=["ret"]).reset_index(drop=True)
df["dow"] = df["time"].dt.dayofweek  # 0=Mon ... 6=Sun (XAUUSD ko co Sun, se rong)
df["month"] = df["time"].dt.month

print(f"Tong so ngay: {len(df)}  |  Khoang: {df['time'].min()} -> {df['time'].max()}")
print()

def permutation_test_group(df, group_col, group_val, n_perm=N_PERM):
    mask = df[group_col] == group_val
    n = mask.sum()
    real_mean = df.loc[mask, "ret"].mean()
    all_ret = df["ret"].values
    perm_means = np.empty(n_perm)
    for i in range(n_perm):
        idx = np.random.choice(len(all_ret), size=n, replace=False)
        perm_means[i] = all_ret[idx].mean()
    p = (np.sum(np.abs(perm_means) >= np.abs(real_mean)) + 1) / (n_perm + 1)
    return n, real_mean, p

print("=== DAY-OF-WEEK (return %, close-to-close) ===")
dow_names = {0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"}
for d in sorted(df["dow"].unique()):
    n, m, p = permutation_test_group(df, "dow", d)
    flag = " <-- p<0.05" if p < 0.05 else ""
    print(f"  {dow_names.get(d,d):4s}  n={n:5d}  mean_ret={m:+.4f}%  p={p:.4f}{flag}")

print()
print("=== MONTH-OF-YEAR (return %, close-to-close) ===")
for mth in range(1, 13):
    n, m, p = permutation_test_group(df, "month", mth)
    flag = " <-- p<0.05" if p < 0.05 else ""
    print(f"  Month {mth:2d}  n={n:5d}  mean_ret={m:+.4f}%  p={p:.4f}{flag}")

print()
print("=== Kiem tra rieng claim cu the tu literature ===")
# Claim 1: Monday am, Friday duong
mon = df.loc[df["dow"] == 0, "ret"]
fri = df.loc[df["dow"] == 4, "ret"]
print(f"Monday: n={len(mon)} mean={mon.mean():+.4f}%  |  Friday: n={len(fri)} mean={fri.mean():+.4f}%")

# Claim 2: Thang 1 tang manh, thang 9 giam manh - so % nam dong duong
df["year"] = df["time"].dt.year
jan_by_year = df[df["month"] == 1].groupby("year")["ret"].sum()
sep_by_year = df[df["month"] == 9].groupby("year")["ret"].sum()
print(f"Thang 1: {(jan_by_year > 0).sum()}/{len(jan_by_year)} nam dong duong, trung binh tong ret thang = {jan_by_year.mean():+.2f}%")
print(f"Thang 9: {(sep_by_year > 0).sum()}/{len(sep_by_year)} nam dong duong, trung binh tong ret thang = {sep_by_year.mean():+.2f}%")
