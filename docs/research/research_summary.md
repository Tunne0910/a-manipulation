# Tổng hợp nghiên cứu XAUUSD/forex — Tài liệu tham khảo lâu dài

**Cập nhật lần cuối: 2026-07-07 (bản 2 — ĐẢO NGƯỢC wick_ratio_down).** Sau khi soát lại bằng phép kiểm placebo-cùng-domain chưa từng áp dụng cho baseline gốc (Nhóm Z5/Z5b/Z6), cả 2 tín hiệu HƯỚNG duy nhất của dự án (G2, wick_ratio_down) đều KHÔNG còn Confirmed — xem mục 4.6 (cập nhật) và mục 8. Mọi câu "G2/wick_ratio_down là tín hiệu hướng thật nhưng net âm" trong các mục dưới đây (viết trước 2026-07-07 chiều) đã LỖI THỜI — giữ nguyên văn để giữ lịch sử suy luận, nhưng đọc cùng phần cập nhật ngay bên dưới mỗi mục. Đây là tài liệu TỔNG HỢP, không thay thế các file chi tiết (`decision_log.md`, `hypotheses_to_test.md`, `confirmed_mechanisms_catalog.md`, `rule_corrections.md`, `phase5_method_filter.md`) — mục đích là cho bất kỳ ai (kể cả chính dự án này trong tương lai) đọc file NÀY trước để nắm bức tranh toàn cảnh trong vài phút, rồi mới đi sâu vào file chi tiết nếu cần. Không lặp lại số liệu đầy đủ ở đây — chỉ giữ kết luận + trỏ nguồn.

## 1. Bối cảnh dự án

Mục tiêu ban đầu: xây EA (Expert Advisor) giao dịch XAUUSD tự động trên MT5, vốn thật **$200**, đòn bẩy **1:1000**, lot tối thiểu 0,01. Phương pháp tiếp cận: **bottom-up, evidence-first** — hiểu cơ chế/tâm lý/thống kê thị trường bằng dữ liệu thật trước, đối chiếu với các phương pháp trading nổi tiếng (ICT/SMC, Wyckoff, Market Profile...) sau, thay vì copy 1 phương pháp có sẵn rồi tin theo. Toàn bộ quá trình dùng kỷ luật Confirm/Reject dựa trên permutation test + verify độc lập bằng raw data (xem mục 6).

Chia vai trò: **Cowork** (phiên làm việc này) — chiến lược, thống kê, verify, research, quyết định hướng đi. **Claude Code** (máy thật của Mduc, có MT5/Python) — kéo dữ liệu, viết code MQL5, chạy backtest/Strategy Tester.

## 2. Cơ chế thị trường đã CONFIRMED (đúng, có bằng chứng thật)

Đây là những gì đã học được là THẬT về hành vi giá XAUUSD — độc lập với việc có xây được chiến lược giao dịch từ đó hay không (xem mục 4 vì sao phần lớn KHÔNG chuyển thành chiến lược được).

| Nhóm | Cơ chế | Effect size / bằng chứng | Ghi chú |
|---|---|---|---|
| A1, A3 | Phiên London/NY overlap có range/volume cao hơn Á (1,762x); đỉnh/đáy ngày tập trung vào overlap (24-25% vs kỳ vọng 16,7%) | p rất nhỏ, n lớn | Cấu trúc thời gian trong ngày — dùng làm bộ lọc ngữ cảnh, không phải tín hiệu độc lập |
| C1, C2 | Volatility clustering (GARCH-like) — biến động cao kéo dài nhiều kỳ sau cú sốc | ACF(\|return\|) dương nhiều lag | Cơ sở cho ATR-based sizing — nhưng bản thân không phải tín hiệu HƯỚNG |
| C3, E3 | tick_volume tương quan dương với \|return\|; volume spike DẪN TRƯỚC biến động 1-3 kỳ | r=0,45 (C3); decay mượt 0,345→0,236→0,202→0,169 (E3) | Dự báo ĐỘ LỚN biến động rất tốt — nhưng KHÔNG dự báo được HƯỚNG (xem Nhóm K, mục 4) |
| E4 | Phản ứng mạnh hơn tại mức giá tròn ($10/$50) so với mức ngẫu nhiên | +0,65 đến +1,8 điểm % | Effect THẬT nhưng rất nhỏ — không đủ làm tín hiệu độc lập |
| G2 | Swing bị phá VỚI VOLUME THẤP → tỷ lệ đảo chiều trong 5 bar cao hơn rõ rệt (Wyckoff Spring/Upthrust) | 59,86% vs 50,64%, p=1,7e-24 | **Phát hiện gốc (tỷ lệ, trong-mẫu) vẫn đúng** — nhưng khi biến thành chiến lược fade (R-multiple), Nhóm Z6 (2026-07-07) cho thấy percentile 0/200 dưới placebo cùng domain — xem mục 4.6 |
| I2 | Biến động mở rộng mạnh quanh giờ tin vĩ mô (NFP/CPI/FOMC/Claims/PPI/Retail) | p<1e-100, generalize qua 6 loại tin | Cơ chế rất vững — nhưng 4 cách khai thác khác nhau đều Reject (mục 4) |
| J1 | Biến động mở rộng quanh giờ London Gold Fix (PM 15:00 London) | p=1,5e-230 | Domain hoàn toàn mới, độc lập I2/C1/C2 — nhưng pattern khai thác cũng Reject |

## 3. Cơ chế đã REJECTED (kiểm chứng là SAI hoặc không tồn tại)

