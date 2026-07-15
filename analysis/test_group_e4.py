"""E4 (hypotheses_to_test.md): gia phan ung tai muc tron ($10, $50) nhieu hon muc
ngau nhien cung khoang cach hay khong.

NGUONG DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua):
- 2 luoi muc tron test rieng, bao cao ca 2 (khong chon 1 cai dep hon sau khi thay ket
  qua): boi so $10 va boi so $50, trai het khoang gia quan sat (min-max close cua mau
  da loc, co dem bien).
- "Cham muc": bar co [low, high] chua muc tron (low <= muc <= high).
- "Phan ung manh": DUNG LAI dinh nghia da pre-register o E1 de nhat quan (khong bia
  nguong moi rieng cho E4) - |return| cua bar NGAY SAU bar cham vuot 1.5 do lech chuan
  |return| toan mau (REACTION_STD_MULT=1.5, giong het E1).
- Doi chung ("muc ngau nhien cung khoang cach", giai quyet dung caveat ve tinh khong
  doc lap cua cac muc tron da nem trong hypotheses_to_test.md): PERMUTATION TEST - dich
  ca luoi (giu nguyen khoang cach $10 hoac $50) bang 1 offset ngau nhien trong
  (0, khoang_cach), lap lai 1000 lan (seed=42 co dinh de tai lap), tinh ty le "cham roi
  phan ung manh" / "tong so lan cham" cho moi luoi da dich, dung lam phan phoi null.
  p-value thuc nghiem = ty le cac lan permutation co ty le lon hon hoac bang ty le quan
  sat duoc o luoi muc tron THAT (khong dich).
- Kiem dinh: empirical p-value tu permutation (1000 lan), khong dung chi-square don
  gian (dung ly do da nem trong hypotheses_to_test.md - cac muc tron khong doc lap ve
  khoang cach).

Du lieu: data/xauusd_h1.csv (loc >=2017-02-27).

Chay: python test_group_e4.py > ../analysis/results_group_e4.txt
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
REACTION_STD_MULT = 1.5   # giong E1
N_PERMUTATIONS = 1000
RANDOM_SEED = 42
GRID_SPACINGS = [10, 50]


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def touch_reaction_rate(grid_min, spacing, n_levels, low, high, ret, reaction_threshold):
    """Vectorized: voi luoi deu (grid_min, spacing, n_levels muc), dem so muc luoi
    nam trong [low[i], high[i]] cho tung bar i (cong thuc dai so thay vi vong lap +
    searchsorted - nhanh hon nhieu tren ~55000 bar x 1001 permutation x 2 luoi).
    Tra ve (tong so lan cham, tong so lan cham co phan ung manh)."""
    low_i = low[:-1]
    high_i = high[:-1]
    lower_idx = np.ceil((low_i - grid_min) / spacing).astype(np.int64)
    upper_idx = np.floor((high_i - grid_min) / spacing).astype(np.int64)
    lower_idx = np.clip(lower_idx, 0, n_levels - 1)
    upper_idx = np.clip(upper_idx, 0, n_levels - 1)
    count_per_bar = np.maximum(upper_idx - lower_idx + 1, 0)
    count_per_bar = np.where((high_i < grid_min) | (low_i > grid_min + (n_levels - 1) * spacing), 0, count_per_bar)

    strong_mask = np.abs(ret[1:]) > reaction_threshold
    n_touch = int(count_per_bar.sum())
    n_strong = int((count_per_bar * strong_mask).sum())
    return n_touch, n_strong


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    df["ret"] = np.log(df["close"]).diff()

    abs_ret_std = df["ret"].abs().std()
    reaction_threshold = REACTION_STD_MULT * abs_ret_std
    print(f"Std |return| toan mau: {abs_ret_std:.5f}, nguong phan ung manh: {reaction_threshold:.5f}")

    low = df["low"].values
    high = df["high"].values
    ret = df["ret"].values
    price_min, price_max = df["close"].min(), df["close"].max()
    print(f"Khoang gia (close) trong mau: {price_min:.2f} -> {price_max:.2f}")

    rng = np.random.default_rng(RANDOM_SEED)

    for spacing in GRID_SPACINGS:
        section(f"E4 - Luoi muc tron boi so ${spacing}")
        grid_min = np.floor(price_min / spacing) * spacing - spacing
        grid_max = np.ceil(price_max / spacing) * spacing + spacing
        n_levels = int(round((grid_max - grid_min) / spacing))
        n_touch_true, n_strong_true = touch_reaction_rate(grid_min, spacing, n_levels, low, high, ret, reaction_threshold)
        rate_true = n_strong_true / n_touch_true if n_touch_true > 0 else np.nan
        print(f"Luoi that: {n_levels} muc, so lan cham: {n_touch_true}, "
              f"so phan ung manh: {n_strong_true}, ty le: {rate_true*100:.3f}%")

        null_rates = []
        for p in range(N_PERMUTATIONS):
            offset = rng.uniform(1, spacing - 1) if spacing > 1 else 0
            n_touch_p, n_strong_p = touch_reaction_rate(grid_min + offset, spacing, n_levels, low, high, ret, reaction_threshold)
            if n_touch_p > 0:
                null_rates.append(n_strong_p / n_touch_p)
        null_rates = np.array(null_rates)
        p_value = (null_rates >= rate_true).sum() / len(null_rates)

        print(f"Permutation null (n={len(null_rates)}): mean={null_rates.mean()*100:.3f}%, "
              f"std={null_rates.std()*100:.3f}%, "
              f"p5={np.percentile(null_rates,5)*100:.3f}%, p95={np.percentile(null_rates,95)*100:.3f}%")
        print(f"Empirical p-value (ty le that >= ty le null): p={p_value:.4f}")
        print(f"Ket luan huong: {'CAO HON null (dung huong gia thuyet)' if rate_true > null_rates.mean() else 'THAP HON hoac bang null'}")


if __name__ == "__main__":
    main()
