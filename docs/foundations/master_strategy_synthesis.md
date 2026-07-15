# Tổng hợp chiến lược master — mọi phát hiện, tách bạch constraint EA/thị trường, phương pháp áp dụng

**Ngày tạo:** 2026-07-07. **Mục đích tài liệu này:** kết hợp TOÀN BỘ những gì dự án đã học được — cơ chế thị trường (Confirmed/Rejected, nhóm A→Z7b), 24 phương pháp trade phổ biến đã khảo sát, mọi ý tưởng mới (Exploratory) — thành 1 bản đồ DUY NHẤT trả lời 3 câu hỏi: (1) đâu là sự thật thị trường vĩnh viễn, (2) đâu là Reject chỉ vì kiến trúc EA cụ thể (không áp dụng cho thủ công), (3) từ đó chiến lược/phương pháp/nhận định market cuối cùng là gì. Không lặp lại số liệu chi tiết đã có ở `hypotheses_to_test.md`/`decision_log.md`/`confirmed_mechanisms_catalog.md` — tài liệu này là LỚP TỔNG HỢP trên cùng, mọi claim đều trỏ được về nguồn.

**Nguyên tắc đọc:** mỗi dòng dưới đây đều gắn 1 trong 2 câu hỏi bắt buộc — "vì sao Reject" (bản chất thị trường sai, hay chỉ 1 cách thi công cụ thể chết) — vì đây là điểm Mduc nhấn mạnh lại 2 lần: không được phủ nhận mọi thứ chỉ vì 1 bản EA cũ thất bại.

---

## PHẦN I — Toàn cảnh mọi domain đã test (A → Z7b), không sót nhóm nào

### I.1 Còn Confirmed (5 cụm cơ chế, KHÔNG có cụm nào là HƯỚNG)

| Cụm | Nhóm gốc | Cơ chế | Vai trò dùng được |
|---|---|---|---|
| Thời gian | A1, A2b, A3 | Overlap London/NY range/volume cao hơn Á 1,6-1,8x; đỉnh/đáy ngày tập trung 24-25% vào overlap | Tầng 1 — đặt trần conviction |
| Biến động/risk-sizing | C1, C2, C3 | Volatility clustering (GARCH-like); sau sốc lớn biến động kéo dài; \|return\|-volume tương quan dương | Tầng 1 phụ + cơ sở ATR-sizing (không phải SL cứng) |
| Trigger biến động | E3 | Volume spike dẫn trước \|return\| tăng 1-3 kỳ, decay mượt | Tầng 2 — đồng hồ báo thức, KHÔNG cho hướng (xem K1 dưới) |
| Anchoring yếu | E4 | Phản ứng tại mức tròn $10/$50 cao hơn ngẫu nhiên nhưng nhỏ | Tầng 4 — củng cố phụ, không bao giờ là lý do độc lập |
| Biến động sự kiện | E2, I2, J1 | Volume/biến động mở rộng quanh NFP/CPI/FOMC (I2, p<1e-100) và London Gold Fix (J1, p=1,5e-230) | Tầng 2 mạnh hơn E3 thường — cơ hội THẬT duy nhất còn mở, xem Phần IV |
| Vĩ mô tần suất thấp | D1 | NHTW mua ròng không nhạy giá (r=0,02); ETF flow nhạy giá (r=0,67) | Ngữ cảnh nền, không phục vụ quyết định trong ngày |

**Không còn tín hiệu HƯỚNG (directional) nào Confirmed** — đây là kết luận đã đóng dứt điểm 2026-07-07 sau Nhóm Z5/Z5b/Z6 (xem I.3).

### I.2 Rejected — sự thật thị trường (áp dụng MỌI cách tiếp cận, kể cả thủ công)

