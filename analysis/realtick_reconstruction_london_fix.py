"""Dong khoang trong bang chung con lai cho Nhom J (London Fix): verify nhom "ca 2 muc
cung cham 1 bar" (bar-level Python danh dau, Model=0 MQL5 van vao lenh duoc, PnL that
theo Model=0 la -$6,69/lenh) bang TICK LICH SU THAT (khong phai Model=0) - dung DUNG
cau truc realtick_reconstruction.py da dung cho NewsStraddleBreakout, doi sang luat/du
lieu London Fix (K=1,N=6 - cau hinh tot nhat da dung o muc 5 bao cao goc).

Ly do can buoc nay (KHONG the coi Model=0 la du): Model=0 ("Every tick") noi suy diem
dieu khien tu du lieu M1 that giua OHLC, sai so nam trong pham vi ~1 phut (nguon: MQL5
Article "The Algorithm of Ticks' Generation within the Strategy Tester",
mql5.com/en/articles/75) - dung o NHOM su kien ma thu tu cham gia mo ho nhat (ca 2 muc
cung cham 1 bar) la dung luc sai so nay quan trong nhat.

Chi verify cho cac su kien bar-level Python da danh dau "both_touched" VA nam trong
khoang tick that con san (>=2026-01-01, gioi han cung da xac nhan truoc) - lay tu
match_real_vs_python_london_fix_merged.csv.

Chay: python realtick_reconstruction_london_fix.py
"""
import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import timedelta

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ANALYSIS_DIR = Path(__file__).resolve().parent
SYMBOL = "XAUUSDm"
K, N = 1, 6
SL_ATR_MULT = 2.0
ATR_PERIOD = 14
TICK_DEPTH_START = pd.Timestamp("2026-01-01", tz="UTC")  # gioi han cung da xac nhan truoc
LOT = 0.01


