# Prompt cho Claude Code — Đặt lệnh chờ demo thật để đo slippage literal quanh CPI 2026-07-14

## Bối cảnh

Đã verify slippage gián tiếp qua tick data (spread giãn 2,5-3 lần, biến động lớn trong ~2 phút đầu sau tin) — nhưng CHƯA đo được literal "giá đặt lệnh chờ vs giá khớp thật", vì không có sự kiện nào đang diễn ra lúc làm việc đó. Bạn (Mduc) đã confirm muốn làm bước tiếp theo: đặt 1 lệnh demo thật, chờ đúng lúc tin ra, đo trực tiếp.

**Đã xác nhận (KHÔNG đoán, tra trực tiếp nguồn chính thức):**
- **CPI tháng 6/2026: công bố 2026-07-14, 08:30 ET** (Nguồn: bls.gov/schedule/news_release/cpi.htm) — **đây là sự kiện GẦN NHẤT, chỉ còn ~11 ngày kể từ 2026-07-03**, ưu tiên setup cho mốc này trước.
- NFP tháng 7/2026: công bố 2026-08-07, 08:30 ET (Nguồn: bls.gov/schedule/news_release/empsit.htm).
- FOMC: họp 2026-07-28/29, tuyên bố chính sách 14:00 ET ngày 2026-07-29 (Nguồn: federalreserve.gov/monetarypolicy/fomccalendars.htm).

## Việc cần làm (cho mốc CPI 2026-07-14 08:30 ET = 12:30 UTC)

1. **Trước giờ công bố ít nhất 5-10 phút (ví dụ 2026-07-14 12:20 UTC)**, trên tài khoản DEMO (không phải real — chỉ để đo, không rủi ro vốn thật):
   - Ghi lại range tham chiếu = high/low của nến gần nhất (M1 hoặc M5, tùy bạn thấy hợp lý) NGAY TRƯỚC giờ công bố.
   - Đặt 2 lệnh chờ (bracket): 1 buy-stop ngay trên high tham chiếu, 1 sell-stop ngay dưới low tham chiếu, khối lượng TỐI THIỂU cho phép của symbol XAUUSDm. Ghi lại chính xác giá đặt của cả 2.

2. **Sau khi tin ra và có lệnh khớp (hoặc cả 2 KHÔNG khớp, hoặc cả 2 cùng khớp do biến động 2 chiều):**
   - Đọc trực tiếp `mt5.history_deals_get()` hoặc `mt5.history_orders_get()` quanh khung giờ đó — lấy giá khớp THẬT (`price` field của deal), so với giá đặt lệnh chờ ban đầu đã ghi ở bước 1. Chênh lệch này chính là slippage thật (đơn vị $).
   - Hủy lệnh chờ còn lại (nếu 1 bên đã khớp) — không cần giữ vị thế lâu, mục đích chỉ đo entry, có thể đóng lệnh ngay sau khi có dữ liệu khớp.
   - Ghi lại thời điểm khớp (millisecond) so với giờ công bố chính thức — dùng đúng cách đo timestamp đã dùng ở báo cáo trước (`time_msc`), và **kiểm tra kỹ lại phép tính chênh lệch thời gian trước khi báo cáo** (lần trước có 1 lỗi tính sai đơn vị giây/mili-giây trong bước tổng hợp — xem `hypotheses_to_test.md` mục I4 nếu muốn biết chi tiết lỗi cũ để tránh lặp lại).

3. **Nếu vì lý do nào đó không kịp/không thực hiện được đúng lúc** (ví dụ không có ai theo dõi đúng giờ 12:30 UTC ngày 14/7): báo lại ngay, không tự bịa số liệu — có thể đặt lại reminder cho lần công bố tiếp theo (NFP 2026-08-07 hoặc FOMC 2026-07-29).

## Định dạng trả về

Bảng: giá đặt lệnh chờ (buy-stop, sell-stop), giá khớp thật (nếu có), chênh lệch $ (slippage thật), thời gian khớp so với giờ công bố. Nếu không lệnh nào khớp (biến động không đủ chạm 1 trong 2 mức), báo rõ điều đó — cũng là thông tin hữu ích (nghĩa là range tham chiếu đặt hơi rộng).