| Nhóm | Cơ chế bị bác bỏ | Vì sao quan trọng |
|---|---|---|
| E1, G1 | ICT/SMC "liquidity sweep" — giá quay lại quét đỉnh/đáy cũ rồi đảo chiều mạnh | Bị bác bỏ 2 lần độc lập, kể cả sau decluster + placebo cùng-domain — hiệu ứng ban đầu tưởng thật hóa ra chỉ là volatility clustering (C1/C2) đội lốt |
| F1, F3 | Loss aversion bất đối xứng phản ứng tin xấu/tốt; momentum/tiếp diễn ngắn hạn (thực ra là mean-reversion nhẹ) | Bác bỏ trực tiếp giả định nền tảng của nhiều phương pháp trend-following |
| G4 | Market Profile "Initial Balance hẹp = lò xo nén" | Ngược hướng hoàn toàn khi đo đúng định nghĩa chuẩn |
| G5 | Candlestick pattern (pin bar/engulfing) tại vùng S/R | Không có edge thêm so với baseline "fade bóng nến dài" đơn giản |
| Nhóm H | High-volume breakout continuation (mọi khung H1/M5/M1) | Sống sót ban đầu nhưng RỚT HẲN sau khi phát hiện lỗi decluster (overlap sự kiện) — bài học phương pháp lớn nhất của giai đoạn giữa dự án |
| L-dow | Day-of-week effect (Monday âm/Friday dương) | Không có ý nghĩa trên 12,5 năm D1 — bác bỏ 1 "lore" phổ biến khác |
| M | COT positioning (vị thế futures cực trị → đảo chiều) | Domain hoàn toàn mới (không phải price-action) — vẫn không có tín hiệu |
| N | DXY → Gold lead-lag intraday | Feasibility thành công (data có sẵn) nhưng cơ chế không tồn tại ở khung H1 |
| S | wick_ratio (Don Norman, hướng "fade/đảo chiều" đã hypothesize) | Dẫn xuất ĐÚNG chuỗi Seven Stages (khác G5) — ban đầu tưởng Confirmed là micro-edge thật (lặp lại độc lập ở H1 và M15) nhưng **Nhóm Z5/Z5b (2026-07-07) ĐẢO NGƯỢC: R gộp thật chỉ nằm percentile 5,5 trong placebo cùng domain (random long, cùng cơ chế thoát) — 94,5% random long còn tốt hơn** — là artifact của drift dài hạn gold, không phải edge đặc thù; xem mục 4.6 |
| L-month | Seasonality tháng 1 | 3 lớp bằng chứng độc lập (Bonferroni, split-half, cross-asset DXY) đều cùng hướng Reject — DXY hoàn toàn phẳng cùng cửa sổ, gold tự nó cũng không đạt ý nghĩa. Đóng dứt điểm 2026-07-06 — candidate mở CUỐI CÙNG của dự án |

**Còn 1 candidate MỞ, chưa Confirm/Reject dứt điểm:** Nhóm L-month (seasonality tháng 1) — có tín hiệu (p=0,0069) nhưng không vượt Bonferroni và suy yếu ở nửa mẫu gần đây — không đủ để hành động, không đủ để đóng hẳn.

## 4. Lịch sử các nỗ lực xây CHIẾN LƯỢC cụ thể — vì sao domain Confirmed không tự động thành EA có lời

Đây là phần quan trọng nhất để không lặp lại công sức đã bỏ ra.

### 4.1 GoldFadeBreakout (Phase 6-8b, EA đầu tiên của dự án)

Thesis: fade false-breakout có điều kiện volume. Code hóa, backtest walk-forward 3 đoạn. Kết luận cuối (Cowork verify độc lập): **chưa đủ bằng chứng thống kê để Confirm** — phát hiện overfitting nghiêm trọng (Sharpe 4,32 in-sample vs −0,12 out-of-sample trên 1 trong các cấu hình tối ưu 240-combo), session filter là bottleneck lớn hơn hẳn edge chính (1-4% vs kỳ vọng 16,7%), và **$200 vốn không an toàn ở bất kỳ mức risk% nào đã test**. Dừng đầu tư thêm, chuyển hướng sang Phase 3b.

### 4.2 Domain tin tức vĩ mô — NewsStraddleBreakout (Nhóm I, I1-I9)

Cơ chế nền (I2) rất vững. Nhưng **4 pattern khai thác khác nhau đều Reject**: I1 (continuation sau breakout), I3 (bracket order gốc — Reject sau khi phát hiện bias bar-level "cả 2 mức cùng chạm 1 bar" thổi phồng edge ảo ~5-6 lần), I3+buffer-entry (đặt lệnh xa hơn — vẫn không đạt ý nghĩa), I9/fade-whipsaw (Reject, PnL âm rõ rệt).

### 4.3 London Gold Fix — LondonFixStraddle (Nhóm J)

Domain mới, độc lập (J1, Confirmed rất mạnh). Nhưng thiết kế straddle-breakout — cùng kiến trúc bracket-order như I3 — **cũng Reject vì đúng lý do y hệt** (nhóm "cả 2 mức cùng chạm 1 bar" có PnL thật âm mạnh). **Kết luận cấp pattern-archetype quan trọng nhất dự án:** "bracket/fade NGAY TẠI 1 mốc thời gian biến động cao dự đoán trước" đã thất bại nhất quán 6 lần trên 2 domain độc lập (I và J) — đây không phải domain sai, mà là 1 KIẾN TRÚC EXECUTION cụ thể đã cạn kiệt.

### 4.4 G2-as-strategy — nỗ lực lớn nhất, kỹ lưỡng nhất (11 biến thể + 1 placebo quyết định, tất cả Reject)

