# Prompt Claude Code — Local "writer health watcher" (dead-man alert on-machine, case writer-crash-lúc-máy-thức)

## Bối cảnh quyết định (đọc để hiểu VÌ SAO, đừng làm khác)
- Rủi ro #5 ("không ai theo dõi người theo dõi") materialize 2026-07-13: máy sleep → `live_state_writer.py`/`alert_watcher.py` ngừng → dashboard đứng ~1.5h, không cảnh báo.
- **Lớp 1 đã xong** (Mduc): `powercfg /change standby-timeout-ac 0` + `hibernate-timeout-ac 0`, verify AC+DC index = 0 → máy không tự sleep nữa. Đây đã chặn ĐÚNG nguyên nhân sự cố.
- Drill 2026-07-13 chứng minh: **scheduled task chạy trên cloud KHÔNG có `mcp__remote-devices__*` (không bridge)** → mô hình "watcher cloud KÉO-đọc file máy" bất khả thi. Phát hiện máy-chết-từ-ngoài bắt buộc máy đẩy heartbeat RA ngoài → Mduc chọn KHÔNG (nguyên tắc "không gì rời máy", nhất quán 7/11). Chấp nhận có ý thức: máy chết hẳn (mất điện/crash/reboot) KHÔNG có cảnh báo chủ động, chỉ lưới re-sync đầu phiên.
- Việc CÒN LÀM ĐƯỢC dưới ràng buộc "không gì rời máy" = watcher LOCAL bắt case **writer chết lúc máy còn thức** (VD lỗi `mt5.initialize() Authorization failed` đã thấy trong `alert_watcher_errors.log` hôm nay) và cảnh báo NGAY TRÊN MÁY.

## Nhiệm vụ
Tạo `mcp/writer_health_watcher.py` + đăng ký Task Scheduler `XAUUSD-WriterHealthWatch`. Watcher này:
- CHỈ ĐỌC các state file (KHÔNG sửa), KHÔNG gọi MT5.
- Phát hiện writer đứng (state cũ quá nhịp) → cảnh báo LOCAL hard-to-miss, KHÔNG gửi gì ra internet.

## Yêu cầu chi tiết
1. **Đầu vào (đọc field `generated_utc` nhúng trong file — KHÔNG dùng file mtime):**
   - `mcp/context_snapshot_state.json` (writer `XAUUSD-LiveStateWriter`, mỗi 5 phút)
   - `mcp/recent_swings_state.json` (cùng writer, 5 phút)
   - `mcp/watch_levels_state.json` (writer `XAUUSD-StructuralLevelWatch`, mỗi 2 phút)
   - ĐỌC `live_state_writer.build_dashboard_html()` để lấy ĐÚNG tên field thời gian + logic/ngưỡng staleness mà bảng infra dashboard đang dùng, rồi TÁI DÙNG (DRY — đừng tạo nguồn-sự-thật thứ 2 cho ngưỡng). Nếu dashboard đã có hằng số ngưỡng, import/parse lại chứ đừng hard-code số khác.
2. **Ngưỡng staleness:** mỗi thành phần: `now_utc - generated_utc > nhịp + grace`. Gợi ý ≈ context/swing >15 phút, watch_levels >8 phút — NHƯNG ưu tiên khớp ngưỡng dashboard đang dùng.
3. **Cảnh báo LOCAL — bắt buộc HIỂN THỊ THẬT khi chạy qua Task Scheduler:** đây là cái bẫy chính. Popup/GUI từ 1 process do Task Scheduler khởi (nền, có thể session-0) THƯỜNG KHÔNG render trên desktop tương tác. PHẢI test thật đến khi hiện. Cơ chế chấp nhận (chọn cái hiện được từ Task-Scheduler-run): Windows toast (BurntToast/PowerShell hoặc `win10toast`), `msg * "<text>"`, cửa sổ Tk always-on-top, hoặc `MessageBoxW` cờ `MB_SETFOREGROUND|MB_TOPMOST|MB_SYSTEMMODAL`. Kèm beep (`winsound.MessageBeep`). Nội dung: thành phần nào cũ, `generated_utc` cuối, trễ bao nhiêu phút, "kiểm tra máy/MT5/Task Scheduler".
4. **Idempotency / chống spam (make-illegal-states-unrepresentable):** KHÔNG pop lại cùng 1 cảnh báo mỗi lần chạy. Giữ `mcp/writer_health_watcher_state.json` (atomic write, single-writer = script này) ghi outage hiện tại (thành phần nào, từ khi nào, last_notified). Chỉ báo lại khi outage MỚI hoặc quá cooldown (VD 60 phút) cho outage đang diễn ra. Khi mọi thứ tươi lại → clear outage + có thể 1 toast "recovered" one-shot.
5. **Fail-safe default:** nếu KHÔNG đọc/parse được 1 state file (thiếu/hỏng/lỗi) → coi thành phần đó STALE → cảnh báo (đừng nuốt lỗi). try/except RIÊNG từng thành phần; 1 file hỏng không chặn kiểm tra file khác. Ghi lỗi `mcp/writer_health_watcher_errors.log` (mirror pattern error-log của các writer khác).
6. **No-console:** phải chạy đúng dưới `pythonw.exe` (không console) y như các writer khác — áp cùng guard `sys.stdout is not None` (rủi ro #9). Verify 1 lần chạy true no-console.
7. **Task Scheduler:** đăng ký `XAUUSD-WriterHealthWatch` mirror cấu hình `XAUUSD-LiveStateWriter` (Interactive only, `pythonw.exe`, working dir = gốc dự án), nhịp mỗi 5 phút. Xác nhận Ready/Enabled, đúng path/argument.

## VERIFY (báo BẰNG CHỨNG, không chỉ khẳng định)
- (a) Chạy tay khi mọi thứ tươi → KHÔNG cảnh báo, thoát sạch, ghi/atomic-update state file (không sót `.tmp`).
- (b) Giả lập stale bằng cách lùi `generated_utc` 1 file (trên COPY hoặc tạm) → cảnh báo nêu ĐÚNG tên thành phần cũ; thành phần khác KHÔNG bị flag nhầm. Khôi phục.
- (c) **QUAN TRỌNG NHẤT:** tạo điều kiện stale rồi chạy `schtasks /Run /tn XAUUSD-WriterHealthWatch` (Task-Scheduler-launched, pythonw, no console) và xác nhận cảnh báo THẬT SỰ HIỆN trên desktop tương tác + beep. Nếu không render (session-0) → đổi cơ chế đến khi hiện. Cảnh báo không hiện = vô dụng.
- (d) Chống spam: chạy 2 lần trong cùng outage giả → lần 2 KHÔNG pop lại (trong cooldown). Qua cooldown / outage mới → có.
- (e) Recovery: khôi phục tươi → lần chạy sau clear outage state (+ toast "recovered" nếu làm).
- (f) Chứng minh read-only: hash nội dung/bytes 3 state file trước/sau khi watcher chạy — KHÔNG đổi.
- (g) Chạy pythonw no-console OK (guard rủi ro #9).

## KHÔNG được đụng
- KHÔNG sửa hành vi `alert_watcher.py` / `live_state_writer.py` / `context_snapshot.py` / `get_recent_swings.py` (được ĐỌC để tái dùng ngưỡng).
- KHÔNG thêm bất kỳ lời gọi mạng/HTTP ra ngoài (nguyên tắc "không gì rời máy").

Báo lại: tóm tắt ngắn + bằng chứng từng mục verify (a)–(g), đặc biệt (c).
