"""MCP server CHI DOC cho MT5 (Exness demo) — phan tich live, KHONG dat lenh.

RANG BUOC AN TOAN (yeu cau cua Mduc, 2026-07-06 — khong duoc vi pham):
- Server nay CHI DOC du lieu tu terminal MT5 dang chay. KHONG import, KHONG goi,
  KHONG expose bat ky ham nao co the gui/sua/dong lenh:
  KHONG mt5.order_send / order_check / order_calc_* , KHONG Buy/Sell/Close wrapper.
- Viec dat lenh do Mduc TU BAM trong MT5. Neu can them tool moi, phai review lai
  file nay bang tay — dung tim cach "tien the" them kha nang ghi.
- Tu viet tu dau, chi dung 2 dependency: package MetaTrader5 chinh thuc cua
  MetaQuotes + FastMCP trong SDK `mcp` chinh thuc (khong tai code tu nguon thu 3).

5 tool duy nhat: get_account, get_rates, get_symbol_info, get_positions, get_history.

Chay thu cong:  python mt5_readonly_server.py   (giao thuc stdio, danh cho MCP client)
Yeu cau: terminal MT5 dang mo va da dang nhap tren cung may.
"""
from datetime import datetime, timezone

import MetaTrader5 as mt5
from mcp.server.fastmcp import FastMCP

mcp_server = FastMCP("mt5-readonly")

# Chi cac timeframe du an dung — anh xa ten -> hang so MT5 (khong eval chuoi tuy y)
TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "M30": mt5.TIMEFRAME_M30,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4,
    "D1": mt5.TIMEFRAME_D1,
    "W1": mt5.TIMEFRAME_W1,
    "MN1": mt5.TIMEFRAME_MN1,
}
MAX_COUNT_PER_CALL = 99999  # gioi han cung cua copy_rates_from_pos (da verify trong du an)


def _ensure_initialized():
    """Ket noi toi terminal MT5 dang chay; nem loi ro rang neu chua co terminal."""
    # account_info() tra None khi chua initialize hoac terminal da tat
    if mt5.account_info() is not None:
        return
    if not mt5.initialize():
        raise RuntimeError(
            f"mt5.initialize() that bai: {mt5.last_error()} — kiem tra terminal MT5 "
            "co dang mo va da dang nhap tren may nay khong."
        )


def _iso_utc(epoch_seconds: float) -> str:
    return datetime.fromtimestamp(epoch_seconds, tz=timezone.utc).isoformat()


@mcp_server.tool()
def get_account() -> dict:
    """Thong tin tai khoan hien tai: balance, equity, margin, leverage, server, loai demo/real."""
    _ensure_initialized()
    a = mt5.account_info()
    if a is None:
        raise RuntimeError(f"account_info() tra None: {mt5.last_error()}")
    return {
        "login": a.login,
        "server": a.server,
        "company": a.company,
        "is_demo": a.trade_mode == mt5.ACCOUNT_TRADE_MODE_DEMO,
        "currency": a.currency,
        "balance": a.balance,
        "equity": a.equity,
        "margin": a.margin,
        "margin_free": a.margin_free,
        "leverage": a.leverage,
        "profit_floating": a.profit,
    }


@mcp_server.tool()
def get_rates(symbol: str, timeframe: str, count: int = 100) -> dict:
    """OHLCV moi nhat cho 1 symbol. timeframe: M1/M5/M15/M30/H1/H4/D1/W1/MN1.
    count: so bar (moi nhat truoc), toi da 99999. Thoi gian tra ve la UTC ISO."""
    _ensure_initialized()
    tf = TIMEFRAMES.get(timeframe.upper())
    if tf is None:
        raise ValueError(f"timeframe khong hop le: {timeframe!r} — chon 1 trong {sorted(TIMEFRAMES)}")
    if not 1 <= count <= MAX_COUNT_PER_CALL:
        raise ValueError(f"count phai trong [1, {MAX_COUNT_PER_CALL}], nhan duoc {count}")
    if not mt5.symbol_select(symbol, True):
        raise ValueError(f"symbol_select({symbol!r}) that bai: {mt5.last_error()}")
    rates = mt5.copy_rates_from_pos(symbol, tf, 0, count)
    if rates is None:
        raise RuntimeError(f"copy_rates_from_pos that bai: {mt5.last_error()}")
    bars = [
        {
            "time": _iso_utc(r["time"]),
            "open": float(r["open"]),
            "high": float(r["high"]),
            "low": float(r["low"]),
            "close": float(r["close"]),
            "tick_volume": int(r["tick_volume"]),
            "spread": int(r["spread"]),
            "real_volume": int(r["real_volume"]),
        }
        for r in rates
    ]
    return {"symbol": symbol, "timeframe": timeframe.upper(), "n_bars": len(bars), "bars": bars}


