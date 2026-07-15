"""Nhom G2 mo rong (2026-07-05): xay G2 (Wyckoff Spring/Upthrust, da Confirmed tu Phase 5
nhung CHUA TUNG duoc xay thanh 1 rule giao dich co PnL) thanh 1 chien luoc FADE cu the.

G2 GOC (`test_group_g2.py`, Confirmed 2026-07-02): swing bi pha (close vuot qua muc) VOI
VOLUME THAP (< median toan mau) co ty le dao chieu tro lai trong 5 bar sau CAO HON RO RET
so voi pha voi volume cao (59.86% vs 50.64%, chi2=104.3, p=1.7e-24) - dung huong Wyckoff
Spring/Upthrust (breakout volume thap = "false breakout", de bi dao nguoc).

Day la TIN HIEU HUONG THAT (khac E3/I2/J1 - chi bao do lon, khong bao huong) - CHUA TUNG
duoc do bang PnL thuc te. Entry o day dung CONFIRMED CLOSE (close cua chinh bar pha, KHONG
phai bracket/stop order) - khong co van de "ai cham truoc" da ha guc 5 pattern truoc.

Rule: khi swing bi pha VOI VOLUME THAP (< median), FADE - vao lenh NGUOC huong pha (swing
high bi pha len -> SHORT; swing low bi pha xuong -> LONG) tai close bar pha. Dong lenh khi
(a) gia dao nguoc quay lai trong muc (dung dinh nghia REVERSAL_WINDOW=5 cua G2 goc) - chot loi
tai close bar do, hoac (b) cham SL=2xATR(14) tai bar pha, hoac (c) het 5 bar ma khong (a)/(b)
xay ra - dong cung tai close bar thu 5 (giu nguyen REVERSAL_WINDOW=5 cua G2 goc, khong tu doi).

Doi chung: (1) nhom volume CAO (dung ro rang giong chi-square goc cua G2), (2) placebo (rule
giong het nhung ap dung tai break kien voi volume THAP nhung o... khong, placebo dung o day la
ap dung FADE tai cac swing break BAT KY khong phan biet volume, so sanh coi volume thap co
THEM gia tri gi khong).

Chay: python test_group_g2_pnl_strategy.py > results_group_g2_pnl_strategy.txt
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
    print(f"So bar H1: {n}, median tick_volume: {median_volume:.1f}")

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
    print(f"Tong so su kien pha (swing high + low): {len(all_breaks)}")

    def simulate_fade(break_bar, price, direction, atr_val):
        """Fade huong pha. direction='high' nghia la bi pha LEN -> fade = vao SHORT.
        Tra ve PnL tho (chua tru spread) hoac None neu thieu du lieu."""
        if break_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        fade_dir = -1 if direction == "high" else 1  # short neu pha len, long neu pha xuong
        entry_price = close[break_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        for j in range(break_bar + 1, window_end + 1):
            # kiem tra SL truoc (dùng high/low trong bar)
            if fade_dir == 1:
                if low[j] <= sl_price:
                    return sl_price - entry_price
            else:
                if high[j] >= sl_price:
                    return entry_price - sl_price
            # kiem tra dao chieu xac nhan (dung dinh nghia goc cua G2: close quay lai trong muc)
            reversed_now = (close[j] < price) if direction == "high" else (close[j] > price)
            if reversed_now:
                return (close[j] - entry_price) * fade_dir
        # het cua so, dong cung tai bar cuoi
        exit_price = close[window_end]
        return (exit_price - entry_price) * fade_dir

    records = []  # (volume_at_break, pnl_raw)
    for i, p, b, direction in all_breaks:
        vol = tick_volume[b]
        pnl = simulate_fade(b, p, direction, atr[b])
        if pnl is not None:
            records.append((vol, pnl))

    records = np.array(records, dtype=[("vol", "f8"), ("pnl", "f8")])
    print(f"So su kien co du lieu mo phong: {len(records)}")

    low_mask = records["vol"] < median_volume
    high_mask = ~low_mask

    for label, mask in [("Volume THAP (< median, dung huong Wyckoff)", low_mask),
                         ("Volume CAO (>= median, doi chung theo G2 goc)", high_mask)]:
        pnl_raw = records["pnl"][mask]
        net = pnl_raw - LIVE_SPREAD_DOLLAR
        p_perm = permutation_p(net)
        print(f"\n--- {label}: n={mask.sum()} ---")
        print(f"  PnL rong TB=${net.mean():+.4f}, median=${np.median(net):+.4f}, win={100*(net>0).mean():.1f}%, "
              f"permutation p(>0)={p_perm:.4f}")

    section_pnl_low = records["pnl"][low_mask] - LIVE_SPREAD_DOLLAR
    section_pnl_high = records["pnl"][high_mask] - LIVE_SPREAD_DOLLAR
    u_stat, u_p = stats.mannwhitneyu(section_pnl_low, section_pnl_high, alternative="greater")
    print(f"\n{'='*90}\nSo sanh truc tiep: Volume THAP co PnL cao hon Volume CAO co y nghia khong?\n{'='*90}")
    print(f"Mann-Whitney (low > high): p={u_p:.4f}")
    print(f"Chenh lech PnL rong TB: {section_pnl_low.mean() - section_pnl_high.mean():+.4f}")

    print(f"\n{'='*90}\nGHI CHU\n{'='*90}")
    print("- Day la lan DAU TIEN G2 duoc do bang PnL thuc te (goc chi do ty le dao chieu nhi phan).")
    print("- SL=2xATR + dong tai xac nhan dao chieu/het 5 bar - chua toi uu, chi la ban dau.")
    print("- Neu Confirmed, buoc tiep theo: verify tick that + EA that qua Claude Code (dung quy trinh)")
    print("  truoc khi tin, dung lap lai sai lam da xay ra voi I3/J-straddle.")


if __name__ == "__main__":
    main()