| Nhóm | Bị bác bỏ | Vì sao đây LÀ sự thật thị trường, không phải lỗi EA |
|---|---|---|
| E1 | Liquidity sweep/stop hunt (giá quét đỉnh/đáy cũ rồi đảo chiều mạnh) | Đo trực tiếp phản ứng giá tại mức cũ CHƯA phá — thấp hơn vùng trống rõ rệt (9,16% vs 13,61%). Không có "đặt lệnh" nào trong phép đo này — thuần túy quan sát hành vi giá, người xem trực tiếp thấy y hệt |
| G1 | "Sweep-and-reverse" tại BẤT KỲ mức giá nào | 2 vòng verify độc lập (decluster + placebo cùng-domain) — toàn bộ hiệu ứng là volatility clustering (C1/C2) đội lốt. Không liên quan cách đặt lệnh |
| F1 | Bất đối xứng phản ứng tin xấu/tốt (loss aversion) | Đo thuần túy độ lớn phản ứng giá sau sốc, không phụ thuộc cách vào lệnh |
| F3 | Momentum/tiếp diễn ngắn hạn 1-3 giờ H1 | Tự tương quan dấu return — đảo chiều nhẹ, nhất quán 10/10 năm. Đây là quan sát thống kê thuần túy trên chuỗi giá |
| G2 | Fade low-volume swing break (Z6) VÀ continuation cùng entry (Z7/Z7b) | Cả 2 hướng khai thác đều test dưới placebo cùng domain (không phải permutation-vs-zero) — G2 percentile 0/200 (fade), Z7 sụp sau 3 kiểm tra sâu (continuation). Placebo dùng ĐÚNG cơ chế thoát của tín hiệu thật, nên không phải lỗi thi công — là filter volume-thấp tự nó chọn sai hướng |
| wick_ratio_down | Nhóm S→Z5/Z5b | Percentile 5,5/200 dưới placebo cùng domain — chỉ là tín hiệu long 1 chiều hấp thụ drift tăng dài hạn gold, không phải edge đặc thù |
| G4 | Initial Balance hẹp = lò xo nén | Đo trực tiếp IB vs rest-range — ngược hướng hoàn toàn |
| G5 | Pin bar/engulfing pattern-matching | Không thêm giá trị so với đo liên tục đơn giản (wick_ratio) |
| Nhóm H | Breakout+volume cao = tiếp diễn tự động | Sau decluster đúng chuẩn — toàn bộ là C1/C2 đội lốt |
| K1 | E3 dùng làm entry sớm (market order, KHÔNG bracket — đã né lỗi EA cố ý) | Tương quan dấu return 3 lag không nhất quán, đổi dấu qua lag — chứng minh trực tiếp E3 CHỈ báo độ lớn, không báo hướng, ngay cả khi loại bỏ hoàn toàn nguy cơ bar-level bias |
| B1 | Gold-DXY correlation cố định 1 chiều | Đo tương quan trượt theo thời gian — không ổn định, có lúc đổi dấu |
| L-dow, L-month | Day-of-week, seasonality tháng 1 | 12,5 năm D1, permutation + Bonferroni + split-half + cross-asset DXY — không ngày/tháng nào đạt ý nghĩa vững |
| M | COT positioning contrarian | Không tổ hợp nào đạt ý nghĩa, tương quan thô ≈0 |
| N | DXY→Gold lead-lag intraday | Dấu đổi chiều liên tục qua 7 lag M5 — dấu hiệu nhiễu thật, không phải cơ chế |
| RSI/Bollinger (Z/Z1) | Fade cực trị oscillator | Tệ hơn CẢ placebo ngẫu nhiên cùng hướng — đúng lúc oscillator báo cực trị, XAUUSD H1 tiếp diễn mạnh hơn trung bình |
| Nhóm Y | "Giữ lệnh lâu hơn" tự động cải thiện kết quả | Placebo random-long CÙNG cơ chế giữ lệnh cho kết quả GẦN NHƯ TRÙNG (3 chữ số thập phân) — đây là market fact quan trọng nhất cho THỦ CÔNG: "cứ giữ thêm sẽ có lời" chỉ là cưỡi lên drift tăng dài hạn gold 2022-2026, không phải kỹ thuật gì đặc biệt — cạm bẫy tâm lý thật, không phải giới hạn EA |

### I.3 Rejected — do kiến trúc EA cụ thể (KHÔNG kết luận gì về thị trường hoặc về khả năng thủ công)

Xem Phần II để phân theo đúng CƠ CHẾ constraint (không chỉ liệt kê theo Nhóm).

### I.4 Chưa đủ mạnh — không Confirm, không Reject (giữ nguyên trạng thái mở, không lặng lẽ quy về 1 phía)

| Nhóm | Vấn đề | Trạng thái |
|---|---|---|
| A2 | Spread Asia > overlap | Nghi ngờ độ tin cậy field MT5 demo — không đủ căn cứ dùng làm filter |
| A4 | Anomaly biên 23h-01h GMT | Chưa out-of-sample |
| F2 | Herding qua volume sau streak | Thiếu artifact kiểm định |
| T1 | Time-series momentum D1, lookback 12 tháng (Moskowitz) | p=0,076 trên N=138 tháng — hướng/độ lớn nhất quán nhưng N có thể quá nhỏ để đạt power. **[Cập nhật 2026-07-08, đã tự verify qua search]** Huang/Li/Wang/Zhou (2020, JFE) xác nhận ĐÚNG hiện tượng này ở cấp học thuật: momentum yếu khi test riêng từng tài sản (asset-by-asset), t-stat pooled "không đáng tin cậy" — p=0,076 của dự án khớp với literature, không phải bất thường riêng. Nguồn dữ liệu dài hơn có thật (FRED GOLDAMGBD228NLBM từ 1968, World Bank Pink Sheet từ 1960, CME GC futures) nếu muốn tăng N re-test sau này. **Cảnh báo:** 1 bảng so sánh Sharpe theo lookback (12M/6M/3W) do research AI cung cấp cùng đợt hóa ra lấy từ nghiên cứu gold futures trên Sàn Thượng Hải (SHFE) — thị trường khác XAUUSD quốc tế (actor/domain mismatch) — KHÔNG dùng bảng đó làm căn cứ chọn lookback mới cho XAUUSD. |
| T2 | Volume-bar thay clock-bar | Confound theo regime, dữ liệu M1 hiện có quá hẹp (3,4 tháng) |
| W, X | Cascade 3 tầng + regime complementarity | Xây trên đúng 2 tín hiệu hướng SAU ĐÓ bị Z5/Z6 đảo ngược — số liệu không còn giá trị, nhưng KIẾN TRÚC kết hợp (không phải số liệu) vẫn là bài học đúng, đã tái sử dụng trong `market_analysis_method.md` |

---

## PHẦN II — Constraint tách bạch theo CƠ CHẾ cụ thể (không chỉ theo Nhóm)

Đây là phần Mduc yêu cầu làm kỹ nhất: **nhiều Reject không phải vì thị trường không có cơ chế, mà vì 1 kiến trúc EA/backtest cụ thể chết — cần gọi tên đúng CƠ CHẾ constraint, vì có RẤT NHIỀU loại khác nhau, không phải 1 loại chung chung.**

