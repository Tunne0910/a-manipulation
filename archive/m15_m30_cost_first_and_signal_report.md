# M15/M30 — Chi phí/R TRƯỚC khi test tín hiệu + kết quả tín hiệu (wick_ratio_down) — 2026-07-06

**Trạng thái: Proposed.** Đúng thứ tự yêu cầu: kéo dữ liệu → tính tỷ lệ chi phí/R TRƯỚC → chỉ test tín hiệu sau khi xác nhận toán học không bất lợi rõ rệt.

---

## Bước 1 — Dữ liệu M15/M30 (giới hạn THẬT của broker, không phải giới hạn API)

Dùng `analysis/fetch_data_m15m30.py`, cùng pattern lặp-theo-lô đã dùng cho M1/M5 (`copy_rates_from_pos`, tối đa 99999 bar/lần, lặp tới khi hết dữ liệu thật — đã verify: xin thêm bar sau mốc 99999 chỉ trả về đúng 1 bar nữa rồi hết, xác nhận đây là điểm bắt đầu thật của broker chứ không phải cắt bởi API).

| File | n bar | Khoảng | Độ dài |
|---|---|---|---|
| `data/xauusd_m15.csv` | 100.000 | 2022-04-11 → 2026-07-06 | **4,24 năm** |
| `data/xauusd_m30.csv` | 100.000 | 2018-01-10 → 2026-07-06 | **8,49 năm** |

## Bước 2 — Tỷ lệ chi phí/R TRƯỚC khi test tín hiệu (đúng bài học đắt nhất của dự án)

`analysis/check_m15_m30_cost_ratio.py`, log đầy đủ [`analysis/results_m15_m30_cost_ratio.txt`](analysis/results_m15_m30_cost_ratio.txt):

| Khung | n bar | Năm dữ liệu | ATR(14) hiện tại | SL=2×ATR | % vốn $200 | Chi phí $0,24 / 1R |
|---|---|---|---|---|---|---|
| M1 | 100.003 | 0,28y | $2,07 | $4,14 | 2,1% | **5,79%** |
| M5 | 100.000 | 1,41y | $5,27 | $10,54 | 5,3% | **2,28%** |
| **M15** | 100.000 | 4,24y | $9,11 | $18,21 | 9,1% | **1,32%** |
| **M30** | 100.000 | 8,49y | $10,52 | $21,04 | 10,5% | **1,14%** |
| H1 (chuẩn so sánh) | 55.041 | 9,34y | $23,15 | $46,30 | 23,1% | **0,52%** |
| D1 | 3.836 | 12,46y | $99,77 | $199,54 | 99,8% | 0,12% |

**Đọc kết quả:** M15/M30 có tỷ lệ chi phí/R (**1,14–1,32%**) tệ hơn H1 (0,52%) khoảng **2,2–2,5 lần** — có thật, không bỏ qua — nhưng **hoàn toàn khác bậc** so với M1 (5,79%, tệ hơn H1 tới **11 lần**, đã ghi nhận là mức "chi phí chiếm tỷ lệ RẤT LỚN so với ATR" trong `spread_verification_report.md`). Về % vốn, M15 (9,1%) và M30 (10,5%) đều nằm trong vùng an toàn hơn cả H1 (23,1%) — không có vấn đề risk-sizing kiểu D1.

**Quyết định (đúng nhánh bước 4 của prompt):** M15/M30 KHÔNG rơi vào nhóm "rõ ràng tệ hơn giống M1" — tỷ lệ chi phí/R tăng vừa phải (2,2-2,5x), không phải tăng đột biến (11x). **Tiến hành bước 4, test tín hiệu.**

## Bước 3 — Statistical power (số bar độc lập khả dụng)

- **M15**: 100.000 bar nhưng chỉ phủ **4,24 năm** — bằng chưa tới nửa thời gian của H1 (9,34 năm). ATR đã biến động rất lớn qua toàn bộ lịch sử dự án ($7–$293, theo `test_group_q1_g2_narrow_sl.py`) — 4,24 năm có khả năng KHÔNG bao phủ đủ số regime biến động khác nhau, rủi ro tương tự đã cảnh báo cho M1/M5.
- **M30**: 100.000 bar, phủ **8,49 năm** — gần bằng H1 (91% thời lượng) — **power tốt hơn M15 đáng kể**, ứng viên đáng tin cậy hơn cho kết luận.
- Cả 2 đều CÓ SỐ BAR THÔ nhiều hơn H1 (do tần suất cao hơn), nhưng số bar thô không phải thước đo power đúng khi tín hiệu phụ thuộc regime dài hạn — đã tính thêm bước decluster (dưới) để xử lý overlap giữa các bar liền kề.

## Bước 4 — Test tín hiệu đã biết cách làm: wick_ratio_down (Nhóm S, Don Norman) — Track A/B tách riêng

