# Prompt cho Claude Code — build `mcp/sniper_watcher.py` (2026-07-09)

Dán nguyên văn file này cho Claude Code trong project `D:\A manipulation`. Claude Code có quyền sửa `mcp/*.py` và `analysis/*.py`, Cowork thì không (theo `system_architecture.md` mục 5) — đây là lý do việc này giao cho Claude Code.

## 0. Bối cảnh (đọc trước khi code bất kỳ dòng nào)

Project này (đọc `CLAUDE.md`, `decision_hierarchy.md`, `market_analysis_method.md` mục 8, `scalping_mode_selfexec_checklist.md` nếu cần hiểu sâu) đã xác nhận Mduc dùng vốn thật $200, đòn bẩy 1:1000, symbol `XAUUSDm`, Exness Standard qua MT5. Có 1 "mode" thứ 2 mới gọi là scalping-mode (sniper_micro) bên cạnh swing-mode gốc — mục tiêu là tăng tốc độ phản ứng tại các mức cấu trúc đã xác định trước (KHÔNG phải tạo thêm setup tần suất cao ở khung nhỏ — direction và zone luôn cố định từ D1/H4, chỉ tốc độ thực thi là khác).

Hiện có checklist thủ công `scalping_mode_selfexec_checklist.md` yêu cầu Mduc tự nhìn chart làm 4 bước rồi tự tính SL/TP/size — Mduc phản hồi việc này "vẫn khó làm thủ công". Nhiệm vụ: build 1 script NỀN (giống `alert_watcher.py`) tự động hoá bước PHÁT HIỆN + TÍNH TOÁN, rồi bắn thông báo kèm SỐ ĐÃ TÍNH SẴN — Mduc chỉ cần đọc thông báo và tự bấm lệnh nếu đồng ý. **Script KHÔNG được tự đặt lệnh (không gọi `order_send` dưới bất kỳ hình thức nào).**

### Bằng chứng nền (đã kiểm chứng bằng backtest, đọc kỹ để hiểu giới hạn)

Đã test quy tắc "nến rejection" (đóng lại xa khỏi vùng ≥ 40% range của nến) trên dữ liệu M1 lịch sử (~3,5 tháng), áp vào **vùng swing M15** (không phải H4 — H4 quá hiếm để đủ mẫu thống kê). Mô phỏng lệnh thật: SL ngay ngoài nến rejection + buffer $0.3, TP = 1.5× khoảng cách SL, tối đa 60 phút:

- reject=True (846 mẫu): winrate 65,7% (TP trước SL), SL trung bình $3,52 → kỳ vọng dương (~+0,64R/lệnh) ở RR 1:1,5.
- reject=False (1.010 mẫu, nhóm đối chứng): winrate 63,7%, nhưng SL trung bình chỉ $1,21 (nhiều mẫu SL quá hẹp để giao dịch thật, 20% bị "SL/TP cùng chạm 1 nến M1" — không phân biệt được cái nào trước).
- Kết luận: **[Exploratory]** — có kỳ vọng dương hợp lý, nhưng: (a) CHƯA trừ chi phí spread/slippage thật, (b) logic đã kiểm chứng trên vùng M15 (tần suất cao), còn script này sẽ áp lên vùng `watch_levels.csv` (thường là H4/D1, tần suất thấp hơn nhiều — cùng LOGIC cơ học nhưng CHƯA kiểm chứng riêng ở tần suất/khung này), (c) chưa test riêng bước lọc nhiễu M5/M15 (mục 4 dưới đây).

Vì vậy: **mọi tín hiệu bắn ra phải được ghi log đầy đủ** (mục 6) — đây là cách duy nhất để sau này kiểm chứng logic có đáng tin khi áp lên watch_levels hay không, đúng tinh thần evidence-first của project.

## 1. Nguyên tắc bắt buộc — không được vi phạm

