"""Doi chieu doc lap so lenh cua NewsStraddleBreakout EA (MQL5, Strategy Tester Model=1
cho ra 693 entries) - replicate LOGIC BAR-LEVEL (khong phai tick-level that nhu EA that
su lam) tren cung du lieu H1 CSV da co san, de:
1. Phan ra so lenh theo TUNG LOAI tin (NFP/CPI/FOMC/Claims) - EA khong log ra dieu nay
   truc tiep, script nay bu lai bang cach doi chieu voi news_events.csv.
2. Uoc luong xem gia tri 693 (MQL5, mo phong fill lenh cho THAT) so voi 440 (Python goc,
   co le dung bar-level approximation) co the lech nhau do CACH MO PHONG khac nhau
   (fill lenh cho thuc su vs kiem tra high/low bar co "cham" muc hay khong).

LUU Y: day la BAR-LEVEL approximation (kiem tra high/low cua bar co vuot qua muc hay
khong), KHONG phai mo phong fill lenh cho thuc su (thu tu gia trong bar, slippage) -
muc dich la CO 1 con so THU 2 doc lap de doi chieu, khong phai thay the ket qua Strategy
Tester that.

Chay: python crosscheck_news_straddle_entries.py
"""
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

K_MACRO, K_CLAIMS = 2, 1
N_MACRO, N_CLAIMS = 10, 1
SL_ATR_MULT = 2.0
ATR_PERIOD = 14
FROM_DATE = pd.Timestamp("2017-02-27", tz="UTC")
TO_DATE = pd.Timestamp("2026-07-04", tz="UTC")
STALE_HOURS = 48


def main():
    bars = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    bars = bars.set_index("time").sort_index()
    # ATR(14) Wilder-smoothed xap xi bang rolling mean cua True Range (du de doi chieu,
    # khong can khop tuyet doi cong thuc Wilder cua MT5)
    high, low, close = bars["high"], bars["low"], bars["close"]
    prev_close = close.shift(1)
    tr = pd.concat([high - low, (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
    atr = tr.rolling(ATR_PERIOD).mean()
    bars["atr14"] = atr

    events = pd.read_csv(DATA_DIR / "news_events.csv", parse_dates=["event_bar_utc"])
    events = events.rename(columns={"event_bar_utc": "t", "event_type": "type"})
    events["t"] = events["t"].dt.tz_localize("UTC")
    events = events[(events["t"] >= FROM_DATE - pd.Timedelta(hours=STALE_HOURS)) & (events["t"] <= TO_DATE)]
    events = events[events["t"] >= FROM_DATE]  # bo qua backlog cu (giong fix InpStaleEventHours ben EA)
    events = events.sort_values("t").reset_index(drop=True)

    bar_index = bars.index
    counts_by_type = {"NFP": 0, "CPI": 0, "FOMC": 0, "CLAIMS": 0}
    both_filled_by_type = {"NFP": 0, "CPI": 0, "FOMC": 0, "CLAIMS": 0}
    expired_by_type = {"NFP": 0, "CPI": 0, "FOMC": 0, "CLAIMS": 0}
    skipped_no_bar = 0
    total_entries = 0

    for _, ev in events.iterrows():
        t_event, etype = ev["t"], ev["type"]
        is_macro = etype != "CLAIMS"
        K = K_MACRO if is_macro else K_CLAIMS

        if t_event not in bar_index:
            skipped_no_bar += 1
            continue
        pos = bar_index.get_loc(t_event)
        if pos == 0 or pos - 1 >= len(bars) or pos + K >= len(bars):
            skipped_no_bar += 1
            continue

        range_high = bars["high"].iloc[pos - 1]
        range_low = bars["low"].iloc[pos - 1]
        atr_val = bars["atr14"].iloc[pos - 1]
        if pd.isna(atr_val) or atr_val <= 0:
            skipped_no_bar += 1
            continue

        # Kiem tra tung bar trong cua so K (tu bar su kien, shift 0..K-1) xem co cham
        # range_high/range_low khong - BAR-LEVEL (dung high/low ca bar, khong phai fill
        # theo thu tu gia thuc trong bar - khac EA that).
        filled_buy = False
        filled_sell = False
        fill_bar_offset = None
        for k in range(K):
            b = bars.iloc[pos + k]
            hit_buy = b["high"] >= range_high
            hit_sell = b["low"] <= range_low
            if hit_buy and hit_sell:
                filled_buy = filled_buy or True
                filled_sell = filled_sell or True
                fill_bar_offset = k
                break
            elif hit_buy:
                filled_buy = True
                fill_bar_offset = k
                break
            elif hit_sell:
                filled_sell = True
                fill_bar_offset = k
                break

        if filled_buy and filled_sell:
            both_filled_by_type[etype] += 1
            continue
        if not filled_buy and not filled_sell:
            expired_by_type[etype] += 1
            continue

        counts_by_type[etype] += 1
        total_entries += 1

    print(f"{'Loai':<8} {'So lenh (bar-level)':>20} {'Het K bar khong khop':>22} {'Ca 2 cung cham':>16}")
    for t in ["NFP", "CPI", "FOMC", "CLAIMS"]:
        print(f"{t:<8} {counts_by_type[t]:>20} {expired_by_type[t]:>22} {both_filled_by_type[t]:>16}")
    print(f"\nTong so lenh (bar-level approximation): {total_entries}")
    print(f"Bo qua (khong tim thay bar hoac ATR invalid): {skipped_no_bar}")
    print(f"\nSo sanh: MQL5 Strategy Tester (Model=1, fill lenh cho THAT theo thu tu gia trong bar) = 693")
    print(f"         Python goc (hypotheses_to_test.md I7) = 440")


if __name__ == "__main__":
    main()
