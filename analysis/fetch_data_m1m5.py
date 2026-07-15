"""Kéo OHLCV XAUUSDm từ MT5 (M1, M5) cho Phase 3b (roadmap.md) và lưu ra CSV trong
data/. Dùng đúng pattern của analysis/fetch_data.py (H1/D1) — thư viện MetaTrader5
chính thức, mt5.copy_rates_from_pos.

LƯU Ý QUAN TRỌNG (đã tự verify trực tiếp qua PowerShell trước khi viết script này,
KHÔNG giả định trước độ dài lịch sử):
- API `copy_rates_from_pos` có giới hạn cứng count=100000 mỗi lần gọi (100000 ->
  "Invalid params", 99999 -> OK) — đây là giới hạn API, không phải giới hạn dữ liệu
  broker. Đã verify: xin thêm bar ở vị trí sau 99999 vẫn trả về được (nếu còn dữ liệu).
- M1: dữ liệu THẬT của broker (Exness-MT5Trial7, XAUUSDm) chỉ có từ ~2026-03-20 20:00
  UTC — tổng cộng ~100002 bar (~3.5 THÁNG). Đã verify bằng cách xin thêm bar ở vị trí
  sau 99999 (chỉ còn đúng 3 bar nữa, cùng mốc 2026-03-20 20:00-20:02) — đây là giới
  hạn THẬT của broker, không phải do count API.
- M5: dữ liệu THẬT chỉ có từ ~2025-02-03 15:10 UTC — 99999 bar (~17 THÁNG). Đã verify
  bằng copy_rates_from với ngày xa hơn (2020-01-01) chỉ trả về đúng 1 bar tại đúng mốc
  2025-02-03 15:10 — xác nhận đây là điểm bắt đầu thật, không phải bị cắt bởi API.

Chay: python fetch_data_m1m5.py
Yêu cầu: terminal MT5 đang mở và đã đăng nhập.
"""
import MetaTrader5 as mt5
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

SYMBOL = "XAUUSDm"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
MAX_COUNT_PER_CALL = 99999  # gioi han cung cua API copy_rates_from_pos (100000 se loi)


def rates_to_df(rates):
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s", utc=True)
    return df


def fetch_full_history(symbol, timeframe, timeframe_name):
    """Keo toi da co the: goi copy_rates_from_pos voi count=MAX_COUNT_PER_CALL, roi
    kiem tra xem con du lieu xa hon (vi tri tiep theo) hay khong - lap cho toi khi
    khong con gi them. KHONG gia dinh truoc do dai lich su."""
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
            # nhan it hon max -> da het du lieu that, khong can xin them
            break
        pos += len(rates)

    if not all_batches:
        return None

    full_df = pd.concat(all_batches, ignore_index=True)
    full_df = full_df.drop_duplicates(subset="time").sort_values("time").reset_index(drop=True)
    return full_df


def main():
    if not mt5.initialize():
        raise RuntimeError(f"mt5.initialize() failed: {mt5.last_error()}")

    if not mt5.symbol_select(SYMBOL, True):
        raise RuntimeError(f"symbol_select({SYMBOL}) failed: {mt5.last_error()}")

    print("=== M1 ===")
    m1_df = fetch_full_history(SYMBOL, mt5.TIMEFRAME_M1, "M1")
    if m1_df is None:
        raise RuntimeError("Khong keo duoc du lieu M1")
    m1_path = DATA_DIR / "xauusd_m1.csv"
    m1_df.to_csv(m1_path, index=False)
    span_days = (m1_df["time"].iloc[-1] - m1_df["time"].iloc[0]).total_seconds() / 86400
    print(f"M1 TONG: {len(m1_df)} bar, {m1_df['time'].iloc[0]} -> {m1_df['time'].iloc[-1]} "
          f"(~{span_days:.1f} ngay, ~{span_days/30.4:.1f} thang) -> {m1_path}")

    print("\n=== M5 ===")
    m5_df = fetch_full_history(SYMBOL, mt5.TIMEFRAME_M5, "M5")
    if m5_df is None:
        raise RuntimeError("Khong keo duoc du lieu M5")
    m5_path = DATA_DIR / "xauusd_m5.csv"
    m5_df.to_csv(m5_path, index=False)
    span_days5 = (m5_df["time"].iloc[-1] - m5_df["time"].iloc[0]).total_seconds() / 86400
    print(f"M5 TONG: {len(m5_df)} bar, {m5_df['time'].iloc[0]} -> {m5_df['time'].iloc[-1]} "
          f"(~{span_days5:.1f} ngay, ~{span_days5/30.4:.1f} thang) -> {m5_path}")

    mt5.shutdown()

    print("\n=== CANH BAO TRUNG THUC (doc truoc khi dung du lieu nay) ===")
    if span_days < 365:
        print(f"M1 CHI CO ~{span_days/30.4:.1f} THANG lich su - KHONG DU de test qua nhieu")
        print("regime thi truong khac nhau (bien dong cao/thap, trend/sideway) nhu quy uoc")
        print("da dung cho H1/D1 (>=2 giai doan, xem definitions.md 'Hieu du/tieu chi hoi tu').")
        print("Chi phan anh DUNG 1 giai doan gan day (2026-03 tro di, trung giai doan bien")
        print("dong cuc cao da xac nhan nhieu lan trong du an) - KHONG the ket luan tong quat")
        print("tu du lieu nay, chi la buoc kham pha so bo.")
    if span_days5 < 365 * 2:
        print(f"M5 co ~{span_days5/30.4:.1f} thang lich su - dai hon M1 nhung van CHI 1 giai")
        print("doan (2025-02 tro di), chua du de test qua >=2 regime khac tinh chat theo")
        print("dung tieu chi da dat ra cho nhom A/C truoc day.")


if __name__ == "__main__":
    main()
