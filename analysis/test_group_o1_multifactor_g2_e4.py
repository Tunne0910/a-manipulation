"""
Nhom O1 (2026-07-05) - Multi-factor dau tien: G2 (Wyckoff volume-thap, Confirmed huong that)
+ E4 (muc tron $10, Confirmed nhung effect nho) lam BO LOC CONFLUENCE.

Boi canh: G2-PnL (rieng le, da Reject 2026-07-05) that bai vi risk/reward kem (thang nhieu/
nho, thua it/lon) chu KHONG phai vi tin hieu huong sai (win rate dung huong Wyckoff van giu).
Domain map A-N da can kiet candidate don le moi (COT, DXY lead-lag deu Reject cung ngay) ->
chuyen sang multi-factor: hypothesis o day la trong tap G2-volume-thap, PHAN NAO xay ra GAN
MUC TRON $10 (E4 - anchoring bias, lenh cho tap trung quanh do) co the co risk/reward TOT HON
(vi muc tron co the tao "tuong ho tro/khang cu" that hon, gia đảo chieu dut khoat hon thay vi
lo tho) - CHUA TUNG test truoc day, day la lan dau ket hop 2 Confirmed mechanism thanh 1 bo loc.

PRE-REGISTERED (dinh nghia TRUOC khi chay):
- Tai su dung CHINH XAC swing_utils.py + simulate_fade() cua G2-PnL (khong doi logic entry/
  exit) - chi THEM 1 dieu kien loc: swing price p co "gan muc tron $10" hay khong.
- Dinh nghia "gan muc tron $10" (MOI, chua tung dung, chon truoc khi chay): |p - round(p/10)*10|
  <= 1.0 (trong pham vi $1 quanh 1 boi so cua $10 - 20% khoang cach luoi, mot cach chon hop ly
  khong qua rong/qua hep, KHONG chinh sau khi thay ket qua).
- Chi xet trong tap con VOLUME THAP (< median) - dung dung tap G2 da Confirmed co tin hieu
  huong, KHONG xet lai tap volume cao (da biet khong co tin hieu huong ro rang).
- So sanh PnL rong TB + Mann-Whitney giua 2 nhom: "gan muc tron" vs "khong gan muc tron",
  trong CHINH tap volume thap. Gia thuyet MOT PHIA: gan muc tron co PnL CAO HON.
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
REVERSAL_WINDOW = 5
ATR_PERIOD = 14
SL_MULT = 2.0
LIVE_SPREAD_DOLLAR = 0.24
RANDOM_SEED = 42
N_PERMUTATION = 20000
ROUND_GRID = 10.0
ROUND_TOLERANCE = 1.0  # $1 quanh boi so $10 - chon truoc khi chay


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


def near_round_10(p, tol=ROUND_TOLERANCE):
    nearest = round(p / ROUND_GRID) * ROUND_GRID
    return abs(p - nearest) <= tol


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

    def simulate_fade(break_bar, price, direction, atr_val):
        if break_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        fade_dir = -1 if direction == "high" else 1
        entry_price = close[break_bar]
        sl_dist = SL_MULT * atr_val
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

    records = []  # (price, vol, pnl, near_round)
    for i, p, b, direction in all_breaks:
        vol = tick_volume[b]
        pnl = simulate_fade(b, p, direction, atr[b])
        if pnl is not None:
            records.append((p, vol, pnl, near_round_10(p)))

    records = np.array(records, dtype=[("price", "f8"), ("vol", "f8"), ("pnl", "f8"), ("near_round", "?")])
    print(f"So su kien co du lieu mo phong: {len(records)}")

    low_vol_mask = records["vol"] < median_volume
    low_vol = records[low_vol_mask]
    print(f"Tap volume THAP (G2 goc): n={len(low_vol)}")
    print(f"  Trong do gan muc tron $10 (+/-${ROUND_TOLERANCE}): n={low_vol['near_round'].sum()} "
          f"({100*low_vol['near_round'].mean():.1f}%)")

    near = low_vol[low_vol["near_round"]]
    far = low_vol[~low_vol["near_round"]]

    for label, sub in [("GAN muc tron $10", near), ("KHONG gan muc tron", far)]:
        net = sub["pnl"] - LIVE_SPREAD_DOLLAR
        p_perm = permutation_p(net)
        print(f"\n--- {label}: n={len(sub)} ---")
        print(f"  PnL rong TB=${net.mean():+.4f}, median=${np.median(net):+.4f}, "
              f"win={100*(net>0).mean():.1f}%, permutation p(>0)={p_perm:.4f}")

    net_near = near["pnl"] - LIVE_SPREAD_DOLLAR
    net_far = far["pnl"] - LIVE_SPREAD_DOLLAR
    u_stat, u_p = stats.mannwhitneyu(net_near, net_far, alternative="greater")
    print(f"\n{'='*90}\nSo sanh: GAN muc tron co PnL cao hon KHONG GAN co y nghia khong (1 phia)?\n{'='*90}")
    print(f"Mann-Whitney (near > far): p={u_p:.4f}")
    print(f"Chenh lech PnL rong TB: {net_near.mean() - net_far.mean():+.4f}")


if __name__ == "__main__":
    main()
