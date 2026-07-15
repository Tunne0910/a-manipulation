"""Keo OHLCV XAUUSDm tu MT5 (M15, M30) cho viec kham pha timeframe moi (M15/M30
chua tung duoc test trong du an - xem prompt_claude_code_pull_m15_m30_cost_first.md).
Dung dung pattern fetch_data_m1m5.py: copy_rates_from_pos theo lo toi da 99999 bar,
lap den khi het du lieu that - KHONG gia dinh truoc do dai lich su (H1 co ~56012 bar/
9.5 nam nen M15/M30 nhieu kha nang vuot gioi han 1 lan goi 99999, phai lap).

Chay: python fetch_data_m15m30.py
Yeu cau: terminal MT5 dang mo va da dang nhap.
"""
import MetaTrader5 as mt5
import pandas as pd
from pathlib import Path

SYMBOL = "XAUUSDm"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
MAX_COUNT_PER_CALL = 99999  # gioi han cung cua API copy_rates_from_pos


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

    for tf_name, tf_const, out_name in [
        ("M15", mt5.TIMEFRAME_M15, "xauusd_m15.csv"),
        ("M30", mt5.TIMEFRAME_M30, "xauusd_m30.csv"),
    ]:
        print(f"=== {tf_name} ===")
        df = fetch_full_history(SYMBOL, tf_const, tf_name)
        if df is None:
            raise RuntimeError(f"Khong keo duoc du lieu {tf_name}")
        path = DATA_DIR / out_name
        df.to_csv(path, index=False)
        span_days = (df["time"].iloc[-1] - df["time"].iloc[0]).total_seconds() / 86400
        print(f"{tf_name} TONG: {len(df)} bar, {df['time'].iloc[0]} -> {df['time'].iloc[-1]} "
              f"(~{span_days:.1f} ngay, ~{span_days/365.25:.2f} nam) -> {path}\n")

    mt5.shutdown()


if __name__ == "__main__":
    main()
