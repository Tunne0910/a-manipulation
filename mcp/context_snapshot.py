"""Snapshot boi canh truoc khi can nhac 1 lenh — Giai doan 1 (phase1_pretrade_decision_framework.md).

Code hoa DUNG muc 3 (4 chi so) va muc 5 (dinh dang Decision Memo) cua dac ta —
KHONG tu them/doi logic, KHONG de xuat BUY/SELL/entry/SL/TP.

Nguon tung nguong (lay nguyen tu dac ta, khong tinh lai):
- "Bar hien tai" trong MOI cong thuc = bar H1 DA DONG gan nhat (bo bar dang hinh
  thanh — bar cuoi copy_rates_from_pos tra ve, range/volume chua day du, thien lech
  xuong he thong). Sua theo dac ta cap nhat 2026-07-07 muc 3.2.
- 3.1 Session: overlap 12-16h GMT, A 0-7h GMT (dinh nghia goc A1).
- 3.2 Volatility regime: ATR(14) bar DA DONG gan nhat / median ATR(14) cua 200 bar
  TRUOC bar do (khong gom bar dang xet — tranh look-ahead). Nguong tercile CO DINH
  tu Nhom X1: <0.878 THAP, 0.878-1.121 TRUNG BINH, >=1.121 CAO.
- 3.3 Volume spike (E3): tick_volume > MEAN_VOL_HIST + 2*STD_VOL_HIST — 2 hang so
  tinh MOT LAN tu data/xauusd_h1.csv post-CUTOFF 2017-02-27 (dung toan mau nhu dinh
  nghia goc E3, KHONG rolling ngan tu 250 bar live). Kiem tra 4 bar DA DONG gan nhat
  (lag 0,1,2,3 — dung cua so E3 da Confirmed, dac ta cap nhat muc 3.3).
- 3.4 Muc tron (E4): gia bid, canh bao neu cach boi so $10 <= $1 hoac $50 <= $5.

RANG BUOC AN TOAN (nhu mt5_readonly_server.py): CHI DOC — khong order_send/order_check,
khong dat/sua/dong lenh duoi bat ky hinh thuc nao.

Chay: python context_snapshot.py   (terminal MT5 dang mo, da dang nhap)

compute_snapshot() (them 2026-07-09, xem prompt_claude_code_live_state_writer_2026-07-09.md):
ham thuan tuy tach tu main(), tra ve dict day du thay vi print — dung cho
mcp/live_state_writer.py ghi ra JSON. main() KHONG doi hanh vi, van goi ham nay roi
print y het truoc gio.
"""
import sys
from datetime import datetime, timezone

import MetaTrader5 as mt5

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    # kiem tra "is not None" (them 2026-07-09): script nay gio duoc import boi
    # live_state_writer.py, co the chay qua pythonw.exe (sys.stdout la None) — thieu
    # kiem tra nay se crash ngay o import time, TRUOC ca khi vao try/except cua caller.
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mac dinh cp1252 lam hong ky tu
import numpy as np
import pandas as pd

SYMBOL = "XAUUSDm"
N_BARS = 250          # toi thieu theo dac ta; du cho ATR(14) + median 200 gia tri truoc bar cuoi
ATR_PERIOD = 14
MEDIAN_WINDOW = 200
# Nguong tercile CO DINH tu Nhom X1 (khong tinh lai tu du lieu moi)
TERCILE_LOW = 0.878
TERCILE_HIGH = 1.121
# Hang so E3: mean/std tick_volume TOAN MAU data/xauusd_h1.csv, CUTOFF 2017-02-27,
# n=55041 bar (2017-02-27 -> 2026-07-01), pandas .std() ddof=1 (y het test_group_e3.py).
# Tinh ngay 2026-07-07 — khi cap nhat file H1 dang ke (vai thang), tinh lai thu cong:
#   pd.read_csv('data/xauusd_h1.csv')...[time>=2017-02-27]['tick_volume'].mean()/.std()
MEAN_VOL_HIST = 5864.5367
STD_VOL_HIST = 7203.4645
SPIKE_LAGS = 4  # lag 0,1,2,3 — dung 4 lag E3 da Confirmed (decay 0.345/0.236/0.202/0.169)


