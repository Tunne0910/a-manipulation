# Phase 5 — Đối chiếu phương pháp nổi tiếng qua bộ lọc cơ chế đã kiểm chứng

Output theo roadmap.md: bảng "rule của phương pháp X — có cơ chế ủng hộ hay không — giữ/loại". Bắt đầu từ 2 điểm đã đề xuất (E1, F3 — nơi dữ liệu khác "lore" phổ biến nhất). Nguồn mô tả phương pháp lấy qua web search (liệt kê cuối file), đối chiếu với `confirmed_mechanisms_catalog.md`.

**Trạng thái: Proposed toàn bộ file — đây là bước phân tích/diễn giải (judgment), không phải fact đơn thuần, cần bạn duyệt trước khi dùng làm căn cứ cho Phase 6.**

---

## 1. ICT/Smart Money Concepts — Liquidity Sweep / Stop Hunt / Equal Highs-Lows

**Rule của phương pháp (theo mô tả từ nguồn — xem Sources):** Giá di chuyển vượt qua một mức quan trọng (swing high/low, đặc biệt "equal highs/lows" — nhiều đỉnh/đáy gần bằng nhau) để kích hoạt cụm lệnh dừng lỗ/lệnh chờ tập trung ở đó, sau đó ĐẢO CHIỀU. "Equal highs/lows" được ICT coi là mục tiêu sweep xác suất cao nhất vì mật độ lệnh dừng ở đó thường lớn hơn các điểm swing bất thường khác.

**Đối chiếu:** E1 (Rejected) — chạm lại vùng đỉnh/đáy swing CHƯA bị phá cho tỷ lệ phản ứng mạnh THẤP HƠN (9.16%) so với vùng trống (13.61%), ngược hướng "sweep rồi đảo chiều mạnh" mà ICT mô tả.

**Cập nhật 2026-07-02 (sau G1 + verify độc lập, xem `rule_corrections.md`):** Đã test hẹp hơn đúng định nghĩa ICT (G1 — sweep-and-reverse thật, tách riêng equal-highs vs swing đơn lẻ). Kết quả 2 tầng:
1. **Claim cụ thể "equal-highs/lows là mục tiêu sweep đặc biệt hơn 1 swing đơn lẻ"** — KHÔNG được ủng hộ (p=0.582, tỷ lệ 19.53% vs 19.89%, không khác nhau).
2. **Claim tổng quát "sweep-and-reverse tại BẤT KỲ mức giá nào dự báo được phản ứng mạnh"** — Claude Code ban đầu báo cáo ủng hộ rất mạnh (19.65% vs vùng trống 12.01%), nhưng Cowork verify độc lập bằng nhóm đối chứng PLACEBO (mức giá ngẫu nhiên qua cùng pipeline) phát hiện placebo cũng cho 17.06% — **~2/3 hiệu ứng thực ra là volatility clustering đã Confirmed (C1/C2), áp dụng cho MỌI mức giá bị sweep-and-reverse, không riêng gì swing**. Phần đặc thù thật cho swing chỉ còn ~2.6 điểm % (vẫn có ý nghĩa vì n lớn, nhưng effect size nhỏ hơn nhiều).

**Giữ/loại: LOẠI cả 2 dạng phát biểu của ICT** — (a) "equal-highs đặc biệt hơn" bị bác bỏ trực tiếp; (b) "sweep tại mức cũ = tín hiệu đặc thù đáng kể" phần lớn chỉ là volatility clustering tổng quát, phần đặc thù cho swing quá nhỏ để làm nền tảng 1 rule độc lập. Không còn ủng hộ cho việc "cân nhắc viết lại E1" như phiên bản trước của file này từng đề xuất — E1 (Reject) và G1 (đã sửa) thực ra khá nhất quán khi đã kiểm soát đúng.

**Bài học phương pháp (áp dụng chung, không chỉ ICT):** bất kỳ rule nào có dạng "SAU KHI xảy ra sự kiện X (đã lọc), thị trường phản ứng mạnh hơn" đều cần đối chứng bằng "sự kiện X áp lên dữ liệu/mức giá NGẪU NHIÊN" trước khi kết luận X có ý nghĩa đặc thù — nếu không sẽ luôn "tìm thấy hiệu ứng" chỉ nhờ volatility clustering đã biết.