@mcp_server.tool()
def get_symbol_info(symbol: str) -> dict:
    """Thong so giao dich hien tai cua symbol: bid/ask, spread (diem va $ quy doi),
    volume_min/step, trade_stops_level, contract size, tick value."""
    _ensure_initialized()
    if not mt5.symbol_select(symbol, True):
        raise ValueError(f"symbol_select({symbol!r}) that bai: {mt5.last_error()}")
    s = mt5.symbol_info(symbol)
    if s is None:
        raise ValueError(f"symbol_info({symbol!r}) tra None: {mt5.last_error()}")
    tick = mt5.symbol_info_tick(symbol)
    spread_points = round((tick.ask - tick.bid) / s.point) if tick else s.spread
    return {
        "symbol": s.name,
        "description": s.description,
        "path": s.path,
        "digits": s.digits,
        "point": s.point,
        "bid": tick.bid if tick else None,
        "ask": tick.ask if tick else None,
        "time_utc": _iso_utc(tick.time) if tick else None,
        "spread_points": spread_points,
        "spread_currency_per_min_lot": round(spread_points * s.trade_tick_value * s.volume_min, 6),
        "volume_min": s.volume_min,
        "volume_max": s.volume_max,
        "volume_step": s.volume_step,
        "trade_stops_level": s.trade_stops_level,
        "trade_freeze_level": s.trade_freeze_level,
        "trade_contract_size": s.trade_contract_size,
        "trade_tick_size": s.trade_tick_size,
        "trade_tick_value": s.trade_tick_value,
        "swap_long": s.swap_long,
        "swap_short": s.swap_short,
    }


@mcp_server.tool()
def get_positions() -> dict:
    """Cac vi the dang mo (neu co) — chi doc, khong dong/sua duoc tu day."""
    _ensure_initialized()
    positions = mt5.positions_get()
    if positions is None:
        positions = ()
    items = [
        {
            "ticket": p.ticket,
            "symbol": p.symbol,
            "type": "buy" if p.type == mt5.POSITION_TYPE_BUY else "sell",
            "volume": p.volume,
            "price_open": p.price_open,
            "price_current": p.price_current,
            "sl": p.sl,
            "tp": p.tp,
            "profit_floating": p.profit,
            "swap": p.swap,
            "time_open_utc": _iso_utc(p.time),
            "comment": p.comment,
        }
        for p in positions
    ]
    return {"n_positions": len(items), "positions": items}


@mcp_server.tool()
def get_history(from_date: str, to_date: str) -> dict:
    """Lich su deal da dong trong khoang [from_date, to_date], dinh dang YYYY-MM-DD (UTC).
    Tra ve tung deal (in/out) voi profit/commission/swap — dung doi soat chi phi that."""
    _ensure_initialized()
    try:
        d_from = datetime.strptime(from_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        d_to = datetime.strptime(to_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError as e:
        raise ValueError(f"Ngay phai dang YYYY-MM-DD: {e}")
    deals = mt5.history_deals_get(d_from, d_to)
    if deals is None:
        deals = ()
    entry_names = {mt5.DEAL_ENTRY_IN: "in", mt5.DEAL_ENTRY_OUT: "out",
                   mt5.DEAL_ENTRY_INOUT: "inout", mt5.DEAL_ENTRY_OUT_BY: "out_by"}
    items = [
        {
            "ticket": d.ticket,
            "order": d.order,
            "position_id": d.position_id,
            "symbol": d.symbol,
            "type": d.type,  # 0=buy 1=sell, cac loai khac (balance...) giu so tho
            "entry": entry_names.get(d.entry, str(d.entry)),
            "volume": d.volume,
            "price": d.price,
            "profit": d.profit,
            "commission": d.commission,
            "swap": d.swap,
            "fee": d.fee,
            "time_utc": _iso_utc(d.time),
            "comment": d.comment,
        }
        for d in deals
    ]
    return {"from": from_date, "to": to_date, "n_deals": len(items), "deals": items}


if __name__ == "__main__":
    mcp_server.run()  # stdio transport mac dinh
