# Roadmap — XAUUSD Market Intelligence → EA

Roadmap này cụ thể hóa quyết định "bottom-up: hiểu cơ chế trước, đối chiếu phương pháp nổi tiếng sau" đã Confirmed trong `decision_log.md`. Đây là tài liệu sống — mỗi lần thay đổi lớn về thứ tự/phạm vi phải ghi lại vào `decision_log.md`.

**Nguyên tắc xuyên suốt (bắt buộc, xem `working_rules.md`):**
- Mỗi phase phải cho ra **output đo được** (số liệu, kết luận có bằng chứng), không dừng ở nhận định cảm tính.
- Claim nào là *fact* phải có nguồn kiểm chứng được; claim nào là *judgment/trade-off* thì ghi rõ lý do, không cần trích dẫn.
- Kết thúc mỗi phase là một **điểm dừng xác nhận (checkpoint)** — bạn duyệt trước khi qua phase sau. Không tự động chạy tiếp.
- Thuật ngữ mới phát sinh → thêm vào `definitions.md` trước khi dùng tiếp.

---

## Phase 0 — Chốt tiêu chí hội tụ (làm trước tiên, bắt buộc)

**Mục tiêu:** Giải quyết lỗ hổng đang để mở — "hiểu đủ" nghĩa là gì. Không có tiêu chí này, các phase sau không biết khi nào dừng.

**Output:** Điền xong mục "Hiểu đủ / tiêu chí hội tụ" trong `definitions.md` — cụ thể: bao nhiêu cơ chế cốt lõi cần có giả thuyết + proxy kiểm chứng được, test nhất quán qua bao nhiêu giai đoạn thị trường khác nhau thì coi là "đủ" để sang Phase 6.

**Tool:** Cowork (bàn luận, không cần code).

**Checkpoint:** Bạn xác nhận tiêu chí này trước khi làm Phase 1.

---

## Phase 0.5 — Walking skeleton: kiểm tra hạ tầng kỹ thuật (làm song song, không phụ thuộc Phase 0)

**Mục tiêu:** Xác nhận toàn bộ chuỗi kỹ thuật hoạt động — viết .mq5 → biên dịch bằng MetaEditor CLI → chạy Strategy Tester → đọc kết quả — **trước khi** đầu tư sâu vào nghiên cứu bản chất. Đây không liên quan gì tới chiến lược thật, dùng 1 EA tối giản (ví dụ MA crossover) chỉ để kiểm tra hạ tầng không phải là rào cản bất ngờ ở Phase 7.

**Lý do đưa vào sớm:** nguyên tắc kỹ thuật phổ biến — kiểm tra đường ống (pipeline) đầu-cuối bằng phiên bản tối giản trước khi đổ công sức vào phần logic phức tạp, để rủi ro hạ tầng (MetaEditor CLI, đường dẫn, license Strategy Tester...) lộ ra sớm và rẻ.

**Output:** 1 file .mq5 tối giản biên dịch thành công + 1 báo cáo backtest chạy được từ Claude Code.

**Tool:** Claude Code (trên máy Windows có MT5).

**Checkpoint:** Xác nhận pipeline chạy trơn tru. Nếu vướng (thiếu MetaEditor CLI, chưa cài MT5 đúng cách...) xử lý ngay ở đây, không để dồn tới cuối.

---

## Phase 1 — Thống kê thực nghiệm của chính giá XAUUSD

**Mục tiêu:** Có bằng chứng số liệu về hành vi giá thật, thay vì suy đoán. Đây là nền tảng "fact" đầu tiên, không phụ thuộc lý thuyết ai cả.

**Nội dung phân tích (trên dữ liệu lịch sử XAUUSD, nhiều khung thời gian):**
- Volatility clustering (biến động có xu hướng theo cụm hay không — hiệu ứng kiểu GARCH)
- Autocorrelation của return theo từng khung thời gian (có xu hướng hay mean-reversion, ở khung nào)
- Hành vi theo phiên (Á/London/New York): range trung bình, thời điểm biến động mạnh nhất
- Hiệu ứng theo ngày trong tuần / theo giờ
- Phân phối biến động quanh tin tức lớn (NFP, CPI, FOMC) so với ngày thường

**Output:** Bộ số liệu + biểu đồ cụ thể, có kết luận rõ ràng kèm khung thời gian dữ liệu dùng (để biết kết luận này áp dụng cho giai đoạn nào, tránh mặc định đúng mãi mãi — đúng tinh thần mục 4.2 "thị trường tự thay đổi").