G2 (phát hiện gốc trong-mẫu vẫn đúng — xem mục 2) được thử biến thành PnL-strategy qua **11 cách khác nhau**, tất cả Reject:
1. Entry gốc (fade tại close, SL=2×ATR, chốt khi đảo chiều xác nhận/hết 5 bar) — PnL âm dù win rate đúng hướng (60,3%).
2. Lọc thêm confluence mức tròn E4 — không cải thiện, chẩn đoán sai (tưởng vấn đề là entry filter).
3-5. Redesign exit bằng TP cố định (1,0×/1,5×/2,0×ATR) — CẢ 3 tệ hơn bản gốc, bác bỏ chẩn đoán "vấn đề là risk/reward exit".
6-7. ML classifier (Logistic Regression + Random Forest) trên 5 feature đa domain — Random Forest còn tệ hơn không làm gì.
8-11. Thu hẹp SL (0,25×/0,5×/1,0×/2,0×ATR, capital-appropriate) — vẫn âm ở cả 4, chỉ giảm độ lớn lỗ.
12. ML regression (dự đoán PnL liên tục thay vì nhị phân) — "thành công" ban đầu (p=0,0001) NHƯNG tự vỡ khi verify sâu: chỉ là C1/C2 đội lốt, tập trung 1 regime hẹp (2025-2026), tail risk −$257,92/lệnh (vượt vốn $200).

**Kết luận (tinh chỉnh sau khi tính lại bằng R-multiple, xem mục 5):** biên độ đảo chiều thật của G2, đo bằng R-multiple GỘP (trước phí), gần như HÒA VỐN/PHẲNG (+0,031R đến −0,023R qua các độ rộng SL) — ban đầu chẩn đoán là "gần bằng 0, và bị chi phí giao dịch cố định đẩy về âm khi tính RÒNG". Đây là 2 chẩn đoán khác nhau về bản chất (tín hiệu không tồn tại vs. tín hiệu tồn tại nhưng quá nhỏ so với chi phí cố định) — xem mục 5 để hiểu vì sao sự khác biệt này từng quan trọng.

**Cập nhật quyết định 2026-07-07 (Nhóm Z6):** phép đo Track A ở trên (permutation-vs-zero) chưa từng đối chiếu với placebo cùng domain. Khi làm đúng phép này (giữ nguyên tỷ lệ long/short 2008/2392, n=4400, cùng cơ chế thoát SL=2×ATR/5-bar): G2 thật R gộp=−0,0211R nằm ở **percentile 0/200** so với placebo random — thấp hơn TOÀN BỘ 200 lượt random. Đây không còn là "tín hiệu nhỏ bị phí nuốt" mà là "filter volume-thấp đang chọn đúng những cú phá vỡ có xu hướng đi tiếp mạnh hơn trung bình — bất lợi cho chiến lược fade". Xem `hypotheses_to_test.md` Nhóm Z6.

### 4.5 Domain map rộng A-N (14 nhóm) — khảo sát toàn diện, không chỉ G2

Ngoài các nỗ lực trên, đã khảo sát: session/time (A), macro correlation (B), volatility (C), NHTW gold buying (D), market structure (E), behavioral (F), method-filter validation (G1-G5), high-volume continuation (H), news (I), London Fix (J), volume-spike-as-entry (K), seasonality (L), COT positioning (M), DXY lead-lag (N) — chi tiết đầy đủ ở `confirmed_mechanisms_catalog.md` và `hypotheses_to_test.md`.

### 4.6 Nhóm S — candlestick dẫn xuất ĐÚNG chuỗi tâm lý Don Norman (khác G5)

G5 (Phase 5) chỉ so khớp folklore pattern (pin bar/engulfing) với dữ liệu — không đi qua chuỗi `domain-con-nguoi.md` yêu cầu (bias tâm lý có tên → vỡ CHÍNH XÁC stage nào → signature đo được → test độc lập). Nhóm S (2026-07-05) làm đúng chuỗi đó lần đầu tiên: bias = overreaction-rồi-correction (De Bondt & Thaler 1985) → vỡ ở Stage 5-7 (Gulf of Evaluation — tốc độ thị trường "đánh giá lại" 1 mức giá vừa đạt) → signature = `wick_ratio` (tỷ lệ bóng nến/toàn range, liên tục, không điều kiện S/R, khác hẳn cách match pattern nhị phân của G5).

**Kết quả:** có tương quan thật với return bar sau (4/6 tổ hợp p<0,05, lag 1-3) — nhưng **NGƯỢC HƯỚNG suy luận ban đầu**: wick dài dự báo TIẾP DIỄN theo hướng wick, không phải đảo chiều như tâm lý "đánh giá lại nhanh" dự đoán. R-multiple gộp khi fade theo đúng hướng đã hypothesize: quá nhỏ để dùng (long +0,015R p=0,022 biên; short không ý nghĩa).

**Ý nghĩa:** framework Don Norman đúng khi chỉ ra wick_ratio là 1 signature đáng đo (có tương quan thật) — nhưng suy luận cụ thể về HƯỚNG có thể sai, và chỉ test độc lập bằng data mới phát hiện ra điều đó. Hiệu ứng tiếp diễn quan sát được rất có thể chỉ là 1 biến thể khác của continuation đã Reject dứt điểm ở Nhóm H — không mở ra domain tâm lý mới, nhưng là ví dụ thứ 2 (sau G2) của mẫu hình "tín hiệu gộp nhỏ, có ý nghĩa thống kê, biến mất khi tính ròng sau phí".

**Cập nhật 2026-07-06 (re-test 5 kịch bản chi phí, `real_cost_and_account_type_report.md`):** đã kiểm tra giả thuyết "đổi account type Exness (Raw Spread/Zero) có thể giảm chi phí đủ để cứu tín hiệu" — KHÔNG được bằng chứng tốt nhất hiện có ủng hộ (proxy Dukascopy cho thấy spread ECN thô không hề nhỏ hơn Standard). G2 vẫn âm ở mọi kịch bản chi phí. wick_ratio_down từng lật dấu dương ở kịch bản chi phí thấp nhất (+0,006 đến +0,008R, p=0,157-0,226 — không ý nghĩa) — nhưng Mduc xác nhận sẽ chỉ dùng account type **Standard** khi live, loại bỏ ngay các kịch bản Raw/Zero khỏi phạm vi liên quan. Ở kịch bản Standard (duy nhất còn áp dụng): R ròng=−0,0176R, p=0,9825. **Đóng Rejected dứt điểm** — không còn khoảng trống bằng chứng nào cần lấp thêm cho câu hỏi này.

