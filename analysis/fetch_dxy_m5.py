"""Keo OHLCV DXYm (US Dollar Index, Exness) khung M5 tu MT5 -> data/dxy_m5.csv.

Dung dung pattern fetch_data_m1m5.py: copy_rates_from_pos theo lo 99999 bar
(gioi han cung API), lap den khi het du lieu that - KHONG gia dinh truoc do dai
lich su broker. Cung cot voi xauusd_m5.csv.

Chay: python fetch_dxy_m5.py  (terminal MT5 dang mo, da dang nhap)
"""
import MetaTrader5 as mt5
import pandas as pd
from pathlib import Path

SYMBOL = "DXYm"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
MAX_COUNT_PER_CALL = 99999


def rates_to_df(rates):
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s", utc=True)
    return df


def fetch_full_history(symbol, timeframe, timeframe_name):
    all_batches = []
    pos = 0
    while True:
        rates = mt5.copy_rates_from_pos(symbol, timeframe, pos, MAX_COUNT_PER_CALL)
        if rates is None or len(rates) == 0:
            print(f"  [{timeframe_name}] vi tri {pos}: khong con du lieu them ({mt5.last_error()})")
            break
        df_batch = rates_to_df(rates)
        all_batches.append(df_batch)
        print(f"  [{timeframe_name}] vi tri {pos}: nhan {len(df_batch)} bar, "
              f"{df_batch['time'].iloc[0]} -> {df_batch['time'].iloc[-1]}")
        if len(rates) < MAX_COUNT_PER_CALL:
            break
        pos += len(rates)
    if not all_batches:
        return None
    full_df = pd.concat(all_batches, ignore_index=True)
    return full_df.drop_duplicates(subset="time").sort_values("time").reset_index(drop=True)


def main():
    if not mt5.initialize():
        raise RuntimeError(f"mt5.initialize() failed: {mt5.last_error()}")
    if not mt5.symbol_select(SYMBOL, True):
        raise RuntimeError(f"symbol_select({SYMBOL}) failed: {mt5.last_error()}")

    df = fetch_full_history(SYMBOL, mt5.TIMEFRAME_M5, "M5")
    if df is None:
        raise RuntimeError("Khong keo duoc du lieu M5 cho DXYm")

    out = DATA_DIR / "dxy_m5.csv"
    df.to_csv(out, index=False)
    span_days = (df["time"].iloc[-1] - df["time"].iloc[0]).total_seconds() / 86400
    print(f"\nM5 TONG: {len(df)} bar, {df['time'].iloc[0]} -> {df['time'].iloc[-1]} "
          f"(~{span_days:.1f} ngay, ~{span_days/30.4:.1f} thang) -> {out}")

    mt5.shutdown()


if __name__ == "__main__":
    main()