### II.1 — Constraint #1: Bar-level OHLC không phân giải đúng thứ tự trong 1 bar (ảnh hưởng 6 lần, 2 domain độc lập)

**Cơ chế:** khi 1 chiến lược đặt lệnh CHỜ TRƯỚC (bracket 2 phía, không biết hướng) tại đúng 1 thời điểm biến động cao dự đoán trước (tin tức/Fix), và cả 2 mức SL/TP cùng bị chạm trong CÙNG 1 bar dữ liệu, backtest Python cấp-bar không biết thứ tự thật (mức nào chạm trước) nên coi là "voided"/bỏ qua. Khi EA thật (hoặc tick data thật) resolve đúng thứ tự, nhóm sự kiện này LUÔN cho PnL âm mạnh (8-43% tùy domain) — Python cấp-bar vô tình loại bỏ đúng nhóm thua lỗ này, thổi phồng edge ảo 5-6 lần.

**Ảnh hưởng:** I1 (continuation), I3 (straddle gốc), I3+buffer-entry, I9 (fade-whipsaw), J (London Fix straddle/fade) — 6 pattern trên 2 domain (I, J) độc lập, cùng chết cùng lý do.

**Vì sao KHÔNG áp dụng cho thủ công:** con người xem biểu đồ trực tiếp lúc tin ra KHÔNG BAO GIỜ cần đặt cả 2 phía "mù" trước — chỉ cần đợi hướng đầu tiên xác nhận thật rồi mới cân nhắc, loại bỏ hoàn toàn nguồn constraint này. **Đây là Loại B kinh điển — cơ chế nền (I2/J1) vẫn Confirmed rất mạnh, chỉ cách khai thác kiểu EA cụ thể chết.**

### II.2 — Constraint #2: Stop cố định theo ATR-multiple, chưa từng đối chiếu vốn thật

**Cơ chế:** toàn bộ pipeline backtest ban đầu kế thừa quy ước SL=2×ATR từ đặc tả EA gốc (Phase 6), dùng xuyên suốt Nhóm G2/O/Q/ML(P,R)/W/X mà KHÔNG kiểm tra ngược bằng $ cụ thể so với vốn $200 thật — mãi tới Nhóm Q (2026-07-05) mới phát hiện: SL=2×ATR ở H1 hiện tại = 23,1% vốn/lệnh, ở D1 = 99,8% vốn/lệnh (gần chắc chắn cháy tài khoản lệnh thua đầu).

**Vì sao KHÔNG phải giới hạn thị trường:** đây thuần túy là bug THIẾT KẾ EA (công thức đóng, tổng quát hóa cho mọi lúc, không phải giới hạn về việc thị trường có edge hay không). **Đã giải quyết dứt điểm ở Giai đoạn 2** (`phase2_conviction_risk_sizing.md`) — thủ công dùng stop theo cấu trúc chart cụ thể (dưới swing low/trên swing high), không dùng bội số ATR chung chung. Không còn là vấn đề mở.

### II.3 — Constraint #3: Exit-rule cơ học cố định (TP fixed/R:R fixed) thay thế thoát động, test TRÊN entry sau này biết là sai hướng

**Cơ chế:** nhiều lần dự án thử thay thế cơ chế thoát động (đảo chiều xác nhận/hết N-bar) bằng 1 công thức đóng: O2 (TP=1,0×/1,5×/2,0×ATR trên G2), Q mục 3-5 (cùng ý tưởng, capital-appropriate), Z3 (R:R cố định 1:1/1:2/1:3 trên wick_ratio_down). **TẤT CẢ đều tệ hơn thoát động gốc.**

**Vì sao chỉ là 1 lớp chẩn đoán hẹp, không phải bằng chứng chống lại thủ công:** cả 4 lần đều test TRÊN 1 entry signal (G2 hoặc wick_ratio_down) mà SAU NÀY (Z6, Z5/Z5b) mới biết là không có giá trị định hướng thật — kết luận đúng của các test này chỉ là "TP/R:R cứng không cứu được 1 entry đã chọn sai hướng từ gốc", KHÔNG chứng minh "thoát theo cấu trúc discretionary (con người quan sát, không theo công thức) sẽ thất bại tương tự" trên 1 setup thật sự tốt. Con người quản lý lệnh theo cấu trúc chart thay đổi (Phase 3), không theo % cố định — chưa từng bị test và bác bỏ.

### II.4 — Constraint #4: Quản lý lệnh động (breakeven/trailing/partial-close) test trên nền tín hiệu đã biết là giả

**Cơ chế:** Z2 (breakeven sau +1R, trailing 1×ATR, chốt 50% tại +1R) test TRÊN wick_ratio_down — A/B gần như không đổi so với baseline, C (chốt 1 nửa) còn TỆ HƠN. Toàn bộ 3 biến thể test trên tín hiệu SAU NÀY biết là artifact (Z5/Z5b).

**Vì sao KHÔNG cấm thủ công dùng breakeven/trailing:** kết luận hẹp — "không cứu được 1 tín hiệu vốn đã không có edge", không phải "breakeven/trailing không bao giờ có giá trị." Nếu Mduc có 1 setup thủ công THẬT tốt (Tầng 3 rõ ràng, không phải wick_ratio_down giả), breakeven/trailing hoàn toàn có thể có giá trị thật — chưa từng bị bác bỏ trên nền hợp lệ.