1. **CHỈ ĐỌC MT5** (`symbol_info_tick`, `copy_rates_from_pos` hoặc tương đương) — TUYỆT ĐỐI không gọi `order_send`, `order_check`, hay bất kỳ hàm đặt/sửa/đóng lệnh nào. Đây là watcher thứ 2 cùng nguyên tắc với `alert_watcher.py`.
2. KHÔNG sửa `alert_watcher.py`, `watch_levels.csv` (chỉ đọc), `mcp/watch_levels_state.json` (chỉ đọc, không ghi — đó là file của alert_watcher.py, tránh xung đột ghi giữa 2 script chạy song song).
3. KHÔNG sửa `context_snapshot.py`, `get_recent_swings.py`, `live_state_writer.py`, hay 2 state file `context_snapshot_state.json`/`recent_swings_state.json` — script mới CHỈ ĐỌC file `context_snapshot_state.json` (lấy `volatility_regime.tercile`) nếu cần, không ghi.
4. File mới, state file mới, log file mới — tất cả đặt tên riêng, không đụng file đang chạy sống.
5. Giữ đúng pattern hoá cứng đã có ở `alert_watcher.py` (đọc file đó trước khi code): atomic write (`.tmp` + `os.replace()`), `_safe_print()` cho pythonw.exe (guard `sys.stdout is not None` NGAY ĐẦU file trước cả import khác nếu cần, tránh bug đã gặp ở `live_state_writer.py`), log lỗi ra file riêng, mỗi lần chạy là 1 lần kiểm tra (không vòng lặp trong, Task Scheduler lo việc lặp lại), try/except cô lập theo từng dòng watch_levels để 1 dòng lỗi không làm hỏng cả lượt chạy.
6. Dùng lại cơ chế thông báo y hệt `alert_watcher.py`: `win11toast.notify()` + push `ntfy.sh` (dùng chung `NTFY_TOPIC = "xauusd-mduc-6mrziuzdypj1"` — đọc đúng giá trị từ `alert_watcher.py`, không tự đổi).

## 2. Nguồn dữ liệu / input

- **Vùng theo dõi**: đọc `watch_levels.csv` (schema: `level_price,direction_note,reason,created_utc,expires_utc`) — dùng chung file này với `alert_watcher.py`, KHÔNG tạo file vùng riêng. Bỏ qua dòng đã `expires_utc` < hiện tại (giống logic `alert_watcher.py`).
- **Hướng lệnh**: LUÔN lấy từ `direction_note` của dòng đó (vd "SHORT nếu test lại từ trên", "LONG nếu giữ vững") — KHÔNG được tự suy ra hướng từ hình dạng nến. Nếu `direction_note` không đọc được rõ ràng SHORT/LONG (vd ghi chú mơ hồ), BỎ QUA dòng đó, log lại lý do bỏ qua, không đoán.
- **Giá M1 gần nhất**: MT5 `copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, N)` — lấy đủ N để dựng cả nến M1 lẫn nến M5 tổng hợp (N ≈ 30 là đủ).
- **Regime hiện tại**: đọc `mcp/context_snapshot_state.json` field `volatility_regime.tercile` — CHỈ ĐỌC, nếu file không tồn tại hoặc lỗi parse thì log cảnh báo và coi như "không rõ" (không chặn tín hiệu, chỉ thêm ghi chú "regime: không rõ" vào thông báo).

## 3. Luật phát hiện (mã hoá đúng checklist Phần B bước 1-4, dùng đúng tham số đã backtest)

Hằng số (đặt ở đầu file, dễ chỉnh sau này):
```python
TOUCH_TOLERANCE = 1.5   # USD — vung quanh level_price tinh la "cham vung"
REJECT_FRAC = 0.4       # nen dong lai xa khoi vung >= 40% range cua no
BUFFER = 0.3            # USD — dem ngoai dinh/day nen rejection khi dat SL
FALLBACK_RR = 1.5       # dung khi khong tim duoc muc cau truc gan nhat lam TP
STRUCTURE_TP_MAX_MULT = 3.0  # muc cau truc lam TP phai nam trong X lan SL_distance, qua xa thi dung fallback RR
```

Với mỗi dòng active trong `watch_levels.csv`:

1. **Bước 1 (chạm vùng)**: nến M1 gần nhất (đã đóng, không dùng nến đang chạy) có `high >= level_price - TOUCH_TOLERANCE` và `low <= level_price + TOUCH_TOLERANCE`? Không → bỏ qua dòng này lượt này.
2. **Bước 2 (regime)**: nếu tercile == "CAO" → vẫn tính toán nhưng gắn cờ `regime_canh_bao=True` trong thông báo (KHÔNG chặn cứng — mục 8 gốc chỉ nói "thận trọng gấp đôi, cân nhắc", để Mduc tự quyết).
3. **Bước 3 (rejection M1)**: với nến M1 vừa chạm — nếu `direction_note` chứa "SHORT": `reject = (high - close) >= REJECT_FRAC * (high - low)`. Nếu chứa "LONG": `reject = (close - low) >= REJECT_FRAC * (high - low)`. Không đạt → bỏ qua dòng này lượt này.
4. **Bước 4 (lọc nhiễu M5, quan trọng nhất — đừng bỏ qua)**: dựng 1 nến M5 tổng hợp từ 5 nến M1 gần nhất kết thúc tại đúng nến rejection (OHLC chuẩn: open=open nến đầu tiên trong 5, close=close nến cuối, high=max, low=min). Áp ĐÚNG công thức rejection ở bước 3 lên nến M5 tổng hợp này (cùng `REJECT_FRAC`). Nếu nến M5 tổng hợp KHÔNG rejection (tức đóng gần đỉnh/đáy của chính nó, cùng hướng với breakout chứ không phải reject) → đây là nhiễu M1, bỏ qua dòng này lượt này.
5. Qua đủ 4 bước → đây là 1 tín hiệu hợp lệ, sang mục 4 tính số.

## 4. Chống bắn trùng

State file riêng `mcp/sniper_watcher_state.json`. Key = `f"{level_price}|{created_utc}|{rejection_bar_time_utc}"` (khác với `alert_watcher.py`: đây cho phép bắn NHIỀU LẦN ở cùng 1 level nếu là các nến rejection riêng biệt ở các thời điểm khác nhau — vì bản chất scalping có thể test lại 1 vùng nhiều lần trong ngày, không phải sự kiện "chạm 1 lần duy nhất" như alert_watcher). Đã bắn với key này rồi → bỏ qua.

## 5. Tính số (bước 5 checklist, ready-to-use)

```
entry_ref = bid hien tai luc chay (ghi ro day chi la tham khao, gia thuc thi se khac it)
Neu SHORT:
    sl = high_cua_nen_rejection + BUFFER
    sl_distance = sl - entry_ref
Neu LONG:
    sl = low_cua_nen_rejection - BUFFER
    sl_distance = entry_ref - sl
```
Nếu `sl_distance <= 0` (bất thường, entry đã vượt qua SL) → bỏ qua, log cảnh báo.

**TP**: tìm dòng khác trong `watch_levels.csv` (đang active) nằm ĐÚNG HƯỚNG có lợi (SHORT → tìm level thấp hơn entry; LONG → tìm level cao hơn entry), lấy level GẦN entry NHẤT theo hướng đó. Nếu khoảng cách từ entry tới level đó <= `STRUCTURE_TP_MAX_MULT * sl_distance` → dùng level đó làm TP, ghi `tp_source="structure"`. Nếu không có level nào phù hợp hoặc quá xa → `tp = entry_ref -+ FALLBACK_RR * sl_distance` (trừ cho SHORT, cộng cho LONG), ghi `tp_source="fallback_rr"`.

**Size cho cả 3 Mức** (không tự chọn Mức — Mduc tự quyết theo `phase2_conviction_risk_sizing.md` mục 2, script chỉ tính sẵn cả 3):
```python
for risk_dollars, ten_muc in [(2, "Muc 1"), (4, "Muc 2"), (6, "Muc 3")]:
    lots = math.floor((0.01 * risk_dollars / sl_distance) / 0.01) * 0.01  # lam tron XUONG ve boi so 0.01
```

## 6. Ghi log (BẮT BUỘC — đây là cách duy nhất kiểm chứng logic sau này)

Mỗi lần bắn tín hiệu hợp lệ, append 1 dòng vào `sniper_watcher_signals_log.csv` (tạo mới nếu chưa có, header cố định):
```
fired_utc,level_price,direction,entry_ref,sl_price,sl_distance,tp_price,tp_distance,tp_source,regime_tercile,lots_muc1,lots_muc2,lots_muc3,rejection_bar_time_utc,m5_synth_reject
```
File này KHÔNG phải `trade_journal.csv` (đó chỉ ghi lệnh Mduc THẬT SỰ đã vào) — đây là log MỌI tín hiệu script phát hiện, kể cả Mduc bỏ qua không vào lệnh, để sau này so sánh tần suất/chất lượng tín hiệu thật so với backtest.

