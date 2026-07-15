"""Domain tin tuc (buoc quyet dinh) - da xac nhan bien dong mo rong RO RET quanh gio tin
(N2, p<1e-100 tren H1, boi so 2-3x ATR thuong, nhat quan H1+M5) nhung KHONG co huong ro
rang (N1, khong y nghia). Buoc nay thiet ke 1 luat giao dich CU THE khai thac bien dong
(khong can du doan huong) - "straddle breakout": dat lenh cho 2 phia quanh range truoc gio
tin, ben nao bi pha truoc thi vao lenh theo huong do.

QUAN TRONG - ap dung dung 2 bai hoc da hoc tu Nhom H (H3/H4):
1) Dung REALIZED EXIT (dong lenh that tai bar co dinh), KHONG dung MFE (lac quan gia tao).
2) Kiem tra tinh doc lap mau (gap giua su kien) truoc khi tin p-value - da kiem o
   test_news_event_continuation.py: gap median H1=134 bar, M5=1446 bar - THUA, khong lo
   overlap nhu Nhom H.

Luat: pre_range = high/low cua bar NGAY TRUOC gio tin (bar b-1). Trong K bar SAU gio tin
(tu bar b), neu high vuot pre_range_high TRUOC khi low vuot pre_range_low -> vao LONG tai
gia pre_range_high; nguoc lai vao SHORT tai pre_range_low; neu ca 2 cung vuot trong 1 bar
hoac khong ben nao vuot trong K bar -> khong vao lenh (bo qua, ghi nhan ty le). Dong lenh
cung tai bar entry_bar+N (dong cung, khong trailing/TP som - dung nhu H3 da lam).

Doi chung PLACEBO: CHINH XAC cung luat, ap dung tai bar ngau nhien thay vi bar tin tuc.

Chay: python test_news_straddle_breakout.py > results_news_straddle_breakout.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
RELEASE_TIME_ET = {"nfp": (8, 30), "cpi": (8, 30), "fomc": (14, 0)}
ATR_PERIOD = 14
RANDOM_SEED = 42
N_PLACEBO = 3000
LIVE_SPREAD_DOLLAR = 0.24


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def load_event_bars(df_time, freq_minutes):
    sorted_times = df_time.values
    event_bars = []
    for name in ["nfp", "cpi", "fomc"]:
        fname = "fomc_dates.csv" if name == "fomc" else f"{name}_release_dates.csv"
        dts = pd.read_csv(DATA_DIR / fname, parse_dates=["date"])
        hour, minute = RELEASE_TIME_ET[name]
        for d in dts["date"]:
            local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=ET)
            utc_dt = local_dt.tz_convert(UTC)
            bar_start = utc_dt.floor(f"{freq_minutes}min" if freq_minutes < 60 else "h")
            idx = np.searchsorted(sorted_times, np.datetime64(bar_start.tz_localize(None)))
            if 0 <= idx < len(sorted_times):
                event_bars.append(idx)
    return sorted(set(event_bars))


def straddle_trade(b, K, N, high, low, close, atr, n):
    """b = bar su kien (gia dinh vao pre-range la bar b-1). Tra ve realized_return_dollar
    (chua tru spread) hoac None neu khong du lieu / khong vao lenh."""
    if b < 1 or b + K + N >= n or atr[b] <= 0 or np.isnan(atr[b]):
        return None
    pre_high = high[b - 1]
    pre_low = low[b - 1]
    entry_bar = None
    direction = None
    for j in range(b, b + K):
        broke_high = high[j] >= pre_high
        broke_low = low[j] <= pre_low
        if broke_high and broke_low:
            return None  # ca 2 phia cung bi cham trong 1 bar - khong ro huong, bo qua
        if broke_high:
            entry_bar, direction, entry_price = j, 1, pre_high
            break
        if broke_low:
            entry_bar, direction, entry_price = j, -1, pre_low
            break
    if entry_bar is None:
        return None
    exit_bar = entry_bar + N
    if exit_bar >= n:
        return None
    pnl_dollar = (close[exit_bar] - entry_price) * direction
    return pnl_dollar


def run_one(fname, label, cutoff, freq_minutes, K_list, N_list):
    df = pd.read_csv(DATA_DIR / fname, parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    if cutoff:
        df = df[df["time"] >= pd.Timestamp(cutoff, tz="UTC")]
    df = df.sort_values("time").reset_index(drop=True)
    df["time_naive"] = df["time"].dt.tz_localize(None)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)

    event_idx = load_event_bars(df["time_naive"], freq_minutes)
    print(f"\n{'#'*90}\n# {label} - n bar={n}, so su kien tin tuc={len(event_idx)}\n{'#'*90}")

    rng = np.random.default_rng(RANDOM_SEED)
    placebo_idx = rng.integers(1, n, size=N_PLACEBO)

    for K in K_list:
        for Nn in N_list:
            real_pnls = [v for b in event_idx if (v := straddle_trade(b, K, Nn, high, low, close, atr, n)) is not None]
            placebo_pnls = [v for b in placebo_idx if (v := straddle_trade(b, K, Nn, high, low, close, atr, n)) is not None]
            real_pnls = np.array(real_pnls)
            placebo_pnls = np.array(placebo_pnls)
            n_no_trigger_real = len(event_idx) - len(real_pnls)

            if len(real_pnls) < 8 or len(placebo_pnls) < 20:
                print(f"K={K}, N={Nn}: KHONG DU DU LIEU (real n={len(real_pnls)})")
                continue

            real_net = real_pnls - LIVE_SPREAD_DOLLAR
            placebo_net = placebo_pnls - LIVE_SPREAD_DOLLAR
            u_stat, u_p = stats.mannwhitneyu(real_pnls, placebo_pnls, alternative="greater")
            win_rate_real = (real_net > 0).mean()
            win_rate_placebo = (placebo_net > 0).mean()

            print(f"\nK={K} bar cho breakout, N={Nn} bar giu lenh:")
            print(f"  REAL: n vao lenh={len(real_pnls)} (bo qua/khong trigger={n_no_trigger_real}), "
                  f"PnL tho TB=${real_pnls.mean():+.4f}, PnL rong (tru spread ${LIVE_SPREAD_DOLLAR}) TB=${real_net.mean():+.4f}, "
                  f"win rate rong={win_rate_real*100:.1f}%")
            print(f"  PLACEBO: n vao lenh={len(placebo_pnls)}, PnL tho TB=${placebo_pnls.mean():+.4f}, "
                  f"PnL rong TB=${placebo_net.mean():+.4f}, win rate rong={win_rate_placebo*100:.1f}%")
            print(f"  Chenh lech PnL tho (REAL - PLACEBO)=${real_pnls.mean()-placebo_pnls.mean():+.4f}  "
                  f"Mann-Whitney p={u_p:.4f}")


def main():
    run_one("xauusd_h1.csv", "H1", "2017-02-27", 60, K_list=[1, 2], N_list=[1, 3, 5, 10])
    run_one("xauusd_m5.csv", "M5", None, 5, K_list=[1, 3], N_list=[3, 6, 12, 24])


if __name__ == "__main__":
    main()
