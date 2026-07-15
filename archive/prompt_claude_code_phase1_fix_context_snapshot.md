Đã đọc báo cáo — output chạy đúng, đối chiếu 4/4 với ví dụ tính tay khớp. Cả 5 điểm bạn nêu đều đã có quyết định, đã sửa trực tiếp vào `phase1_pretrade_decision_framework.md` (mục 3.2, 3.3, 3.4) — đọc lại 2 mục đó trước khi sửa code, đừng chỉ đọc tóm tắt dưới đây.

**Việc cần sửa trong `context_snapshot.py`:**

1. **Bar đang hình thành (điểm b của bạn) — lỗi thật, phải sửa.** "Bar hiện tại" trong toàn bộ đặc tả phải là bar H1 ĐÃ ĐÓNG, không phải bar cuối cùng `copy_rates_from_pos` trả về (bar đó chưa đóng, range/volume chưa đầy đủ, thiên lệch xuống một cách hệ thống). Sửa: bỏ bar cuối cùng ra khỏi mọi phép tính, dùng bar[-2] (bar đóng gần nhất) làm "hiện tại" cho CẢ ATR14/regime (3.2) LẪN volume spike (3.3). Đơn giản nhất: cắt bỏ 1 bar cuối trong mảng rates trước khi tính bất kỳ chỉ số nào.

2. **Số bar kiểm spike — lỗi của tôi ở prompt trước, không phải của bạn.** Đúng phải là 4 bar (lag 0,1,2,3), không phải 3 — E3 gốc test đúng 4 lag này (decay 0,345→0,236→0,202→0,169, 4 số cho 4 lag). Sửa: kiểm tra 4 bar ĐÃ ĐÓNG gần nhất (sau khi đã bỏ bar đang hình thành ở điểm 1), không phải 3.

3. **Cửa sổ mean/std tick_volume — quan trọng nhất, cũng là lỗi của tôi ở prompt trước.** Định nghĩa gốc E3 dùng "toàn mẫu" lịch sử, không phải rolling ngắn. 250 bar (~10 ngày) làm ngưỡng tự thích nghi theo biến động gần đây — phá vỡ đúng ý nghĩa "bất thường so với chuẩn lịch sử" mà E3 đo. Sửa: tính `mean_vol`/`std_vol` MỘT LẦN từ `data/xauusd_h1.csv` (post-CUTOFF `2017-02-27`, đúng file/cutoff toàn dự án dùng xuyên suốt — không phải kéo live), lưu thành 2 hằng số cố định trong code (comment rõ ngày tính, để sau này biết khi nào cần tính lại — không cần tự động hóa việc "cập nhật định kỳ", làm thủ công khi cần là đủ). Việc lấy 250 bar live vẫn giữ nguyên để tính ATR14/regime (3.2) — chỉ riêng mean/std volume là đổi sang tính từ file lịch sử.

4. **Bid làm giá tham chiếu mức tròn (điểm c) — giữ nguyên, không cần sửa.** Đã xác nhận chênh lệch không đáng kể so với ngưỡng $1/$5.

5. **Luôn in dòng volume spike, rút gọn khi không có (điểm d) — giữ nguyên cách bạn đã làm, đúng ý định.**

Sau khi sửa xong, chạy lại 1 lần thật, dán output mới, và nói rõ giá trị `mean_vol`/`std_vol` mới tính được từ file lịch sử là bao nhiêu (để tôi lưu vào tài liệu, tránh phải hỏi lại lần sau).