**Điều cần xác nhận trước khi bắt đầu:** nguồn dữ liệu lịch sử XAUUSD lấy từ đâu (xuất từ MT5, hay nguồn khác) — **chưa có, cần bạn quyết định hoặc cung cấp**, vì tôi không tự mặc định một nguồn nào để tránh vi phạm rule không tự bịa dữ liệu.

**Tool:** Cowork (Python phân tích dữ liệu, không cần MT5 sống).

**Checkpoint:** ✅ Đã duyệt (2026-07-01) — A1, A2b, A3 (câu hỏi gốc), C1, C2, C3 Confirmed qua dữ liệu XAUUSDm thật (MT5, đã lọc lỗi nhãn H1/D1, verify độc lập 2 lần). A2 (spread) giữ Proposed. Xem `hypotheses_to_test.md` và `rule_corrections.md` cho chi tiết. Coi là nền tảng đủ vững để tiếp tục Phase 2.

---

## Phase 2 — Bản đồ driver vĩ mô + kiểm tra độ ổn định theo thời gian

**Mục tiêu:** Xác định các mối quan hệ vĩ mô ảnh hưởng XAUUSD (DXY, lợi suất thực, dòng tiền trú ẩn, ngân hàng trung ương) **và đo mức độ ổn định của từng mối quan hệ theo thời gian**, không mặc định đúng vĩnh viễn.

**Output:** Bảng tương quan rolling-window theo từng giai đoạn (ví dụ theo từng năm/regime), chỉ rõ giai đoạn nào mối quan hệ mạnh/yếu/gãy.

**Tool:** Cowork.

**Checkpoint:** ✅ Đã duyệt (2026-07-02) — B1 (tương quan gold-DXY bất ổn định) và D1 (NHTW không nhạy giá, ETF nhạy giá) Confirmed trên dữ liệu vĩ mô thật (FRED + WGC + MT5), verify độc lập qua 2 proxy DXY và kiểm chứng chéo số liệu WGC. B3 (kênh chi phí cơ hội "sạch nhất") Rejected — kết quả phủ định có giá trị. B2, B4 giữ mở (bằng chứng chưa đủ mạnh). Xem `hypotheses_to_test.md`, `rule_corrections.md`.

---

## Phase 3 — Proxy cho cấu trúc thị trường & thanh khoản

**Mục tiêu:** Giải quyết mâu thuẫn đã nêu ở lượt trước — thanh khoản/động cơ thật không quan sát được, nhưng cần proxy đo được. Dùng dữ liệu khả dụng qua MT5 (tick volume, phản ứng giá tại vùng đỉnh/đáy cũ, độ giãn spread quanh tin tức) làm đại diện gián tiếp, kiểm định xem proxy đó có tương quan thật với biến động sau đó hay không.

**Output:** Danh sách proxy đã test, proxy nào cho tín hiệu có ý nghĩa thống kê, proxy nào không.

**Tool:** Cowork (phân tích) + có thể cần Claude Code nếu cần kéo dữ liệu tick trực tiếp từ MT5.

**Checkpoint:** ✅ Đã duyệt (2026-07-02) — E1 Rejected (ngược hướng giả thuyết gốc, χ²=187, p=1.4e-42); E2 Confirmed cho tick_volume (spread không Confirm, nghi ngờ độ tin cậy field MT5 demo); E3 Confirmed (dẫn trước 1-3 lag, không chỉ đồng thời); E4 Confirmed (2 lưới $10/$50 nhất quán, effect size nhỏ). Cowork verify độc lập raw data + phát hiện 1 lỗi nhỏ trong lịch FOMC (xem `rule_corrections.md`). Xem `hypotheses_to_test.md` nhóm E.

---

## Phase 4 — Giả thuyết tâm lý hành vi → kiểm định bằng số liệu

**Mục tiêu:** Chuyển các cơ chế tâm lý đã nêu (anchoring, loss aversion, herding — Behavioral Finance) thành giả thuyết cụ thể có thể kiểm định trên dữ liệu XAUUSD, ví dụ: giá phản ứng nhiều hơn ở mức tròn (anchoring) hay không, đảo chiều tại vùng nhiều SL tập trung hay không.

**Output:** Từng giả thuyết kèm kết quả kiểm định (ủng hộ / không ủng hộ / không đủ dữ liệu kết luận).