**Cập nhật 2026-07-06 (Nhóm U — test cross-timeframe M15/M30, `m15_m30_cost_first_and_signal_report.md`):** áp dụng đúng nguyên tắc "tính chi phí/R trước khi test tín hiệu" (`concept_timeframe_explained.md`). wick_ratio_down lặp lại độc lập ở M15 (2022-2026, +0,0165R, p=0,0165) gần như giống hệt H1 (+0,0152R, p=0,0215) — lúc đó nâng lên Confirmed, tưởng là 1 micro-edge THẬT. Nhưng R ròng vẫn âm rõ ở CẢ 3 khung (H1/M15/M30) với chi phí Standard — đóng dứt điểm cho mục đích giao dịch, đã phủ toàn bộ phổ timeframe hợp lý (M1→D1). **(Kết luận "Confirmed" này đã bị đảo ngược — xem ngay dưới đây.)**

**ĐẢO NGƯỢC 2026-07-07 (Nhóm Z5/Z5b, `hypotheses_to_test.md`):** Mọi permutation test dùng ở trên (Nhóm S, Nhóm U) chỉ kiểm "R có khác 0 không" — CHƯA BAO GIỜ đối chiếu với placebo cùng domain (random long, cùng cơ chế thoát 5-bar) dù đây là nguyên tắc dự án đã áp dụng đúng cho G1/Nhóm Y/Z1/Z4. Khi làm đúng phép này lần đầu tiên: dựng phân phối null N=200 draw "random long, cùng n=11005, cùng cơ chế thoát" — mean +0,0250R, median +0,0252R. wick_ratio_down THẬT (+0,0152R) chỉ nằm ở **percentile 5,5** — 94,5% lượt random long cùng cơ chế còn cho R gộp cao hơn tín hiệu "Confirmed" này. **Kết luận mới: wick_ratio_down KHÔNG có giá trị đặc thù — nó chỉ là 1 tín hiệu long 100% một chiều hấp thụ trọn vẹn drift tăng dài hạn của gold (2017-2026, đặc biệt 2022-2026), y hệt lý do Nhóm Y/Z4 đã Reject cho các biến thể quản lý lệnh.** Nhóm U (replication M15) nhiều khả năng chỉ lặp lại CÙNG artifact drift ở khung khác, không phải bằng chứng độc lập thật — chưa re-test riêng nhưng cần đọc với lưu ý này. Sai sót này tồn tại ~2 ngày dự án (Nhóm S→U→W→X) trước khi bị phát hiện, nhờ Mduc nhấn mạnh: hiểu cơ chế mới quan trọng, không phải chỉ có pattern.

### 4.7 Nhóm W/X — kết hợp đúng vai trò ("Lego"), và ý tưởng EA tự nhận diện regime

Mduc chỉ ra domain/pattern/constraint discipline có thể đã khiến mọi test làm ĐỘC LẬP, khác hẳn ICT/SMC luôn kết hợp nhiều lớp. **Nhóm W (2026-07-06):** cascade 3 tầng dùng ĐÚNG 3 mảnh đã Confirmed, mỗi mảnh đúng vai trò cấu trúc riêng (A1/A3=khi nào, E3=trigger, wick_ratio_down=hướng) — cho R gộp LỚN NHẤT (+0,0231R) và R ròng ÍT ÂM NHẤT (−0,0067R) từng thấy cho tín hiệu này, nhưng mẫu giảm mạnh (n=1.014) khiến p=0,182 — không đạt ý nghĩa. Khác hẳn 2 lần kết hợp phẳng trước đó (O1 AND-filter, ML ensemble) — cả 2 đều làm TỆ hơn hoặc không thêm gì. Kết luận: kết hợp ĐÚNG vai trò (không phải 1 lăng kính thứ 4, mà là áp cả 3 lăng kính gốc đồng thời lên bài toán ghép mảnh) có tác dụng thật, nhưng cạn ở giới hạn mẫu — xếp loại "tài sản nghiên cứu", không dùng ngay.

**Nhóm X (2026-07-06):** test cụ thể ý tưởng "EA tự nhận diện regime + đa chiến lược" bằng cách xem 2 tín hiệu hướng duy nhất (G2, wick_ratio_down) có bổ trợ qua regime biến động khác nhau không. Kết quả: KHÔNG bổ trợ như kỳ vọng — cả 2 cùng mạnh lên ở tercile biến động CAO (không phải "mỗi cái mạnh ở 1 regime riêng"). Walk-forward xác nhận chiều hướng nhưng cũng phát hiện bất ổn định qua thời gian (train p=0,30 vs test 2022-2026 p=0,0145) — gắn Unknown/Promising, không Confirm. Verdict: ý tưởng đúng về khái niệm hệ thống nhưng CHƯA khả thi — chỉ có 2 mảnh hướng yếu, không đủ "tồn kho" để route giữa chúng.

**Flag quan trọng 2026-07-07:** cả Nhóm W (cascade) lẫn Nhóm X (regime complementarity) đều dùng wick_ratio_down (và W còn dùng cả G2) làm thành phần "hướng" — 2 tín hiệu này giờ đã bị Reject dứt điểm dưới placebo cùng domain (mục 4.6, Nhóm Z5/Z5b/Z6). Kết luận "R gộp lớn nhất +0,0231R" (W) và "bất ổn định qua walk-forward" (X) nhiều khả năng chỉ là biểu hiện khác của CÙNG artifact drift dài hạn, chưa được re-test riêng với placebo — đọc 2 mục này như "tài liệu lịch sử về phương pháp kết hợp", không phải kết quả còn hiệu lực về mặt tín hiệu.

