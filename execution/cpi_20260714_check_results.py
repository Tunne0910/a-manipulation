"""Doc lai log tu cpi_20260714_place_orders.py, kiem tra ket qua khop lenh THAT qua
mt5.history_orders_get()/mt5.history_deals_get(), tinh slippage that ($), huy lenh cho
con lai (neu co 1 ben khop), dong vi the ngay sau khi do xong (khong giu lau - dung muc
dich chi de do entry). Neu ca 2 cung khop, dong ca 2.

Neu chua ben nao khop, script CHI cho toi da MAX_WAIT_MINUTES (mac dinh 8 phut - de vua
trong 1 lan goi Bash tool, gioi han 10 phut) roi thoat voi trang thai "chua khop". Script
IDEMPOTENT - goi lai nhieu lan an toan (cancel/close tren ticket da xu ly se tu that bai
im lang, khong crash). Luoi don-chac-chan: Task Scheduler job
"XAUUSD-CPI-CheckResults-Final" (~13:15 UTC) goi lai script voi co --final - khi do neu
van chua ben nao khop se huy MOI lenh cho con lai + dong vi the neu co + ghi report,
khong de lenh demo treo vo chu.

LUU Y QUAN TRONG (tranh lap lai loi cu da ghi o hypotheses_to_test.md muc I4): time_msc
tra ve la MILLISECOND tu epoch - PHAI dung unit='ms' khi pd.to_datetime(), KHONG phai
unit='s'. Kiem tra ky don vi truoc khi bao cao chenh lech thoi gian.

Chay luc ~12:45 UTC (15 phut sau gio cong bo) - lap lich qua Windows Task Scheduler job
"XAUUSD-CPI-CheckResults" (Interactive-only); lan cuoi ~13:15 UTC qua job
"XAUUSD-CPI-CheckResults-Final" voi --final. KHONG dung CronCreate/scheduler in-process
cua Cowork (khong chay duoc script can MT5 - su co #11).
"""
import json
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

import MetaTrader5 as mt5
import pandas as pd

from execution_gate import assert_armed  # Phase 0.1: arming gate + kill-switch (xem EXECUTION_MANIFEST.md)

LOG_PATH = Path(__file__).resolve().parent.parent / "data" / "cpi_20260714_slippage_test_orders.json"
REPORT_PATH = Path(__file__).resolve().parent.parent / "cpi_20260714_slippage_result.md"
SYMBOL = "XAUUSDm"
MAX_WAIT_MINUTES = 8  # gioi han de vua trong 1 lan goi Bash tool (timeout toi da 10 phut)
RECHECK_INTERVAL_SEC = 120  # 2 phut


def fetch_order_state(ticket):
    orders = mt5.history_orders_get(ticket=ticket)
    if orders and len(orders) > 0:
        return orders[0]
    # co the van con la pending order (chua vao history) - kiem tra orders dang mo
    open_orders = mt5.orders_get(ticket=ticket)
    if open_orders and len(open_orders) > 0:
        return open_orders[0]
    return None


def fetch_fill_deal(order_ticket):
    """Tim deal 'in' gan voi order ticket nay trong history_deals_get quanh gio cong bo."""
    start = datetime(2026, 7, 14, 12, 0, tzinfo=timezone.utc)
    end = datetime(2026, 7, 14, 14, 0, tzinfo=timezone.utc)
    deals = mt5.history_deals_get(start, end)
    if deals is None:
        return None
    for d in deals:
        if d.order == order_ticket and d.entry == mt5.DEAL_ENTRY_IN:
            return d
    return None