def _ensure_initialized():
    """Ket noi toi terminal MT5 dang chay (dung pattern mt5_readonly_server.py)."""
    if mt5.account_info() is not None:
        return
    if not mt5.initialize():
        raise RuntimeError(
            f"mt5.initialize() that bai: {mt5.last_error()} — kiem tra terminal MT5 "
            "co dang mo va da dang nhap tren may nay khong."
        )


def _resolve_symbol():
    """Uu tien XAUUSDm; neu khong co, tim ung vien gold trong symbols_get() va bao ro."""
    if mt5.symbol_select(SYMBOL, True):
        return SYMBOL
    candidates = [s.name for s in mt5.symbols_get() if "XAU" in s.name.upper()]
    raise RuntimeError(
        f"Khong chon duoc symbol {SYMBOL!r} ({mt5.last_error()}). "
        f"Ung vien gold tren broker nay: {candidates}"
    )


def compute_atr(high, low, close, period):
    """ATR(14) — dung het cong thuc cac script goc cua du an (rolling mean cua TR)."""
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def compute_snapshot(symbol=SYMBOL) -> dict:
    """Tinh toan snapshot, tra ve dict day du. Raise Exception neu loi (KHONG tu nuot loi
    o day — caller (main() hoac live_state_writer.py) quyet dinh xu ly). Dung lai NGUYEN
    logic cua main() ban dau, chi doi output tu print() sang return dict."""
    _ensure_initialized()
    symbol = _resolve_symbol()

    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_H1, 0, N_BARS)
    if rates is None or len(rates) < N_BARS:
        raise RuntimeError(f"copy_rates_from_pos tra ve {0 if rates is None else len(rates)} bar "
                           f"(can {N_BARS}): {mt5.last_error()}")
    rates = rates[:-1]  # BO bar cuoi (dang hinh thanh) — "bar hien tai" = bar DA DONG gan nhat
    high = rates["high"].astype(float)
    low = rates["low"].astype(float)
    close = rates["close"].astype(float)
    tick_volume = rates["tick_volume"].astype(float)

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise RuntimeError(f"symbol_info_tick({symbol!r}) tra None: {mt5.last_error()}")

    now_utc = datetime.now(timezone.utc)  # theo yeu cau: KHONG dung gio may local

    # --- 3.1 Session context (A1/A3) ---
    gio_gmt = now_utc.hour
    if 12 <= gio_gmt < 16:
        session_code = "OVERLAP"
        session_line = "OVERLAP London/NY (bien dong that cao hon ~1.6x A, dinh/day ngay tap trung o day)"
    elif 0 <= gio_gmt < 7:
        session_code = "A"
        session_line = "phien A (bien dong thap, it dinh/day ngay that)"
    else:
        session_code = "NEUTRAL"
        session_line = "ngoai overlap va ngoai A (chua co bang chung rieng, coi nhu trung tinh)"

    # --- 3.2 Volatility regime (C1/C2, tercile Nhom X1) ---
    atr = compute_atr(high, low, close, ATR_PERIOD)
    atr14_hien_tai = atr[-1]
    atr_truoc = atr[:-1]                       # KHONG gom bar hien tai — tranh look-ahead
    atr_truoc = atr_truoc[~np.isnan(atr_truoc)]
    if len(atr_truoc) < MEDIAN_WINDOW:
        raise RuntimeError(f"Chi co {len(atr_truoc)} gia tri ATR truoc bar hien tai, can {MEDIAN_WINDOW}")
    median_atr200 = float(np.median(atr_truoc[-MEDIAN_WINDOW:]))
    regime_ratio = atr14_hien_tai / median_atr200
    if regime_ratio < TERCILE_LOW:
        tercile = "THAP"
    elif regime_ratio < TERCILE_HIGH:
        tercile = "TRUNG BINH"
    else:
        tercile = "CAO"
    regime_line = (f"{tercile} (ATR14/median200 = {regime_ratio:.2f}; ATR14 = ${atr14_hien_tai:.2f}) — "
                   f"SL goi y = k x ATR14, Mduc tu chon k theo conviction (Giai doan 2)")
    if tercile == "CAO":
        regime_line += (" — SL nen rong hon binh thuong, va theo C2 bien dong cao co xu huong "
                        "KEO DAI, dung ky vong ha nhiet ngay")

    # --- 3.3 Volume spike (E3): nguong tu hang so lich su toan mau, 4 bar DA DONG gan nhat ---
    nguong_spike = MEAN_VOL_HIST + 2 * STD_VOL_HIST
    bon_bar_cuoi = tick_volume[-SPIKE_LAGS:]   # bar dong gan nhat + 3 bar truoc (lag 0,1,2,3)
    co_spike = bool((bon_bar_cuoi > nguong_spike).any())
    if co_spike:
        spike_line = ("CO — Volume spike trong 4 bar gan day (lag 0-3) — E3: |return| ky toi "
                      "co xu huong cao hon baseline (decay 0,345→0,236→0,202→0,169). "
                      "KHONG du bao huong — chi canh bao do lon, khong phai tin hieu vao lenh")
    else:
        spike_line = "KHONG"

    # --- 3.4 Muc tron (E4, phu) ---
    gia_hien_tai = tick.bid
    muc_10 = round(gia_hien_tai / 10) * 10
    muc_50 = round(gia_hien_tai / 50) * 50
    kc_10 = abs(gia_hien_tai - muc_10)
    kc_50 = abs(gia_hien_tai - muc_50)
    gan_10 = kc_10 <= 1
    gan_50 = kc_50 <= 5
    if gan_10 or gan_50:
        muc = f"${muc_10:.0f} (muc $10, cach ${kc_10:.2f})" if gan_10 else \
              f"${muc_50:.0f} (muc $50, cach ${kc_50:.2f})"
        round_line = (f"gia {gia_hien_tai:.3f} dang GAN muc tron {muc} — effect that nhung NHO "
                      f"(+0,65 den +1,8 diem %, Nhom E4). Khong bao gio dung lam ly do doc lap, "
                      f"chi la 1 diem confluence phu")
    else:
        round_line = (f"gia {gia_hien_tai:.3f} cach muc $10 gan nhat (${muc_10:.0f}) ${kc_10:.2f}, "
                      f"cach muc $50 gan nhat (${muc_50:.0f}) ${kc_50:.2f} — KHONG du gan, "
                      f"bo qua yeu to nay")

    return {
        "generated_utc": now_utc.isoformat(),
        "symbol": symbol,
        "bid": gia_hien_tai,
        "session": {"code": session_code, "note": session_line},
        "volatility_regime": {
            "tercile": tercile,
            "atr14": atr14_hien_tai,
            "median_atr200": median_atr200,
            "ratio": regime_ratio,
            "note": regime_line,
        },
        "volume_spike": {
            "present": co_spike,
            "threshold": nguong_spike,
            "last_4_bars": bon_bar_cuoi.tolist(),
            "note": spike_line,
        },
        "round_number": {
            "near_10": gan_10,
            "near_50": gan_50,
            "nearest_10": muc_10,
            "dist_10": kc_10,
            "nearest_50": muc_50,
            "dist_50": kc_50,
            "note": round_line,
        },
        # nhac disclaimer: MEAN_VOL_HIST/STD_VOL_HIST tinh 1 lan 2026-07-07, co the loi thoi
        # neu data/xauusd_h1.csv duoc cap nhat ma khong tinh lai (xem comment dau file).
        "constants_calculated_on": "2026-07-07",
    }


def main():
    snap = compute_snapshot()
    now_utc = datetime.fromisoformat(snap["generated_utc"])

    # --- Muc 5: Decision Memo (khong co phan tu-kiem — Mduc tu doi chieu bang muc 4) ---
    print(f"[Snapshot boi canh — {now_utc.strftime('%Y-%m-%d %H:%M')} GMT — {snap['symbol']}]")
    print(f"- Phien: {snap['session']['note']}")
    print(f"- Volatility regime: {snap['volatility_regime']['note']}")
    print(f"- Volume spike (4 bar dong gan nhat, lag 0-3): {snap['volume_spike']['note']}")
    print(f"- Muc tron: {snap['round_number']['note']}")
    print()
    print("[Khong dua ra khuyen nghi BUY/SELL] — cong cu nay KHONG thay quyet dinh huong "
          "cua Mduc, chi cung cap boi canh + ganh nang bang chung nguoc cho ly do da co san "
          "(doi chieu bang muc 4 cua phase1_pretrade_decision_framework.md).")


if __name__ == "__main__":
    main()