### II.5 — Constraint #5 (cạm bẫy KHÁI NIỆM quan trọng nhất cho THỦ CÔNG, không phải EA): "giữ lệnh nếu đà còn tốt" là 1 cược hướng trần trụi đội lốt kỹ thuật quản lý lệnh

**Cơ chế:** Z4 mã hóa đúng ý "tiếp tục theo dõi, giữ nếu đà còn tăng" — kết quả ban đầu rất đẹp (R gộp +0,0286R, R ròng gần hòa vốn) nhưng placebo bắt buộc (long ngẫu nhiên áp ĐÚNG quy tắc extend) cho kết quả CÒN TỐT HƠN tín hiệu thật (+0,0392R). Quy tắc "giữ nếu đà tốt" hóa ra chỉ là 1 phiên bản khác của time-series momentum/trend-following dài hạn (T1) — không phải kỹ thuật quản lý lệnh trung lập.

**Vì sao đây KHÔNG phải constraint EA mà là cảnh báo THẬT cho chính Mduc:** đây là loại lỗi con người discretionary DỄ MẮC HƠN EA — "cảm thấy đà còn tốt nên giữ thêm" là đúng cơ chế disposition effect/momentum bias tự nhiên của não người (Seven Stages Stage 7 — Evaluate). Khi Mduc tự thấy mình đang "giữ lệnh vì đà còn tốt", cần tự hỏi: đây là 1 lý do kỹ thuật mới thật (invalidation chưa xảy ra, theo đúng pre-commitment Giai đoạn 3), hay là chính cạm bẫy Z4 vừa phơi bày (1 cược hướng mới, chưa qua kiểm chứng, ngụy trang thành "quản lý lệnh")? Đây là 1 trong số ít phát hiện Reject của dự án áp dụng MẠNH HƠN cho thủ công so với EA.

### II.6 — Constraint #6: Kết hợp cơ học nhiều feature (ML/AND-filter) không tìm ra giá trị — vì KHÔNG CÓ gì đáng kết hợp, không phải vì kỹ thuật kết hợp kém

**Cơ chế:** O (G2+E4 AND-filter), P (Logistic Regression + Random Forest classifier), R (ML regression) đều thử kết hợp CƠ HỌC nhiều Confirmed-feature thành 1 quyết định — tất cả thất bại. Ban đầu chẩn đoán là "kỹ thuật kết hợp/mô hình chưa đủ tinh vi." Sau Z5/Z6 (đảo ngược G2, wick_ratio_down), hiểu đúng lý do: **không phải kỹ thuật ML/AND-filter kém, mà vì KHÔNG CÓ tín hiệu hướng thật nào tồn tại để kết hợp** — kết hợp 0 với 0 vẫn ra 0, bất kể thuật toán tinh vi đến đâu.

**Ý nghĩa cho thủ công:** đừng kỳ vọng "kết hợp nhiều chỉ báo kỹ thuật cùng lúc" tự nó tạo ra edge nếu từng mảnh riêng lẻ không có giá trị định hướng — đây là bài học ĐÃ ĐÚNG cho cascade `market_analysis_method.md` (Tầng 3 phải do con người lấp, không có mảnh cơ học nào để "kết hợp" nữa).

### II.7 — Constraint #7 (thêm 2026-07-10, rút ra từ vòng nghiên cứu ICT/SMC): backtest cơ học chỉ test được phần RULE, KHÔNG BAO GIỜ test được phần NHẬN ĐỊNH THỊ TRƯỜNG đứng trước rule — áp dụng NGƯỢC LẠI cho mọi Reject đã có, không riêng ICT

**Cơ chế:** mọi backtest, dù đơn giản (1 rule cố định) hay đã cố gate bằng biến ngữ cảnh thật (Test 1/Test 2 vòng combo ICT 2026-07-10 — gate sweep/OB bằng absorption mục 3b, E3, session overlap), đều phải nén "nhận định thị trường" thành 1 công thức hữu hạn chiều, cố định. Con người có kinh nghiệm KHÔNG làm vậy — họ tổng hợp nhiều mảnh ngữ cảnh cùng lúc, có trọng số thay đổi theo tình huống, tích luỹ qua lặp lại nhiều lần (đây chính là bản chất "kinh nghiệm": pattern recognition đã được chiêm nghiệm đủ lâu để biết KHI NÀO dùng cái này, khi nào dùng cái kia — không phải trực giác huyền bí). Đây LÀ đúng cơ chế đã phát hiện ở `market_first_principles.md` mục 4 qua khủng hoảng `scalp_range_revert` (rule hình học fail vì thiếu bước "actor nào đang chi phối"), giờ tổng quát hoá thành 1 constraint chính thức.

**Hệ quả bắt buộc khi đọc BẤT KỲ Reject nào (không riêng ICT) — 2 tầng kết luận phải tách bạch, không gộp:**
1. "Rule tự động (không gate) không có edge" — backtest trả lời được, đã trả lời cho toàn bộ Phần I.2.
2. "Rule + N biến ngữ cảnh cụ thể đã thử (E3/session/absorption/v.v.) không có edge" — backtest trả lời được TRONG PHẠM VI đã gate, đã trả lời cho ICT (Test 1/2 combo).
3. "Rule này vô giá trị ngay cả khi 1 người kinh nghiệm đọc trực tiếp, tổng hợp toàn bộ ngữ cảnh không mã hoá được" — **backtest KHÔNG BAO GIỜ trả lời được câu này**, bất kể gate thêm bao nhiêu biến. Đây không phải lỗ hổng kỹ thuật cần vá thêm test — là giới hạn CỐ HỮU của phương pháp backtest. Câu duy nhất trả lời được bằng forward-log thật (Giai đoạn 4), không phải bằng test thêm.

