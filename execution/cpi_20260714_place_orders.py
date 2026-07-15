"""Dat bracket order demo (buy-stop + sell-stop, lot toi thieu) quanh gio cong bo CPI
thang 6/2026 (2026-07-14, 08:30 ET = 12:30 UTC) de do slippage entry THAT literal (gia
dat lenh cho vs gia khop that) - buoc tiep theo sau slippage_verification_report.md
(chi do gian tiep qua tick data lich su) va phase6_news_straddle_slippage_investigation.md
(mo phong lai bang tick that cho su kien QUA KHU, khong phai dat lenh THAT).

AN TOAN QUAN TRONG NHAT: chi chay tren tai khoan DEMO (Login=433831910,
Exness-MT5Trial7) - script TU DONG KIEM TRA login truoc khi dat bat ky lenh nao, huy bo
(khong dat gi) neu khong dung tai khoan demo da xac nhan. KHONG chinh sua kiem tra nay.

Chay luc ~12:20 UTC (10 phut truoc gio cong bo) - lap lich qua Windows Task Scheduler
job "XAUUSD-CPI-PlaceOrders" (Interactive-only), hoac chay tay neu can. LUU Y: KHONG
dung CronCreate/scheduler in-process cua Cowork - no khong chay duoc script can MT5
tren may nay (su co #11). Ghi lai toan bo thong tin can cho script check ket qua
(cpi_20260714_check_results.py) vao file JSON.

Quy tac xu ly cua so MT5 (ap dung xuyen suot du an): kiem tra terminal64.exe da chay
chua truoc, KHONG launch moi neu da co, launch minimized neu can, KHONG bao gio kill.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import MetaTrader5 as mt5

from execution_gate import assert_armed  # Phase 0.1: arming gate + kill-switch (xem EXECUTION_MANIFEST.md)

EXPECTED_LOGIN = 433831910
EXPECTED_SERVER_SUBSTR = "Exness"
SYMBOL = "XAUUSDm"
ANNOUNCEMENT_UTC = datetime(2026, 7, 14, 12, 30, 0, tzinfo=timezone.utc)
OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "cpi_20260714_slippage_test_orders.json"


def check_terminal_running():
    result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq terminal64.exe"],
                             capture_output=True, text=True, shell=True)
    return "terminal64.exe" in result.stdout


def main():
    # Phase 0.1: gate TRUOC moi thu khac — vang ARMED / co KILL -> refuse, khong cham MT5.
    # Demo-guard ben duoi GIU NGUYEN (defense-in-depth), gate KHONG thay the no.
    assert_armed("cpi_20260714_place_orders.py")
    now_utc = datetime.now(timezone.utc)
    print(f"Thoi diem chay: {now_utc.isoformat()} UTC (gio cong bo du kien: {ANNOUNCEMENT_UTC.isoformat()})")

    was_running = check_terminal_running()
    print(f"terminal64.exe truoc khi chay: {'DANG CHAY' if was_running else 'CHUA CHAY'}")
    if not was_running:
        print("CANH BAO: terminal64.exe chua chay - script nay KHONG tu launch terminal "
              "(theo dung quy tac khong duoc de terminal tu pop len). Can launch minimized "
              "TRUOC khi chay script nay (vi du qua PowerShell Start-Process -WindowStyle Minimized), "
              "hoac dam bao cron job da lam viec nay truoc.")

    if not mt5.initialize():
        print("LOI: mt5.initialize() that bai:", mt5.last_error())
        sys.exit(1)

    # ==================== KIEM TRA AN TOAN BAT BUOC ====================
    acc = mt5.account_info()
    if acc is None:
        print("LOI: khong lay duoc account_info(). DUNG LAI, KHONG dat lenh gi.")
        mt5.shutdown()
        sys.exit(1)
    print(f"Tai khoan hien tai: login={acc.login}, server={acc.server}, trade_mode={acc.trade_mode}")
    if acc.login != EXPECTED_LOGIN or EXPECTED_SERVER_SUBSTR not in acc.server:
        print(f"*** DUNG LAI - TAI KHOAN KHONG KHOP DEMO DA XAC NHAN ***")
        print(f"Ky vong login={EXPECTED_LOGIN}, server chua '{EXPECTED_SERVER_SUBSTR}'. "
              f"Thuc te: login={acc.login}, server={acc.server}. KHONG dat lenh nao ca - "
              f"co the terminal dang dang nhap tai khoan khac (kho la tai khoan REAL $200). "
              f"Bao cao lai cho user, KHONG tu y thu lai voi tai khoan khac.")
        mt5.shutdown()
        sys.exit(1)
    if acc.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
        print(f"*** DUNG LAI - trade_mode={acc.trade_mode} KHONG PHAI DEMO (0). KHONG dat lenh. ***")
        mt5.shutdown()
        sys.exit(1)
    print("Da xac nhan: DUNG tai khoan demo. Tiep tuc dat lenh.")
    # ==================== HET KIEM TRA AN TOAN ====================

    mt5.symbol_select(SYMBOL, True)
    info = mt5.symbol_info(SYMBOL)
    point = info.point
    min_lot = info.volume_min
    stops_level_points = info.trade_stops_level  # khoang cach toi thieu (diem) tu gia hien tai

    # Range tham chieu = bar M1 vua dong (shift=1, khong dung bar dang hinh thanh shift=0)
    rates = mt5.copy_rates_from_pos(SYMBOL, mt5.TIMEFRAME_M1, 1, 1)
    if rates is None or len(rates) == 0:
        print("LOI: khong lay duoc bar M1. Dung lai.")
        mt5.shutdown()
        sys.exit(1)
    range_high = float(rates[0]["high"])
    range_low = float(rates[0]["low"])
    bar_time = datetime.fromtimestamp(int(rates[0]["time"]), tz=timezone.utc)
    print(f"Bar M1 tham chieu (shift=1): {bar_time.isoformat()} UTC, high={range_high}, low={range_low}")

    tick = mt5.symbol_info_tick(SYMBOL)
    current_spread_points = (tick.ask - tick.bid) / point
    print(f"Gia hien tai: bid={tick.bid}, ask={tick.ask}, spread={current_spread_points:.0f} diem")

    # Dam bao khoang cach toi thieu tu gia hien tai (trade_stops_level) - neu range qua
    # hep (gan gia hien tai hon muc toi thieu broker cho phep), nudge ra ngoai vua du.
    min_dist = stops_level_points * point
    if range_high - tick.ask < min_dist:
        range_high = tick.ask + min_dist + point
        print(f"  Da nudge buy-stop ra xa hon (stops_level={stops_level_points} diem): high moi={range_high}")
    if tick.bid - range_low < min_dist:
        range_low = tick.bid - min_dist - point
        print(f"  Da nudge sell-stop ra xa hon (stops_level={stops_level_points} diem): low moi={range_low}")

    request_buy = {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": SYMBOL,
        "volume": min_lot,
        "type": mt5.ORDER_TYPE_BUY_STOP,
        "price": round(range_high, info.digits),
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_FOK if (info.filling_mode & 1) else mt5.ORDER_FILLING_IOC,
        "comment": "CPI20260714 slippage test BUYSTOP",
    }
    request_sell = {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": SYMBOL,
        "volume": min_lot,
        "type": mt5.ORDER_TYPE_SELL_STOP,
        "price": round(range_low, info.digits),
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_FOK if (info.filling_mode & 1) else mt5.ORDER_FILLING_IOC,
        "comment": "CPI20260714 slippage test SELLSTOP",
    }

    result_buy = mt5.order_send(request_buy)
    result_sell = mt5.order_send(request_sell)

    print(f"Ket qua dat BUY STOP: retcode={result_buy.retcode}, comment={result_buy.comment}, "
          f"ticket={result_buy.order}")
    print(f"Ket qua dat SELL STOP: retcode={result_sell.retcode}, comment={result_sell.comment}, "
          f"ticket={result_sell.order}")

    log = {
        "placed_at_utc": now_utc.isoformat(),
        "announcement_utc": ANNOUNCEMENT_UTC.isoformat(),
        "range_bar_time_utc": bar_time.isoformat(),
        "range_high": range_high,
        "range_low": range_low,
        "spread_at_placement_points": current_spread_points,
        "min_lot": min_lot,
        "buy_stop": {
            "requested_price": request_buy["price"],
            "retcode": result_buy.retcode,
            "success": result_buy.retcode == mt5.TRADE_RETCODE_DONE or result_buy.retcode == mt5.TRADE_RETCODE_PLACED,
            "ticket": result_buy.order,
        },
        "sell_stop": {
            "requested_price": request_sell["price"],
            "retcode": result_sell.retcode,
            "success": result_sell.retcode == mt5.TRADE_RETCODE_DONE or result_sell.retcode == mt5.TRADE_RETCODE_PLACED,
            "ticket": result_sell.order,
        },
        "account_login": acc.login,
        "account_server": acc.server,
    }
    OUT_PATH.parent.mkdir(exist_ok=True)
    OUT_PATH.write_text(json.dumps(log, indent=2))
    print(f"\nDa luu log vao {OUT_PATH}")

    mt5.shutdown()


if __name__ == "__main__":
    main()
