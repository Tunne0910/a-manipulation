"""Kéo OHLCV XAUUSDm từ MT5 (H1, D1) và lưu ra CSV trong data/.

Chạy: python fetch_data.py
Yêu cầu: terminal MT5 đang mở và đã đăng nhập (mt5.initialize() cần terminal chạy sẵn).
"""
import MetaTrader5 as mt5
import pandas as pd
from pathlib import Path

SYMBOL = "XAUUSDm"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def rates_to_df(rates):
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s", utc=True)
    return df


def main():
    if not mt5.initialize():
        raise RuntimeError(f"mt5.initialize() failed: {mt5.last_error()}")

    if not mt5.symbol_select(SYMBOL, True):
        raise RuntimeError(f"symbol_select({SYMBOL}) failed: {mt5.last_error()}")

    # D1: cap thực tế của broker này là ~3836 bar (từ 2014-01-14)
    d1 = mt5.copy_rates_from_pos(SYMBOL, mt5.TIMEFRAME_D1, 0, 4000)
    if d1 is None:
        raise RuntimeError(f"copy_rates_from_pos D1 failed: {mt5.last_error()}")
    d1_df = rates_to_df(d1)
    d1_path = DATA_DIR / "xauusd_d1.csv"
    d1_df.to_csv(d1_path, index=False)
    print(f"D1: {len(d1_df)} bars, {d1_df['time'].iloc[0]} -> {d1_df['time'].iloc[-1]}  -> {d1_path}")

    # H1: cap thực tế ~56012 bar (từ 2014-01-14)
    h1 = mt5.copy_rates_from_pos(SYMBOL, mt5.TIMEFRAME_H1, 0, 60000)
    if h1 is None:
        raise RuntimeError(f"copy_rates_from_pos H1 failed: {mt5.last_error()}")
    h1_df = rates_to_df(h1)
    h1_path = DATA_DIR / "xauusd_h1.csv"
    h1_df.to_csv(h1_path, index=False)
    print(f"H1: {len(h1_df)} bars, {h1_df['time'].iloc[0]} -> {h1_df['time'].iloc[-1]}  -> {h1_path}")

    mt5.shutdown()


if __name__ == "__main__":
    main()
