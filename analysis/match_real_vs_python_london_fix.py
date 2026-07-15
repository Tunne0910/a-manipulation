"""Viec A tuong tu cho domain J (London Fix) - so PnL nhom 'lenh THEM' (MQL5 that filled
nhung Python bar-level noi 'both_touched') vs nhom 'lenh KHOP' (ca 2 phuong phap deu noi
filled), dung DUNG phuong phap da kiem chung o match_real_vs_python_trades.py (NewsStraddle-
Breakout) - chi don gian hoa vi LondonFixStraddle chi co 1 loai su kien (PMFIX), Comment
field la "PMFIX BUYSTOP"/"PMFIX SELLSTOP", Open Time trong bang Orders CHINH LA bar su kien
(khong can tra cuu rieng).

Chay cho cau hinh K=1,N=6 (p that tot nhat trong 4 cau hinh da test, 0.107).

Chay: python match_real_vs_python_london_fix.py
"""
import re
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ANALYSIS_DIR = Path(__file__).resolve().parent
ATR_PERIOD = 14
SL_MULT = 2.0
K, N = 1, 6  # cau hinh dang phan tich
HTM_FILE = "london_fix_K1_N6_fixed.htm"


def compute_atr_sma(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def straddle_with_sl_status(b, K, N, sl_mult, high, low, close, atr, n):
    if b < 1 or b + K + N >= n or atr[b] <= 0 or np.isnan(atr[b]):
        return "invalid", None
    pre_high = high[b - 1]
    pre_low = low[b - 1]
    entry_bar = direction = entry_price = None
    for j in range(b, b + K):
        bh = high[j] >= pre_high
        bl = low[j] <= pre_low
        if bh and bl:
            return "both_touched", None
        if bh:
            entry_bar, direction, entry_price = j, 1, pre_high
            break
        if bl:
            entry_bar, direction, entry_price = j, -1, pre_low
            break
    if entry_bar is None:
        return "expired", None
    sl_dist = sl_mult * atr[b]
    sl_price = entry_price - direction * sl_dist
    exit_bar_max = entry_bar + N
    if exit_bar_max >= n:
        return "invalid", None
    for j in range(entry_bar, exit_bar_max + 1):
        if direction == 1:
            if low[j] <= sl_price:
                return "filled", sl_price - entry_price
        else:
            if high[j] >= sl_price:
                return "filled", entry_price - sl_price
    return "filled", (close[exit_bar_max] - entry_price) * direction


def parse_orders_table(html):
    start = html.find("<b>Orders</b>")
    end = html.find("<b>Deals</b>")
    segment = html[start:end]
    rows = re.findall(r"<tr[^>]*><td>([\d.]+ [\d:]+)</td><td>(\d+)</td><td>XAUUSDm</td>"
                       r"<td>(buy stop|sell stop)</td><td colspan=\"2\">[^<]*</td><td>([\d.]+)</td>"
                       r"<td>[^<]*</td><td>[^<]*</td><td colspan=\"2\">[^<]*</td><td>(filled|canceled)</td>"
                       r"<td>(PMFIX[^<]*)</td></tr>", segment)
    recs = []
    for open_time, ticket, otype, price, state, comment in rows:
        recs.append({
            "open_time": pd.Timestamp(open_time.replace(".", "-", 2), tz="UTC"),
            "ticket": int(ticket), "order_type": otype, "price": float(price),
            "state": state, "comment": comment.strip(),
        })
    return pd.DataFrame(recs)


def parse_deals_table(html):
    start = html.find("<b>Deals</b>")
    end = html.find("</table>", start)
    segment = html[start:end]
    rows = re.findall(r"<tr[^>]*><td>([\d.]+ [\d:]+)</td><td>(\d+)</td><td>XAUUSDm</td>"
                       r"<td>(buy|sell)</td><td>(in|out)</td><td>[\d.]+</td><td>([\d.]+)</td>"
                       r"<td>(\d+)</td><td>[^<]*</td><td>[^<]*</td><td>(-?[\d., ]+)</td>"
                       r"<td>[^<]*</td><td>([^<]*)</td></tr>", segment)
    recs = []
    for time_s, deal, dtype, direction, price, order_ref, profit, comment in rows:
        recs.append({
            "time": pd.Timestamp(time_s.replace(".", "-", 2), tz="UTC"),
            "deal": int(deal), "deal_type": dtype, "direction": direction,
            "price": float(price), "order_ref": int(order_ref),
            "profit": float(profit.replace(" ", "").replace(",", "")), "comment": comment.strip(),
        })
    return pd.DataFrame(recs).sort_values("deal").reset_index(drop=True)


def main():
    html = open(ANALYSIS_DIR / HTM_FILE, encoding="utf-16", errors="ignore").read()
    orders = parse_orders_table(html)
    deals = parse_deals_table(html)
    print(f"So dong Orders: {len(orders)}, Deals: {len(deals)}")

    filled_orders = orders[(orders["state"] == "filled") & (orders["comment"].str.startswith("PMFIX"))].copy()
    filled_orders["direction"] = np.where(filled_orders["order_type"] == "buy stop", 1, -1)
    print(f"So lenh cho THAT SU khop: {len(filled_orders)}")

    in_deals = deals[deals["direction"] == "in"].set_index("order_ref")
    out_deals = deals[deals["direction"] == "out"].reset_index(drop=True)

    real_trades = []
    for _, o in filled_orders.iterrows():
        if o["ticket"] not in in_deals.index:
            continue
        in_deal = in_deals.loc[o["ticket"]]
        if isinstance(in_deal, pd.DataFrame):
            in_deal = in_deal.iloc[0]
        later_outs = out_deals[out_deals["deal"] > in_deal["deal"]]
        if len(later_outs) == 0:
            continue
        out_deal = later_outs.iloc[0]
        real_trades.append({"event_bar_time": o["open_time"], "pnl_real": out_deal["profit"]})
    df_real = pd.DataFrame(real_trades)
    print(f"So lenh that ghep duoc day du: {len(df_real)}")

    bars = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    bars["time"] = pd.to_datetime(bars["time"], utc=True)
    bars = bars.set_index("time").sort_index()
    high, low, close = bars["high"].values, bars["low"].values, bars["close"].values
    atr = compute_atr_sma(high, low, close, ATR_PERIOD)
    bar_index = bars.index

    events = pd.read_csv(DATA_DIR / "london_fix_events.csv", parse_dates=["event_bar_utc"])
    events["event_bar_utc"] = events["event_bar_utc"].dt.tz_localize("UTC")
    events = events[(events["event_bar_utc"] >= "2017-02-27") & (events["event_bar_utc"] <= "2026-07-04")]

    py_status = []
    for t in events["event_bar_utc"]:
        if t not in bar_index:
            py_status.append({"event_bar_time": t, "py_status": "no_bar"})
            continue
        pos = bar_index.get_loc(t)
        status, pnl = straddle_with_sl_status(pos, K, N, SL_MULT, high, low, close, atr, len(bars))
        py_status.append({"event_bar_time": t, "py_status": status, "py_pnl": pnl})
    df_py = pd.DataFrame(py_status)
    print(f"\nPhan loai {len(df_py)} su kien PM fix theo Python bar-level (K={K},N={N}):")
    print(df_py["py_status"].value_counts())

    merged = df_real.merge(df_py, on="event_bar_time", how="left")
    matched = merged[merged["py_status"] == "filled"]
    extra = merged[merged["py_status"] == "both_touched"]
    other = merged[~merged["py_status"].isin(["filled", "both_touched"])]

    print(f"\n=== KET QUA GHEP (K={K},N={N}) ===")
    print(f"Nhom KHOP: n={len(matched)}, PnL that TB=${matched['pnl_real'].mean():+.3f}, "
          f"PnL Python TB=${matched['py_pnl'].mean():+.3f}")
    print(f"Nhom THEM: n={len(extra)}, PnL that TB=${extra['pnl_real'].mean():+.3f}")
    if len(other) > 0:
        print(f"Nhom khac ({dict(other['py_status'].value_counts())}): n={len(other)}, "
              f"PnL that TB=${other['pnl_real'].mean():+.3f}")

    merged.to_csv(ANALYSIS_DIR / "match_real_vs_python_london_fix_merged.csv", index=False)
    print("\nDa luu match_real_vs_python_london_fix_merged.csv")


if __name__ == "__main__":
    main()