**Sai lầm cần tránh (đã mắc phải khi báo cáo ICT lần trước, Mduc chỉ ra đúng):** trình bày kết luận "Reject" mà không tách rõ 3 tầng trên, khiến người đọc phải tự đoán/hỏi lại xem đâu là giới hạn backtest, đâu là bản chất thị trường sai. Từ nay, MỌI báo cáo Reject/Confirm phải tự gắn nhãn rõ đang trả lời tầng nào trong 3 tầng trên.

**Ý nghĩa tích cực, không phải "công cốc":** toàn bộ nghiên cứu pattern chi tiết đã làm (E1/G1/OB/FVG/OTE/G2/RSI-BB...) — dù KHÔNG mảnh nào dùng được như rule tự động — vẫn là NGUYÊN LIỆU THÔ cần thiết cho tầng 3 ở trên: Mduc biết pattern nào đã bị bác bỏ dưới dạng máy móc, hiểu TẠI SAO (lý do domain-level cụ thể, không phải "vì test ra số xấu"), từ đó tự phán đoán được khi nào 1 ý tưởng trong số đó đáng chú ý trong 1 bối cảnh cụ thể — đúng như cách 1 trader kinh nghiệm lâu năm thực sự học được nghề: qua tiếp xúc lặp lại với chính các pattern này, không phải nhờ 1 công thức. Đây là lý do yêu cầu ban đầu "nghiên cứu sâu, luận ra pattern" là ĐÚNG đắn ngay từ đầu — sản phẩm cuối không phải 1 rule, mà là nền tảng hiểu biết để Tầng 3 (`market_analysis_method.md`) có gì để dựa vào khi đọc trực tiếp.

**Tổng kết Phần II:** trong 7 cơ chế constraint kể trên, chỉ **Constraint #1** (bar-level bias) là THỰC SỰ chỉ ảnh hưởng EA và mở ra cơ hội thủ công thật (Phần IV). Constraint #2 đã sửa dứt điểm. Constraint #3, #4 chỉ hẹp lại phạm vi kết luận (không cấm thủ công, chỉ chưa chứng minh được gì thêm). Constraint #5 thực ra là cảnh báo THỦ CÔNG áp dụng MẠNH hơn EA. Constraint #6 hội tụ về market fact (không có gì để kết hợp) chứ không còn là giới hạn kỹ thuật thuần túy. **Constraint #7 áp dụng cho TOÀN BỘ 6 constraint trước và mọi Reject trong Phần I.2** — mọi kết luận Reject trong tài liệu này chỉ bác bỏ được "rule tự động" (có hoặc không gate bằng biến ngữ cảnh cụ thể đã thử), KHÔNG bác bỏ được giá trị của 1 người kinh nghiệm đọc trực tiếp — đây chính là lý do domain-level (không phải lựa chọn tuỳ ý) vì sao Phần V phải là cascade bán-discretionary với Tầng 3 do con người lấp.

---

## PHẦN III — 24 phương pháp trade phổ biến, đối chiếu ngắn gọn (đầy đủ ở `research_trading_methods_landscape.md`)

13/19 khái niệm cốt lõi có thể test đã được dự án tự kiểm chứng bằng dữ liệu XAUUSD thật (không suy diễn từ nguồn ngoài). Không phương pháp phổ biến nào Confirmed VÀ đủ lớn vượt chi phí Standard $200.