def close_position_if_open(order_ticket, symbol):
    positions = mt5.positions_get(symbol=symbol)
    if not positions:
        return None
    # Chi co 1 test nay dung symbol XAUUSDm tren tai khoan demo trong khung gio nay - dong
    # BAT KY vi the nao dang mo tren symbol (khong can loc theo ticket cu the).
    for pos in positions:
        tick = mt5.symbol_info_tick(symbol)
        close_type = mt5.ORDER_TYPE_SELL if pos.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
        price = tick.bid if pos.type == mt5.ORDER_TYPE_BUY else tick.ask
        req = {
            "action": mt5.TRADE_ACTION_DEAL, "symbol": symbol, "volume": pos.volume,
            "type": close_type, "position": pos.ticket, "price": price,
            "type_filling": mt5.ORDER_FILLING_IOC, "comment": "CPI20260714 close after measure",
        }
        res = mt5.order_send(req)
        return res
    return None


def cancel_pending(ticket):
    req = {"action": mt5.TRADE_ACTION_REMOVE, "order": ticket}
    return mt5.order_send(req)


def compute_slippage_dollar(requested_price, fill_price, direction, symbol_info):
    point = symbol_info.point
    tick_value = symbol_info.trade_tick_value
    tick_size = symbol_info.trade_tick_size
    value_per_point_1lot = tick_value * (point / tick_size)
    diff_points = (fill_price - requested_price) / point * direction
    return diff_points * value_per_point_1lot * (symbol_info.volume_min / 1.0)


