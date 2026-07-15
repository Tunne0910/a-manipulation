# Prompt cho Claude Code — So sánh "254 lệnh thêm" vs "lệnh khớp cả 2 phương pháp" + mở rộng mẫu tick thật

## Bối cảnh

Đã verify độc lập `phase6_news_straddle_slippage_investigation.md` — Việc 2 (spread sensitivity) khớp chính xác 100% khi Cowork tự chạy lại độc lập ($2.076,83/$1.918,43/$1.865,63 ở $0,24/$0,60/$0,72, permutation p=0,00000 cả 3 mức). Đáng tin cậy.

**1 điều chỉnh nhỏ về Việc 1c:** kết luận "$6,99 vs $4,57/lệnh, cùng dấu cùng bậc → làm yếu đi giả thuyết Model=0 sai" hơi lạc quan so với cỡ mẫu — **n=38 lệnh là quá nhỏ để phân biệt được giữa edge $8-9/lệnh (Python) và edge suy yếu còn ~$1/lệnh (694 lệnh thật)**. Không phản đối kết luận tổng thể (vẫn "chưa xác định được"), chỉ đề nghị coi phát hiện này là "chưa đủ dữ liệu để nói gì", không phải "bằng chứng làm yếu giả thuyết" — tránh đánh giá quá cao độ tin cậy của 1 mẫu 38 lệnh.

**Đồng ý với đề xuất hướng tiếp theo #1 của báo cáo** — đây là hướng có khả năng giải thích cao nhất trong 3 đề xuất đã nêu.

## Việc cần làm

### Việc A (ưu tiên cao nhất): So PnL "254 lệnh thêm" vs "lệnh khớp cả 2 phương pháp"

- Từ 694 lệnh thật (MQL5, `analysis/news_straddle_model0_full_backtest.htm`) và 440 lệnh Python gốc (`hypotheses_to_test.md` I6/I7) — xác định lệnh nào trong 694 lệnh thật là "khớp" với 1 trong 440 lệnh Python (cùng sự kiện/cùng bar/cùng hướng vào lệnh) và lệnh nào là "thêm" (sự kiện mà Python bar-level phải hủy vì "cả 2 mức đều bị chạm trong bar" nhưng MQL5 thật phân giải được thứ tự nên vào lệnh).
- So sánh PnL/lệnh trung bình giữa 2 nhóm này. Giả thuyết cần kiểm chứng: nhóm "thêm" (sự kiện có 2 mức bị chạm gần nhau — đặc trưng bởi biến động đảo chiều nhanh) có PnL/lệnh THẤP HƠN ĐÁNG KỂ so với nhóm "khớp" — nếu đúng, đây là phần lớn lời giải cho khoảng chênh còn lại.
- **Quan trọng:** cũng phải so sánh PnL/lệnh của riêng nhóm "khớp" (không tính nhóm thêm) với PnL/lệnh trung bình mà Python báo cáo cho đúng các lệnh đó — nếu ngay cả nhóm "khớp" cũng đã thấp hơn nhiều so với Python (không chỉ do nhóm "thêm" kéo xuống), nghĩa là còn 1 nguyên nhân KHÁC đang tác động lên toàn bộ, không chỉ riêng nhóm lệnh mới — cần nêu rõ cả 2 khả năng, không chỉ báo cáo trung bình gộp.

### Việc B: Mở rộng mẫu tick thật (nếu khả thi)

- `analysis/realtick_reconstruction.py` mới chạy 6 tháng (42 sự kiện, n=38 khớp) — quá nhỏ để kết luận gì chắc chắn về Model=0. Kiểm tra xem lịch sử tick thật của broker cho XAUUSDm phủ được xa tới đâu (thử `mt5.copy_ticks_range()` lùi dần về quá khứ, ví dụ thử 1 năm, 2 năm, xem còn tick liên tục không hay bắt đầu thưa/rỗng).
- Nếu phủ được ít nhất 1-2 năm liên tục — chạy lại `realtick_reconstruction.py` cho toàn bộ khoảng đó (không chỉ 6 tháng) để có cỡ mẫu đủ lớn so sánh trực tiếp với Model=0 trên CÙNG khoảng, và có thể chạy permutation test trên mẫu tick thật này luôn (nếu n đủ lớn, ví dụ >100 lệnh).
- Nếu không phủ được xa hơn 6 tháng — báo cáo rõ giới hạn này, không cố mở rộng giả.

## Ràng buộc

- Vẫn CHƯA gắn EA vào demo/live. Không chạm $200 thật.
- Nếu Việc A cho thấy nhóm "khớp" cũng đã suy yếu nhiều (không chỉ do nhóm "thêm") — đây là phát hiện quan trọng, nêu rõ, không giảm nhẹ.

## Định dạng trả về

Bảng so sánh PnL/lệnh: nhóm "thêm" vs nhóm "khớp" vs Python gốc (cho đúng nhóm "khớp"). Kết quả Việc B (độ sâu tick thật, kết quả nếu mở rộng được). Ước tính lại % của khoảng chênh $1.721,78 giải thích được sau khi có thêm phát hiện này.