**Tool:** Cowork.

**Checkpoint:** ⚠️ Duyệt một phần (2026-07-02) — F1 Rejected, F3 Rejected (cả 2 đã double-check qua nhiều ngưỡng/giai đoạn, xem `hypotheses_to_test.md` nhóm F). **F2 còn treo** — chờ Claude Code lưu script/output thật cho phần kiểm định bổ sung trước khi xét Confirm (xem `rule_corrections.md`). Phase 4 coi như đủ nền để tiếp tục Phase 5 (F2 không phải blocker vì kể cả nếu sau này Confirm, chỉ là 1 hiệu ứng nhỏ, không phải nền tảng lớn).

---

## Phase 5 — Đối chiếu phương pháp nổi tiếng qua bộ lọc cơ chế

**Mục tiêu:** Lấy các phương pháp nổi tiếng (Wyckoff, Price Action, Market Profile, ICT/SMC...) và lọc: rule nào khớp với cơ chế đã kiểm chứng ở Phase 1–4 thì giữ, rule nào chỉ là pattern-matching hậu nghiệm không có cơ sở thì loại — không copy nguyên phương pháp nào.

**Output:** Bảng "rule của phương pháp X — có cơ chế ủng hộ hay không — giữ/loại".

**Tool:** Cowork.

**Checkpoint:** Duyệt bảng lọc trước khi tổng hợp.

---

## Phase 6 — Tổng hợp thành bộ rule/phương pháp riêng

**Mục tiêu:** Ghép các mảnh đã kiểm chứng (Phase 1–5) thành một bộ rule vào lệnh/thoát lệnh/quản lý rủi ro nhất quán — đây chính là "phương pháp riêng" bạn muốn, được lắp từ mảnh ghép có bằng chứng, không copy nguyên khối.

**Output:** Đặc tả chiến lược đầy đủ (điều kiện vào lệnh, thoát lệnh, SL/TP, quản lý vốn) — ghi thành entry Confirmed trong `decision_log.md`.

**Tool:** Cowork.

**Checkpoint:** ✅ Đã duyệt phần cốt lõi (2026-07-02) — thesis trung tâm (fade false-break volume thấp, G2) và bảng loại trừ (mục 5) đã được user xác nhận đúng tinh thần mong muốn. Tham số cụ thể (ngưỡng volume rolling, SL/TP, size) vẫn CHƯA xác định — để Phase 7-8 backtest quyết định, không tự bịa số. Xem `phase6_strategy_spec.md`.

---

## Phase 7 — Viết EA (MQL5)

**Mục tiêu:** Code hóa đặc tả từ Phase 6.

**Tool:** Claude Code.

**Checkpoint:** ✅ Đã duyệt (2026-07-02) — Cowork verify độc lập toàn bộ 411 dòng `GoldFadeBreakout.mq5`, không phát hiện lookahead bias, logic khớp `phase6_strategy_spec.md`, không code rule nào trong bảng loại trừ. 2 bug hạ tầng tự bắt (Phase 0.5 chưa chạy, news filter FILE_COMMON) đã verify là có thật qua log/rule_corrections.md.

---

## Phase 8 — Backtest walk-forward + kiểm tra qua nhiều regime

**Mục tiêu:** Kiểm định ngoài mẫu (out-of-sample), không chỉ tối ưu tham số trên 1 giai đoạn. Test riêng qua các giai đoạn thị trường khác tính chất (biến động cao/thấp, trend/sideway) để xem chiến lược có thật sự dựa trên cơ chế bền vững hay chỉ ăn may 1 giai đoạn.

**Output:** Báo cáo hiệu suất theo từng giai đoạn, không chỉ 1 con số tổng.

**Tool:** Claude Code + MT5 Strategy Tester.

**Checkpoint:** ✅ ĐÓNG (2026-07-03, Confirmed) — GoldFadeBreakout đã qua đủ vòng kiểm định (walk-forward 3 đoạn, mở rộng lưới 240 tổ hợp, khám phá exit logic, permutation test chuẩn hóa) và KHÔNG đạt ý nghĩa thống kê ở bất kỳ cấu hình nào (p luôn >0.05), cộng $200 vốn thật không đủ an toàn để trade thesis này ở điều kiện thị trường 2021 trở đi (bất kỳ risk% hợp lý nào). Quyết định: dừng đầu tư thêm vào GoldFadeBreakout, KHÔNG sang Phase 9 với thesis này. Giữ làm tài liệu tham khảo phương pháp (walk-forward discipline, permutation test, domain/pattern/constraint). Toàn bộ lịch sử kiểm định: `phase7_8_backtest_results.md`, `phase8b_next_steps.md`, `phase8b_results.md`, `decision_log.md` (2026-07-03). Chuyển trọng tâm sang Phase 3b.

