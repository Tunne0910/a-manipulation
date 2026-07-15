# EA "LondonFixStraddle" — verify domain mới London Gold Fix (Nhóm J, 2026-07-05)

**Trạng thái: Proposed — kết luận Reject cho straddle-breakout tại PM fix.** Đúng lộ trình verify tick thật/EA thật đã áp dụng cho I3 (NewsStraddleBreakout): bar-level Python cho p=0,0000-0,0074 (rất mạnh) nhưng **backtest thật (Model=0) cho p=0,107-0,365, KHÔNG có config nào có ý nghĩa thống kê**. Cùng cơ chế gốc với I3 đã xác nhận qua matched-vs-extra. EA chưa gắn demo/live.

**Phát hiện phụ quan trọng trong lúc làm việc này:** tìm ra 1 bug thật (`trade.PositionClose()` thất bại im lặng lúc ~21:00 UTC hàng ngày) ảnh hưởng ĐÁNG KỂ tới domain J (do tần suất sự kiện cao, hàng ngày) — đã sửa, xem mục 2.

---

## 1. Xác minh múi giờ/DST

15:00 Europe/London → UTC: mùa đông (GMT) = 15:00 UTC, mùa hè (BST) = 14:00 UTC — xác nhận qua `zoneinfo` cho các mốc chuyển giờ cụ thể 2026 (29/3 chuyển BST, 25/10 chuyển về GMT). Cowork's TEST 1 (range/ATR quanh bar này, p=1,5e-230 cho PM fix K=1) là bằng chứng gián tiếp mạnh xác nhận quy đổi đúng bar — sai múi giờ sẽ không cho tín hiệu biến động rõ như vậy.

## 2. Bug fail-safe phát hiện trong lúc backtest — đã sửa

Chạy K=1,N=1 2 lần với CÙNG config cho kết quả **giống hệt tuyệt đối** (xác nhận Model=0 deterministic) nhưng K=1,N=1 và K=1,N=6 (cùng K=1) lại cho `both_filled_voided` khác nhau bất thường (0 vs 203). Điều tra log thô: **335/337 lần đóng lệnh thất bại xảy ra ĐÚNG lúc 21:00:00 UTC** (khoảng bảo trì MT5 hàng ngày) — code cũ không kiểm tra kết quả `trade.PositionClose()`, cứ coi là thành công, để lại vị thế orphaned bị "dọn chung" với lệnh MỚI ở sự kiện tiếp theo, nhầm thành "cả 2 bên cùng khớp". Đã sửa cả `LondonFixStraddle.mq5` và `NewsStraddleBreakout.mq5` (kiểm tra `CountPositionsForMagic()==0` trước khi chuyển state, giữ nguyên state để tự thử lại bar sau nếu thất bại). Chi tiết: `rule_corrections.md` [2026-07-05].

**Ảnh hưởng cụ thể của bug (K=1,N=6, config bị ảnh hưởng nặng nhất):** cả `both_filled_voided` (203→0) lẫn Total Net Profit ($154,74→$738,60, gần gấp 5 lần) đều thay đổi lớn. NewsStraddleBreakout bị ảnh hưởng RẤT NHẸ (tần suất sự kiện thấp hơn nhiều — xem `rule_corrections.md`).

## 3. Code

`analysis/ea_source/LondonFixStraddle.mq5` (kiến trúc copy từ `NewsStraddleBreakout.mq5` đã kiểm chứng, đơn giản hóa cho 1 loại sự kiện PMFIX). Compile 0 lỗi/0 cảnh báo. Sự kiện sinh bởi `analysis/gen_london_fix_events.py` (2440 bar PM fix, 2017-2026, business day — CHƯA loại ngày lễ ngân hàng Anh, rủi ro nhỏ đã biết pha loãng chứ không tạo tín hiệu giả).

## 4. Kết quả backtest — 4 cấu hình đã pre-register (Model=0, toàn bộ 2017-2026, ĐÃ SỬA BUG)

| Cấu hình | n lệnh | Tổng PnL | PnL TB/lệnh | p THẬT (MQL5) | p bar-level (Cowork, pilot) |
|---|---|---|---|---|---|
| K=1,N=1 | 1.960 | $169,34 | $+0,086 | **0,365** | 0,0008 |
| K=2,N=3 | 2.120 | $379,61 | $+0,179 | **0,235** | 0,0000 |
| K=1,N=6 | 1.966 | $788,12 | $+0,401 | **0,107** | 0,0001 |
| K=2,N=10 | 2.127 | $697,94 | $+0,328 | **0,207** | 0,0074 |