### 4.8 Khảo sát 24 phương pháp trade phổ biến + test khoảng trống cuối (Nhóm Z) — 2026-07-07

`research_trading_methods_landscape.md` khảo sát có nguồn 24 phương pháp phổ biến (ICT/SMC, Wyckoff, Elliott Wave, Harmonic/Fibonacci, Price Action, Turtle/Donchian, MA crossover, momentum học thuật, mean-reversion, stat arb, Volume/Market Profile, order flow, VWAP, multi-timeframe, session, news, carry trade, COT, grid/martingale, ML, prop-firm risk), đối chiếu từng cái với catalog Confirmed/Rejected của dự án. Phát hiện: 13/19 khái niệm cốt lõi đã được dự án tự kiểm chứng bằng dữ liệu thật — không phương pháp nào Confirmed VÀ đủ lớn vượt chi phí Standard. Grid/Martingale: khuyến nghị không theo đuổi (phản bác toán học trực tiếp). Khoảng trống thật duy nhất còn lại: mean-reversion RSI/Bollinger — test ngay (Nhóm Z1): **Rejected dứt điểm, tệ hơn cả placebo ngẫu nhiên cùng hướng** (đúng lúc oscillator báo cực trị, XAUUSD H1 tiếp diễn mạnh hơn trung bình, ngược hẳn tiền đề mean-reversion). Đóng khoảng trống cuối cùng mà khảo sát phương pháp phổ biến chỉ ra.

### 4.9 Audit chất lượng dữ liệu (2026-07-07)

Kiểm tra trực tiếp `xauusd_h1.csv`: 0 lỗi OHLC/timestamp trùng/giá âm. Cross-check 4 mốc lịch sử độc lập (đỉnh 8/2020 ~$2070, Ukraine 3/2022 ~$2069, cutoff 2/2017 ~$1255, ATH 1/2026 $5595, giá hiện tại 7/2026 ~$4180) đều khớp nguồn công khai — dữ liệu giá đáng tin. Phát hiện: 2014-2016 chỉ ~1 bar/ngày (không phải H1 thật) nhưng MỌI script đã dùng `CUTOFF=2017-02-27` từ đầu nên không ảnh hưởng bất kỳ kết luận nào. Giai đoạn cực đoan 1-3/2026 (ATH rồi crash vì xung đột Iran) xác nhận là CÓ THẬT — củng cố cảnh báo đã có: kết luận dựa nhiều vào giai đoạn gần đây cần đọc thận trọng vì đây là biến động lịch sử bất thường.

## 5. Tách "chiến lược trade" (Track A) khỏi "quản lý vốn" (Track B) — 2 câu hỏi liên hệ chặt nhưng cần đào sâu độc lập

Toàn bộ dự án ban đầu đo mọi kết quả bằng PnL đô la trực tiếp (phụ thuộc luôn vào SL$, chi phí cố định, và quy mô vốn $200 cùng lúc) — điều này che mất sự khác biệt giữa "phương pháp trade có bắt được cái gì thật không" và "với vốn thật $200, kết quả ra sao". Từ Nhóm Q/R/S trở đi, tách rõ 2 track:

- **Track A — chất lượng tín hiệu (R-multiple GỘP, trước phí):** chuẩn hóa PnL theo khoảng cách SL (R = PnL/SL_distance), KHÔNG phụ thuộc quy mô vốn hay chi phí cố định. Trả lời: phương pháp này có bắt được 1 edge thật không, bất kể giao dịch bằng $200 hay $200.000.
- **Track B — quản lý vốn thật (PnL RÒNG, sau phí $0,24 + slippage, theo đúng $200 + đòn bẩy 1:1000):** trả lời: với vốn/chi phí thật, kết quả thực tế ra sao — đây là nơi lỗ hổng risk-sizing (dưới đây) và chi phí giao dịch cố định phát huy tác động.

**Phát hiện xuyên suốt khi áp dụng 2 track cho G2 và wick_ratio_down (Nhóm S), lúc ban đầu:** cả 2 đều có Track A gần 0 hoặc dương nhỏ (G2: +0,031R đến −0,023R tùy SL; wick_ratio_down: +0,015R, p=0,022) nhưng Track B luôn âm rõ rệt — vì chi phí cố định $0,24/lệnh ăn tỷ trọng lớn của 1 R nhỏ trên vốn nhỏ. Diễn giải LÚC ĐÓ: "tín hiệu tìm được luôn nhỏ hơn ngưỡng chi phí giao dịch cố định".

**Cập nhật 2026-07-07 (Nhóm Z5/Z5b/Z6):** diễn giải trên cần sửa lại — không phải Track A "dương nhỏ nhưng thật", mà Track A của CẢ 2 tín hiệu đều không vượt qua placebo cùng domain (wick_ratio_down: percentile 5,5/200; G2: percentile 0/200). Nghĩa là con số Track A dương nhỏ ban đầu chủ yếu phản ánh drift/cấu trúc chung của thị trường (mà 1 placebo ngẫu nhiên cùng cơ chế cũng bắt được, thậm chí tốt hơn), không phải giá trị đặc thù của tín hiệu. Bài học phương pháp mới, quan trọng hơn bài học cũ: **Track A (R gộp) phải luôn được so với placebo cùng domain/cùng cơ chế thoát trước khi kết luận "có tín hiệu", không chỉ so với 0** — nếu không, permutation-vs-zero có thể dương giả do cùng hấp thụ 1 hiệu ứng nền chung (ở đây là drift tăng dài hạn của gold 2017-2026).