- **Bác bỏ trực tiếp bằng dữ liệu riêng:** ICT/SMC liquidity sweep (E1, G1), Market Profile Initial Balance (G4), candlestick folklore (G5), Turtle/MA-crossover continuation ở H1 (F3, ngược hướng), RSI/Bollinger mean-reversion (Z1), COT (M), DXY lead-lag (N), seasonality (L-dow/L-month).
- **Cơ chế Confirmed, mọi cách khai thác Reject (Constraint #1):** news/economic calendar (I), London Fix (J).
- **Chặn bởi giới hạn vật chất, không phải ý tưởng sai:** order flow/Footprint/DOM (không có Level 2 ở MT5 Standard), stat arb/pairs (vốn $200 không đủ mở 2 chân lệnh).
- **Không thể test theo thiết kế:** Elliott Wave (unfalsifiable), Harmonic/Fibonacci (nền tảng tỷ lệ đã bác bỏ ngoài).
- **Actor-mismatch, không phải thiếu bằng chứng:** VWAP làm tín hiệu bán lẻ (thiết kế cho benchmark thực thi tổ chức lớn).
- **Phản bác toán học trực tiếp, không cần test:** Grid/Martingale.
- **Đã áp dụng ĐÚNG tinh thần, không phải chưa thử:** Multi-timeframe/Triple Screen (Nhóm W — kiến trúc đúng, số liệu build trên tín hiệu sau này bị đảo ngược), Session/kill-zone (A1/A3, Confirmed).
- **Học thuật vững nhất nhưng chưa replicate trên riêng gold:** time-series momentum (T1, p=0,076) — literature (Huang/Li/Wang/Zhou 2020) xác nhận đây là hạn chế thống kê đã biết ở cấp tài sản đơn lẻ, không phải bất thường của riêng dự án; dữ liệu dài hơn có sẵn (FRED/World Bank/CME) nếu muốn re-test.
- **Chưa test, học thuật ủng hộ CÓ tồn tại nhưng nguồn gốc tự phủ nhận giá trị thực chiến:** chart pattern hình học cổ điển (H&S) — Lo/Mamaysky/Wang (2000) và Savin/Weller/Zvingelis (2007, đã tự verify) xác nhận H&S có sức dự báo thống kê thật (5-7%/năm risk-adjusted), NHƯNG chính SWZ (2007) kết luận "little or no support for the profitability of a stand-alone trading strategy" — dự báo có thật không đồng nghĩa chiến lược độc lập có lời. Ưu tiên THẤP, chỉ đáng làm nếu đọc kỹ được TẠI SAO stand-alone thất bại trước khi code hóa.

---

## PHẦN IV — Cơ hội có cơ chế nền thật, nhưng khả năng thực thi tại vốn $200 đáng ngờ (cập nhật 2026-07-08 sau research độc lập + tự verify)

**Theo dõi phản ứng thủ công quanh sự kiện tin tức vĩ mô (NFP/CPI/FOMC/Claims/PPI/Retail — I2) và London Gold Fix (10:30/15:00 London — J1).**

- Cơ chế nền: Confirmed RẤT mạnh (p<1e-100 và p=1,5e-230), chưa từng bị nghi ngờ ở bất kỳ vòng verify nào.
- Lý do EA chết: Constraint #1 (Phần II.1) — cần đặt lệnh mù cả 2 phía trước khi biết hướng, đúng cấu trúc bị bar-level bias phá hủy.
- Lý do thủ công KHÔNG dính constraint này: Mduc (qua Cowork/Claude Code phân tích trực tiếp) xem hướng phản ứng ĐẦU TIÊN thật rồi mới cân nhắc vào lệnh — loại bỏ hoàn toàn nhu cầu "đặt lệnh mù."

**[Cập nhật 2026-07-08 — hạ mức lạc quan, KHÔNG đóng hẳn]** Một research AI độc lập được giao khảo sát chất lượng thực thi retail (Exness Standard) quanh tin lớn — Cowork đã tự verify lại 2 con số cụ thể qua trang chính thức Exness Help Center (Higher Margin Requirements) và phát hiện báo cáo gốc có 2 sai lệch: (1) cửa sổ HMR thật là 15 phút trước + **90 GIÂY** sau tin (báo cáo gốc ghi nhầm 5 phút), (2) đòn bẩy trong HMR cho XAU là **khoảng 1:200–1:1000** (không phải mức cố định 1:200 như báo cáo gốc suy diễn). Sau khi sửa 2 điểm này, kết luận tổng thể của research (spread giãn mạnh + slippage thật trên lệnh market order + không có "slippage-free" cho market order, chỉ áp dụng cho pending order) **vẫn đứng vững về mặt CƠ CHẾ**, nhưng các con số $ cụ thể (spread ~80 pip, slippage ~30 pip, tổng ~$1,10/lệnh 0.01 lot) đến từ nguồn thứ cấp (blog/podcast dạy trade), CHƯA phải dữ liệu gốc đã verify — **[Exploratory, chưa kiểm chứng bằng dữ liệu/lệnh thật]**, không phải [Confirmed].

- **Đánh giá lại độ ưu tiên:** đây KHÔNG còn là "cơ hội thật duy nhất đáng làm ngay" như đánh giá ban đầu — chi phí vi cấu trúc (spread giãn + slippage) trên vốn $200/lot 0.01 nhiều khả năng ăn 1 phần đáng kể biên lợi nhuận lý thuyết, dù không đến mức chắc chắn "hoàn toàn KHÔNG khả thi" như research AI kết luận (kết luận đó dựa 1 phần vào 2 số liệu HMR đã sai). **Trade-off đã chọn:** không đầu tư thêm effort nghiên cứu sâu domain này ngay bây giờ; nếu muốn kiểm chứng, cách ĐÚNG duy nhất là 1 lần thử thật RẤT NHỎ (trong ngân sách $40, trần $15/lệnh đã có) quanh 1 sự kiện tin cụ thể, ghi nhận CHÊNH LỆCH GIÁ THẬT lúc entry so với giá lý thuyết trước tin — không suy luận thêm từ backtest hay số liệu thứ cấp.
- Đã có hạ tầng: Giai đoạn 1 (context snapshot có mục "trước tin vĩ mô lớn" trong bảng trigger), Giai đoạn 5 (`phase5_alerting_when_to_check_in.md` mục 1), 2 nhắc nhở tự động đã đặt cho CPI (14/7/2026) và FOMC (29/7/2026) — mục đích giờ là QUAN SÁT chi phí thực thi thật (spread/slippage lúc đó), không phải kỳ vọng vào lệnh có lời ngay.
- **Giới hạn trung thực:** cơ chế nền (biến động tăng quanh tin) vẫn là phát hiện vững nhất dự án. Câu hỏi còn mở KHÔNG phải "cơ chế có thật không" (có) mà là "chi phí thực thi tại $200/Standard có ăn hết edge không" (chưa biết chắc, ước tính ban đầu nghiêng về "có ăn đáng kể" nhưng dựa trên nguồn thứ cấp). Kiểm chứng ĐÚNG cách duy nhất: quan sát trực tiếp 1-2 lần tại CPI/FOMC sắp tới, không phải suy luận thêm từ tài liệu.

**Không còn cơ hội mở nào khác đáng ưu tiên ngay** — G2 (cả 2 hướng), wick_ratio_down, RSI/Bollinger, seasonality, COT, DXY lead-lag đều đã đóng dứt điểm bằng bằng chứng thật (không phải do EA). Chart pattern hình học cổ điển (H&S/triangle) vẫn là khoảng trống chưa test — xem ghi chú Phần III cập nhật 2026-07-08.

**Sửa quy trình quan trọng (phát hiện thật 2026-07-08 tối, từ chính 1 lần thử sniper_micro thất bại vì độ trễ phân tích, xem `market_analysis_method.md` mục 8 + case 13/14 `no_trade_log.csv`):** Mduc chỉ ra đúng — nếu đợi tin ra RỒI MỚI phân tích phản ứng, thời gian đọc dữ liệu + tính SL/TP + viết Decision Memo (vài phút) đã đủ để giá chạy qua vùng vào lệnh hợp lý, đúng bài học độ trễ vừa gặp ở quy mô M1. Quy trình ĐÚNG cho I2/J1 (Phần IV) phải là **chuẩn bị TRƯỚC khi tin ra**, không phải phân tích SAU khi giá đã phản ứng mạnh:
1. **Trước tin (30-60 phút):** xác định sẵn (a) cấu trúc đa khung hiện tại (D1/H4/M15, hướng nào đang chiếm ưu thế trước tin), (b) các mức kháng cự/hỗ trợ quan trọng CẢ 2 phía giá hiện tại (không chỉ phía đang nghiêng), (c) bối cảnh kỳ vọng thị trường đang định giá gì cho sự kiện đó (vd: xác suất hike/cut theo CME FedWatch hoặc tương đương, dot plot/kỳ họp gần nhất nói gì) — bước (c) này là bước MỚI thêm 2026-07-08, cần 1-2 lượt WebSearch nhanh trước khi tin ra, không phải chỉ nhìn chart.
2. **Soạn sẵn 2 nhánh kịch bản (không phải 1):** nếu tin ra theo hướng A (vd: hawkish hơn kỳ vọng) → dự kiến giá phản ứng hướng nào, mức nào cần phá để xác nhận, SL/TP tham khảo đặt sẵn; nếu tin ra hướng B (dovish hơn) → tương tự nhánh ngược lại. Cả 2 nhánh soạn TRƯỚC khi tin ra.
3. **Lúc tin ra:** việc AI cần làm chỉ là XÁC NHẬN giá đang khớp nhánh nào (có phá đúng mức đã định trước, có volume thật đi kèm không) — KHÔNG phân tích lại từ đầu. Đây là cách duy nhất tránh độ trễ đã gặp.
4. Áp dụng ngay cho CPI (14/7/2026, xem scheduled task `xauusd-cpi-jul14-reminder`) và FOMC statement (29/7/2026, `xauusd-fomc-jul29-reminder`) — chuẩn bị bước (1)+(2) TRƯỚC giờ tin khoảng 30-60 phút, không đợi tin ra mới bắt đầu.

**Kết quả lần thử THẬT đầu tiên (FOMC Minutes 16-17/6, công bố 18:00 UTC 2026-07-08 — xem case 15/16 `no_trade_log.csv`):** quy trình chuẩn bị trước hoạt động đúng thiết kế (2 nhánh kịch bản soạn sẵn, lúc tin ra chỉ cần đối chiếu chứ không phân tích lại từ đầu — nhanh hơn hẳn cách cũ). NHƯNG kết quả quan sát: (a) bản thân nội dung tin lần này đã mơ hồ ngay từ đầu (hawkish tông nhưng xác suất hike tháng 9 chỉ 50-55%, mâu thuẫn với báo cáo việc làm yếu) nên không có nhánh nào rõ để chọn; (b) phản ứng giá cũng mờ nhạt tương ứng — không nến nào phá dứt khoát qua 1 trong 2 mức đã định trước, dù đã giật lên rồi tụt lại nhiều lần quanh vùng $4,075. **Bài học cập nhật cho Phần IV:** ngay cả khi CHUẨN BỊ đúng cách, không phải sự kiện tin Confirmed nào cũng cho ra phản ứng đủ dứt khoát để trade — chất lượng chuẩn bị không đảm bảo chất lượng tín hiệu, 2 việc độc lập nhau. Cũng phát hiện thêm 1 dấu hiệu bổ trợ hữu ích: so sánh volume H1 đoạn phản ứng (16:00-18:00 UTC) với đoạn trước đó cho thấy volume yếu hơn rõ rệt (~38% thấp hơn) dù giá vẫn nhích lên — dấu hiệu Wyckoff effort-vs-result cảnh báo khả năng "bull trap" hơn là đảo chiều thật, dùng bổ trợ chứ không thay thế yêu cầu phá mức xác nhận.

---

## PHẦN V — Chiến lược & phương pháp áp dụng cuối cùng

**Cấu trúc:** cascade 4 tầng theo vai trò cấu trúc riêng biệt (KHÔNG cộng dồn phẳng — bài học `feedback_role_cascade_not_flat_combination.md`, mắc lỗi 2 lần trong dự án trước khi sửa đúng). Đặc tả đầy đủ, không lặp lại ở đây: **`market_analysis_method.md`**.

- **Tầng 1 (KHI NÀO, đặt trần):** A1/A3 session overlap + C1/C2 volatility regime.
- **Tầng 2 (TRIGGER):** E3 volume spike (đồng hồ báo thức, không cho hướng — xem K1, Phần I.2) + trường hợp mạnh hơn: trước tin/Fix đã biết (I2/J1, Phần IV).
- **Tầng 3 (HƯỚNG, lõi — chỗ AI+con người lấp vào vì không còn mảnh cơ học nào Confirmed):** cấu trúc đa khung D1→H4→M15 (swing HH/HL, `swing_utils.py`) + effort-vs-result Wyckoff (đọc bổ trợ, cơ chế = E3/C1-C3) + cảnh báo đọc wick/nến bằng trực giác có thể sai hướng (Nhóm S) + danh sách tránh có nguồn (ICT/SMC, Elliott, Harmonic/Fib, VWAP-bán lẻ, RSI/BB, Grid/Martingale).
- **Tầng 4 (XÁC NHẬN/LỌC, veto-only):** tự-kiểm đối chiếu Phần I.2/II + E4 mức tròn (củng cố nhẹ, không bao giờ tự sinh ý tưởng).

**Nối vào quyết định thực thi:** Giai đoạn 1 (bối cảnh sống) → Giai đoạn 2 (size lệnh theo Mức conviction, cascade không cộng dồn) → Giai đoạn 3 (pre-commitment + debias disposition effect, đặc biệt cảnh giác Constraint #5) → Giai đoạn 4 (forward-log, cách kiểm chứng ĐÚNG cho quyết định thủ công, không phải backtest) → Giai đoạn 5 (biết khi nào cần vào nhắn AI — tách detection/interpretation).

---

## PHẦN VI — Nhận định thị trường hiện tại (bối cảnh, KHÔNG phải tín hiệu giao dịch)

**Cấu trúc dữ liệu đã audit (2026-07-07):** `xauusd_h1.csv` sạch, cross-check 4 mốc lịch sử độc lập khớp nguồn công khai. Giai đoạn 2022-2026 có drift tăng dài hạn đặc biệt mạnh (chiến tranh Nga-Ukraine 2022, khủng hoảng ngân hàng 2023, rally lên $3000+, ATH 1/2026 $5595 rồi crash vì xung đột Iran 1-3/2026) — bất kỳ kết luận nào dựa nhiều vào giai đoạn này cần đọc thận trọng (đúng cảnh báo đã lặp lại ở Nhóm Y, Z4, S).

**Driver vĩ mô dài hạn (học thuật vững về HƯỚNG, KHÔNG dùng làm rule ngắn hạn — Loại A, đã Reject dùng ngắn hạn ở B1/B3):** vàng là tài sản zero-yield — real yield (TIPS 10Y) tăng = chi phí cơ hội giữ vàng tăng = áp lực giảm giá; NHTW mua ròng/USD yếu/rủi ro tài khóa hỗ trợ giá tăng. Đây là domain vĩ mô CHẬM (tháng-quý), sai actor-timescale nếu dùng làm rule H1/ngày.

**Giá hiện tại (~7/2026):** khoảng $4180 (theo dữ liệu snapshot Giai đoạn 1, 2026-07-07). Đọc con số này CHỈ như bối cảnh — không có tín hiệu hướng cơ học nào để diễn giải nó, đúng kết luận Phần I.1: mọi Confirmed hiện tại chỉ nói về THỜI ĐIỂM/BIẾN ĐỘNG, không nói về HƯỚNG. Hướng chỉ đến từ Tầng 3 (đọc đa khung thủ công, Phần V), không có công thức nào thay thế.

---

## PHẦN VII — Giới hạn trung thực & bản đồ tài liệu

**Trung thực về những gì tài liệu này KHÔNG làm được:** đây là bản đồ TỔNG HỢP những gì đã kiểm chứng — không tạo ra tín hiệu mới, không đảm bảo Tầng 3 (đọc thủ công) sẽ có lời. Giá trị thật: (1) không lặp lại 30+ nhóm test đã Reject dứt điểm, (2) phân biệt đúng Reject-vì-thị-trường (không thử lại) khỏi Reject-vì-EA (đáng thử lại dạng thủ công — chỉ còn Phần IV), (3) tổng hợp phương pháp đọc thị trường thành 1 cascade dùng được ngay.

**Bản đồ tài liệu chi tiết (không lặp số liệu ở đây, tra khi cần):**
- Số liệu đầy đủ từng nhóm: `hypotheses_to_test.md` (A→Z7b), `decision_log.md` (lịch sử quyết định theo ngày)
- Bảng tra nhanh Confirmed/Rejected: `confirmed_mechanisms_catalog.md`
- Tường thuật lịch sử các nỗ lực xây chiến lược: `research_summary.md`
- Phân loại Reject theo constraint gốc (bản đầu, ít chi tiết hơn Phần II ở đây): `ea_reject_reclassification_for_manual.md`
- Khảo sát 24 phương pháp phổ biến có nguồn: `research_trading_methods_landscape.md`
- Phương pháp đọc thị trường (cascade 4 tầng, đặc tả đầy đủ): `market_analysis_method.md`
- Hệ thống thủ công+AI 5 giai đoạn: `phase1_pretrade_decision_framework.md` → `phase5_alerting_when_to_check_in.md`
- Nhật ký lệnh thật (trống, sẵn sàng dùng): `trade_journal.csv`