---

## Phase 9 — Forward test / demo

**Mục tiêu:** Chạy demo thật, so sánh hiệu suất thật với kỳ vọng từ backtest.

**Tool:** Claude Code + MT5 desktop.

**Trạng thái:** Tạm hoãn vô thời hạn cho thesis GoldFadeBreakout (đóng ở Phase 8, xem checkpoint phía trên) — chỉ quay lại nếu Phase 3b hoặc hướng nghiên cứu mới tìm được edge đạt ý nghĩa thống kê.

**Checkpoint:** Sai lệch lớn giữa demo và backtest → ghi vào `rule_corrections.md`, tìm nguyên nhân trước khi cân nhắc live.

---

## Phase 3b — Nhánh nghiên cứu tần suất giao dịch cao (ĐANG HOẠT ĐỘNG — trọng tâm chính từ 2026-07-03)

**Mục tiêu:** GoldFadeBreakout (~0.46 lệnh/tháng) không thể tiệm cận mục tiêu lợi nhuận tham vọng của bạn dù risk-size thế nào (đã chứng minh bằng mô phỏng, `decision_log.md` 2026-07-02), và đã đóng ở Phase 8 sau khi không đạt ý nghĩa thống kê qua nhiều vòng kiểm định (Phase 8b). Trần thực tế có bằng chứng cho chiến lược tần suất cao là ~8-15%/tháng (`research_target_feasibility.md`) — cần khung thời gian nhỏ hơn nhiều (M1-M5) và cơ chế khác hẳn C1/C2/E3 (hiện đo trên H1/D1).

**Việc cần làm (lặp lại đúng quy trình Phase 1-6 đã dùng, không tắt bước nào):**
1. Kiểm tra volatility clustering/autocorrelation/session behavior ở M1-M5 — chưa chắc giống H1/D1.
2. Đánh giá thực tế hạ tầng thực thi (VPS/latency, slippage thật trên gold lúc biến động cao) — backtest M1 trên MT5 dễ lạc quan giả nếu không mô phỏng đúng.
3. Tìm cơ chế/pattern mới phù hợp tần suất cao (không copy nguyên 1 phương pháp scalping có sẵn — đúng tinh thần dự án).
4. Đặt mục tiêu tham chiếu 8-15%/tháng (trần có bằng chứng), không phải 100%/tháng.

**Tool:** Cowork (research/thống kê H1→M5) + Claude Code (backtest thật, đặc biệt cần đánh giá slippage/tick data).

**Checkpoint:** Bước 1 xong (volatility clustering M1-M5). Bước 2 xong (spread thật ~$0.24 verify qua Claude Code + tự đối chiếu tick data — field `spread` lịch sử KHÔNG đáng tin). Bước 3 (tìm cơ chế mới) đã test 4 ứng viên price-action (order flow — bị chặn hạ tầng, bid-ask bounce — không mang thông tin, VWAP — Rejected, Nhóm H — Rejected toàn bộ sau decluster). **2026-07-03: chuyển sang domain hoàn toàn khác — tin tức vĩ mô theo lịch (NFP/CPI/FOMC), xem Nhóm I trong `hypotheses_to_test.md`.** Kết quả: biến động mở rộng quanh giờ tin — Confirmed cực mạnh (p<1e-100 H1). Chiến lược "straddle breakout" khai thác — thống kê rất mạnh (p<0.0001) nhưng CHƯA Confirm vì backtest giả định fill hoàn hảo, chưa có slippage thật quanh giờ tin (đúng rủi ro mục 2 đã cảnh báo từ đầu) — đã gửi Claude Code xác minh (`prompt_claude_code_news_slippage.md`), chờ kết quả. Đây là hướng khả quan nhất tính đến nay trong toàn bộ Phase 3b.

