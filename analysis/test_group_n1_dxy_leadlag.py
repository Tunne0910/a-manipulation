"""
Nhom N1 - DXY -> Gold lead-lag o khung intraday M5 (2025-02-25 -> 2026-07-01, ~16.2 thang).
Domain MOI (khac B1 - B1 do TUONG QUAN TINH o khung NGAY, da Confirmed la KHONG on dinh/
co luc doi dau; cau hoi o day khac han: o khung PHUT/GIO, DXY co DAN TRUOC gold hay khong,
bat ke dau tuong quan on dinh hay khong).

PRE-REGISTERED (dinh nghia TRUOC khi nhin ket qua):
- Merge DXY M5 va XAUUSD M5 theo dung timestamp (inner join - chi giu bar co ca 2 phia).
- Return = log return tung bar M5 cho ca 2 chuoi.
- Lag test (don vi: so bar M5, 1 bar=5 phut): 1,2,3,6,12,24,36 (5,10,15,30,60,120,180 phut).
- Gia thuyet: corr(dxy_ret[t], gold_ret[t+lag]) != 0 (hai phia - KHONG gia dinh truoc dau,
  vi B1 da Confirmed tuong quan tinh doi dau qua thoi gian, khong co ly do gia dinh dau o day).
- Null distribution: circular shift toan bo chuoi dxy_ret mot luong ngau nhien (giu nguyen
  cau truc tu tuong quan NOI TAI cua tung chuoi, chi pha vo quan he CHEO giua 2 chuoi) -
  KHAC voi permutation shuffle tung diem (se pha huy tu tuong quan, de tao duong gia).
  N_SHIFT = 3000, shift ngau nhien tu 50 den len(series)-50 (tranh trung/gan 0).
- p = ty le |null corr| >= |real corr| (hai phia).

Neu co lag nao co y nghia: buoc tiep theo (CHUA lam o day) la thiet ke rule giao dich cu
the va test PnL that - dung dung ky luat "test co che truoc, thiet ke pattern sau" da ap
dung cho J1 (bien dong mo rong quanh Fix) truoc khi thu straddle-breakout.
"""
import pandas as pd
import numpy as np

np.random.seed(42)
N_SHIFT = 3000
LAGS = [1, 2, 3, 6, 12, 24, 36]

dxy = pd.read_csv("/sessions/zealous-hopeful-goldberg/mnt/A manipulation/data/dxy_m5.csv", parse_dates=["time"])
gold = pd.read_csv("/sessions/zealous-hopeful-goldberg/mnt/A manipulation/data/xauusd_m5.csv", parse_dates=["time"])

dxy = dxy[["time", "close"]].rename(columns={"close": "dxy_close"})
gold = gold[["time", "close"]].rename(columns={"close": "gold_close"})

merged = pd.merge(dxy, gold, on="time", how="inner").sort_values("time").reset_index(drop=True)
print(f"DXY bar: {len(dxy)}  |  Gold bar: {len(gold)}  |  Merged (inner, cung timestamp): {len(merged)}")
print(f"Khoang chung: {merged['time'].min()} -> {merged['time'].max()}")

merged["dxy_ret"] = np.log(merged["dxy_close"] / merged["dxy_close"].shift(1))
merged["gold_ret"] = np.log(merged["gold_close"] / merged["gold_close"].shift(1))
merged = merged.dropna(subset=["dxy_ret", "gold_ret"]).reset_index(drop=True)
print(f"Sau khi tinh return (bo bar dau): n={len(merged)}")
print()

dxy_ret = merged["dxy_ret"].values
gold_ret = merged["gold_ret"].values
n = len(dxy_ret)

# Tuong quan DONG THOI (mo ta, khong phai tieu chi quyet dinh - chi de biet dau ky vong)
contemp_corr = np.corrcoef(dxy_ret, gold_ret)[0, 1]
print(f"=== Mo ta: tuong quan DONG THOI (lag=0) tren giai doan nay: {contemp_corr:+.4f} ===")
print()

def circular_shift_corr(a, b, lag):
    """corr(a[t], b[t+lag]) - align 2 mang, bo phan khong khop."""
    if lag == 0:
        return np.corrcoef(a, b)[0, 1]
    return np.corrcoef(a[:-lag], b[lag:])[0, 1]

print("=== LEAD-LAG: corr(dxy_ret[t], gold_ret[t+lag]) ===")
for lag in LAGS:
    real_corr = circular_shift_corr(dxy_ret, gold_ret, lag)
    null_corrs = np.empty(N_SHIFT)
    for i in range(N_SHIFT):
        shift = np.random.randint(50, n - 50)
        shifted_dxy = np.roll(dxy_ret, shift)
        null_corrs[i] = circular_shift_corr(shifted_dxy, gold_ret, lag)
    p = (np.sum(np.abs(null_corrs) >= np.abs(real_corr)) + 1) / (N_SHIFT + 1)
    minutes = lag * 5
    flag = " <-- p<0.05" if p < 0.05 else ""
    print(f"  lag={lag:2d} bar ({minutes:3d} phut)  corr={real_corr:+.4f}  p={p:.4f}{flag}")

print()
print("=== Doi chieu H1 (resample tu M5, lag tinh theo GIO - khop cach do cua F3/du an) ===")
merged_idx = merged.set_index("time")
h1_dxy = merged_idx["dxy_close"].resample("1h").last().dropna()
h1_gold = merged_idx["gold_close"].resample("1h").last().dropna()
h1 = pd.DataFrame({"dxy_close": h1_dxy, "gold_close": h1_gold}).dropna()
h1["dxy_ret"] = np.log(h1["dxy_close"] / h1["dxy_close"].shift(1))
h1["gold_ret"] = np.log(h1["gold_close"] / h1["gold_close"].shift(1))
h1 = h1.dropna()
h1_dxy_ret = h1["dxy_ret"].values
h1_gold_ret = h1["gold_ret"].values
n_h1 = len(h1_dxy_ret)
print(f"H1 resample: n={n_h1} bar")
for lag in [1, 2, 3]:
    real_corr = circular_shift_corr(h1_dxy_ret, h1_gold_ret, lag)
    null_corrs = np.empty(N_SHIFT)
    for i in range(N_SHIFT):
        shift = np.random.randint(10, n_h1 - 10)
        shifted_dxy = np.roll(h1_dxy_ret, shift)
        null_corrs[i] = circular_shift_corr(shifted_dxy, h1_gold_ret, lag)
    p = (np.sum(np.abs(null_corrs) >= np.abs(real_corr)) + 1) / (N_SHIFT + 1)
    flag = " <-- p<0.05" if p < 0.05 else ""
    print(f"  lag={lag} gio  corr={real_corr:+.4f}  p={p:.4f}{flag}")
