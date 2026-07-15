"""Luu 1 mau nho tick data (1 ngay day du) de tham khao/verify cau truc - KHONG phai
toan bo lich su, vi da xac nhan du lieu khong co truong buy/sell-initiated va khong co
trade price that (last luon = 0) - xem phase3b_domain_map.md muc 4 cho ly do day du.

Chi giu field co y nghia: time, bid, ask, flags (bo last/volume/volume_real vi luon = 0).

Chay: python fetch_tick_sample.py
"""
import MetaTrader5 as mt5
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

SYMBOL = "XAUUSDm"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
SAMPLE_DATE = datetime(2026, 7, 2, tzinfo=timezone.utc)


def main():
    if not mt5.initialize():
        raise RuntimeError(f"mt5.initialize() failed: {mt5.last_error()}")
    if not mt5.symbol_select(SYMBOL, True):
        raise RuntimeError(f"symbol_select({SYMBOL}) failed: {mt5.last_error()}")

    start = SAMPLE_DATE.replace(hour=0, minute=0, second=0, microsecond=0)
    end = SAMPLE_DATE.replace(hour=23, minute=59, second=59, microsecond=0)
    ticks = mt5.copy_ticks_range(SYMBOL, start, end, mt5.COPY_TICKS_ALL)
    if ticks is None:
        raise RuntimeError(f"copy_ticks_range failed: {mt5.last_error()}")

    df = pd.DataFrame(ticks)
    print(f"Tong tick lay duoc: {len(df)}")
    print(f"last != 0: {(df['last'] != 0).sum()} (ky vong 0)")
    print(f"volume != 0: {(df['volume'] != 0).sum()} (ky vong 0)")
    print(f"unique flags: {sorted(df['flags'].unique().tolist())}")

    # chi giu field co y nghia
    df["time"] = pd.to_datetime(df["time"], unit="s", utc=True)
    out = df[["time", "bid", "ask", "flags"]].copy()

    out_path = DATA_DIR / f"xauusd_ticks_sample_{SAMPLE_DATE.date()}.csv"
    out.to_csv(out_path, index=False)
    print(f"Da luu {len(out)} dong -> {out_path}")

    mt5.shutdown()


if __name__ == "__main__":
    main()