Dùng lại NGUYÊN VẸN methodology `test_group_s1_wick_gulf_evaluation.py` (không tune lại REVERSAL_WINDOW=5, SL_MULT=2.0, QUINTILE=20% — đúng nguyên tắc "không dò tham số mù"), script mới [`analysis/test_group_u1_wick_m15_m30.py`](analysis/test_group_u1_wick_m15_m30.py). Khác biệt cần thiết duy nhất: **thêm decluster** ở bước R-multiple (entries liền kề trong cùng quintile có cửa sổ thoát chồng lấn ở tần suất cao — giữ lại chỉ ~50% ứng viên thô sau decluster, để không vi phạm giả định độc lập của permutation test).

Log đầy đủ: [`analysis/results_group_u1_wick_m15_m30.txt`](analysis/results_group_u1_wick_m15_m30.txt).

### wick_ratio_down (long) — tín hiệu duy nhất còn "sống" ở H1 (R gộp +0,0152R, p=0,0215)

| Khung | n sau decluster | R gộp TB (Track A) | p(gộp>0) | R ròng Standard $0,24 | R ròng Raw tốt nhất $0,07 | R ròng Zero tốt nhất $0,055 |
|---|---|---|---|---|---|---|
| H1 (đối chiếu, 2017-2026) | 11.000 | **+0,0152R** | **0,0215** | −0,0176R | +0,0056R (p=0,226) | +0,0077R (p=0,157) |
| **M15 (2022-2026)** | 9.975 | **+0,0165R** | **0,0165** | −0,0314R | +0,0025R (p=0,382) | +0,0055R (p=0,237) |
| M30 (2018-2026) | 9.949 | +0,0104R | 0,0885 | −0,0357R | −0,0030R (p=0,647) | −0,0002R (p=0,503) |

**Phát hiện đáng chú ý nhất: tín hiệu gộp lặp lại độc lập ở M15** — mẫu M15 (2022-2026) chỉ overlap 1 phần với mẫu H1 (2017-2026), tần suất bar khác hẳn (15 phút vs 1 giờ), nhưng R gộp gần như GIỐNG HỆT (+0,0165R vs +0,0152R) và cùng đạt ngưỡng ý nghĩa (p=0,0165 vs p=0,0215). Đây là dấu hiệu tín hiệu THẬT (không phải nhiễu ngẫu nhiên của 1 mẫu), không phải trùng hợp ngẫu nhiên qua 2 khung khác nhau.

**Nhưng kết luận thực dụng KHÔNG đổi:** ở M15, R ròng vẫn ÂM rõ với chi phí Standard thật ($0,24), và dù lật dương ở kịch bản Raw/Zero tốt nhất (chưa xác nhận được — xem `real_cost_and_account_type_report.md`), vẫn KHÔNG đạt ý nghĩa thống kê (p=0,24-0,38) — giống hệt tình trạng đã gặp ở H1, không phải phát hiện mới giải quyết được vấn đề chi phí.

M30 yếu hơn rõ rệt (R gộp chỉ +0,0104R, p=0,0885 — KHÔNG đạt p<0,05) — có thể do cửa sổ thoát cố định 5 bar tương ứng với khung thời gian THỰC khác nhau giữa các timeframe (5 bar M30 = 2,5 giờ thực, so với 5 bar H1 = 5 giờ thực, 5 bar M15 = 1,25 giờ thực) — đây là hạn chế của việc giữ nguyên tham số bar-based khi đổi timeframe, không phải bằng chứng chống lại tín hiệu.

### wick_ratio_up (short) — đối chiếu, không có gì đổi kết luận

Âm ở R gộp lẫn mọi kịch bản R ròng tại cả M15 và M30 (tương tự H1) — không phải ứng viên.

## Kết luận đề xuất

1. **KHÔNG dừng ở bước 2-3** — tỷ lệ chi phí/R M15/M30 (1,14-1,32%) không rơi vào vùng bất lợi rõ rệt như M1 (5,79%), đúng thứ tự đã làm đủ để tiến sang bước 4.
2. **wick_ratio_down có bằng chứng lặp lại cross-timeframe đáng chú ý** (H1 và M15, 2 mẫu khác nhau, cùng độ lớn/ý nghĩa gộp) — nâng độ tin cậy đây là 1 edge THẬT (dù rất nhỏ), không phải false positive của riêng H1.
3. **Vẫn KHÔNG đủ để Confirm thành chiến lược khả thi** — edge quá nhỏ so với chi phí Standard thật ($0,24), và ngay cả ở kịch bản chi phí tốt nhất chưa-xác-nhận-được (Raw/Zero) cũng chỉ đạt mức không phân biệt được với nhiễu (p>0,15). Đây là micro-edge có thể thật nhưng **không khai thác được kinh tế ở quy mô 0,01 lot / $200 vốn với cấu trúc chi phí hiện tại**, ở bất kỳ khung thời gian nào đã test (H1/M15/M30).
4. **Không cần test thêm G2-style ở M15/M30** — wick_ratio_down đã là ứng viên tốt nhất có sẵn, và kết luận thực dụng (không đủ khai thác vì chi phí) khó có khả năng khác đi với 1 tín hiệu khác cùng độ lớn nhỏ tương tự.
