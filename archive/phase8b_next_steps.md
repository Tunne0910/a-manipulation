# Phase 8b — Việc cần làm tiếp trước khi xét lại Phase 9

**Trạng thái: Đã chuyển Claude Code thực thi (2026-07-02), chờ kết quả.** Brief này tổng hợp việc cần Claude Code làm tiếp, dựa trên kiểm chứng độc lập của Cowork ở `phase7_8_backtest_results.md` mục 5, cộng phát hiện về vốn/đòn bẩy thật (mục 0) và lỗi phân loại domain/pattern đã tự sửa (mục 0b). Thứ tự thực thi đề xuất: 0 → 0b (song song được) → 1-3.

---

## 0. [ƯU TIÊN CAO NHẤT] Position sizing — EA hiện tại KHÔNG an toàn cho vốn $200

**Bối cảnh:** Bạn xác nhận vốn trade thật là **$200**, đòn bẩy **1:1000**. EA hiện tại dùng lot cố định `InpLots=0.01` (input mặc định), backtest chạy trên balance khởi điểm **$10,000** (thấy rõ trong report: dòng "balance" đầu tiên = 10 000.00).

**Kiểm tra margin (không phải vấn đề):** 0.01 lot XAUUSD ở giá ~$4081 (giá gần nhất trong dữ liệu), đòn bẩy 1:1000 → margin cần chỉ ~$4.08. Không phải nút thắt.

**Vấn đề thật — rủi ro trên mỗi lệnh tính theo % vốn $200 (dùng số liệu lãi/lỗ THẬT từ report, lot 0.01 không đổi vì đây là lot tối thiểu, không giảm được nữa):**

| Chỉ số | Đoạn 1 | Đoạn 2 | Đoạn 3 (regime hiện tại) |
|---|---|---|---|
| Largest loss trade ($) | -15.27 | -9.70 | **-54.97** |
| Largest loss / vốn $200 | -7.6% | -4.9% | **-27.5%** |
| Maximal consecutive loss ($) | -15.33 | -9.70 | **-82.75** |
| Consecutive loss / vốn $200 | -7.7% | -4.9% | **-41.4%** |
| Equity Drawdown Maximal ($) | 48.78 | 13.37 | **149.76** |
| Drawdown / vốn $200 | -24.4% | -6.7% | **-74.9%** |

**Đọc kết quả:** Số % Drawdown báo cáo gốc (0.25%-1.50%) chỉ đúng khi tính trên nền $10,000. Cùng lot 0.01 (không co giãn theo vốn — EA hiện không có risk-based sizing) áp lên vốn $200 thật, drawdown tương đương **~25% đến ~75% tài khoản**, và Đoạn 3 (regime biến động cao, giống hiện tại 2025-2026) có thể mất hơn 40% vốn chỉ trong 1 chuỗi thua liên tiếp (5 lệnh). Đây không phải rủi ro lý thuyết — Đoạn 3 dùng đúng dữ liệu 2024-2026, giai đoạn gần nhất và biến động cao nhất trong toàn bộ lịch sử test.

**Nguyên nhân gốc:** SL/TP co giãn theo ATR ($ thật, không phải % vốn) nhưng lot lại CỐ ĐỊNH — không có risk-based position sizing. Khi ATR tăng (biến động cao, như hiện tại), rủi ro $ mỗi lệnh tăng theo nhưng lot không giảm để bù — trên vốn nhỏ, đây là lỗ hổng quản trị rủi ro nghiêm trọng, độc lập hoàn toàn với câu hỏi "chiến lược có edge thật hay không" (mục 5 `phase7_8_backtest_results.md`).

**Việc cần làm (Claude Code):**
1. Thêm risk-based position sizing vào EA: lot = (equity × risk%) / (SL_distance_$ × contract_size), risk% đề xuất khởi điểm 0.5-1%/lệnh (khởi điểm thận trọng cho tài khoản nhỏ, không phải con số tối ưu — cần bạn xác nhận mức risk% chấp nhận được, đây là quyết định khẩu vị rủi ro thuộc về bạn, không phải điều Claude tự quyết).
2. Kiểm tra: ở vốn $200, risk 0.5-1%/lệnh × SL distance lớn nhất quan sát được (Đoạn 3, tương ứng ATR cao) có cho ra lot < 0.01 (dưới mức tối thiểu broker cho phép) không — nếu có, nghĩa là **$200 có thể chưa đủ để trade an toàn theo đúng thesis này ở lot tối thiểu**, cần báo lại trung thực thay vì ép chạy.
3. Chạy lại walk-forward 3 đoạn với risk-based sizing, báo cáo lại drawdown tính trên % vốn thật $200 (không phải $10,000).

