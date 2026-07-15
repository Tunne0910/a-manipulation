"""G5 (hypotheses_to_test.md, mo rong F3): pin bar/engulfing tai vung swing cu co xac
suat dao chieu cao hon baseline toan mau hay khong.

NGUONG DAT TRUOC (COPY NGUYEN VAN tu hypotheses_to_test.md):
Pin bar = ty le (high-low) so voi (|close-open|) >= 3 VA bong 1 phia (tren hoac duoi)
chiem >= 66% toan range bar. Engulfing = bar hien tai co |close-open| > |close-open|
bar truoc VA range [open,close] bar hien tai bao tron range [open,close] bar truoc,
nguoc dau. "Vung gan swing cu" = trong band +-0.1% cua 1 swing high/low con hieu luc
(dung lai E1). "Dao chieu" = return 1-3 bar sau NGUOC DAU voi huong bong nen/engulfing
va vuot 1 nguong toi thieu (0.5 std |return|).
Kiem dinh: so sanh ty le dao chieu giua (pin bar/engulfing tai vung swing cu) vs
(baseline toan mau), chi-square hoac binomial test so voi ty le nen.

DIEN GIAI CU THE HOA (quyet dinh TRUOC khi chay, de xu ly phan con mo ho trong dac ta
o tren - "huong bong nen/engulfing" va "baseline" duoc cu the hoa nhu sau):
- "Huong" cua 1 bar BAT KY (khong chi bar dat pattern) = dung 1 quy tac hinh hoc THONG
  NHAT ap dung cho MOI bar: upper_shadow=high-max(open,close), lower_shadow=
  min(open,close)-low. Neu lower_shadow>upper_shadow -> huong=-1 (bong duoi dai hon,
  gia bi day xuong roi tu choi -> "huong bong" tro xuong). Neu upper_shadow>lower_shadow
  -> huong=+1. Nguoc lai (bang nhau) -> huong=0 (khong xac dinh, loai khoi mau).
  Rieng bar dat dieu kien ENGULFING: huong = -sign(close-open) cua chinh bar engulfing
  (tuc huong cua bar BI NHAN CHIM, vi engulfing dao nguoc huong do).
- "Dao chieu" = returns[i+1..i+3] (BAT KY bar nao trong 3 bar) di NGUOC voi "huong" o
  tren (tuc predicted_direction = -huong) va |return do| > 0.5*std(|return|) toan mau.
- Baseline = ap dung CHINH XAC cong thuc "huong" + "dao chieu" o tren cho MOI bar trong
  toan mau (khong loc theo pin-bar/engulfing) - day la mo rong tu nhien cua quy tac
  hinh hoc dung cho pattern sang moi bar, cho phep so sanh cong bang (cung cong thuc,
  chi khac o buoc loc hinh dang + vi tri gan swing).

Du lieu: data/xauusd_h1.csv, loc >=2017-02-27.
Dung lai swing_utils.py de xac dinh "vung gan swing cu" (touch band 0.1%, MIN_AGE_BARS,
broken_at) - dung dinh nghia E1.

Chay: python test_group_g5.py > ../analysis/results_group_g5.txt
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at, MIN_AGE_BARS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")

PIN_RATIO_MIN = 3
PIN_SHADOW_PCT_MIN = 0.66
TOUCH_BAND_PCT = 0.001   # y het E1
REVERSAL_STD_MULT = 0.5
REVERSAL_WINDOW = 3


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    df["ret"] = np.log(df["close"]).diff()

    open_ = df["open"].values
    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    ret = df["ret"].values
    n = len(df)

    ret_std = df["ret"].abs().std()
    reversal_threshold = REVERSAL_STD_MULT * ret_std
    print(f"So bar H1: {n}, nguong dao chieu (0.5 std |return|): {reversal_threshold:.5f}")

    range_ = high - low
    body = np.abs(close - open_)
    upper_shadow = high - np.maximum(open_, close)
    lower_shadow = np.minimum(open_, close) - low

    # huong hinh hoc (universal rule) cho MOI bar
    geom_direction = np.where(lower_shadow > upper_shadow, -1,
                               np.where(upper_shadow > lower_shadow, 1, 0))

    # pin bar qualification
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(body > 0, range_ / body, np.inf)
    upper_pct = np.where(range_ > 0, upper_shadow / range_, 0)
    lower_pct = np.where(range_ > 0, lower_shadow / range_, 0)
    is_pin = (ratio >= PIN_RATIO_MIN) & ((upper_pct >= PIN_SHADOW_PCT_MIN) | (lower_pct >= PIN_SHADOW_PCT_MIN))
    print(f"So pin bar phat hien: {is_pin.sum()}")

    # engulfing qualification
    is_engulf = np.zeros(n, dtype=bool)
    engulf_direction = np.zeros(n)
    body_top = np.maximum(open_, close)
    body_bot = np.minimum(open_, close)
    cur_sign = np.sign(close - open_)
    for i in range(1, n):
        if body[i] > body[i - 1] and body[i - 1] > 0 and cur_sign[i] != 0 and cur_sign[i] == -np.sign(close[i - 1] - open_[i - 1]) and np.sign(close[i-1]-open_[i-1]) != 0:
            if body_top[i] >= body_top[i - 1] and body_bot[i] <= body_bot[i - 1]:
                is_engulf[i] = True
                engulf_direction[i] = -cur_sign[i]  # huong cua bar BI nhan chim
    print(f"So engulfing bar phat hien: {is_engulf.sum()}")

    # huong tong hop: uu tien engulfing neu ca 2 cung dung (hiem), khong thi dung geom
    direction = np.where(is_engulf, engulf_direction, geom_direction)
    is_pattern = is_pin | is_engulf
    print(f"So bar la pin bar HOAC engulfing (huong xac dinh != 0): {(is_pattern & (direction != 0)).sum()}")

    # vung gan swing cu: dung swing_utils, giong E1
    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]
    sh_broken = np.array([broken_at(i, high[i], "high", close) for i in sh_idx])
    sl_broken = np.array([broken_at(i, low[i], "low", close) for i in sl_idx])

    near_swing = np.zeros(n, dtype=bool)
    for i, b in zip(sh_idx, sh_broken):
        start = i + MIN_AGE_BARS
        end = min(b, n)
        if start >= end:
            continue
        band = high[i] * TOUCH_BAND_PCT
        seg = high[start:end]
        hits = np.where(np.abs(seg - high[i]) <= band)[0]
        near_swing[start + hits] = True
    for i, b in zip(sl_idx, sl_broken):
        start = i + MIN_AGE_BARS
        end = min(b, n)
        if start >= end:
            continue
        band = low[i] * TOUCH_BAND_PCT
        seg = low[start:end]
        hits = np.where(np.abs(seg - low[i]) <= band)[0]
        near_swing[start + hits] = True

    print(f"So bar 'gan swing cu' (touch band E1): {near_swing.sum()}")

    def reversal_success(i, dir_):
        if dir_ == 0 or i + REVERSAL_WINDOW >= n:
            return None
        predicted = -dir_
        for k in range(1, REVERSAL_WINDOW + 1):
            r = ret[i + k]
            if np.sign(r) == predicted and abs(r) > reversal_threshold:
                return True
        return False

    section("G5 - Pin bar/engulfing tai vung swing cu vs baseline toan mau")

    pattern_mask = is_pattern & near_swing & (direction != 0)
    pattern_idx = np.where(pattern_mask)[0]
    pattern_results = [reversal_success(i, direction[i]) for i in pattern_idx]
    pattern_results = [r for r in pattern_results if r is not None]
    n_pattern = len(pattern_results)
    n_pattern_success = sum(pattern_results)
    print(f"So su kien pattern (pin/engulfing) TAI VUNG SWING CU: {n_pattern}")
    if n_pattern > 0:
        print(f"  Dao chieu thanh cong: {n_pattern_success} ({n_pattern_success/n_pattern*100:.2f}%)")

    all_idx = np.where(direction != 0)[0]
    all_idx = all_idx[all_idx + REVERSAL_WINDOW < n]
    baseline_results = [reversal_success(i, direction[i]) for i in all_idx]
    baseline_results = [r for r in baseline_results if r is not None]
    n_baseline = len(baseline_results)
    n_baseline_success = sum(baseline_results)
    print(f"So bar baseline (toan mau, huong xac dinh): {n_baseline}")
    print(f"  Dao chieu thanh cong: {n_baseline_success} ({n_baseline_success/n_baseline*100:.2f}%)")

    if n_pattern > 0:
        table = [[n_pattern_success, n_pattern - n_pattern_success],
                 [n_baseline_success, n_baseline - n_baseline_success]]
        chi2, p, dof, expected = stats.chi2_contingency(table)
        print(f"\nBang 2x2 (pattern-tai-swing vs baseline toan mau): {table}")
        print(f"chi2={chi2:.3f}, p={p:.3e}")

        binom_p = stats.binomtest(n_pattern_success, n_pattern, p=n_baseline_success / n_baseline,
                                   alternative="greater").pvalue
        print(f"Binomial test (pattern > ty le nen): p={binom_p:.3e}")
        print(f"Chenh lech: {n_pattern_success/n_pattern*100 - n_baseline_success/n_baseline*100:+.2f} diem %")
    else:
        print("KHONG co su kien pattern nao tai vung swing cu - khong the kiem dinh.")


if __name__ == "__main__":
    main()
