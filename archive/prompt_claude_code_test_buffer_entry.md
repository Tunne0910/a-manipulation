# Prompt cho Claude Code — Thử thiết kế entry mới: bracket đặt CÁCH XA range gốc (buffer theo ATR), thay vì đúng tại range

## Bối cảnh — bản chất vấn đề đã xác định rõ (không lặp lại lỗi cũ)

Đã xác nhận (2 lớp độc lập, Model=0 + tick thật): chiến lược "NewsStraddleBreakout" bản gốc (bracket đặt ĐÚNG TẠI high/low bar trước sự kiện) thất bại KHÔNG PHẢI vì cơ chế biến động không có thật (I2 vẫn Confirmed rất mạnh, p<1e-100) — mà vì ~42,5% sự kiện là "đảo chiều nhanh" (cả 2 mức bị chạm trong cùng 1 bar), và khi vào lệnh thật cho nhóm này (không tránh được vì bracket đặt sát giá), nhóm đó lỗ nặng (-$4,49/lệnh thật). Thử lọc hậu kiểm bằng `rel_range` (range bar trước/ATR) — dự báo đúng nhóm rủi ro nhưng KHÔNG cứu được ý nghĩa thống kê khi áp trực tiếp.

**Đây KHÔNG phải lỗi domain, mà là lỗi THIẾT KẾ ENTRY cụ thể** (bracket đặt quá sát giá, bị "đảo chiều nhanh" thọc thủng cả 2 phía). Trước khi kết luận đóng hẳn domain tin tức, Cowork đã tự thử 1 thiết kế entry KHÁC (chưa từng test trong dự án — khác cả I1 "continuation sau shock" đã Rejected, và I3 "bracket sát giá" đã Rejected): **đặt bracket CÁCH XA range gốc 1 khoảng đệm (buffer) theo ATR**, thay vì đúng tại high/low bar trước.

## Kết quả pilot (Cowork tự làm, CHỈ ở mức bar-level OHLC — CHƯA verify qua tick thật/MQL5 thật, nên CHƯA được tin)

| Buffer (×ATR) | % sự kiện "cả 2 chạm" (bar-level) | n lệnh vào | PnL TB/lệnh (bar-level, CHƯA đáng tin) | p |
|---|---|---|---|---|
| 0 (bản gốc) | 42,5% | 425 | $+4,67 | 0,00000 |
| 0,25 | 24,5% | 527 | $+3,37 | 0,00000 |
| **0,5** | **12,6%** | **548** | **$+1,72** | **0,00615** |
| 0,75 | 7,0% | 504 | $+0,42 | 0,290 |
| 1,0 | 4,4% | 456 | $−1,37 | 0,957 |

**Quan trọng:** bảng trên dùng CÙNG phương pháp bar-level đã biết là KHÔNG đáng tin cho chính chiến lược này (đây chính xác là lý do toàn bộ vụ điều tra trước xảy ra — bar-level không mô phỏng đúng thứ tự chạm giá thật). Con số bar-level ở đây CHỈ dùng để SÀNG LỌC xem buffer nào đáng thử tiếp — KHÔNG được dùng làm căn cứ quyết định.

**Điểm đáng chú ý (cấu trúc, không phải con số $):** buffer 0,25-0,5×ATR làm giảm mạnh tỷ lệ "cả 2 chạm" (từ 42,5% xuống 12,6-24,5%) trong khi vẫn giữ được số lệnh hợp lý (527-548) — đây là thay đổi CƠ CHẾ thật (bớt phụ thuộc "đoán đúng thứ tự chạm" vì cần biến động lớn hơn mới chạm được 1 trong 2 mức), không chỉ là chỉnh tham số suông.

## Việc cần làm

1. **Sửa `NewsStraddleBreakout.mq5`**: thêm input `InpEntryBufferATRMult` (thử 0,25 và 0,5, giữ cấu hình K/N/SL như cũ) — bracket đặt tại `rangeHigh + buffer` / `rangeLow - buffer` thay vì đúng `rangeHigh`/`rangeLow`, với `buffer = InpEntryBufferATRMult × ATR(14 tại bar sự kiện)`.
2. **Backtest lại Model=0 toàn bộ 2017-2026** cho cả 2 mức buffer (0,25 và 0,5) — dùng đúng phương pháp đã kiểm chứng ở lần trước (Comment field để ghép Orders/Deals, không suy đoán).
3. **Verify bằng tick thật** cho khoảng 2026-01→2026-07 (đã biết đây là giới hạn cứng của lịch sử tick) — so PnL/lệnh thật với Model=0 trên cùng khoảng, giống hệt cách đã làm trước.
4. Permutation test trên kết quả THẬT (không phải bar-level) cho cả 2 mức buffer.

## Ràng buộc

- Đây là LẦN THỬ CUỐI trên domain tin tức trước khi Cowork/Mduc quyết định đóng hẳn hướng này và tìm domain khác — nếu buffer 0,25 VÀ 0,5 đều KHÔNG cho kết quả thật (không phải bar-level) có ý nghĩa thống kê, dừng lại, không thử thêm biến thể nào nữa trên domain này.
- Vẫn CHƯA gắn demo/live.

## Định dạng trả về

Bảng kết quả THẬT (Model=0 toàn bộ 9,5 năm + tick thật 6 tháng) cho 2 mức buffer, permutation p-value, so sánh trực tiếp với bản gốc (buffer=0, p=0,174) — kết luận rõ: có mức buffer nào phục hồi được ý nghĩa thống kê hay không.