---

## 2. Trend-following / Momentum Continuation (Wyckoff Markup Phase, Price Action breakout-and-hold)

**Rule của phương pháp (theo mô tả từ nguồn):** Sau khi giá breakout khỏi vùng tích lũy (Wyckoff accumulation), thị trường bước vào giai đoạn markup — xu hướng có định hướng, higher-highs/higher-lows, được khối lượng ủng hộ ("Law of Effort vs Results": effort cao (volume) đi kèm result (giá di chuyển) cao thì xu hướng đáng tin, ngược lại thì không). Đây là cơ sở lý thuyết cho nhiều rule "trade theo xu hướng đã xác nhận, không đoán đảo chiều".

**Đối chiếu:**
- F3 (Rejected) — dấu return (sign) tự tương quan ÂM ở lag 1-5 (đảo chiều nhẹ, không phải tiếp diễn), nhất quán 10/10 năm trên H1.
- C1, C3 (Confirmed) — volatility clustering và tương quan volume-|return| dương — đây thực ra ỦNG HỘ đúng "Law of Effort vs Results" của Wyckoff (volume cao đi kèm biến động cao có ý nghĩa), KHÔNG mâu thuẫn.

**Giữ/loại: KHÔNG LOẠI TOÀN BỘ — tách rõ 2 phần của rule, chỉ loại 1 phần:**
- **Phần bị loại:** rule dạng "giá vừa tăng/giảm N kỳ liên tiếp → tiếp tục cùng hướng ở (các) kỳ ngay sau" (short-term sign momentum, lag giờ/ngày) — F3 bác bỏ trực tiếp, nhất quán qua nhiều năm.
- **Phần vẫn giữ được (không bị F3 bác bỏ):** "khi volume/effort cao đi kèm biến động giá cao thì tín hiệu đáng tin hơn" (Law of Effort vs Results) — được C1, C3, E3 ủng hộ từ góc độ khác (volatility-volume, không phải sign persistence).

**Giới hạn khi kết luận (nêu trung thực):** **F3 test ở khung THỜI GIAN NGẮN (lag 1-5 bar H1/D1 = vài giờ tới vài ngày).** Wyckoff markup phase là cấu trúc khung THỜI GIAN DÀI HƠN NHIỀU (nhiều tuần/tháng, xác định bằng đặc điểm cấu trúc — breakout khỏi vùng tích lũy, higher-high/higher-low — không phải bằng chuỗi dấu return liên tiếp). **F3 KHÔNG bác bỏ được toàn bộ khái niệm markup-phase-trend-continuation của Wyckoff** — chỉ bác bỏ được dạng cụ thể "short-term sign momentum". Đây là 2 tuyên bố khác nhau về quy mô thời gian, không nên gộp lại thành "Wyckoff sai". Muốn test đúng claim Wyckoff hơn cần 1 hypothesis riêng ở khung thời gian tuần/tháng (chưa làm).

---

## 3. Wyckoff Spring / Upthrust (false breakout trap)

**Rule của phương pháp:** Spring = giá phá VỠ xuống dưới support trong vùng tích lũy rồi ĐẢO CHIỀU tăng mạnh (tín hiệu mua, đặc biệt đáng tin nếu volume phá thấp); Upthrust = phá lên trên resistance rồi đảo chiều giảm (tín hiệu bán). Bản chất: bẫy trader theo breakout trước khi đi hướng ngược lại.

**Đối chiếu:** Đây thực ra là **cùng 1 cơ chế cốt lõi với "liquidity sweep" của ICT/SMC ở mục 1** (Wyckoff có trước ICT ~100 năm, cùng mô tả hiện tượng "phá mức rồi đảo chiều"), nên áp dụng đúng kết luận và giới hạn đã nêu ở mục 1: E1 (Rejected) không ủng hộ dạng tổng quát. Điểm khác: Wyckoff Spring nhấn mạnh thêm điều kiện volume THẤP lúc phá mức — E1 chưa tách theo điều kiện volume tại thời điểm chạm/phá, nên phép test hiện tại còn thô hơn cả yêu cầu của Wyckoff, không chỉ của ICT.

