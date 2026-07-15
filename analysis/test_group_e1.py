"""E1 (hypotheses_to_test.md): phan ung gia khi quay lai cham vung dinh/day swing cu.

NGUONG DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua):
- Swing high/low: fractal chuan 5-bar (2 bar truoc + 2 bar sau), N=2 moi ben - lua chon
  pho bien/chuan (Bill Williams fractal), khong tu tune de ra ket qua dep.
- "Da hinh thanh truoc do >= N phien": swing phai it nhat 20 bar H1 tuoi (~20 gio giao
  dich) truoc khi tinh la mot swing "cu" co the test revisit.
- "Chua bi pha": swing high bi pha neu co bar nao CLOSE > gia swing high (analogous cho
  swing low: CLOSE < gia swing low). Swing bi pha thi khong con duoc dung de test tiep.
- "Quay lai cham": bar sau co high (voi swing high) hoac low (voi swing low) nam trong
  band 0.1% quanh gia swing (|bar_high - swing_price| / swing_price <= 0.001).
- "Phan ung manh" (bien nhi phan, metric CHINH duy nhat - khong thu nhieu metric roi
  chon cai dep): |return| cua bar NGAY SAU bar cham (1 bar sau) vuot 1.5 do lech chuan
  cua toan bo phan phoi |H1 return| trong mau da loc (>=2017-02-27).
- Nhom doi chung "vung trong": cac bar KHONG nam trong band 0.1% cua BAT KY swing con
  hieu luc (chua bi pha) nao tai thoi diem do - lay random subsample cung kich thuoc
  voi nhom "cham swing" de so sanh ty le (dung random seed co dinh=42 de tai lap duoc).
- Kiem dinh: chi-square 2x2 (cham swing vs vung trong) x (phan ung manh vs khong).

Du lieu: data/xauusd_h1.csv, LOC theo ngay >= 2017-02-27 (dung quy uoc da xac lap o
nhom A - xem rule_corrections.md).

Chay: python test_group_e1.py > ../analysis/results_group_e1.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")

FRACTAL_WING = 2          # 2 bar moi ben -> fractal 5-bar
MIN_AGE_BARS = 20         # swing phai >= 20 bar tuoi truoc khi test revisit
TOUCH_BAND_PCT = 0.001    # 0.1%
REACTION_STD_MULT = 1.5   # nguong |return| 1 bar sau cham
RANDOM_SEED = 42


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def load_h1():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    df["ret"] = np.log(df["close"]).diff()
    return df


def find_fractals(df):
    n = len(df)
    is_swing_high = np.zeros(n, dtype=bool)
    is_swing_low = np.zeros(n, dtype=bool)
    highs = df["high"].values
    lows = df["low"].values
    w = FRACTAL_WING
    for i in range(w, n - w):
        window_h = highs[i - w:i + w + 1]
        window_l = lows[i - w:i + w + 1]
        if highs[i] == window_h.max() and (window_h == highs[i]).sum() == 1:
            is_swing_high[i] = True
        if lows[i] == window_l.min() and (window_l == lows[i]).sum() == 1:
            is_swing_low[i] = True
    return is_swing_high, is_swing_low


def main():
    df = load_h1()
    print(f"So bar H1 (da loc >=2017-02-27): {len(df)}")
    abs_ret_std = df["ret"].abs().std()
    reaction_threshold = REACTION_STD_MULT * abs_ret_std
    print(f"Std |return| toan mau: {abs_ret_std:.5f}, nguong phan ung manh: {reaction_threshold:.5f}")

    is_sh, is_sl = find_fractals(df)
    print(f"So swing high phat hien: {is_sh.sum()}, swing low: {is_sl.sum()}")

    swing_high_idx = np.where(is_sh)[0]
    swing_low_idx = np.where(is_sl)[0]
    swing_high_price = df["high"].values[swing_high_idx]
    swing_low_price = df["low"].values[swing_low_idx]

    close = df["close"].values
    high = df["high"].values
    low = df["low"].values
    ret = df["ret"].values
    n = len(df)

    # xac dinh thoi diem swing bi pha (index dau tien sau khi hinh thanh ma close vuot qua)
    def broken_at(idx, price, direction):
        # direction='high' -> broken khi close > price; 'low' -> broken khi close < price
        after = close[idx + 1:]
        if direction == "high":
            broken_rel = np.where(after > price)[0]
        else:
            broken_rel = np.where(after < price)[0]
        return idx + 1 + broken_rel[0] if len(broken_rel) > 0 else n  # n = "khong bao gio bi pha trong mau"

    sh_broken = np.array([broken_at(i, p, "high") for i, p in zip(swing_high_idx, swing_high_price)])
    sl_broken = np.array([broken_at(i, p, "low") for i, p in zip(swing_low_idx, swing_low_price)])

    # gan nhan "cham swing con hieu luc" cho tung bar j: bar j cham 1 swing X neu
    # j >= idx_X + MIN_AGE_BARS, j < broken_X, va high/low[j] nam trong band cua price_X
    touch_flag = np.zeros(n, dtype=bool)
    touch_reaction = []  # (1 neu |ret[j+1]| > threshold)

    for i, p, b in zip(swing_high_idx, swing_high_price, sh_broken):
        start = i + MIN_AGE_BARS
        end = min(b, n)
        if start >= end - 1:
            continue
        band = p * TOUCH_BAND_PCT
        seg_high = high[start:end - 1]  # -1 vi can j+1 hop le
        hits = np.where(np.abs(seg_high - p) <= band)[0]
        for h in hits:
            j = start + h
            touch_flag[j] = True
            touch_reaction.append(1 if abs(ret[j + 1]) > reaction_threshold else 0)

    for i, p, b in zip(swing_low_idx, swing_low_price, sl_broken):
        start = i + MIN_AGE_BARS
        end = min(b, n)
        if start >= end - 1:
            continue
        band = p * TOUCH_BAND_PCT
        seg_low = low[start:end - 1]
        hits = np.where(np.abs(seg_low - p) <= band)[0]
        for h in hits:
            j = start + h
            touch_flag[j] = True
            touch_reaction.append(1 if abs(ret[j + 1]) > reaction_threshold else 0)

    n_touch_events = len(touch_reaction)
    n_touch_strong = sum(touch_reaction)
    print(f"\nSo su kien 'cham swing' (co the 1 bar cham nhieu swing, dem tung lan cham): {n_touch_events}")
    print(f"So su kien phan ung manh trong nhom cham: {n_touch_strong} ({n_touch_strong/n_touch_events*100:.2f}%)")

    # nhom doi chung: bar KHONG cham bat ky swing nao (touch_flag=False), loai 1 bar cuoi (khong co j+1)
    control_pool = np.where(~touch_flag[:-1])[0]
    rng = np.random.default_rng(RANDOM_SEED)
    control_sample_idx = rng.choice(control_pool, size=min(len(control_pool), n_touch_events * 5), replace=False)
    control_reaction = [1 if abs(ret[j + 1]) > reaction_threshold else 0 for j in control_sample_idx]
    n_control_strong = sum(control_reaction)
    n_control = len(control_reaction)
    print(f"So bar doi chung (vung trong, lay mau {5}x so su kien cham, seed={RANDOM_SEED}): {n_control}")
    print(f"So phan ung manh trong nhom doi chung: {n_control_strong} ({n_control_strong/n_control*100:.2f}%)")

    section("E1 - Ket qua chi-square 2x2 (cham swing vs vung trong) x (phan ung manh vs khong)")
    table = [[n_touch_strong, n_touch_events - n_touch_strong],
             [n_control_strong, n_control - n_control_strong]]
    chi2, p, dof, expected = stats.chi2_contingency(table)
    print(f"Bang 2x2: {table}")
    print(f"chi2={chi2:.3f}, p={p:.3e}, dof={dof}")
    print(f"Ty le phan ung manh: cham swing={n_touch_strong/n_touch_events*100:.2f}% vs "
          f"vung trong={n_control_strong/n_control*100:.2f}%")
    print(f"Chenh lech: {n_touch_strong/n_touch_events*100 - n_control_strong/n_control*100:+.2f} diem %")


if __name__ == "__main__":
    main()
