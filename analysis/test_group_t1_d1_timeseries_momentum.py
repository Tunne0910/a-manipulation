"""
Nhom T1 (2026-07-06) - Test "time series momentum" (Moskowitz-Ooi-Pedersen 2012) o D1
XAUUSD - cau hoi CHUA tung duoc test truoc do (F3 chi test H1, ket luan mean-reversion
nhe). Day la cau hoi khac: momentum kieu hoc thuat (lookback THANG, khong phai bar/gio)
co ton tai o D1 XAUUSD khong?

PRE-REGISTERED (dinh nghia truoc khi chay):
- Resample D1 -> return THANG (calendar month, non-overlapping - tranh loi decluster
  da hoc duoc tu Nhom H).
- Tin hieu thang m = dau cua tong return 12 thang truoc do (m-12 toi m-1).
- Vi the thang m = tin hieu * return thang m (dung method luan TSMOM goc).
- Test: permutation (sign-flip, N=20000, giu quy uoc toan du an) tren chuoi return
  chien luoc - p < 0.05 la nguong.
- Day la cau hoi DOMAIN (momentum co ton tai khong), khong phai 1 EA cu the - khong
  can R-multiple/SL, chi can % return thang + permutation test, giong cach F3 da lam.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(".") / "data"
N_PERMUTATION = 20000
RANDOM_SEED = 42
LOOKBACK_MONTHS = 12

def permutation_p_mean(vals, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    vals = np.array(vals)
    real_sum = vals.sum()
    abs_vals = np.abs(vals)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(vals)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()

def main():
    df = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.sort_values("time").reset_index(drop=True)

    # Resample thanh return THANG (calendar month) - lay close cuoi thang
    df = df.set_index("time")
    monthly_close = df["close"].resample("ME").last().dropna()
    monthly_ret = monthly_close.pct_change().dropna()

    print(f"So thang du lieu: {len(monthly_ret)}  ({monthly_ret.index.min()} -> {monthly_ret.index.max()})")

    # Tin hieu: tong return 12 thang truoc (m-12 den m-1), ap dung cho thang m
    trailing_12m = monthly_ret.rolling(LOOKBACK_MONTHS).sum().shift(1)
    signal = np.sign(trailing_12m)

    valid = signal.notna() & monthly_ret.notna() & (signal != 0)
    strat_ret = (signal[valid] * monthly_ret[valid]).values
    buyhold_ret = monthly_ret[valid].values

    n = len(strat_ret)
    p_strat = permutation_p_mean(strat_ret)
    win_rate = 100 * (strat_ret > 0).mean()
    mean_strat = strat_ret.mean() * 100
    mean_buyhold = buyhold_ret.mean() * 100

    print(f"\n=== TSMOM (12-thang lookback, 1-thang hold) tren D1 XAUUSD ===")
    print(f"n thang test = {n}")
    print(f"Return TB chien luoc/thang = {mean_strat:+.3f}%  win={win_rate:.1f}%  p(permutation)={p_strat:.4f}")
    print(f"Return TB buy&hold/thang (doi chieu) = {mean_buyhold:+.3f}%")
    print(f"Ty le thang signal=Long: {100*(signal[valid]>0).mean():.1f}%")

    # Robustness: thu lookback 6 thang va 24 thang de xem co nhat quan khong
    for lb in [6, 24]:
        trailing = monthly_ret.rolling(lb).sum().shift(1)
        sig = np.sign(trailing)
        v = sig.notna() & monthly_ret.notna() & (sig != 0)
        sr = (sig[v] * monthly_ret[v]).values
        p = permutation_p_mean(sr)
        print(f"  [robustness lookback={lb}thang] n={len(sr)}  return TB={sr.mean()*100:+.3f}%/thang  "
              f"win={100*(sr>0).mean():.1f}%  p={p:.4f}")

    # Split-half (truoc/sau 2020-06) de kiem tra on dinh qua thoi gian
    mid = pd.Timestamp("2020-06-30", tz="UTC")
    first_half = valid & (monthly_ret.index <= mid)
    second_half = valid & (monthly_ret.index > mid)
    for label, mask in [("2014-2020", first_half), ("2020-2026", second_half)]:
        sr = (signal[mask] * monthly_ret[mask]).values
        if len(sr) < 5:
            continue
        p = permutation_p_mean(sr)
        print(f"  [split {label}] n={len(sr)}  return TB={sr.mean()*100:+.3f}%/thang  "
              f"win={100*(sr>0).mean():.1f}%  p={p:.4f}")

if __name__ == "__main__":
    main()