**Cập nhật 2026-07-02 (sau G2):** Đã test đúng điều kiện volume thấp (G2) — kết quả KHÁC với mục 1, và KHÔNG bị ảnh hưởng bởi vấn đề control của G1, vì G2 là so sánh trong-mẫu (2 nhóm cùng là "swing đã bị phá thật", chỉ khác volume lúc phá — không cần đối chứng "vùng trống"/placebo như G1). Kết quả: swing bị phá với volume THẤP có tỷ lệ đảo chiều 59.86% vs volume CAO 50.64% (p=1.7e-24) — chênh lệch rõ ràng, đúng hướng Wyckoff.

**Giữ/loại: GIỮ phần "volume thấp lúc phá làm tăng xác suất đảo chiều"** — đây là phát hiện có cơ sở thật, khác biệt quan trọng so với mục 1 (ICT liquidity sweep tổng quát, đã LOẠI): Wyckoff Spring/Upthrust CÓ thêm 1 điều kiện lọc (volume thấp) mà bản ICT sweep thông thường không nhấn mạnh, và chính điều kiện lọc thêm đó mới là phần có giá trị thật — không phải bản thân việc "phá mức rồi đảo chiều" (đã LOẠI ở mục 1 sau khi kiểm soát volatility clustering).

## 4. Market Profile — Initial Balance breakout & Value Area migration

**Rule của phương pháp:** (a) Initial Balance (IB, thường là biên độ giờ đầu phiên) hẹp → coi như "lò xo nén", breakout khỏi IB hẹp mang tính xác thực cao hơn; IB rộng → thị trường có xu hướng đi ngang tiếp. (b) "Không bán khi value đang dịch lên, không mua khi value đang dịch xuống" — tôn trọng hướng dịch chuyển của vùng giá trị (value area) qua nhiều phiên.

**Đối chiếu:**
- (a) khớp khá tốt về mặt CẤU TRÚC với A1+A3 (Confirmed): phiên Á (thường là giờ đầu với nhiều broker/thị trường) có range thấp hơn overlap 1.762 lần (A1), và cực trị trong ngày tập trung rõ rệt vào khung overlap (A3, 24-25% vs kỳ vọng 16.7%) — tức "biên độ hẹp đầu phiên rồi breakout thật ở phiên sau" là mô tả ĐÚNG với cấu trúc biến động XAUUSD theo giờ đã kiểm chứng, dù A1/A3 không test trực tiếp khái niệm "Initial Balance" theo đúng định nghĩa Market Profile (khung 1 giờ đầu New York, không phải phiên Á cả 7 giờ).
- (b) chưa có hypothesis nào test trực tiếp "value area migration" nhiều phiên — không đối chiếu được, để mở.

**Cập nhật 2026-07-02 (sau G4, đo đúng khung giờ IB chuẩn 12:00-13:00 GMT thay vì suy diễn từ A1/A3):** Kết quả NGƯỢC HƯỚNG rõ ràng — IB rộng đi kèm biến động phần còn lại ngày RỘNG HƠN 2.4 lần (không phải hẹp hơn "lò xo nén" như Market Profile mô tả), p=5.3e-66. Khớp với volatility clustering (C1, Confirmed) hơn là cơ chế "IB hẹp = thăm dò, dễ bùng nổ sau" của Market Profile.

**Giữ/loại: LOẠI (a)** — khi đo đúng định nghĩa IB chuẩn (không phải suy diễn cấu trúc thô từ A1/A3 như nhận định ban đầu ở trên), dữ liệu XAUUSD nói ngược hẳn với rule Market Profile. Bài học: nhận định "khớp về cấu trúc" ban đầu (dựa trên A1/A3) hóa ra sai khi test trực tiếp — cảnh báo về việc suy luận gián tiếp qua cơ chế tương tự thay vì test đúng định nghĩa. **(b) value area migration vẫn để mở, chưa test.**