def main():
    # Phase 0.1: script nay ORDER-CAPABLE (cancel_pending/close_position = mt5.order_send)
    # va truoc day KHONG co demo-guard — gate arming la lop chan duy nhat + bat buoc.
    assert_armed("cpi_20260714_check_results.py")
    if not LOG_PATH.exists():
        print(f"LOI: khong tim thay {LOG_PATH} - script dat lenh co the chua chay hoac chay that bai. Dung lai.")
        return
    log = json.loads(LOG_PATH.read_text())
    print(f"Doc log: dat lenh luc {log['placed_at_utc']}, buy_stop ticket={log['buy_stop']['ticket']}, "
          f"sell_stop ticket={log['sell_stop']['ticket']}")

    if not mt5.initialize():
        print("LOI: mt5.initialize() that bai:", mt5.last_error())
        return

    info = mt5.symbol_info(SYMBOL)
    announcement_utc = datetime.fromisoformat(log["announcement_utc"])

    buy_ticket = log["buy_stop"]["ticket"]
    sell_ticket = log["sell_stop"]["ticket"]

    is_final = "--final" in sys.argv

    elapsed_waited = 0
    buy_fill = sell_fill = None
    while elapsed_waited <= MAX_WAIT_MINUTES * 60:
        buy_fill = fetch_fill_deal(buy_ticket)
        sell_fill = fetch_fill_deal(sell_ticket)
        if buy_fill is not None or sell_fill is not None:
            break
        print(f"Chua co ben nao khop (da cho {elapsed_waited//60} phut) - thu lai sau {RECHECK_INTERVAL_SEC//60} phut...")
        time.sleep(RECHECK_INTERVAL_SEC)
        elapsed_waited += RECHECK_INTERVAL_SEC

    if buy_fill is None and sell_fill is None and not is_final:
        print(f"\nCHUA khop ben nao sau {MAX_WAIT_MINUTES} phut kiem tra lan nay - CHUA huy lenh "
              f"(de nguyen cho lan kiem tra tiep theo). Goi lai script nay (them '--final' neu day la "
              f"lan kiem tra CUOI CUNG, se huy lenh con lai neu van chua khop).")
        mt5.shutdown()
        return

    results = {}
    for label, ticket, fill, req_price, direction in [
        ("buy_stop", buy_ticket, buy_fill, log["buy_stop"]["requested_price"], 1),
        ("sell_stop", sell_ticket, sell_fill, log["sell_stop"]["requested_price"], -1),
    ]:
        if fill is None:
            results[label] = {"filled": False}
            continue
        fill_time = pd.to_datetime(fill.time_msc, unit="ms", utc=True)  # QUAN TRONG: unit='ms', khong phai 's'
        delay_vs_announcement = (fill_time.to_pydatetime() - announcement_utc).total_seconds()
        slippage = compute_slippage_dollar(req_price, fill.price, direction, info)
        results[label] = {
            "filled": True, "fill_price": fill.price, "requested_price": req_price,
            "slippage_dollar": slippage, "fill_time_utc": fill_time.isoformat(),
            "delay_vs_announcement_seconds": delay_vs_announcement,
        }

    # Huy lenh cho con lai (neu 1 ben khop) hoac ca 2 (neu het thoi gian cho khong ben nao khop)
    if not results["buy_stop"]["filled"]:
        cancel_res = cancel_pending(buy_ticket)
        print(f"Huy buy-stop con lai (chua khop): retcode={cancel_res.retcode if cancel_res else 'N/A'}")
    if not results["sell_stop"]["filled"]:
        cancel_res = cancel_pending(sell_ticket)
        print(f"Huy sell-stop con lai (chua khop): retcode={cancel_res.retcode if cancel_res else 'N/A'}")

    # Dong vi the da mo (neu co) - chi do entry, khong giu lenh
    filled_ticket = buy_ticket if results["buy_stop"]["filled"] else (sell_ticket if results["sell_stop"]["filled"] else None)
    if filled_ticket is not None:
        close_res = close_position_if_open(filled_ticket, SYMBOL)
        print(f"Dong vi the sau khi do: retcode={close_res.retcode if close_res else 'N/A (khong tim thay vi the mo)'}")

    both_filled = results["buy_stop"]["filled"] and results["sell_stop"]["filled"]

    lines = [
        "# Kết quả đo slippage entry THẬT — CPI 2026-07-14 12:30 UTC\n",
        f"**Trạng thái: Proposed.** Đo bằng lệnh chờ demo THẬT (login={log['account_login']}, "
        f"server={log['account_server']}), không phải mô phỏng.\n",
        f"- Range tham chiếu: bar M1 {log['range_bar_time_utc']}, high={log['range_high']}, low={log['range_low']}",
        f"- Spread lúc đặt lệnh: {log['spread_at_placement_points']:.0f} điểm\n",
        "| Bên | Giá đặt | Giá khớp thật | Slippage ($) | Thời gian khớp | Chênh so với giờ công bố |",
        "|---|---|---|---|---|---|",
    ]
    for label, name in [("buy_stop", "Buy-stop"), ("sell_stop", "Sell-stop")]:
        r = results[label]
        if r["filled"]:
            lines.append(f"| {name} | {r['requested_price']} | {r['fill_price']} | ${r['slippage_dollar']:+.4f} | "
                         f"{r['fill_time_utc']} | {r['delay_vs_announcement_seconds']:+.3f} giây |")
        else:
            lines.append(f"| {name} | {r.get('requested_price', 'N/A')} | KHÔNG khớp | — | — | — |")

    if both_filled:
        lines.append("\n**CẢ 2 BÊN ĐỀU KHỚP** — biến động 2 chiều đủ mạnh chạm cả 2 mức. Đã đóng cả 2 vị thế ngay sau khi đo.")
    elif not results["buy_stop"]["filled"] and not results["sell_stop"]["filled"]:
        lines.append(f"\n**KHÔNG BÊN NÀO KHỚP** sau {MAX_WAIT_MINUTES} phút chờ — range tham chiếu có thể đặt hơi rộng, "
                     f"hoặc biến động sự kiện này không đủ mạnh để chạm 1 trong 2 mức.")
    else:
        filled_name = "Buy-stop" if results["buy_stop"]["filled"] else "Sell-stop"
        lines.append(f"\n**Chỉ {filled_name} khớp** — đã hủy lệnh chờ còn lại, đóng vị thế ngay sau khi đo.")

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nDa ghi bao cao vao {REPORT_PATH}")
    print("\n".join(lines))

    mt5.shutdown()


if __name__ == "__main__":
    main()
