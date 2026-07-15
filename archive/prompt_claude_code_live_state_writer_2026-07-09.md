# Prompt tự chứa cho Claude Code — thêm state-file writer cho context_snapshot/get_recent_swings

**Gửi bởi:** Cowork, 2026-07-09. **Mục đích:** giảm token tiêu hao — hiện tại mỗi lần Cowork cần dữ liệu M15/H4/D1 sống (session/regime/volume spike/mức tròn + swing đa khung) phải soạn prompt tự chứa, nhờ Mduc dán qua Claude Code, đợi output console, dán ngược lại — vòng lặp này lặp lại nhiều lần/ngày. Trong khi đó `alert_watcher.py` đã có pattern RẺ: tự ghi `watch_levels_state.json`, Cowork chỉ `Read` trực tiếp, không cần ai relay. Việc cần làm: nâng `context_snapshot.py` và `get_recent_swings.py` lên CÙNG pattern đó, KHÔNG đổi hành vi CLI hiện có.

## Nguyên tắc bắt buộc (đọc trước khi code)

1. **CHỈ ĐỌC tuyệt đối** — không thêm bất kỳ `order_send`/`order_check`/đặt-sửa-đóng lệnh nào. Giữ nguyên constraint gốc của cả 2 script.
2. **KHÔNG tính lại công thức/ngưỡng** — `MEAN_VOL_HIST`, `STD_VOL_HIST`, `TERCILE_LOW/HIGH`, `FRACTAL_WING`, logic bỏ bar đang hình thành (`rates[:-1]`) — copy nguyên, không sửa.
3. **KHÔNG đổi hành vi CLI cũ** — `python context_snapshot.py` và `python get_recent_swings.py` chạy tay vẫn phải in console y hệt bây giờ. Đây là refactor thêm khả năng mới, không phải thay thế.
4. **KHÔNG đụng `alert_watcher.py`** — nó đã hardened + đang chạy sống 24/7 qua Task Scheduler, không có lý do gì để sửa trong prompt này. Việc mới phải nằm ở file/script riêng.
5. Mirror đúng pattern atomic-write đã có trong `alert_watcher.py::_save_state()` (ghi `.tmp` rồi `os.replace()`), và pattern `_safe_print()`/error-log khi chạy qua `pythonw.exe` (không có console).

## Việc cần làm

### 1. Refactor `mcp/context_snapshot.py`

Tách phần tính toán (mục 3.1–3.4 hiện tại trong `main()`) ra 1 hàm thuần túy, ví dụ:

```python
def compute_snapshot(symbol=SYMBOL) -> dict:
    """Trả về dict đầy đủ dữ liệu snapshot. Raise Exception nếu lỗi (KHONG tự nuốt lỗi ở đây —
    caller quyết định xử lý). Dùng lại NGUYÊN logic hiện có trong main(), chỉ đổi output
    từ print() sang return dict có cấu trúc."""
    ...
```

`main()` hiện tại giữ nguyên hành vi (gọi `compute_snapshot()` rồi print y hệt cũ — không đổi 1 dòng output console).

Dict trả về nên có cấu trúc rõ ràng, ví dụ (đặt tên field tự nhiên theo dữ liệu thật, đây chỉ là gợi ý khung):

```python
{
  "generated_utc": "...",        # datetime.now(timezone.utc).isoformat()
  "symbol": "XAUUSDm",
  "bid": 4068.739,
  "session": {"code": "OVERLAP" | "A" | "NEUTRAL", "note": "..."},
  "volatility_regime": {"tercile": "THAP"|"TRUNG BINH"|"CAO", "atr14": ..., "median_atr200": ..., "ratio": ...},
  "volume_spike": {"present": bool, "threshold": ..., "last_4_bars": [...]},
  "round_number": {"near_10": bool, "near_50": bool, "nearest_10": ..., "dist_10": ..., "nearest_50": ..., "dist_50": ...},
  "constants_calculated_on": "2026-07-07",  # nhắc disclaimer MEAN_VOL_HIST/STD_VOL_HIST co the loi thoi
}
```

### 2. Refactor `mcp/get_recent_swings.py`

Tương tự, tách hàm:

```python
def compute_all_swings(symbol=SYMBOL) -> dict:
    """Trả dict cho cả 3 khung D1/H4/M15. Mỗi khung xử lý ĐỘC LẬP trong try/except riêng —
    1 khung lỗi (vd MT5 tạm trả None) KHÔNG được làm hỏng 2 khung còn lại, giống pattern
    per-row isolation của alert_watcher.py. Khung lỗi ghi {"error": "..."} thay vì "swings": [...]."""
    ...
```

Cấu trúc gợi ý:

```python
{
  "generated_utc": "...",
  "symbol": "XAUUSDm",
  "timeframes": {
    "D1": {"data_range_utc": ["...", "..."], "swings": [{"type": "SWING HIGH"|"SWING LOW", "price": ..., "time_utc": "...", "bars_ago": N}, ...]},
    "H4": {...},
    "M15": {...}
  }
}
```