## 5. Price Action — Candlestick reversal (pin bar, engulfing)

**Rule của phương pháp:** Nến có bóng dài (pin bar) hoặc nến nhấn chìm nến trước (engulfing) tại vùng S/R + thuận xu hướng lớn hơn → xác suất đảo chiều cao hơn. Bằng chứng từ chính cộng đồng price-action cũng KHÔNG đồng nhất — 1 nguồn nói "~60% thắng khi đúng ngữ cảnh (tại S/R + thuận trend)", nguồn khác nói backtest không đổi khi bỏ hẳn điều kiện engulfing (tức bản thân hình nến không thêm giá trị ngoài ngữ cảnh).

**Đối chiếu:** F3 (Rejected momentum, dấu return có xu hướng ĐẢO CHIỀU nhẹ, nhất quán 10/10 năm H1) là 1 tín hiệu nền (base rate) ủng hộ HƯỚNG chung "đảo chiều dễ xảy ra hơn tiếp diễn ở khung ngắn" — về mặt hướng, đây là tin tốt cho lớp phương pháp "trade đảo chiều" nói chung hơn là lớp "trade tiếp diễn". Nhưng F3 đo tự tương quan DẤU của return, không phải hình dạng nến cụ thể (pin bar/engulfing) — không phải bằng chứng trực tiếp cho riêng 2 pattern này.

**Cập nhật 2026-07-02 (sau G5, test trực tiếp hình dạng nến):** Không có bằng chứng — pin bar/engulfing tại vùng swing cũ (54.34%) không khác baseline cùng công thức (55.32%), p=0.327. Cả 2 nhóm đều ~55% (cao hơn 50% ngẫu nhiên), gợi ý "fade bóng nến dài hơn" có chút giá trị CHUNG trên mọi bar, nhưng thêm điều kiện hình dạng nghiêm ngặt + vị trí gần swing KHÔNG cải thiện thêm.

**Giữ/loại: LOẠI dạng phát biểu cụ thể** (pin bar/engulfing tại S/R không có edge thêm so với 1 baseline "fade bóng nến" đơn giản hơn) — nhất quán với đánh giá "bằng chứng không đồng nhất" mà chính cộng đồng price-action cũng thừa nhận.

---

## Việc còn thiếu (Phase 5)

**Cập nhật 2026-07-02 — cả 5 candidate (nhóm G) đã test + Cowork verify độc lập:**
1. G1 (equal-highs/lows ICT) — LOẠI cả 2 phần (equal-highs không đặc biệt hơn; "sweep tổng quát" phần lớn là volatility clustering, không phải hiệu ứng đặc thù swing — xem cảnh báo trong `rule_corrections.md`).
2. G2 (Wyckoff Spring/Upthrust, volume thấp) — GIỮ, bằng chứng rõ ràng, thiết kế so sánh sạch (không dính lỗi control như G1).
3. G3 (Wyckoff momentum khung tuần) — trung tính thật sự, không đủ dữ liệu (n=650 tuần) để kết luận theo hướng nào.
4. G4 (Initial Balance chuẩn) — LOẠI, ngược hướng rõ ràng, khớp volatility clustering hơn là "lò xo nén".
5. G5 (candlestick pattern) — LOẠI dạng cụ thể, có gợi ý 1 baseline chung yếu hơn (~55%) chưa test riêng.

Còn lại chưa đụng tới: "Cause and Effect" của Wyckoff (Point & Figure counting), Fibonacci retracement/extension, Value Area migration (Market Profile mục 4b).

**Phase 5 coi như đủ để tổng hợp Phase 6** với những gì đã có — phần còn thiếu (Fibonacci, P&F counting, Value Area migration) là các rule ít trung tâm hơn trong hầu hết phương pháp phổ biến, có thể bổ sung sau nếu Phase 6 cần.

---

---

## Bổ sung 2026-07-05 (Task #54) — Khảo sát phương pháp rộng hơn sau khi domain map A-K đã trưởng thành