def wilder_atr(high, low, close, period):
    """Dung Wilder smoothing - khop DUNG cong thuc iATR() MQL5 that (khac SMA cua bar-
    level Python) - vi muc dich o day la mo phong lai CHINH XAC EA that, khong phai hoi
    "Python bar-level noi gi"."""
    prev_close = close.shift(1)
    tr = pd.concat([high - low, (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
    atr = tr.copy()
    atr.iloc[:period] = np.nan
    atr.iloc[period - 1] = tr.iloc[:period].mean()
    for i in range(period, len(tr)):
        atr.iloc[i] = (atr.iloc[i - 1] * (period - 1) + tr.iloc[i]) / period
    return atr


def main():
    merged = pd.read_csv(ANALYSIS_DIR / "match_real_vs_python_london_fix_merged.csv", parse_dates=["event_bar_time"])
    merged["event_bar_time"] = pd.to_datetime(merged["event_bar_time"], utc=True)
    both_touched = merged[merged["py_status"] == "both_touched"].copy()
    both_touched_recent = both_touched[both_touched["event_bar_time"] >= TICK_DEPTH_START]
    print(f"So su kien 'both_touched' (bar-level) trong toan bo mau: {len(both_touched)}")
    print(f"So su kien nam trong khoang tick that con san (>= {TICK_DEPTH_START.date()}): {len(both_touched_recent)}")
    if len(both_touched_recent) == 0:
        print("KHONG co su kien nao de verify - dung lai.")
        return

    if not mt5.initialize():
        print("initialize failed", mt5.last_error())
        return
    mt5.symbol_select(SYMBOL, True)
    info = mt5.symbol_info(SYMBOL)
    point = info.point
    tick_value = info.trade_tick_value
    tick_size = info.trade_tick_size
    value_per_point_1lot = tick_value * (point / tick_size)

    bars = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    bars["time"] = pd.to_datetime(bars["time"], utc=True)
    bars = bars.set_index("time").sort_index()
    bars["atr14"] = wilder_atr(bars["high"], bars["low"], bars["close"], ATR_PERIOD)
    bar_index = bars.index

    results = []
    for _, ev in both_touched_recent.iterrows():
        t_event = ev["event_bar_time"]
        model0_pnl = ev["pnl_real"]

        if t_event not in bar_index:
            results.append({"t": t_event, "outcome": "no_bar", "model0_pnl": model0_pnl})
            continue
        pos = bar_index.get_loc(t_event)
        if pos == 0:
            continue
        range_high = bars["high"].iloc[pos - 1]
        range_low = bars["low"].iloc[pos - 1]
        atr_val = bars["atr14"].iloc[pos - 1]
        if pd.isna(atr_val) or atr_val <= 0:
            results.append({"t": t_event, "outcome": "invalid_atr", "model0_pnl": model0_pnl})
            continue

        window_end_dt = (t_event + timedelta(hours=K + N + 2)).to_pydatetime()
        ticks = mt5.copy_ticks_range(SYMBOL, t_event.to_pydatetime(), window_end_dt, mt5.COPY_TICKS_ALL)
        if ticks is None or len(ticks) == 0:
            results.append({"t": t_event, "outcome": "no_tick_data", "model0_pnl": model0_pnl})
            continue
        tdf = pd.DataFrame(ticks)
        tdf["time_dt"] = pd.to_datetime(tdf["time_msc"], unit="ms", utc=True)

        pending_end = t_event + timedelta(hours=K)
        window1 = tdf[tdf["time_dt"] < pending_end]

        entry_row = None
        direction = None
        entry_theo = None
        both_same_tick = False
        for _, tick in window1.iterrows():
            hit_buy = tick["ask"] >= range_high
            hit_sell = tick["bid"] <= range_low
            if hit_buy and hit_sell:
                both_same_tick = True
                break
            if hit_buy:
                entry_row, direction, entry_theo = tick, 1, range_high
                break
            if hit_sell:
                entry_row, direction, entry_theo = tick, -1, range_low
                break

        if both_same_tick:
            results.append({"t": t_event, "outcome": "both_same_tick_real", "model0_pnl": model0_pnl})
            continue
        if entry_row is None:
            results.append({"t": t_event, "outcome": "expired_real", "model0_pnl": model0_pnl})
            continue

        entry_price = entry_row["ask"] if direction == 1 else entry_row["bid"]
        entry_time = entry_row["time_dt"]
        slippage = (entry_price - entry_theo) if direction == 1 else (entry_theo - entry_price)

        sl_dist = atr_val * SL_ATR_MULT
        sl_price = entry_price - direction * sl_dist
        exit_deadline = entry_time + timedelta(hours=N)

        window2 = tdf[(tdf["time_dt"] >= entry_time) & (tdf["time_dt"] <= exit_deadline)]
        exit_price = None
        exit_reason = None
        for _, tick in window2.iterrows():
            if direction == 1 and tick["bid"] <= sl_price:
                exit_price, exit_reason = tick["bid"], "SL"
                break
            if direction == -1 and tick["ask"] >= sl_price:
                exit_price, exit_reason = tick["ask"], "SL"
                break
        if exit_price is None:
            last_ticks = tdf[tdf["time_dt"] <= exit_deadline]
            if len(last_ticks) == 0:
                results.append({"t": t_event, "outcome": "no_tick_at_exit", "model0_pnl": model0_pnl})
                continue
            last_tick = last_ticks.iloc[-1]
            exit_price = last_tick["bid"] if direction == 1 else last_tick["ask"]
            exit_reason = "N_bar_time"

        pnl_points = (exit_price - entry_price) / point * direction
        pnl_dollar = pnl_points * value_per_point_1lot * (LOT / 1.0)

        results.append({
            "t": t_event, "outcome": "filled", "direction": direction,
            "entry_theo": entry_theo, "entry_real": entry_price, "slippage_$": slippage,
            "exit_reason": exit_reason, "pnl_real_tick": pnl_dollar, "model0_pnl": model0_pnl,
        })

    mt5.shutdown()

    df = pd.DataFrame(results)
    df.to_csv(ANALYSIS_DIR / "realtick_london_fix_both_touched_results.csv", index=False)
    print(f"\nTong so su kien xu ly: {len(df)}")
    print(df["outcome"].value_counts())
    print(df.to_string())

    filled = df[df["outcome"] == "filled"]
    if len(filled) > 0:
        print(f"\n=== {len(filled)} su kien 'both_touched' (bar-level) VERIFY BANG TICK THAT ===")
        print(f"PnL tick THAT TB/lenh: ${filled['pnl_real_tick'].mean():+.4f}, tong=${filled['pnl_real_tick'].sum():+.2f}")
        print(f"PnL Model=0 TB/lenh (DUNG cac su kien nay): ${filled['model0_pnl'].mean():+.4f}, tong=${filled['model0_pnl'].sum():+.2f}")
        print(f"Slippage entry TB: ${filled['slippage_$'].mean():+.4f}")
        both_same = (df["outcome"] == "both_same_tick_real").sum()
        print(f"So su kien ca 2 muc CUNG CHAM 1 TICK THAT (khong the phan giai duoc, kha nang cao "
              f"gia gap manh): {both_same}")


if __name__ == "__main__":
    main()
