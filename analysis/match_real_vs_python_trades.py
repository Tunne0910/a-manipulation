"""Viec A - so PnL nhom 'lenh THEM' (khong co trong 440 lenh Python goc, MQL5 that phan
giai duoc thu tu cham gia) vs nhom 'lenh KHOP' (ca 2 phuong phap deu tinh la 1 lenh) vs
PnL Python bao cao cho DUNG nhom khop do.

Nguon du lieu THAT (khong doan/khong suy dien):
- `analysis/news_straddle_model0_full_backtest.htm` — bang Orders (cot Comment co san
  "NSB <TYPE> BUYSTOP/SELLSTOP", cot Open Time = CHINH XAC bar su kien, cot State =
  filled/canceled) va bang Deals (deal 'in' lien ket qua cot Order ve dung ticket lenh
  cho da filled, deal 'out' ngay sau la lenh dong, cot Profit = PnL that).
- Khac cach Cowork da thu va bi loi ("khop noi ticket ra so vo ly") - o day dung TICKET
  cua ORDER (khong phai POSITION) de lien ket Orders->Deals, va lay deal 'out' theo THU
  TU BANG (deal tiep theo ngay sau deal 'in' cung symbol) thay vi co gang tu suy dien lien
  ket phuc tap hon - EA nay luon dam bao chi 1 vi the mo tai 1 thoi diem (state machine
  tuan tu), nen 'deal out ngay sau deal in' la chinh xac 100%, khong can gi phuc tap hon.

Phan loai 763 su kien (da dedup, trong khoang backtest) theo logic bar-level CUA PYTHON
(dung LAI ham straddle_with_sl(), ATR SMA nhu ban goc, KHONG phai Wilder cua MQL5 - vi
muc dich la hoi "Python VOI PHUONG PHAP CUA NO se noi gi ve DUNG 763 su kien nay"):
- "filled": 1 ben cham gia trong K bar (bar-level) -> Python se coi la 1 lenh.
- "both_touched": ca 2 muc deu bi cham trong CUNG 1 bar -> Python HUY (tra ve None).
- "expired": khong ben nao cham trong K bar.

Nhom KHOP = MQL5 that filled (that su vao lenh) VA Python bar-level cung noi "filled".
Nhom THEM = MQL5 that filled NHUNG Python bar-level noi "both_touched" (hoac hiem hon,
"expired").

Chay: python match_real_vs_python_trades.py
"""
import re
import numpy as np
import pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ANALYSIS_DIR = Path(__file__).resolve().parent
ATR_PERIOD = 14
SL_MULT = 2.0
K_MACRO, K_CLAIMS = 2, 1
N_MACRO, N_CLAIMS = 10, 1