Sau chuỗi 6 lần Reject liên tiếp (mọi biến thể "bracket/fade tại 1 mốc thời gian dự đoán trước"), Mduc yêu cầu research chuyên sâu hơn các phương pháp/trường phái trading KHÁC hẳn những gì đã thử — tận dụng việc domain map hiện đã đủ rộng (A-K) để lọc ứng viên qua bộ lọc `confirmed_mechanisms_catalog.md` TRƯỚC khi backtest, thay vì phát minh-rồi-test từng ý tưởng đơn lẻ như trước.

### 6. Seasonality (Calendar effect) — Nhóm L, ĐÃ TEST (xem `hypotheses_to_test.md` Nhóm L)

**Rule của phương pháp:** biến động có tính lặp lại theo lịch — ngày trong tuần (Monday âm/Friday dương do chốt lời phòng ngừa cuối tuần) và tháng trong năm (Tháng 1 tăng mạnh do Tết Nguyên Đán + tái cơ cấu danh mục, Tháng 9 giảm mạnh).

**Đối chiếu + kết quả:** Domain hoàn toàn mới (khác A1-A4 vốn đo theo GIỜ trong ngày). Đã test trực tiếp trên D1 thật 12,5 năm (`analysis/test_group_l1_seasonality.py`, free-look Cowork, không cần Claude Code). Day-of-week: **LOẠI dứt điểm** (không ngày nào có ý nghĩa). Month-of-year (Tháng 1): **⏳ mở** — hướng đúng, gần ngưỡng nhưng không vượt Bonferroni, và suy yếu rõ ở nửa mẫu gần đây (2021-2026) — ứng viên đáng chú ý nhất trong phiên này nhưng chưa đủ để hành động.

**Giữ/loại:** LOẠI day-of-week. Month-of-year (Tháng 1) giữ như 1 open item ưu tiên thấp — cần so sánh cross-asset hoặc thêm dữ liệu trước khi đầu tư backtest EA.

### 7. COT (Commitment of Traders) positioning — Nhóm M, ĐỀ XUẤT ƯU TIÊN CAO NHẤT, CHƯA TEST

**Rule của phương pháp:** Báo cáo CFTC hàng tuần (thứ Sáu, dữ liệu tính đến thứ Ba) cho biết vị thế futures vàng COMEX của từng nhóm trader (Managed Money/quỹ đầu cơ, Commercial/producer-merchant, Non-reportable). Dùng làm chỉ báo NGƯỢC (contrarian): khi Managed Money net long đạt cực trị nhiều năm → cảnh báo quá mua, dễ điều chỉnh; khi gần 0/net short → dễ có đáy. Commercial net short cực trị thường báo đáy giá; Non-Commercial net long cực trị thường báo đỉnh.

**Vì sao đáng ưu tiên hơn các ứng viên khác:** đây là domain THẬT SỰ khác biệt — dữ liệu về VỊ THẾ của người tham gia thị trường thật (không phải suy diễn từ price action như ICT/SMC, không phải lặp lại pattern "đua vào lệnh tại 1 mốc thời gian" đã thất bại 6 lần). Dữ liệu công khai, miễn phí, có sẵn thư viện Python (`cot_reports` trên GitHub, hoặc API CFTC `publicreporting.cftc.gov`) — không cần đợi Claude Code kéo dữ liệu MT5, có thể tự lấy trực tiếp. Lịch sử đủ dài (Legacy Report từ 1986, Disaggregated Report từ 2009) để test qua nhiều chu kỳ thị trường.

**Giới hạn cần lường trước:** (a) tần suất THẤP (1 điểm dữ liệu/tuần) — không phù hợp cho EA scalping H1 hiện tại, sẽ là 1 chiến lược HOÀN TOÀN KHÁC về bản chất (giữ lệnh nhiều ngày-tuần, không phải vài giờ) — cần đặc tả entry/exit riêng, không tái dùng kiến trúc bracket-order hiện có; (b) độ trễ báo cáo (dữ liệu thứ Ba, công bố thứ Sáu — độ trễ 3 ngày, phải tôn trọng khi backtest, không "nhìn trước" dữ liệu); (c) claim "extreme positioning → đảo chiều" cần định nghĩa CỤ THỂ "extreme" là gì (percentile bao nhiêu, so với cửa sổ bao lâu) trước khi test — nếu không sẽ dễ HARKing khi chọn ngưỡng sau khi nhìn thấy kết quả.

