"""
Nhom Q1 (2026-07-05) - Kiem tra lever CHUA TUNG thu: thu hep SL (thay vi 2xATR co dinh
tu dau du an), dong co thuc su moi phat hien qua phan tich constraint von that.

PHAT HIEN LAM CO SO (tinh truoc khi chay, tu du lieu thuc da co):
- ATR(14) D1 gan nhat (~$99.77) -> SL=2xATR D1 = $199.54 = 99.8% von $200 cho 0.01 lot ->
  loai hoan toan pivot sang D1 voi kien truc rui ro hien tai.
- ATR(14) H1 gan nhat (~$20.76) -> SL=2xATR H1 = $41.52 = 20.75% von $200 cho 1 lenh - RUI
  RO CAO hon muc thuong duoc khuyen nghi (1-2%/lenh), va MOI test G2/O1/O2/P tu dau den gio
  deu dung co dinh SL=2xATR ma CHUA TUNG kiem tra co phu hop voi $200 von that hay khong -
  day la 1 gia dinh ke thua tu dac ta EA ban dau, chua bao gio bi challenge.
- Nhom O2 da chan doan: bien do dao chieu that (dung huong G2, xay ra 60% thoi gian) qua
  NHO so voi SL=2xATR - nhung O2 CHI thu doi TP (giu SL co dinh). CHUA TUNG thu giam SL -
  day la 1 lever thuc su chua khai thac, khong phai "thu them 1 tham so" mu.

PRE-REGISTERED (dinh nghia TRUOC khi chay):
- Giu nguyen entry (fade tai close bar pha, TOAN BO universe - khong gioi han truoc volume
  thap/cao, giong Nhom P) va exit "chot khi dao chieu xac nhan hoac het 5 bar" (thiet ke TOT
  NHAT da tim duoc, Nhom O2) - CHI doi SL_MULT.
- Test 4 muc SL_MULT: 0.25, 0.5, 1.0, 2.0 (2.0 = ban goc, doi chieu). Bao cao CA 4, khong
  chon dep nhat.
- Tinh CA (a) PnL rong TB/lenh (nhu cac test truoc) VA (b) rui ro thuc te: SL_MULT x ATR
  tai thoi diem GAN NHAT trong mau (2026) so voi von $200 - de biet muc nao THUC SU an toan
  cho $200, khong chi muc nao co PnL dep tren trung binh 9,5 nam qua (ATR da thay doi rat
  nhieu qua thoi gian, tu $7 den $293).
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
REVERSAL_WINDOW = 5
ATR_PERIOD = 14
SL_MULTS = [0.25, 0.5, 1.0, 2.0]
# Kich ban chi phi round-turn 0.01 lot XAUUSDm - xem real_cost_and_account_type_report.md
# de biet nguon tung con so (Standard = Observed; Raw/Zero = Supported (commission chinh
# thuc) + Inferred (spread, chua do live duoc tren Exness that, dung Dukascopy ECN that
# 2017-2020 lam proxy tham khao vi khong mo duoc demo Raw/Zero moi)).
COST_SCENARIOS = {
    "Standard (Observed, $0.24)": 0.24,
    "Raw Spread tot nhat (spread~0 + $7/lot commission)": 0.07,
    "Zero tot nhat (spread~0 + $5.5/lot commission)": 0.055,
    "Raw Spread neu spread that ~= Dukascopy 2020 ($0.40) + commission": 0.47,
    "Zero neu spread that ~= Dukascopy 2020 ($0.40) + commission": 0.455,
}
RANDOM_SEED = 42
N_PERMUTATION = 20000
CAPITAL = 200.0


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def permutation_p(pnls, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    pnls = np.array(pnls)
    real_sum = pnls.sum()
    abs_vals = np.abs(pnls)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(pnls)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    tick_volume = df["tick_volume"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    median_volume = np.median(tick_volume)
    atr_recent = atr[~np.isnan(atr)][-1]
    print(f"ATR(14) H1 gan nhat trong mau: ${atr_recent:.2f}")
    for m in SL_MULTS:
        sl_dollar = m * atr_recent
        print(f"  SL_MULT={m}: SL that hien tai = ${sl_dollar:.2f} = {100*sl_dollar/CAPITAL:.1f}% von $200")
    print()

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n:
                breaks.append((i, p, b, direction))
        return breaks

    sh_breaks = collect_breaks(sh_idx, high[sh_idx], "high")
    sl_breaks = collect_breaks(sl_idx, low[sl_idx], "low")
    all_breaks = sh_breaks + sl_breaks
    print(f"Tong so su kien pha: {len(all_breaks)}  |  median tick_volume: {median_volume:.1f}")
    print()

    def simulate_fade(break_bar, price, direction, atr_val, sl_mult):
        if break_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        fade_dir = -1 if direction == "high" else 1
        entry_price = close[break_bar]
        sl_dist = sl_mult * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        for j in range(break_bar + 1, window_end + 1):
            if fade_dir == 1:
                if low[j] <= sl_price:
                    return sl_price - entry_price
            else:
                if high[j] >= sl_price:
                    return entry_price - sl_price
            reversed_now = (close[j] < price) if direction == "high" else (close[j] > price)
            if reversed_now:
                return (close[j] - entry_price) * fade_dir
        exit_price = close[window_end]
        return (exit_price - entry_price) * fade_dir

    base_records = []
    for i, p, b, direction in all_breaks:
        vol = tick_volume[b]
        if b + 1 >= n or atr[b] <= 0 or np.isnan(atr[b]):
            continue
        base_records.append((vol, b, direction, atr[b]))

    records_full = []
    for i, p, b, direction in all_breaks:
        vol = tick_volume[b]
        if b + 1 >= n or atr[b] <= 0 or np.isnan(atr[b]):
            continue
        if vol >= median_volume:
            continue
        records_full.append((p, b, direction, atr[b]))

    print(f"(Xac nhan lai) Tap volume THAP: n={len(records_full)}")
    print()

    pnls_by_sl = {}
    for sl_mult in SL_MULTS:
        pnls = []
        for p, b, direction, atr_val in records_full:
            pnl = simulate_fade(b, p, direction, atr_val, sl_mult)
            if pnl is not None:
                pnls.append(pnl)
        pnls_by_sl[sl_mult] = np.array(pnls)

    for scenario_name, cost in COST_SCENARIOS.items():
        print(f"===== Kich ban chi phi: {scenario_name} (${cost:.3f}/lenh) =====")
        for sl_mult in SL_MULTS:
            gross = pnls_by_sl[sl_mult]
            net = gross - cost
            p_perm = permutation_p(net)
            sl_dollar_now = sl_mult * atr_recent
            r_net_mean = net.mean() / sl_dollar_now
            print(f"  SL_MULT={sl_mult} (SL=${sl_dollar_now:.2f}, {100*sl_dollar_now/CAPITAL:.1f}% von): "
                  f"n={len(net)}  PnL rong TB=${net.mean():+.4f} ({r_net_mean:+.4f}R)  "
                  f"win={100*(net>0).mean():.1f}%  permutation p(>0)={p_perm:.4f}")
        print()


if __name__ == "__main__":
    main()
