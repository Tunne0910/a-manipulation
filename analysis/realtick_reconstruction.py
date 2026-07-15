"""Mo phong lai CHINH XAC logic NewsStraddleBreakout.mq5 bang TICK THAT (copy_ticks_range,
da xac nhan lay duoc du lieu that qua Python API cho khoang 2026-01-01 -> 2026-07-04, 54.4
trieu tick) - dung khi Model=3 (Every tick based on real ticks) cua Strategy Tester KHONG
chay duoc qua /config CLI trong moi truong nay (that bai giong het nhau o ca 3 khoang thoi
gian da thu: full range, 2 thang gan day, 6 thang gan day - xem
phase6_news_straddle_slippage_investigation.md muc 1).

Muc dich: (a) do TRUC TIEP slippage entry that (gia dat lenh cho vs gia khop that tren tick
that), (b) so sanh SO LENH/PnL voi Model=0 (tick gia lap tu OHLC) tren CUNG khoang du lieu,
de biet Model=0 co dang tao ra ket qua sai lech dang ke khong.

Quy uoc khop lenh (dung theo chuan giao dich that):
- Buy-stop kich hoat khi ASK >= range_high (mua o gia ASK).
- Sell-stop kich hoat khi BID <= range_low (ban o gia BID).
- Dong BUY (SL hoac het N bar) tai gia BID (ban de dong).
- Dong SELL (SL hoac het N bar) tai gia ASK (mua de dong).

Chay: python realtick_reconstruction.py
"""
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
    if not mt5.initialize():
        print("initialize failed", mt5.last_error())
        return
    mt5.symbol_select(SYMBOL, True)
    info = mt5.symbol_info(SYMBOL)
    point = info.point
    tick_value = info.trade_tick_value
    tick_size = info.trade_tick_size
    value_per_point_1lot = tick_value * (point / tick_size)
    print(f"point={point}, tick_value={tick_value}, tick_size={tick_size}, "
          f"gia_tri_1_diem_1_lot=${value_per_point_1lot:.4f}, LOT={LOT}")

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
        range_high = bars["high"].iloc[pos - 1]
        range_low = bars["low"].iloc[pos - 1]
        atr_val = bars["atr14"].iloc[pos - 1]
        if pd.isna(atr_val) or atr_val <= 0:
            continue

        # Pull tick that cho ca cua so K (cho khop) + N (giu lenh), du du cho ca 2 giai doan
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
            continue  # da ghi both_filled_same_tick o tren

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
        pnl_dollar = pnl_points * value_per_point_1lot * (LOT / 1.0)  # value_per_point_1lot da la 1 lot chuan, LOT=0.01

        results.append({
            "t": t_event, "type": etype, "outcome": "filled", "direction": direction,
            "entry_theo": entry_theo, "entry_real": entry_price, "slippage_$": slippage,
            "exit_reason": exit_reason, "exit_price": exit_price, "pnl_$": pnl_dollar,
        })

    mt5.shutdown()

    df = pd.DataFrame(results)
    df.to_csv(DATA_DIR.parent / "analysis" / "realtick_reconstruction_results.csv", index=False)
    print(f"\nTong so su kien xu ly: {len(df)}")
    print(df["outcome"].value_counts())

    filled = df[df["outcome"] == "filled"]
    if len(filled) > 0:
        print(f"\n=== {len(filled)} lenh THUC SU khop (tick that) ===")
        print(f"Slippage entry TB: ${filled['slippage_$'].mean():+.4f}, median=${filled['slippage_$'].median():+.4f}, "
              f"min=${filled['slippage_$'].min():+.4f}, max=${filled['slippage_$'].max():+.4f}")
        print(f"PnL TB/lenh (truoc spread/swap): ${filled['pnl_$'].mean():+.4f}, tong=${filled['pnl_$'].sum():+.2f}")
        print(f"Ty le SL/het N bar: {dict(filled['exit_reason'].value_counts())}")
        print("\nTheo loai su kien:")
        for t in ["NFP", "CPI", "FOMC", "CLAIMS"]:
            sub = filled[filled["type"] == t]
            if len(sub) > 0:
                print(f"  {t}: n={len(sub)}, PnL TB=${sub['pnl_$'].mean():+.4f}, slippage TB=${sub['slippage_$'].mean():+.4f}")


if __name__ == "__main__":
    main()