def compute_atr_sma(high, low, close, period):
    """Dung Y HET cong thuc Python goc (rolling mean don gian, KHONG Wilder)."""
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def straddle_with_sl_status(b, K, N, sl_mult, high, low, close, atr, n):
    """Nhu straddle_with_sl() ban goc nhung tra ve CA status (filled/expired/both_touched)
    de phan biet duoc 2 truong hop dang tra ve None ('khong khop') - KHONG doi logic PnL,
    chi bo sung nhan trang thai."""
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
                       r"<td>(NSB [^<]*)</td></tr>", segment)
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
    html = open(ANALYSIS_DIR / "news_straddle_model0_full_backtest.htm", encoding="utf-16", errors="ignore").read()
    orders = parse_orders_table(html)
    deals = parse_deals_table(html)
    print(f"So dong Orders parse duoc: {len(orders)}, Deals: {len(deals)}")

    filled_orders = orders[(orders["state"] == "filled") & (orders["comment"].str.startswith("NSB"))].copy()
    filled_orders["event_type"] = filled_orders["comment"].str.extract(r"NSB (\w+)")
    filled_orders["direction"] = np.where(filled_orders["order_type"] == "buy stop", 1, -1)
    print(f"So lenh cho THAT SU khop (State=filled, co comment NSB): {len(filled_orders)}")

    in_deals = deals[deals["direction"] == "in"].set_index("order_ref")
    out_deals = deals[deals["direction"] == "out"].reset_index(drop=True)

    real_trades = []
    for _, o in filled_orders.iterrows():
        if o["ticket"] not in in_deals.index:
            continue
        in_deal = in_deals.loc[o["ticket"]]
        if isinstance(in_deal, pd.DataFrame):  # trung ticket (khong nen xay ra, canh bao neu co)
            in_deal = in_deal.iloc[0]
        # deal 'out' dong lenh nay la deal 'out' co deal-ticket NHO NHAT nhung > deal-ticket cua in_deal
        # (EA chi mo 1 vi the tai 1 thoi diem - deal out tiep theo trong thu tu la CHINH XAC deal dong lenh nay)
        later_outs = out_deals[out_deals["deal"] > in_deal["deal"]]
        if len(later_outs) == 0:
            continue
        out_deal = later_outs.iloc[0]
        real_trades.append({
            "event_bar_time": o["open_time"], "event_type": o["event_type"], "direction": o["direction"],
            "entry_theo_price": o["price"], "entry_real_price": in_deal["price"],
            "pnl_real": out_deal["profit"],
        })
    df_real = pd.DataFrame(real_trades)
    print(f"So lenh that ghep duoc Order->Deal in->Deal out day du: {len(df_real)}")

    dup_bar = df_real["event_bar_time"].duplicated(keep=False)
    if dup_bar.any():
        print(f"CANH BAO: {dup_bar.sum()} dong co event_bar_time TRUNG (nghi ngo la truong hop "
              f"'ca 2 ben cung khop' - ca 2 order deu filled cho cung 1 su kien) - liet ke:")
        print(df_real[dup_bar])

    # --- Phan loai 763 su kien theo bar-level Python (ATR SMA, dung logic goc) ---
    bars = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    bars["time"] = pd.to_datetime(bars["time"], utc=True)
    bars = bars.set_index("time").sort_index()
    high, low, close = bars["high"].values, bars["low"].values, bars["close"].values
    atr = compute_atr_sma(high, low, close, ATR_PERIOD)
    bar_index = bars.index

    events = pd.read_csv(DATA_DIR / "news_events.csv", parse_dates=["event_bar_utc"])
    events["event_bar_utc"] = events["event_bar_utc"].dt.tz_localize("UTC")
    events = events[(events["event_bar_utc"] >= "2017-02-27") & (events["event_bar_utc"] <= "2026-07-04")]

    py_status = []
    for _, ev in events.iterrows():
        t, etype = ev["event_bar_utc"], ev["event_type"]
        is_macro = etype != "CLAIMS"
        K = K_MACRO if is_macro else K_CLAIMS
        N = N_MACRO if is_macro else N_CLAIMS
        if t not in bar_index:
            py_status.append({"event_bar_time": t, "event_type": etype, "py_status": "no_bar", "py_pnl": None})
            continue
        pos = bar_index.get_loc(t)
        status, pnl = straddle_with_sl_status(pos, K, N, SL_MULT, high, low, close, atr, len(bars))
        py_status.append({"event_bar_time": t, "event_type": etype, "py_status": status, "py_pnl": pnl})
    df_py = pd.DataFrame(py_status)
    print(f"\nPhan loai {len(df_py)} su kien theo Python bar-level:")
    print(df_py["py_status"].value_counts())

    # --- Ghep MQL5 that voi Python bar-level tren CUNG event_bar_time ---
    merged = df_real.merge(df_py, on="event_bar_time", suffixes=("_real", "_py"), how="left")
    matched = merged[merged["py_status"] == "filled"]
    extra = merged[merged["py_status"] == "both_touched"]
    other = merged[~merged["py_status"].isin(["filled", "both_touched"])]

    print(f"\n=== KET QUA GHEP ===")
    print(f"Nhom KHOP (MQL5 that filled VA Python bar-level cung noi filled): n={len(matched)}")
    print(f"  PnL that TB/lenh (MQL5): ${matched['pnl_real'].mean():+.3f}, tong=${matched['pnl_real'].sum():+.2f}")
    print(f"  PnL Python bar-level TB/lenh (DUNG nhom nay): ${matched['py_pnl'].mean():+.3f}, tong=${matched['py_pnl'].sum():+.2f}")
    print(f"\nNhom THEM (MQL5 that filled NHUNG Python bar-level noi both_touched -> se huy): n={len(extra)}")
    print(f"  PnL that TB/lenh (MQL5): ${extra['pnl_real'].mean():+.3f}, tong=${extra['pnl_real'].sum():+.2f}")
    if len(other) > 0:
        print(f"\nNhom KHAC (py_status={dict(other['py_status'].value_counts())}): n={len(other)}")
        print(f"  PnL that TB/lenh (MQL5): ${other['pnl_real'].mean():+.3f}, tong=${other['pnl_real'].sum():+.2f}")

    print(f"\n=== Theo loai su kien (nhom KHOP) ===")
    for t in ["NFP", "CPI", "FOMC", "CLAIMS"]:
        sub = matched[matched["event_type_real"] == t]
        if len(sub) > 0:
            print(f"  {t}: n={len(sub)}, PnL that TB=${sub['pnl_real'].mean():+.3f}, PnL Python TB=${sub['py_pnl'].mean():+.3f}")

    print(f"\n=== Theo loai su kien (nhom THEM) ===")
    for t in ["NFP", "CPI", "FOMC", "CLAIMS"]:
        sub = extra[extra["event_type_real"] == t]
        if len(sub) > 0:
            print(f"  {t}: n={len(sub)}, PnL that TB=${sub['pnl_real'].mean():+.3f}")

    df_real.to_csv(ANALYSIS_DIR / "match_real_trades_raw.csv", index=False)
    merged.to_csv(ANALYSIS_DIR / "match_real_vs_python_merged.csv", index=False)
    print(f"\nDa luu: match_real_trades_raw.csv, match_real_vs_python_merged.csv")


if __name__ == "__main__":
    main()