## 7. Thông báo (toast + ntfy, dùng lại `_notify()` pattern của `alert_watcher.py`)

Title: `f"SNIPER {direction} tai ${level_price:,.2f}"`
Message gồm đủ: giá hiện tại, SL (giá + khoảng cách $), TP (giá + khoảng cách $ + nguồn structure/fallback), lots cho Mức 1/2/3, regime hiện tại (+ cảnh báo nếu CAO), reminder ngắn "chỉ tham khảo, tự xác nhận trước khi vào lệnh".

## 8. Task Scheduler

Tên task: `XAUUSD-SniperWatcher`. Cadence: **mỗi 1 phút** (nhanh hơn 2 task hiện có vì bản chất scalping cần phản ứng nhanh — đã xác nhận không xung đột MT5 khi 2 script cùng đọc, xem `system_architecture.md` risk #10, nhưng giờ sẽ là 3 script cùng lúc, cần test lại xem có tranh chấp gì không). Chạy `pythonw.exe mcp\sniper_watcher.py`, working directory = project root.

## 9. Test bắt buộc trước khi báo hoàn tất

1. Chạy `python mcp/sniper_watcher.py` có console — không lỗi, in ra log tóm tắt số dòng active/bỏ qua/bắn.
2. Test chạy detached qua pythonw.exe thật (không có console) — xác nhận không crash do `sys.stdout is None` (bug y hệt đã gặp ở `live_state_writer.py`, PHẢI test lại đúng cách này, đừng giả định đã fix ở chỗ khác là đủ).
3. Test với `watch_levels.csv` tạm có 1 dòng test giá rất gần bid hiện tại + dựng thử nến M1 giả lập rejection (có thể mock dữ liệu MT5 hoặc dùng dữ liệu lịch sử gần nhất có sẵn) — xác nhận toàn bộ pipeline bước 1-5 chạy đúng, số tính ra hợp lý (SL/TP/lots không âm, không NaN).
4. Test 3 script (`alert_watcher.py`, `sniper_watcher.py` bản mới, và `live_state_writer.py`) chạy đồng thời (giả lập qua Task Scheduler hoặc chạy tay song song) — không lỗi tranh chấp MT5, không ghi đè state file của nhau.
5. Test trường hợp `watch_levels.csv` không có dòng nào active (hết hạn hết) — script chạy xong sạch sẽ, không lỗi, không bắn gì.
6. Test trường hợp `context_snapshot_state.json` không tồn tại/lỗi parse — script vẫn chạy tiếp, không crash, chỉ thiếu phần regime trong thông báo.
7. Xác nhận `sniper_watcher_signals_log.csv` được tạo/append đúng, đọc lại bằng `csv.DictReader` không lỗi.

## 10. KHÔNG làm

- KHÔNG gọi bất kỳ hàm đặt/sửa/đóng lệnh MT5 nào.
- KHÔNG tự suy luận hướng từ hình dạng nến (luôn lấy từ `direction_note`).
- KHÔNG sửa `watch_levels.csv`, `alert_watcher.py`, `watch_levels_state.json`, `context_snapshot.py`, `get_recent_swings.py`, `live_state_writer.py`, 2 state file JSON đang chạy sống.
- KHÔNG tự thêm bộ lọc/tham số ngoài mục 3 (nếu thấy cần thêm, dừng lại, hỏi trước khi tự quyết — đây là logic vừa mới kiểm chứng bằng backtest, đổi ngầm sẽ làm mất liên kết với bằng chứng đã có).

## 11. Báo cáo lại (bắt buộc khi xong)

- Tóm tắt các file mới/sửa, đường dẫn đầy đủ.
- Kết quả từng bước test ở mục 9 (đạt/không đạt, log lỗi nếu có).
- Bất kỳ bug/edge-case phát hiện được trong lúc code (như đã từng phát hiện bug `sys.stdout` ở lần trước) — báo rõ, đừng tự sửa âm thầm không nói.
- Xác nhận đã tạo Task Scheduler `XAUUSD-SniperWatcher` chưa, hay cần Mduc tự tạo qua giao diện (nếu Claude Code không có quyền tạo task tự động).
