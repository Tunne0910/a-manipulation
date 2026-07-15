# Prompt cho Claude Code — Kéo M1 lịch sử dài hơn để test volume/dollar/imbalance-bar đúng cách

Bối cảnh: dự án đã thử wick_ratio_down (continuation signal, quintile 80%) trên clock-bar (M1 tới D1) và volume-bar (Nhóm T2). Volume-bar cho kết quả không kết luận được vì M1 hiện tại (`data/xauusd_m1.csv`) chỉ có ~3,4 tháng (2026-03-20 → 2026-07-02) — một giai đoạn biến động cực đoan trong lịch sử dự án, không đủ để làm split-half hay kiểm tra qua nhiều regime.

Việc cần làm:

1. Kéo lại M1 XAUUSD (Exness, hoặc symbol tương đương broker đang dùng) với lịch sử DÀI NHẤT mà MT5/server cho phép — không giới hạn ở vài tháng gần nhất. Nếu server giới hạn (ví dụ MT5 mặc định chỉ giữ khoảng 1-2 năm M1 cho tài khoản demo), báo cáo rõ giới hạn thật là bao nhiêu (không giả định).
2. Lưu file mới `xauusd_m1_full.csv` (giữ nguyên `xauusd_m1.csv` cũ, không ghi đè) với cùng format cột (time, open, high, low, close, tick_volume) như file M1 hiện tại.
3. KHÔNG chạy test tín hiệu nào ở bước này — chỉ kéo dữ liệu và báo cáo: khoảng thời gian thực tế lấy được, số bar, có bao nhiêu "regime" biến động rõ rệt khác nhau trong khoảng đó (ước lượng nhanh bằng ATR D1 resample, không cần phân tích sâu).

Sau khi có dữ liệu, Cowork sẽ tự làm tiếp: dựng lại volume-bar/dollar-bar (Lopez de Prado) trên toàn bộ lịch sử mới, áp lại đúng phương pháp wick_ratio_down (S1) + decluster (U1) + placebo domain/pattern/constraint (bài học Nhóm Y — bắt buộc so sánh với long/short ngẫu nhiên trước khi tin bất kỳ con số đẹp nào), và kiểm tra split-half qua ít nhất 2 giai đoạn biến động khác nhau trước khi kết luận Confirm/Reject.