**Liên quan:** `phase7_8_backtest_results.md` mục 4 (đã nêu sơ bộ "money management đơn giản" trước khi biết vốn thật), `decision_log.md`.

---

## 0b. [MỚI] Khám phá exit logic khác — đừng coi p_win≈50%/R:R=1:1 là cố định

**Bối cảnh:** Kết luận "risk-size không giúp ích" (mục 0, decision_log 2026-07-02) dùng p_win≈50%, R:R=1:1 làm input — đây KHÔNG phải hằng số của thị trường, chỉ là kết quả đo được của 1 cấu hình exit cụ thể (SL=TP=2.5×ATR cố định, chọn qua 24 tổ hợp trên Đoạn 1). Đã tự nhận thiếu ở `phase7_8_backtest_results.md` mục 4 ("chưa có cơ chế thoát lệnh khi không có setup mới") nhưng chưa nối với vấn đề position sizing.

**Việc cần làm (Claude Code, song song mục 1-3, KHÔNG phụ thuộc Phase 3b):**
1. Thử trailing stop (khóa lời khi giá đi đúng hướng một khoảng, thay vì chờ TP cố định).
2. Thử chốt lời từng phần (partial exit tại 1×R, để phần còn lại chạy tới TP xa hơn hoặc trailing).
3. Thử R:R bất đối xứng với lưới rộng hơn 24 tổ hợp hiện tại (ví dụ SL=1.5-3.5×ATR, TP=2-6×ATR, bước nhỏ hơn) — grid cũ chỉ 4 mốc SL×TP, có thể bỏ sót vùng có p_win/EV tốt hơn.
4. Với mỗi biến thể, chạy permutation test (mục 3) để biết p_win cải thiện có ý nghĩa thống kê hay chỉ là curve-fit thêm.

**Nếu tìm được cấu hình có edge dương thật (p<0.05 ở permutation test):** quay lại tính risk-sizing khả thi (mục 0) với p_win mới — kết luận "không risk-size được" có thể không còn đúng.

## 1. Mở rộng lưới tối ưu tham số

Lưới 24 tổ hợp hiện tại không exhaustive (đã ghi nhận trung thực trong `phase7_8_backtest_results.md`). Mở rộng thêm ít nhất: `VolumeN` thêm mốc 1000, `SLMult`/`TPMult` thêm mốc 2.0/3.0, giữ nguyên tiêu chí chọn đã đặt trước (Sharpe cao nhất, ≥20 lệnh) — không đổi tiêu chí sau khi thấy kết quả.

## 2. Funnel số lệnh qua từng bước lọc

Báo cáo số sự kiện "break + volume thấp" gốc → sau session filter (12-16 GMT) → sau news filter → sau `OnlyOnePosition`, cho cả 3 đoạn. Hiện chưa có số liệu này — cần biết filter nào đang cắt mẫu nhiều nhất trước khi quyết định nới lỏng filter nào để tăng cỡ mẫu (n hiện tại 7-24 lệnh/đoạn quá nhỏ cho permutation test đạt ý nghĩa thống kê).

## 3. Đưa permutation test vào pipeline chuẩn

Từ giờ, mỗi lần backtest walk-forward phải kèm permutation test (giữ nguyên |profit| mỗi lệnh, gán lại dấu ngẫu nhiên 50/50, ≥10.000 lần, tính p-value một phía) như 1 bước output bắt buộc, không chỉ báo cáo Sharpe/PF/Net Profit đơn thuần — tránh lặp lại tình huống Sharpe cao (3.24) nhưng thực chất không phân biệt được với nhiễu (p=0.20).

---

## Thứ tự đề xuất

Mục 0 (position sizing) làm TRƯỚC — đây là vấn đề an toàn vốn thật, độc lập với câu hỏi "chiến lược có edge hay không", và ảnh hưởng tới cách đọc mọi kết quả backtest sau này (drawdown % phải tính đúng trên $200, không phải $10,000). Mục 1-3 làm sau, có thể song song với nhau.