**KHÔNG có cấu hình nào đạt ý nghĩa thống kê thật** (p>0,05 ở cả 4), dù bar-level Python báo TẤT CẢ 4 cấu hình đều rất mạnh (p≤0,0074). Đây là mức thổi phồng rất lớn, đặc biệt K=2,N=3 (p=0,0000 → 0,235).

## 5. Verify tick thật — xác nhận ĐÚNG CÙNG CƠ CHẾ đã tìm ra ở I3

Dùng cấu hình tốt nhất (K=1,N=6), ghép 1.966 lệnh thật (Comment field `"PMFIX BUYSTOP/SELLSTOP"` trong Orders/Deals, giống phương pháp đã kiểm chứng ở NewsStraddleBreakout) với phân loại bar-level Python trên toàn bộ 2.440 sự kiện PM fix:

| Nhóm | n | PnL thật TB/lệnh | PnL Python bar-level TB/lệnh |
|---|---|---|---|
| KHỚP (cả 2 phương pháp đều "filled") | 1.740 | $+1,233 | $+1,351 |
| **THÊM (bar-level nói "cả 2 mức cùng chạm 1 bar" → hủy)** | **182** | **$−6,693** | (Python cho $0, không tính) |
| Khác (expired/edge case) | 44 | $−3,148 | — |

**Nhất quán tuyệt đối với phát hiện ở NewsStraddleBreakout:** nhóm "cả 2 mức cùng chạm trong 1 bar" (195/2.440 = 8,0% — đúng như Cowork đã ước tính sơ bộ 8,2%) khi MQL5 thật phân giải được thứ tự và VẪN vào lệnh, cho PnL **ÂM MẠNH** ($−6,69/lệnh) — đây chính là nguyên nhân bar-level Python thổi phồng edge, vì bar-level loại bỏ ĐÚNG nhóm sự kiện có PnL âm này ra khỏi mẫu.

> **Cập nhật 2026-07-05:** phát hiện mục 5 này ban đầu chỉ verify qua Model=0 vs bar-level Python (thiếu lớp tick lịch sử thật độc lập như đã làm cho I3). Đã đóng khoảng trống này ở `phase6_london_fix_realtick_gap_closure.md` — verify 8/182 sự kiện "both_touched" (giới hạn bởi độ sâu tick thật) bằng tick lịch sử thật: **8/8 lệnh khớp đúng dấu thắng/thua với Model=0**, trung bình PnL tick thật cho đúng 8 sự kiện này là −$3,05/lệnh (âm, không đảo ngược kết luận — khác con số −$6,69 vì đó là trung bình toàn mẫu 182, không phải cùng tập con). Kết luận Reject giữ nguyên.

## 6. Spread — cùng giới hạn đã biết

Trường `spread` trong `data/xauusd_h1.csv` tại 2.409 bar PM fix (mean=212,1) gần như giống hệt 5.000 bar ngẫu nhiên (mean=214,5) — xác nhận lại giới hạn đã biết: trường này không phản ánh giãn nở spread thật quanh giờ fix. Không đo thêm bằng tick thật cho domain này (đã có kết luận Reject rõ ràng từ mục 4-5, chi phí giao dịch không phải là nút thắt quyết định).

## 7. Kết luận

**Reject straddle-breakout tại PM fix London** (cả 4 cấu hình K/N đã pre-register). Cơ chế I2 (biến động mở rộng quanh giờ fix) **vẫn Confirmed rất mạnh** ở tầng hệ thống (p=1,5e-230 theo Cowork) — chỉ riêng cách khai thác bằng bracket order thẳng tại range là chưa đủ, đúng bản chất "domain có thật, pattern khai thác cụ thể chưa tìm ra" (market-truth domain-2). Không nên tiếp tục thử thêm biến thể K/N khác trên đúng thiết kế bracket-tại-range này — nếu muốn tiếp tục domain J, hướng khả dĩ (chưa làm, đề xuất cho Cowork cân nhắc) là thử buffer-entry (đã hiệu quả một phần, dù chưa đủ, cho NewsStraddleBreakout) áp dụng cho London Fix.

## Ràng buộc

**EA vẫn CHƯA gắn demo/live.** Không chạm $200 thật.

## File liên quan

- `analysis/ea_source/LondonFixStraddle.mq5`, `analysis/gen_london_fix_events.py`, `data/london_fix_events.csv`
- `analysis/london_fix_K{1_N1,2_N3,1_N6,2_N10}_fixed.htm`
- `analysis/match_real_vs_python_london_fix.py`, `analysis/match_real_vs_python_london_fix_merged.csv`
- `rule_corrections.md` [2026-07-05] (bug PositionClose fail-safe)
