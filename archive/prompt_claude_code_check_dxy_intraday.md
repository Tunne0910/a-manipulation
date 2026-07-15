# Prompt cho Claude Code — kiểm tra khả năng lấy dữ liệu DXY/USD-index intraday

**Cập nhật ưu tiên (2026-07-05):** việc này TỪNG được xếp "dự phòng, không khẩn cấp" khi còn buffer-entry/London Fix/COT đang chờ xử lý. Nay cả 3 đã đóng (buffer-entry Reject, London Fix Reject, COT Reject 2026-07-05) — đây là ứng viên MỞ duy nhất còn lại trong domain map A-M (`phase5_method_filter.md` mục 9) chưa được giải quyết dứt điểm (chỉ mới biết dữ liệu D1 không đủ, chưa biết dữ liệu intraday có lấy được không). Đề nghị làm NGAY, không còn là việc "khi rảnh".

**Bối cảnh gốc:** B1 (Confirmed) đã trả lời "tương quan Gold-DXY có ổn định không" (không, có lúc đổi dấu) ở khung NGÀY — nhưng CHƯA trả lời câu hỏi khác: ở khung GIỜ/PHÚT, DXY hoặc real yield có DẪN TRƯỚC gold vài giờ không (lead-lag, khác hẳn correlation tĩnh).

**Lý do:** Nếu cả buffer-entry (B1) và fade-whipsaw (A2, đã Reject) đều không cho kết quả, bước tiếp theo trong `plan_2026-07-05_next_steps.md` là pivot sang domain mới — ứng viên đầu tiên là **quan hệ dẫn-trễ (lead-lag) giữa DXY/lợi suất thực (real yield) và gold ở khung thời gian NGẮN** (không phải tương quan tĩnh — B1 macro đã Confirmed tương quan Gold-DXY KHÔNG ổn định/có lúc đổi dấu ở khung ngày, nhưng chưa test ở khung phút/giờ liệu 1 bên có dẫn trước bên kia hay không). Cowork đã kiểm tra dữ liệu hiện có (`data/dxym_d1.csv`, `dtwexbgs.csv`, `dfii10.csv`) — **tất cả đều chỉ ở tần suất NGÀY (D1)**, không đủ để test lead-lag ở khung giờ/phút cần cho 1 EA giao dịch tần suất cao.

**Việc cần làm (chỉ khi rảnh, không khẩn cấp):**

1. Kiểm tra tài khoản MT5 hiện tại (Exness demo) có symbol nào đại diện cho US Dollar Index không (thử tìm kiếm "DXY", "USDX", "DOLLAR", "USDIDX" trong danh sách symbol khả dụng — `mt5.symbols_get()` hoặc tương đương). Nếu không có sẵn trong Market Watch, thử `mt5.symbol_select()` để bật hiển thị rồi tìm lại.

2. Nếu tìm được 1 symbol phù hợp: kiểm tra xem có lấy được dữ liệu M5 (hoặc M1) lịch sử cho symbol đó qua `mt5.copy_rates_from()`/`copy_rates_range()` hay không, và phủ được bao xa (tương tự cách đã lấy `xauusd_m5.csv` — muốn có ít nhất khớp đúng khung thời gian với `xauusd_m5.csv` hiện có: 2025-02-03 → 2026-07-02, càng dài càng tốt).

3. Nếu lấy được: xuất ra `data/dxy_m5.csv` (cùng format cột với `xauusd_m5.csv`: time, open, high, low, close, tick_volume, spread, real_volume) và báo lại đã lấy được bao nhiêu bar, khoảng thời gian nào.

4. Nếu KHÔNG có symbol DXY/USD-index nào trên broker này: báo lại rõ ràng "không khả thi qua MT5 broker hiện tại" — Cowork sẽ tìm nguồn khác (ví dụ dữ liệu forex pairs riêng lẻ EURUSD/GBPUSD/USDJPY... để tự tính 1 proxy USD-index tổng hợp, nếu cần).

**Không cần làm gì thêm ngoài bước lấy dữ liệu này** — KHÔNG chạy backtest, KHÔNG test hypothesis nào ở bước này. Đây chỉ là bước chuẩn bị hạ tầng dữ liệu, chờ Cowork thiết kế hypothesis cụ thể sau khi biết dữ liệu có sẵn hay không.
