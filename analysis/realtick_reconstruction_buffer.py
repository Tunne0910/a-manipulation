"""Ban mo rong cua realtick_reconstruction.py - them tham so BUFFER_ATR_MULT (buffer entry
- prompt_claude_code_test_buffer_entry.md) de kiem chung bang tick THAT cho ca 2 muc buffer
(0.25 va 0.5) da test qua Model=0. Logic giong het realtick_reconstruction.py, chi khac:
entry_theo (gia ly thuyet dat lenh cho) = range_high + buffer / range_low - buffer, thay vi
dung tai range_high/range_low.

Chay: python realtick_reconstruction_buffer.py 0.25
      python realtick_reconstruction_buffer.py 0.5
"""
import sys
import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import timedelta

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SYMBOL = "XAUUSDm"
K_MACRO, K_CLAIMS = 2, 1
N_MACRO, N_CLAIMS = 10, 1
SL_ATR_MULT = 2.0
ATR_PERIOD = 14
WINDOW_START = pd.Timestamp("2026-01-01", tz="UTC")
WINDOW_END = pd.Timestamp("2026-07-04", tz="UTC")
LOT = 0.01


def wilder_atr(high, low, close, period):
    prev_close = close.shift(1)
    tr = pd.concat([high - low, (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
    atr = tr.copy()
    atr.iloc[:period] = np.nan
    atr.iloc[period - 1] = tr.iloc[:period].mean()
    for i in range(period, len(tr)):
        atr.iloc[i] = (atr.iloc[i - 1] * (period - 1) + tr.iloc[i]) / period
    return atr


def main():
    buffer_mult = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    print(f"BUFFER_ATR_MULT = {buffer_mult}")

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

    events = pd.read_csv(DATA_DIR / "news_events.csv", parse_dates=["event_bar_utc"])
    events["event_bar_utc"] = events["event_bar_utc"].dt.tz_localize("UTC")
    events = events[(events["event_bar_utc"] >= WINDOW_START) & (events["event_bar_utc"] <= WINDOW_END)]
    events = events.sort_values("event_bar_utc").reset_index(drop=True)
    print(f"So su kien trong khoang {WINDOW_START.date()} -> {WINDOW_END.date()}: {len(events)}")

    results = []
    for _, ev in events.iterrows():
        t_event, etype = ev["event_bar_utc"], ev["event_type"]
        is_macro = etype != "CLAIMS"
        K = K_MACRO if is_macro else K_CLAIMS
        N = N_MACRO if is_macro else N_CLAIMS

        if t_event not in bar_index:
            continue
        pos = bar_index.get_loc(t_event)
        if pos == 0:
            continue
        raw_high = bars["high"].iloc[pos - 1]
        raw_low = bars["low"].iloc[pos - 1]
        atr_val = bars["atr14"].iloc[pos - 1]
        if pd.isna(atr_val) or atr_val <= 0:
            continue

        buffer_dist = atr_val * buffer_mult
        range_high = raw_high + buffer_dist
        range_low = raw_low - buffer_dist

        window_end_dt = (t_event + timedelta(hours=K + N + 2)).to_pydatetime()
        ticks = mt5.copy_ticks_range(SYMBOL, t_event.to_pydatetime(), window_end_dt, mt5.COPY_TICKS_ALL)
        if ticks is None or len(ticks) == 0:
            results.append({"t": t_event, "type": etype, "outcome": "no_tick_data"})
            continue
        tdf = pd.DataFrame(ticks)
        tdf["time_dt"] = pd.to_datetime(tdf["time_msc"], unit="ms", utc=True)

        pending_end = t_event + timedelta(hours=K)
        window1 = tdf[tdf["time_dt"] < pending_end]

        entry_row = None
        direction = None
        entry_theo = None
        for _, tick in window1.iterrows():
            hit_buy = tick["ask"] >= range_high
            hit_sell = tick["bid"] <= range_low
            if hit_buy and hit_sell:
                results.append({"t": t_event, "type": etype, "outcome": "both_filled_same_tick"})
                entry_row = "VOID"
                break
            if hit_buy:
                entry_row, direction, entry_theo = tick, 1, range_high
                break
            if hit_sell:
                entry_row, direction, entry_theo = tick, -1, range_low
                break

        if entry_row is None:
            results.append({"t": t_event, "type": etype, "outcome": "expired_no_fill"})
            continue
        if isinstance(entry_row, str):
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
                results.append({"t": t_event, "type": etype, "outcome": "no_tick_at_exit"})
                continue
            last_tick = last_ticks.iloc[-1]
            exit_price = last_tick["bid"] if direction == 1 else last_tick["ask"]
            exit_reason = "N_bar_time"

        pnl_points = (exit_price - entry_price) / point * direction
        pnl_dollar = pnl_points * value_per_point_1lot * (LOT / 1.0)

        results.append({
            "t": t_event, "type": etype, "outcome": "filled", "direction": direction,
            "entry_theo": entry_theo, "entry_real": entry_price, "slippage_$": slippage,
            "exit_reason": exit_reason, "exit_price": exit_price, "pnl_$": pnl_dollar,
        })

    mt5.shutdown()

    df = pd.DataFrame(results)
    out_name = f"realtick_reconstruction_buffer_{str(buffer_mult).replace('.', 'p')}_results.csv"
    df.to_csv(Path(__file__).resolve().parent / out_name, index=False)
    print(f"\nTong so su kien xu ly: {len(df)}")
    print(df["outcome"].value_counts())

    filled = df[df["outcome"] == "filled"]
    if len(filled) > 0:
        print(f"\n=== {len(filled)} lenh THUC SU khop (tick that, buffer={buffer_mult}) ===")
        print(f"Slippage entry TB: ${filled['slippage_$'].mean():+.4f}")
        print(f"PnL TB/lenh (truoc spread/swap): ${filled['pnl_$'].mean():+.4f}, tong=${filled['pnl_$'].sum():+.2f}")
        print(f"Ty le SL/het N bar: {dict(filled['exit_reason'].value_counts())}")

        rng = np.random.default_rng(42)
        pnls = filled["pnl_$"].values
        real_total = pnls.sum()
        n_perm = 20000
        signs = rng.choice([-1, 1], size=(n_perm, len(pnls)))
        perm_totals = (signs * np.abs(pnls)).sum(axis=1)
        p = (perm_totals >= real_total).mean()
        print(f"Permutation test (20000 lan, sign-flip): real_total=${real_total:.2f}, p={p:.5f}")


if __name__ == "__main__":
    main()