**Cập nhật 2026-07-04 → 2026-07-05:** Backtest EA thật (694 lệnh, không lọc trước) phát hiện bar-level Python đã vô tình bỏ sót nhóm "cả 2 mức cùng chạm" (lỗ nặng) — sau khi tính đúng, cả straddle gốc (I3/I5/I6/I7/I8) mất ý nghĩa thống kê (p=0.174), kể cả sau khi thử bộ lọc `rel_range`. **I3 dạng bracket-order REJECTED.** I2 (biến động mở rộng) vẫn Confirmed, giữ làm domain nền. Đã thử pattern thứ 3 (buffer-entry, ATR-multiple) — gửi Claude Code verify, xem như "lần thử cuối" trên domain này, kết quả đang chờ (task #42). Track A1 (đóng nợ G1 dứt điểm, REJECT toàn bộ — xem `rule_corrections.md`/`decision_log.md` 2026-07-05) và Track A2 (fade-whipsaw trên M5, free-look sơ bộ — REJECTED, xem `hypotheses_to_test.md` I9) đã hoàn thành, cả hai không mở ra hướng mới. Đang chờ B1 (buffer-entry) + B2 (CPI 07-14 slippage) trước khi áp cây quyết định ở `plan_2026-07-05_next_steps.md` (build EA nếu buffer-entry Confirmed, hoặc đóng domain I2 cho mục đích giao dịch và pivot sang domain mới nếu không).

**ĐÓNG DỨT ĐIỂM 2026-07-06 → 2026-07-07 (file này không còn cập nhật tiếp từ đây — xem lý do bên dưới):** buffer-entry + London Fix đều Reject (07-05), toàn bộ tìm kiếm tín hiệu cơ học H1 XAUUSD $200/Standard chính thức đóng 2026-07-06 (ràng buộc thật: Mduc chỉ dùng Standard khi live). Research mở rộng thêm (Nhóm T→Z7b, 24 phương pháp phổ biến, wick_ratio/G2) tiếp tục qua 07-06→07-07 nhưng **kết thúc bằng Z5/Z5b/Z6/Z7b đảo ngược 2 tín hiệu hướng cuối cùng còn Confirmed (wick_ratio_down, G2-continuation)** — dự án hiện KHÔNG còn bất kỳ tín hiệu hướng cơ học nào Confirmed. Toàn bộ chi tiết: `decision_log.md` (mọi entry 2026-07-05 → 2026-07-07), `master_strategy_synthesis.md` (tổng hợp không sót, tách constraint EA/thị trường).

**Vì sao roadmap này không viết tiếp "Phase 11":** sau khi domain HƯỚNG đóng hẳn, dự án KHÔNG tiếp tục theo cấu trúc Phase 0-10 ở trên nữa (vốn thiết kế cho 1 pipeline nghiên cứu → xây EA cơ học). Toàn bộ trọng tâm chuyển sang 1 hệ thống khác hẳn về bản chất — **thủ công + AI đọc thị trường trực tiếp** (con người lấp vai trò HƯỚNG mà không có công thức nào thay thế được) — đặc tả trong 5 file `phase1_pretrade_decision_framework.md` → `phase5_alerting_when_to_check_in.md`. **Cảnh báo tên trùng:** những file đó dùng "Giai đoạn 1-5", KHÔNG PHẢI cùng 1 trục đếm với "Phase 1-10" của roadmap này — 2 hệ thống đánh số độc lập, tình cờ trùng chữ. Đọc `CLAUDE.md` (mục 1) và `master_strategy_synthesis.md` (Phần V) để biết hệ thống đang thật sự vận hành.

---

## Phase 10 — Vòng lặp giám sát & thích nghi

**Mục tiêu:** Vì thị trường luôn biến thiên (mục 4.2/4.5 tài liệu gốc), EA không phải "xong là xong" — cần cơ chế định kỳ kiểm tra xem các cơ chế nền tảng (Phase 1–4) còn đúng không, và cập nhật khi lệch.

**Output:** Lịch review định kỳ (ví dụ mỗi quý) — so sánh số liệu mới với giả thuyết cũ, ghi nhận vào `rule_corrections.md` nếu có thay đổi.

**Tool:** Cowork (review/phân tích) → Claude Code (cập nhật code nếu cần).

---

## Ghi chú về tốc độ

Tôi không đặt mốc thời gian cụ thể (tuần/tháng) cho từng phase vì không có căn cứ để ước lượng thời gian bạn có thể dành — con số đó nếu tôi tự đưa ra sẽ là bịa, vi phạm chính rule đã đặt ra. Tốc độ đi qua từng phase phụ thuộc bạn; roadmap này chỉ đảm bảo **thứ tự đúng và có checkpoint**, không đảm bảo tốc độ.
