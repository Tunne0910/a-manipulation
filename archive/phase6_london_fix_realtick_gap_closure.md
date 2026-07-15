# Đóng khoảng trống bằng chứng — verify nhóm "cả 2 mức cùng chạm" (London Fix) bằng tick thật

**Trạng thái: Proposed.** Đóng khoảng trống đã nêu: nhóm "cả 2 mức cùng chạm 1 bar" trong `phase6_london_fix_backtest_report.md` mục 5 chỉ mới verify qua Model=0 vs bar-level Python — **chưa có lớp tick lịch sử thật độc lập như đã làm cho I3**. Việc này bổ sung đúng lớp đó.

---

## 1. Mẫu verify được

182 sự kiện "both_touched" (bar-level Python đánh dấu) trong toàn bộ 2017-2026, nhưng lịch sử tick thật của broker chỉ phủ từ **2026-01-01** (giới hạn cứng đã xác nhận trước) → **chỉ 8/182 sự kiện (4,4%) nằm trong khoảng verify được được**. Đây là mẫu nhỏ, đã báo trước trong yêu cầu ("lấy được bao nhiêu thì verify bấy nhiêu, báo cáo rõ n").

## 2. Kết quả — so từng lệnh (không chỉ trung bình gộp)

| Ngày sự kiện | Hướng | Slippage entry | PnL Model=0 | PnL tick THẬT | Cùng dấu? |
|---|---|---|---|---|---|
| 2026-01-06 | Buy | +$0,036 | +$8,07 | **+$3,71** | ✓ |
| 2026-01-16 | Buy | +$0,006 | −$28,60 | **−$30,38** | ✓ |
| 2026-01-28 | Buy | +$0,010 | +$159,45 | **+$93,37** | ✓ |
| 2026-02-20 | Buy | +$0,313 | −$39,47 | **−$40,45** | ✓ |
| 2026-02-26 | Sell | +$0,040 | −$38,42 | **−$44,07** | ✓ |
| 2026-04-20 | Buy | +$0,165 | −$12,32 | **−$9,90** | ✓ |
| 2026-05-04 | Sell | +$0,061 | +$37,79 | **+$40,48** | ✓ |
| 2026-05-20 | Sell | +$0,038 | −$39,65 | **−$37,19** | ✓ |

**8/8 lệnh khớp DẤU (thắng/thua) giữa Model=0 và tick thật — win rate giống hệt nhau (3/8 = 37,5% cả 2 phương pháp).** Không có lệnh nào mà Model=0 nói thắng còn tick thật nói thua (hoặc ngược lại). Slippage entry đo trực tiếp: luôn dương (bất lợi hoặc bằng 0), nhất quán với mọi lần đo slippage trước đó trong dự án.

## 3. Điểm cần nêu rõ — KHÔNG so trực tiếp với con số "-$6,69" của toàn mẫu 182

Con số $−6,69/lệnh trong báo cáo gốc là **trung bình của TOÀN BỘ 182 sự kiện** (2017-2026). 8 sự kiện verify được ở đây chỉ là 1 tập con nhỏ (đầu năm 2026), **không đại diện thống kê cho toàn bộ 182** — so sánh đúng đắn phải là: Model=0 TRÊN ĐÚNG 8 SỰ KIỆN NÀY cho trung bình **+$5,86/lệnh** (KHÁC với -$6,69 của toàn mẫu — do hiệu ứng chọn mẫu nhỏ/regime, đã thấy hiện tượng tương tự ở các lần verify tick thật trước trong dự án: cửa sổ 2026 gần đây có xu hướng "đẹp hơn" mẫu dài hạn). Trung bình tick thật cho ĐÚNG 8 sự kiện này: **−$3,05/lệnh**.

**So sánh đúng (apples-to-apples, cùng 8 sự kiện):** Model=0 (+$5,86) vs tick thật (−$3,05) — tick thật cho kết quả **XẤU HƠN** Model=0 cho mẫu nhỏ này, không phải tốt hơn. Nguyên nhân: 2 lệnh thắng (06/01, 28/01) có PnL tick thật THẤP HƠN ĐÁNG KỂ so với Model=0 giả định ($3,71 vs $8,07; $93,37 vs $159,45), trong khi các lệnh thua có độ lớn gần tương đương giữa 2 phương pháp.

## 4. Kết luận

Áp dụng đúng tiêu chí đã đặt trước trong prompt: **tick thật cho kết quả CÙNG HƯỚNG ÂM** (trung bình -$3,05/lệnh cho mẫu này, không phải dương) — dù khác con số tuyệt đối -$6,69 (do khác mẫu, đã giải thích ở mục 3), **KHÔNG rơi vào trường hợp "dương hẳn" cần xem lại toàn bộ**. Ngược lại, tick thật cho thấy Model=0 có xu hướng **LẠC QUAN HƠN thực tế** ở đúng nhóm sự kiện mơ hồ này (đặc biệt phần lệnh thắng bị Model=0 phóng đại) — nếu có sai lệch, sai lệch đó làm cho Reject càng có cơ sở hơn, không phải ít hơn.

**Bằng chứng mạnh nhất củng cố độ tin cậy của Model=0 cho domain J:** 8/8 lệnh khớp đúng hướng thắng/thua — Model=0 không hề gán ngẫu nhiên/sai hướng cho nhóm sự kiện "thứ tự chạm mơ hồ nhất" này, dù sai số nội suy tick lý thuyết có thể lên tới ~1 phút.

**Giữ nguyên kết luận Reject của `phase6_london_fix_backtest_report.md`** — không cần xem lại bằng dữ liệu tick thật đầy đủ hơn. Khoảng trống bằng chứng đã nêu coi như đã đóng, trong giới hạn mẫu tick thật hiện có (n=8, giới hạn cứng bởi độ sâu lịch sử tick của broker, không phải do chọn mẫu tùy tiện).

## Ràng buộc

**Vẫn CHƯA gắn demo/live** — đúng yêu cầu, đây vẫn là bước xác minh phương pháp.

## File liên quan

- `analysis/realtick_reconstruction_london_fix.py`, `analysis/realtick_london_fix_both_touched_results.csv`