**Đã kiểm tra feasibility ngay (2026-07-05):** thử cài `cot_reports` và gọi `cftc.gov` trực tiếp từ sandbox Cowork — bị chặn (`403 Forbidden` qua proxy, xác nhận đây là giới hạn mạng chung của sandbox, không riêng cftc.gov — thử luôn cả google.com cũng lỗi tương tự). **Kết luận: dữ liệu COT public/miễn phí thật, nhưng phải kéo qua Claude Code (máy thật của Mduc, có internet bình thường), không kéo được trực tiếp từ Cowork** — đúng đúng phân công đã có của dự án (Cowork chiến lược/thống kê, Claude Code dữ liệu/code/backtest).

**Đề xuất hành động (propose, don't ask):** đây là ứng viên NÊN LÀM TIẾP THEO cho domain mới. Đã soạn `prompt_claude_code_pull_cot_gold.md` (dán đầy đủ trong chat) — yêu cầu Claude Code kéo dữ liệu COT gold qua thư viện `cot_reports` hoặc trực tiếp CFTC API, định nghĩa ngưỡng "extreme" TRƯỚC KHI nhìn kết quả (percentile 90/10 của z-score net position trên cửa sổ rolling 2-3 năm — chọn trước, tránh HARKing), rồi test tương quan với return D1/tuần sau đó bằng permutation test (đúng phương pháp đã dùng xuyên suốt dự án).

**Kết quả (2026-07-05, Claude Code + Cowork verify độc lập):** 808 tuần COT thật (2011-2026), pool test n=650 tuần (2014-2026), đúng thiết kế pre-registered. **REJECTED** — không tổ hợp nào trong 4 (extreme long/short × cửa sổ 2/3 năm) đạt ý nghĩa (p=0,61-0,92), tương quan thô z-score vs forward return ≈0 (+0,027). Chi tiết đầy đủ: `hypotheses_to_test.md` Nhóm M. **Domain COT đóng lại** — khác 6 lần Reject trước (do trùng pattern-archetype), lần này là hiệu ứng thật sự không tồn tại trên 1 domain độc lập, mới.

### 8. Volume Spread Analysis (VSA) / Order flow / Footprint chart — LOẠI NGAY từ bước feasibility, không test

**Rule của phương pháp:** đọc "dấu chân" của dòng tiền lớn qua mối quan hệ volume-spread-close position trong bar (VSA), hoặc chi tiết hơn — khối lượng khớp tại TỪNG mức giá, tách bên mua chủ động (tại ask) và bên bán chủ động (tại bid) trong 1 bar (footprint/order flow).

**Đối chiếu với domain vật chất (Product Truth — reality precedes design):** đã xác nhận qua research (web search) đây là giới hạn CỨNG không vượt qua được với dữ liệu hiện có, không phải vấn đề phương pháp phân tích — forex spot (bao gồm XAUUSDm qua broker) là thị trường OTC phi tập trung, KHÔNG có sổ lệnh trung tâm; "tick_volume" mà MT5 cung cấp chỉ là số lần báo giá thay đổi từ 1 broker, KHÔNG phải khối lượng giao dịch thật, càng không có breakdown bid/ask theo từng mức giá cần cho footprint. VSA/order flow đúng nghĩa chỉ khả thi trên thị trường futures tập trung (COMEX gold futures) có sổ lệnh thật — không phải trên XAUUSDm spot mà dự án đang giao dịch.

**Giữ/loại: LOẠI hoàn toàn, không test** — đây không phải "chưa đủ bằng chứng" mà là "không có dữ liệu đúng loại cần thiết", nên không đáng dành thời gian thử biến thể nào của VSA/order flow trên dữ liệu hiện có. Nếu muốn theo đuổi lớp domain này thật sự, cần chuyển sang giao dịch futures COMEX (thay đổi hoàn toàn instrument, ngoài phạm vi dự án hiện tại với vốn $200/broker forex).

### 9. Intermarket lead-lag (DXY/real yield dẫn trước gold ở khung ngắn) — vẫn nghẽn ở feasibility dữ liệu, chưa giải quyết

Đã ghi nhận từ phiên trước (`prompt_claude_code_check_dxy_intraday.md`, ưu tiên thấp, chưa hành động): toàn bộ dữ liệu DXY/real yield hiện có chỉ ở tần suất NGÀY, không đủ để test lead-lag ở khung phút/giờ. B1/B3 (Confirmed/Rejected) đã trả lời câu hỏi "tương quan có ổn định không" (không) và "real yield có sạch hơn DXY không" (không) — nhưng CHƯA trả lời câu hỏi khác: "ở khung intraday, DXY có DẪN TRƯỚC gold vài giờ không". Vẫn treo, cần Claude Code kiểm tra khả năng lấy DXY futures intraday qua MT5 broker trước khi biết có đáng làm tiếp không.

### 10. Các phương pháp khác — vẫn deprioritized, không đủ lý do đổi ưu tiên

Giữ nguyên đánh giá cũ: Fibonacci retracement/extension, Elliott Wave, Point & Figure counting (Wyckoff Cause-and-Effect), Value Area migration nhiều phiên (Market Profile 4b) — đều là các rule ít trung tâm hơn hoặc mang tính chủ quan cao (Elliott Wave đặc biệt khó chính thức hóa thành rule đo được khách quan, dễ HARKing khi đếm sóng sau khi đã biết kết quả) so với các ứng viên đã liệt kê ở trên. Không có phát hiện mới nào trong đợt research này đủ để nâng ưu tiên các mục này lên trước COT (mục 7) hoặc trước việc quay lại backtest.

### Tổng kết ưu tiên (Task #54, cập nhật 2026-07-05 — cả COT lẫn DXY lead-lag đã đóng)

1. ~~COT positioning (Nhóm M)~~ — **ĐÃ ĐÓNG, Reject.**
2. ~~DXY/real yield intraday lead-lag (Nhóm N)~~ — **ĐÃ ĐÓNG, Reject** — feasibility thành công (`data/dxy_m5.csv`) nhưng cơ chế không tồn tại ở khung H1 liên quan, dấu tương quan đổi chiều liên tục qua các lag M5 (nhiễu, không phải tín hiệu thật).
3. **Seasonality Tháng 1 (Nhóm L)** — ứng viên MỞ DUY NHẤT còn lại trong toàn bộ domain map A-N, nhưng yếu (không vượt Bonferroni, suy yếu ở out-of-sample) — cần cross-asset check (bạc/DXY) trước khi đầu tư backtest EA, ưu tiên thấp.
4. VSA/order flow — đóng hẳn (giới hạn dữ liệu cứng).
5. Fibonacci/Elliott/P&F/Value Area migration — deprioritized, không đổi.

**Nhận định cấp cao hơn từng domain riêng lẻ (cập nhật sau khi N đóng):** tính cả phiên 2026-07-05, dự án đã test single-signal độc lập qua **14 nhóm domain (A-N)** — tuyệt đại đa số Rejected khi đo bằng PnL/permutation/cross-correlation test thật. Chỉ còn ĐÚNG 1 candidate mở (L-month, đã yếu) trong toàn bộ domain map. Các cơ chế CÒN Confirmed (C1/C2/E3/E4/G2/A1/A3/I2/J1) đều đúng ở tầng MÔ TẢ THỊ TRƯỜNG nhưng CHƯA cơ chế nào tự nó chuyển thành 1 chiến lược PnL dương sau chi phí giao dịch thật khi thử độc lập. **Đây không còn là nghi ngờ mà là bằng chứng đủ mạnh để hành động theo fork đã nêu ở quyết định [2026-07-05] "Nhóm K + G2-PnL":** tìm 1 tín hiệu ĐƠN LẺ trên khung H1 XAUUSD đã chạm giới hạn thực sự (không phải do chọn sai domain hết lần này đến lần khác — đã thử đủ rộng, đủ nhiều loại: session-time, macro, positioning, cross-asset, seasonality, volume, swing structure). **Hướng multi-factor (kết hợp C1 + E4 + G2 thành 1 rule composite) trở thành hướng CHÍNH tiếp theo, không còn là 1 trong nhiều lựa chọn.**

## Sources (bổ sung Task #54)

- [Day-of-the-week effect and January effect examined in gold and silver metals](https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/4996/IMC_2012_02_Kohli.pdf)
- [Gold Price Seasonality: Why January Surges and September Drops](https://copi-tools.com/blog/xauusd-anomaly/)
- [Understanding the CFTC COT Report: A Modern Trader's Guide to Gold Futures Intelligence](https://jinlow.substack.com/p/understanding-the-cftc-cot-report)
- [COT Report for Gold: How to Read Futures Positioning](https://metalorix.com/en/learn/markets-trading/cot-report-for-gold)
- [CFTC Commitments of Traders — Historical Compressed](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm)
- [cot_reports Python library (GitHub)](https://github.com/NDelventhal/cot_reports)
- [Volume Spread Analysis (VSA) for Forex Traders — data limitation discussion](https://www.thinkcapital.com/volume-spread-analysis-vsa-trading-strategy/)
- [A Review of Gold Pricing: Real Interest Rate and U.S. Dollar Index](https://www.researchgate.net/publication/378173204_A_Review_of_Gold_Pricing_Real_Interest_Rate_and_US_Dollar_Index)
- [Intermarket Analysis: Oil, Gold, US Dollar and Stock Market](https://www.researchgate.net/publication/363253707_Intermarket_Analysis_Oil_Gold_US_Dollar_and_Stock_Market)

## Sources

- [What Is a Liquidity Sweep? Stop Hunt Explained (ICT) - SwapHunt](https://swaphunt.dev/articles/liquidity-sweeps-explained)
- [Liquidity Sweep vs Liquidity Run — ICT Smart Money Concepts](https://innercircletrader.net/tutorials/ict-liquidity-sweep-vs-liquidity-run/)
- [What Is the Smart Money Concept and How Does the ICT Trading Strategy Work? | ATAS](https://atas.net/blog/what-is-the-smart-money-concept-and-how-does-the-ict-trading-strategy-work/)
- [Smart Money Concepts (SMC): 12 Core Principals with Trading Guide](https://www.strike.money/technical-analysis/smart-money-concepts)
- [Wyckoff Method - Wyckoff Analytics](https://www.wyckoffanalytics.com/wyckoff-method/)
- [Wyckoff Theory – Principles, Phases, Strategies, and Trading Examples](https://www.strike.money/technical-analysis/wyckoff-method)
- [Understanding the Wyckoff Method: A Comprehensive Guide | Capital.com](https://capital.com/en-int/learn/technical-analysis/the-wyckoff-method)
- [Wyckoff Distribution Trading Guide - Alchemy Markets](https://alchemymarkets.com/education/guides/wyckoff-distribution/)
- [What Is a Wyckoff Distribution? Spot Market Tops Early - B2Broker](https://b2broker.com/news/what-is-a-wyckoff-distribution-a-traders-guide-to-spotting-reversals/)
- [Market Profile Trading Explained: TPO Charts, Value Area, and Day Types | GrandAlgo Blog](https://grandalgo.com/blog/market-profile-trading-explained)
- [How to Use the Initial Balance (Market Profile Hacks & Tricks) - TRADEPRO Academy](https://tradeproacademy.com/how-to-use-the-initial-balance/)
- [Single Prints in Market Profile: Setups & Trend Days | OFL](https://orderflowlabs.com/blogs/theblog/market-profile)
- [Engulfing & Pinbar Candlestick Patterns: How to Identify & Trade Reversals - A1 Trading](https://www.a1trading.com/technical-analysis-course/engulfing-pinbar-candlestick-pattern/)
- [Bullish Engulfing Pattern: The Ultimate Guide - Daily Price Action](https://dailypriceaction.com/blog/how-to-trade-the-bullish-engulfing-pattern/)