**Lỗ hổng risk-sizing cụ thể (Track B, độc lập với câu hỏi có edge hay không):** Toàn bộ pipeline PnL của dự án dùng cố định **SL=2×ATR**, kế thừa từ đặc tả EA gốc, **chưa từng được kiểm tra với $200 vốn thật** cho tới Nhóm Q. Tính trực tiếp (2026-07-05): ATR(14) H1 hiện tại → SL=2×ATR = **23,1% vốn/lệnh**; ATR(14) D1 hiện tại → SL=2×ATR = **99,8% vốn/lệnh** (gần như chắc chắn cháy tài khoản ở lệnh thua đầu). Đây là lý do quyết định **KHÔNG pivot sang D1** với kiến trúc rủi ro hiện tại — bằng tính toán cụ thể, không phải cảm tính. **Bất kỳ chiến lược tương lai nào phải tính lại SL theo risk% cố định trên vốn thật, không dùng ATR-multiple cố định mà không kiểm tra ngược, VÀ phải báo cáo cả Track A lẫn Track B — không chỉ 1 trong 2.**

## 6. Bài học phương pháp quan trọng nhất (tái sử dụng được cho MỌI nghiên cứu tương lai)

1. **Domain/Pattern/Constraint tách biệt** — 1 domain Confirmed (cơ chế thị trường thật) không tự động nghĩa là 1 pattern (cách khai thác cụ thể) sẽ có lời. Phải thử ít nhất 1 pattern thay thế trước khi Reject domain; nhưng khi NHIỀU pattern khác nhau đều thất bại cùng lý do (như bracket-order 6 lần), đó là tín hiệu vấn đề nằm ở tầng execution-design, không phải domain.
2. **Bar-level OHLC hệ thống thổi phồng edge** cho mọi chiến lược "bracket order tại 1 thời điểm biến động cao dự đoán trước" — nhóm sự kiện "cả 2 mức cùng chạm 1 bar" luôn có PnL thật âm mạnh khi resolve đúng bằng tick thật/EA thật, nhưng bị bar-level Python bỏ sót (coi là "voided"), thổi phồng edge ảo 5-6 lần.
3. **Decluster bắt buộc** trước khi tin bất kỳ test thống kê nào trên các "sự kiện" có thể chồng lấn cửa sổ đo — phát hiện muộn ở Nhóm H (median gap giữa sự kiện chỉ 1 bar trong khi cửa sổ đo 20 bar) suýt khiến 1 domain giả được Confirm.
4. **1 feature/tín hiệu nhị phân đơn có thể dự đoán đúng nhưng không đủ để ra quyết định giao dịch tốt** — ép 1 tín hiệu ngữ cảnh/gestalt (như `rel_range` hay G2's volume threshold) thành 1 ngưỡng cứng phá hủy chính sắc thái làm nó có giá trị.
5. **Classifier nhị phân sai mục tiêu khi payoff bất đối xứng** — accuracy nhị phân (P(thắng)) không tương đương kỳ vọng PnL dương khi thắng nhỏ/thua lớn hoặc ngược lại; cần regression hoặc cost-sensitive learning.
6. **1 kết quả ML "đẹp" phải verify sâu trước khi tin** — kiểm tra: (a) so với baseline đơn giản hơn (feature đơn) có thêm giá trị gì không, (b) có tập trung vào 1 regime/giai đoạn hẹp không, (c) đuôi phân phối (tail risk) có vượt quá vốn thật không. Cả 3 lớp này đã bắt được 1 false positive thật trong dự án (Nhóm R).
7. **Vốn thật luôn phải reframe từ backtest** — không dùng nguyên công thức risk (ATR-multiple, %) mà không tính lại bằng $ cụ thể so với vốn hiện có, đặc biệt khi biến động thị trường đã thay đổi rất nhiều qua thời gian (ATR D1 dao động $7-293 qua 12,5 năm).
8. **Verify độc lập từ raw data, không tin report đẹp** — mọi con số quan trọng trong dự án đều được tự tái tạo lại từ raw log/data trước khi tin, kể cả report tự tin nhất (xem `ky-luat-van-hanh.md`).
9. **Luôn báo cáo R-multiple GỘP (Track A, chất lượng tín hiệu) tách biệt khỏi PnL RÒNG (Track B, quản lý vốn thật)** — gộp 2 câu hỏi này vào 1 con số PnL đô la duy nhất che mất sự khác biệt giữa "không có tín hiệu" và "có tín hiệu nhỏ nhưng bị chi phí cố định trên vốn nhỏ nuốt mất" — 2 chẩn đoán này dẫn tới 2 hướng đi tương lai hoàn toàn khác nhau (xem mục 5).
10. **1 suy luận tâm lý (Don Norman/behavioral finance) có thể đúng về việc "có tín hiệu" nhưng sai về HƯỚNG** — chỉ test độc lập bằng data mới phát hiện được, không dừng ở lý luận (Nhóm S: wick dài dự báo tiếp diễn, ngược hướng "đánh giá lại nhanh → đảo chiều" suy luận từ Seven Stages).
11. **Bài học quan trọng nhất, phát hiện muộn nhất (2026-07-07): permutation-test-vs-ZERO KHÔNG đủ để Confirm 1 tín hiệu — phải luôn đối chiếu với placebo cùng domain (cùng cơ chế thoát, entry ngẫu nhiên/không điều kiện).** Đây là nguyên tắc dự án tự đặt ra và áp dụng đúng ở nhiều chỗ (G1, Nhóm Y, Z1, Z4) nhưng lại BỎ SÓT ở chính 2 tín hiệu hướng quan trọng nhất (G2 gốc — Nhóm Q, wick_ratio_down gốc — Nhóm S) suốt ~2 ngày dự án, chỉ bị phát hiện khi áp dụng đúng lại cho baseline gốc (Z5/Z5b/Z6) thay vì chỉ cho các biến thể mới. Bài học cụ thể: khi 1 tín hiệu chỉ giao dịch 1 chiều (100% long như wick_ratio_down) trong 1 thị trường có drift dài hạn rõ (gold 2017-2026), permutation-vs-zero gần như CHẮC CHẮN cho p nhỏ giả — vì đang so với "không giao dịch gì" thay vì "giao dịch ngẫu nhiên cùng hướng". Quy tắc áp dụng cho MỌI test tương lai, không chỉ 2 tín hiệu này.

## 7. Hạ tầng kỹ thuật đã xây (dùng lại được)

- **Skill `market-truth`** — đóng gói toàn bộ phương pháp tư duy của dự án (3 lăng kính domain + 2 lớp cross-cutting + checklist review kỹ thuật EA cụ thể). Dùng lại cho bất kỳ nghiên cứu định lượng trading nào trong tương lai.
- **Dữ liệu sẵn có:** XAUUSD H1/M1/M5/D1 (2014-2026), tick thật NFP mẫu, tick thật Dukascopy 2017-2020 (~11GB, chưa dùng), COT weekly 2011-2026, DXY M5 2025-2026.
- **Bài học kỹ thuật EA** (đã tìm và sửa bug thật): `trade.PositionClose()` thất bại im lặng lúc bảo trì broker (~21:00 UTC) nếu không kiểm tra kết quả; race condition OnTick/OnTradeTransaction; checklist đầy đủ ở `references/checklist-ea-review.md` trong skill.

## 8. Khuyến nghị nếu tiếp tục trong tương lai (cập nhật 2026-07-07 — bản mới nhất)

**Trạng thái hiện tại, nói thẳng (đã cập nhật 2026-07-07 chiều sau Nhóm Z5/Z5b/Z6):** đã khảo sát toàn diện nhất có thể trong phạm vi $200/Standard/Exness/XAUUSD — mọi timeframe (M1→D1), 20+ nhóm domain, 24 phương pháp trade phổ biến (đối chiếu có nguồn), 2 hướng ML, kỷ luật kết hợp đúng vai trò (Nhóm W), ý tưởng regime-switching (Nhóm X), dữ liệu nguồn đã audit đủ tin, VÀ (mới nhất) áp dụng đúng phép kiểm placebo-cùng-domain cho chính 2 tín hiệu hướng nền tảng. Kết quả: **danh mục Confirmed KHÔNG còn tín hiệu HƯỚNG (directional) nào** — cả G2 lẫn wick_ratio_down đều Reject dứt điểm dưới placebo (percentile 0 và 5,5 trong 200 draw ngẫu nhiên cùng cơ chế). Danh mục Confirmed còn lại chỉ là cơ chế về THỜI GIAN/BIẾN ĐỘNG: A1/A3 (thời gian), E3 (trigger biến động), C1/C2 (risk-sizing) — không phải "hướng net âm sau chi phí" như bản trước viết, mà là "không có hướng nào tồn tại đặc thù cả". Không có phương pháp phổ biến nào khảo sát được có bằng chứng Confirmed VÀ đủ lớn để vượt chi phí.

**Khuyến nghị của tôi — dừng chủ động tìm tín hiệu mới trong đúng phạm vi này (kết luận này CÀNG mạnh hơn sau phát hiện Z5/Z5b/Z6, không phải yếu đi).** Lý do: (1) 30+ nhóm test độc lập đã chạy trong dự án, tiếp tục cắt dữ liệu theo cách mới làm tăng rủi ro "garden of forking paths" nhanh hơn tăng cơ hội tìm được edge thật; (2) mọi hướng có căn cứ ngoài tốt (Mesfin longer-hold, RSI/Bollinger, 24 phương pháp phổ biến) đã thử và Reject với bằng chứng mạnh (kể cả placebo, không chỉ p-value đơn); (3) vấn đề cốt lõi ĐÃ THAY ĐỔI cách hiểu: không phải "tín hiệu thật quá nhỏ so với chi phí" (chẩn đoán cũ) mà là "chưa từng tìm được tín hiệu hướng nào vượt qua placebo cùng domain cả — kể cả trước khi tính chi phí". Đây là 1 kết luận nghiêm trọng hơn bản trước, không phải do thiếu sót tìm kiếm mà do lỗi phương pháp kiểm định (permutation-vs-zero) vừa được sửa.

**2 việc đang chạy, không cần thêm hành động chủ động (để tự hoàn tất):**
- Task #43 — đo slippage thật quanh CPI 2026-07-14 (còn ~1 tuần) — chỉ hoàn thiện hồ sơ chi phí, không đổi quyết định chiến lược.
- Prompt đã gửi Claude Code kéo M1 lịch sử dài hơn (Nhóm Y follow-up) — khi có, mở lại volume/dollar-bar qua nhiều regime đúng cách; đây là việc DUY NHẤT còn "mở" về mặt kỹ thuật, phụ thuộc dữ liệu chưa có chứ không phải ý tưởng chưa thử.

**Quyết định chiến lược thật — đây là lựa chọn của Mduc, không phải việc Cowork tự tìm thêm được:**
1. **Tăng vốn thật** — không đổi công thức risk% nhưng đổi mức chịu đựng tail-risk, có thể mở lại D1/SL rộng hơn.
2. **Dùng danh mục đã Confirmed làm công cụ hỗ trợ quyết định THỦ CÔNG** (không tự động hóa) — ví dụ: chỉ giao dịch trong giờ overlap (A1/A3), dùng volume spike (E3) làm cảnh báo biến động sắp tới, dùng ATR/volatility clustering (C1/C2) để co giãn SL — đây là cách dùng nghiên cứu KHÔNG cần vượt qua ngưỡng chi phí cố định vì không phải hệ thống tần suất cao.
3. ~~Triển khai Nhóm W (cascade) ở quy mô paper-test/rất nhỏ~~ — **KHÔNG còn khuyến nghị này nữa (2026-07-07):** Nhóm W dùng wick_ratio_down (và gián tiếp G2) làm thành phần hướng, cả 2 đã Reject dứt điểm dưới placebo. Cascade không còn "giả thuyết tốt nhất hiện có" mà là kiến trúc đúng gắn vào 1 thành phần hướng đã biết là artifact — không nên triển khai dưới bất kỳ hình thức nào cho tới khi có 1 tín hiệu hướng mới thật sự vượt qua placebo cùng domain.
4. **Dừng ở đây, dùng tài liệu làm tham khảo lâu dài** — `research_summary.md`, skill `market-truth`, `confirmed_mechanisms_catalog.md`, `research_trading_methods_landscape.md` đều đã đủ đầy đủ để bất kỳ ai (kể cả dự án tương lai) không phải làm lại từ đầu.

Tôi nghiêng về **phương án 2** làm hướng thực tế nhất ở quy mô $200 hiện tại (không cần thay đổi gì, dùng được ngay, đúng với thứ ĐÃ chứng minh là thật — thời gian/trigger/risk-sizing — thay vì cố ép phần "hướng" vốn đã chứng minh là quá yếu). Phương án 1 (tăng vốn) là đòn bẩy mạnh nhất về lâu dài nhưng không phải quyết định kỹ thuật.

---

## Khuyến nghị các bản trước (giữ lại để tham khảo lịch sử, không phải kết luận mới nhất)

**Cập nhật 2026-07-06 — đóng dứt điểm chính thức.** Hướng "giảm chi phí cố định bằng đổi account type" (đề xuất ở bản trước của mục này) đã được test và KHÔNG khả thi — vừa vì bằng chứng thực nghiệm (proxy Dukascopy) không ủng hộ Raw/Zero rẻ hơn Standard, vừa vì Mduc xác nhận sẽ chỉ dùng Standard khi live (ràng buộc thật, không phải giả định). Đã kiểm tra toàn diện qua domain (14+ nhóm + Nhóm S), pattern (11 biến thể G2, 6 lần bracket-order), risk sizing, 2 hướng ML, và chi phí giao dịch (5 kịch bản, thu hẹp về đúng 1 kịch bản thật) — **không tìm được chiến lược khả thi trên khung H1 XAUUSD, $200 vốn, account Standard, kiến trúc EA hiện tại, dù xét bằng Track A hay Track B.** Đây là kết luận cuối cùng cho phạm vi này, không phải "chưa xong" — không nên tiếp tục tìm thêm tín hiệu hay chi phí thấp hơn trong phạm vi giả định hiện tại.

**Cập nhật 2026-07-06 — TOÀN BỘ candidate đã đóng, kể cả M15/M30 và L-month.** Sau khi hiểu rõ bản chất timeframe (`concept_timeframe_explained.md`), đã test hết các hướng còn mở của bản trước:

- **M15/M30** — đã kéo dữ liệu, tính chi phí/R trước (M15=1,32%, M30=1,14%, tệ hơn H1 2,2-2,5x nhưng xa mức thảm họa M1), test lại wick_ratio_down — Confirmed lặp lại thật ở M15 nhưng R ròng vẫn âm rõ ở Standard. Đóng dứt điểm (Nhóm U).
- **L-month (seasonality tháng 1)** — cross-check với DXY (cùng cửa sổ 2021-2026): DXY hoàn toàn phẳng, gold tự nó cũng không đạt ý nghĩa trong đúng cửa sổ này. Đóng Rejected dứt điểm.
- **Time series momentum ở D1, volume-bar thay clock-bar (Nhóm T)** — cả 2 test thêm bằng dữ liệu có sẵn, đều Unknown/không đủ mạnh (confound theo regime).

**Kết quả: KHÔNG CÒN CANDIDATE NÀO ĐANG MỞ trong phạm vi $200/Standard/Exness/XAUUSD, ở BẤT KỲ timeframe nào (M1 → M5 → M15 → M30 → H1 → D1).** Việc còn lại duy nhất: **Task #43** (chờ đo slippage thật CPI 2026-07-14, còn ~8 ngày, chỉ để hoàn thiện hồ sơ chi phí, không ảnh hưởng quyết định chiến lược nào).

Nếu muốn tiếp tục dự án sau điểm này, cần 1 quyết định phạm vi MỚI (không phải việc Cowork tự quyết được nữa vì đã hết dư địa kỹ thuật):
- **Tăng vốn thật** — đổi lại toàn bộ phép tính risk%, mở lại được cả D1 lẫn SL rộng hơn.
- **Đổi instrument/thị trường khác hoàn toàn** — ngoài phạm vi ban đầu của dự án.
- **Value Area migration, Fibonacci, Point & Figure counting** — 3 phương pháp deprioritized còn lại, chưa test, nhưng ít trung tâm hơn hẳn các phương pháp đã loại (độ ưu tiên thấp).
- **Chấp nhận dừng ở đây** — dùng toàn bộ tài liệu (`research_summary.md`, skill `market-truth`, `confirmed_mechanisms_catalog.md`) làm tham khảo lâu dài cho quyết định trading thủ công hoặc dự án tương lai, không tiếp tục tìm EA tự động cho phạm vi này nữa.

Nếu KHÔNG muốn thay đổi giả định nền tảng nào ở trên: dự án đã đạt điểm dừng hợp lý cho việc tìm chiến lược cụ thể — kiến thức đã Confirmed (mục 2) và bài học phương pháp (mục 6) vẫn có giá trị lâu dài bất kể có EA nào đi vào live hay không.
