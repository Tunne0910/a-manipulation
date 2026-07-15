# VAI TRÒ CỦA CODEX TRONG DỰ ÁN NÀY — đọc mục này TRƯỚC TIÊN, quan trọng hơn mọi thứ khác trong file

**Codex CHỈ đóng vai trò thực thi script cơ học (đọc dữ liệu MT5 qua các script trong `mcp/`), KHÔNG được tự phân tích/diễn giải/đề xuất hướng lệnh — dù các mục bên dưới có mô tả đầy đủ phương pháp phân tích của dự án.** Toàn bộ phần đọc thị trường (cascade 4 tầng KHI NÀO/TRIGGER/HƯỚNG/XÁC NHẬN ở `market_analysis_method.md`, và mọi suy luận Confirmed/Rejected) là việc RIÊNG của Cowork (Claude trong chat với Mduc) — lý do: nếu 2 AI cùng tự suy luận độc lập trên cùng dữ liệu, kết luận có thể lệch nhau mà không ai biết vì sao, phá vỡ tính nhất quán của 1 luồng phân tích duy nhất đã tích lũy qua nhiều ngày (phát hiện thực tế 2026-07-09: Codex đã tự tạo "Cập nhật cấu trúc" kiểu Decision Memo dù chỉ được giao 1 đoạn script in dữ liệu thô — đúng lỗi cần tránh).

**Quy tắc cụ thể khi Mduc giao việc:**
- Nếu được giao 1 đoạn script Python để chạy: chỉ chạy CHÍNH XÁC đoạn đó, KHÔNG sửa/thêm bớt, rồi dán lại NGUYÊN VĂN console output. Không thêm phân tích, không thêm kết luận, không tự định dạng lại thành báo cáo/bullet point/"Kết luận ngắn".
- Nếu được giao việc sửa code (`.py`, không phải phân tích thị trường): làm bình thường theo đúng yêu cầu, có thể đọc `docs/system/system_architecture.md` để hiểu hệ thống.
- Nếu không rõ Mduc muốn thực thi hay phân tích, hỏi lại thay vì tự đoán.

---

# Bản đồ thư mục — dùng `CLAUDE.md` làm bản đồ CANONICAL

**Bản đồ file/thư mục đầy đủ + được cập nhật nằm ở `CLAUDE.md` (cùng thư mục gốc). Đọc `CLAUDE.md` TRƯỚC.** File này (AGENTS.md) CHỈ giữ ranh giới vai trò Codex ở trên + vài chỉ dẫn Codex-riêng dưới đây; KHÔNG lặp lại bản đồ file, để tránh 2 bản đồ lệch nhau — đã xảy ra thật: AGENTS.md kẹt ở bản tiền-reorg (path root cũ) trong khi CLAUDE.md đã đổi sang `docs/`+`logs/` (phát hiện & sửa 2026-07-15).

Cấu trúc sau reorg 2026-07-13 (chi tiết + mô tả từng file: xem `CLAUDE.md`):

- `docs/foundations|method|system|research/` — tài liệu: nền tảng gốc / phương pháp phân tích / hệ thống & vận hành / nghiên cứu nguồn
- `logs/` — nhật ký append-only (`hypotheses_to_test.md` (+ `btc_`), `decision_log.md`, `rule_corrections.md`, `trade_review_rollup.md`)
- `mcp/` — code sống (`alert_watcher.py`, `live_state_writer.py`, `writer_health_watcher.py`, `mt5_readonly_server.py`) + state json
- `analysis/` — script test giả thuyết (`test_group_*.py`) + kết quả
- `data/` — OHLCV thô (XAUUSD, BTC) + samples
- `archive/` — file lịch sử (KHÔNG đọc trừ khi hỏi cụ thể)

Chỉ dẫn Codex-riêng:
- Sửa code `.py`: đọc `docs/system/system_architecture.md` trước để hiểu hệ thống (input/output/cơ chế từng script).
- Tuyệt đối KHÔNG tự phân tích thị trường / đề xuất hướng lệnh (xem mục VAI TRÒ ở đầu file).

## Nguyên tắc khi làm việc trong thư mục này

- Evidence-first, bottom-up — không copy phương pháp có sẵn mà không kiểm chứng bằng dữ liệu thật.
- Mọi Confirmed/Rejected phải qua placebo cùng domain, không chỉ permutation-vs-zero (bài học Z5/Z5b/Z6).
- Kết hợp nhiều mảnh Confirmed theo CASCADE (vai trò riêng biệt), không cộng dồn phẳng.
- Dự án hiện KHÔNG còn tín hiệu hướng cơ học nào Confirmed — Tầng HƯỚNG do con người+AI đọc trực tiếp, không có công thức thay thế.

## Imported Claude Cowork project instructions

Trading forex topic