`main()` giữ nguyên console output cũ, gọi `compute_all_swings()` rồi format y hệt hiện tại.

### 3. File mới `mcp/live_state_writer.py`

Orchestrator mới, chạy độc lập, Task Scheduler riêng (KHÔNG chung với `alert_watcher.py`):

- Init MT5 1 lần (dùng `_ensure_initialized()` pattern y hệt các script khác).
- Gọi `compute_snapshot()` trong try/except riêng → ghi atomic `mcp/context_snapshot_state.json`. Lỗi → ghi vào `mcp/live_state_writer_errors.log` (kèm traceback + timestamp UTC, pattern y hệt `alert_watcher.py::_log_exception`), KHÔNG crash toàn bộ script.
- Gọi `compute_all_swings()` trong try/except riêng → ghi atomic `mcp/recent_swings_state.json`. Cùng cơ chế cô lập lỗi.
- Dùng `_safe_print()` pattern y hệt `alert_watcher.py` (script sẽ chạy qua `pythonw.exe`, không có console — `print()` trần sẽ crash).
- Atomic write: `.json.tmp` rồi `os.replace()` — copy Y HỆT `_save_state()` của `alert_watcher.py`, đừng viết lại từ đầu.
- Mỗi lần chạy là 1 lần kiểm tra, không tự lặp vòng trong (Task Scheduler chịu trách nhiệm lặp lại — đúng thiết kế `alert_watcher.py`).

### 4. Task Scheduler

Tạo task MỚI (không sửa `XAUUSD-StructuralLevelWatch`), ví dụ tên `XAUUSD-LiveStateWriter`, chạy `pythonw.exe live_state_writer.py`, nhịp **5 phút** (không cần 2 phút — cấu trúc H4/D1/M15/session/regime không đổi nhanh bằng tick giá).

## Checklist bắt buộc trước khi báo xong (giống cách đã tự verify alert_watcher.py hardening)

1. Chạy tay `python context_snapshot.py` và `python get_recent_swings.py` — xác nhận console output GIỐNG HỆT trước khi refactor (so sánh trực tiếp, không phải "nhìn qua thấy giống").
2. Chạy tay `python live_state_writer.py` (có console, chưa qua pythonw) — xác nhận cả 2 file JSON được tạo, đúng schema, `generated_utc` là giờ UTC thật (không phải giờ máy local).
3. Test cô lập lỗi: giả lập 1 khung (vd M15) lỗi (tạm sửa tên symbol/timeframe sai có chủ đích) — xác nhận D1/H4 vẫn ghi bình thường, lỗi được log vào `live_state_writer_errors.log`, script không crash. Nhớ revert lại sau test.
4. **Câu hỏi mở quan trọng nhất — PHẢI test thật, không suy đoán:** chạy `alert_watcher.py` và `live_state_writer.py` gần như đồng thời (hoặc để Task Scheduler chạy cả 2 job cùng lúc 1 lần) — có lỗi/xung đột gì khi 2 process cùng gọi MT5 API vào chung 1 terminal không? Báo cáo rõ kết quả dù có lỗi hay không.
5. Đo thời gian 1 chu kỳ `live_state_writer.py` chạy hết bao lâu (để đánh giá nhịp 5 phút có dư thời gian không, tránh chu kỳ sau chồng lên chu kỳ trước nếu máy chậm).
6. Để Task Scheduler chạy tự nhiên 2-3 chu kỳ thật, xác nhận `generated_utc` cập nhật đúng mỗi lần, JSON không bao giờ ở trạng thái dở dang/hỏng khi Cowork đọc giữa lúc đang ghi (đây là lý do bắt buộc atomic write).
7. Xác nhận lại: cả 2 script sửa + file mới KHÔNG import bất kỳ hàm `order_*` nào — grep nhanh `order_send\|order_check` trong cả 3 file, phải ra rỗng.

## KHÔNG làm trong prompt này

- Không sửa `watch_levels.csv`, `alert_watcher.py`, `watch_levels_state.json`.
- Không thêm logic đề xuất hướng/entry/SL/TP vào bất kỳ đâu — 2 script này vẫn chỉ là dữ liệu thô, Cowork là nơi diễn giải.
- Không đổi ngưỡng/hằng số hiện có.

## Báo cáo lại cho Cowork sau khi xong

Cần đủ các mục sau để Cowork cập nhật `system_architecture.md` + `CLAUDE.md`:
- Kết quả câu hỏi mở #4 (concurrency MT5) — có vấn đề gì không, nếu có thì mitigate thế nào.
- Thời gian trung bình 1 chu kỳ chạy hết bao lâu.
- Đường dẫn chính xác 2 file JSON mới + xác nhận schema cuối cùng (có thể khác gợi ý ở trên nếu cần điều chỉnh khi code thật).
- Có phát sinh vấn đề nào khác ngoài dự kiến không.
