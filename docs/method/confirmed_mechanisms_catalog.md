# Bộ cơ chế đã kiểm chứng (Phase 1-4) — dùng làm bộ lọc cho Phase 5

Tổng hợp toàn bộ kết luận Confirmed/Rejected từ nhóm A-F (`hypotheses_to_test.md`) thành 1 bảng tham chiếu duy nhất, kèm ý nghĩa cụ thể khi dùng để lọc rule của các phương pháp nổi tiếng ở Phase 5. Không lặp lại số liệu chi tiết (xem `hypotheses_to_test.md` nếu cần), chỉ giữ kết luận + hàm ý lọc.

**Quy ước:** ✅ Confirmed | ❌ Rejected (bằng chứng ngược hướng rõ ràng, không phải "thiếu dữ liệu") | ⏳ Proposed/mở (chưa đủ căn cứ theo cả 2 hướng).

---

## Biến động theo phiên / thời gian

| # | Cơ chế | Trạng thái | Hàm ý lọc cho Phase 5 |
|---|---|---|---|
| A1 | Range overlap (London/NY) > Asia, 1.762x | ✅ | Rule nào dựa vào "giao dịch mạnh hơn trong khung overlap" có cơ sở thật — giữ. |
| A2b | tick_volume overlap > Asia | ✅ | Củng cố A1 qua proxy khác. |
| A2 | Spread Asia > overlap | ⏳ | Chưa đủ căn cứ dùng spread làm điều kiện lọc, do nghi ngờ độ tin cậy field MT5. |
| A3 | Đỉnh/đáy ngày tập trung vào khung overlap (24-25% vs kỳ vọng 16.7%) | ✅ | Rule "breakout/đảo chiều chính trong ngày thường xảy ra ở overlap" có cơ sở — giữ. |
| A4 | Anomaly biên 23h-01h GMT | ⏳ | Chưa chính thức hóa (cần out-of-sample) — không dùng làm căn cứ lọc, chỉ ghi chú theo dõi. |

## Vĩ mô (Gold-DXY, real yield, NHTW)

| # | Cơ chế | Trạng thái | Hàm ý lọc cho Phase 5 |
|---|---|---|---|
| B1 | Tương quan Gold-DXY KHÔNG ổn định theo thời gian, có lúc đổi dấu | ✅ | Loại mọi rule giả định tương quan DXY-gold cố định 1 chiều xuyên suốt (kiểu "DXY tăng → gold luôn giảm") — không có cơ sở. |
| B3 | Kênh chi phí cơ hội (real yield) KHÔNG "sạch" hơn kênh DXY | ❌ | Rule ưu tiên real yield/lãi suất thực làm driver chính duy nhất (bỏ qua DXY) không có cơ sở mạnh hơn rule dùng DXY. |
| D1 | NHTW mua ròng không nhạy giá (r=0.02); ETF flow nhạy giá (r=0.67) | ✅ | Rule dùng tin "NHTW mua vàng" làm tín hiệu giao dịch ngắn/trung hạn không có cơ sở; rule theo dòng vốn ETF có cơ sở hơn (nhưng đây là info tần suất thấp, khó áp dụng EA ngắn hạn). |

## Volatility clustering / phản hồi hành vi

| # | Cơ chế | Trạng thái | Hàm ý lọc cho Phase 5 |
|---|---|---|---|
| C1 | Volatility clustering (GARCH-like), ACF(\|return\|) dương nhiều lag | ✅ | Rule điều chỉnh SL/TP/size theo biến động gần đây (kiểu ATR-based) có cơ sở — giữ. |
| C2 | Sau cú sốc lớn, biến động cao kéo dài nhiều kỳ | ✅ | Rule "tránh vào lệnh ngay sau cú sốc lớn" hoặc "mở rộng SL sau cú sốc" có cơ sở. |
| C3 | \|return\|-volume tương quan dương (r=0.45) | ✅ | Rule dùng volume làm proxy biến động có cơ sở (một phần, không phải toàn bộ). |
| E3 | Volume spike DẪN TRƯỚC biến động 1-3 kỳ (không chỉ đồng thời) | ✅ | Rule dùng volume spike làm cảnh báo SỚM cho biến động sắp tới có cơ sở mạnh — đáng chú ý nhất cho Phase 6. |

## Cấu trúc thị trường / thanh khoản (Phase 3)

| # | Cơ chế | Trạng thái | Hàm ý lọc cho Phase 5 |
|---|---|---|---|
| E1 | Chạm swing high/low cũ CHƯA phá → phản ứng mạnh THẤP HƠN vùng trống (9.16% vs 13.61%) | ❌ | **Quan trọng:** ngược trực tiếp với khái niệm "liquidity pool/stop hunt" nền tảng của ICT/SMC (giả định giá quay lại quét đỉnh/đáy cũ để "ăn" thanh khoản rồi đảo chiều mạnh). Dữ liệu cho thấy điều ngược lại — mức cũ chưa phá có xu hướng hấp thụ/giữ giá. Khi lọc ICT/SMC ở Phase 5, đây là điểm phải soi kỹ nhất. |
| E2 | tick_volume tăng quanh NFP/CPI/FOMC (~3.7x với FOMC); spread không có tín hiệu | ✅ (volume) / ⏳ (spread) | Rule "tránh/tận dụng biến động quanh tin lớn" dùng volume có cơ sở; dùng spread MT5 demo thì không. |
| E4 | Phản ứng tại mức tròn ($10/$50) cao hơn ngẫu nhiên, nhưng nhỏ (+0.65 đến +1.46 điểm %) | ✅ (effect nhỏ) | Rule "mức tròn là kháng cự/hỗ trợ tâm lý" (anchoring, dùng nhiều trong Price Action) có cơ sở thật nhưng YẾU — không nên dùng làm tín hiệu độc lập, chỉ hợp lý làm yếu tố confluence phụ. |

## Tâm lý hành vi (Phase 4)

| # | Cơ chế | Trạng thái | Hàm ý lọc cho Phase 5 |
|---|---|---|---|
| F1 | Bất đối xứng biến động sau sốc âm/dương (loss aversion) | ❌ | Rule giả định "thị trường phản ứng mạnh hơn với tin xấu so với tin tốt cùng độ lớn" không có cơ sở trên XAUUSD (đã double-check 4 ngưỡng). |
| F2 | Herding qua volume sau streak (loại 1 kiểm định) | ⏳ | Chưa đủ căn cứ do thiếu artifact — không dùng để lọc cho tới khi Confirm chính thức. |
| F3 | Dấu return tự tương quan (momentum do herding) | ❌ | **Quan trọng:** dữ liệu cho thấy ĐẢO CHIỀU nhẹ (mean-reversion), không phải tiếp diễn — nhất quán 10/10 năm trên H1. Rule thuần túy "trend continuation/momentum chasing" (dùng nhiều trong nhiều phương pháp theo xu hướng) không có cơ sở trực tiếp từ tự tương quan dấu; nếu có edge theo trend thật, phải đến từ cơ chế khác (ví dụ volatility clustering C1, không phải từ bản thân chuỗi dấu). |

---

## Bổ sung sau Phase 5 (nhóm G, 2026-07-02)

| # | Cơ chế | Trạng thái | Ghi chú |
|---|---|---|---|
| G2 | Swing bị phá với tick_volume THẤP → tỷ lệ đảo chiều trong 5 bar sau cao hơn rõ rệt (59.86% vs 50.64% volume cao) | ✅ | Phát hiện MỚI, thiết kế sạch (so sánh trong-mẫu). Đáng đưa vào Phase 6: rule "false breakout + volume thấp = tín hiệu đảo chiều" có cơ sở thật trên XAUUSD. |
| G1 | "Sweep-and-reverse" tại mức giá bất kỳ dự báo phản ứng mạnh | ❌ (toàn bộ, dứt điểm 2026-07-05) | Cowork verify 2 vòng: vòng 1 phát hiện ~2/3 là artifact volatility clustering (C1/C2); vòng 2 (decluster + placebo cùng-domain) cho thấy phần còn lại (~1/3) cũng biến mất (-1.16 điểm %, p=0.137) — toàn bộ hiệu ứng là C1/C2 đội lốt, không đặc thù cho swing/equal-highs/liquidity pool. Xem `rule_corrections.md` [2026-07-03] và [2026-07-05]. Không đưa vào Phase 6 dưới bất kỳ hình thức nào. |
| G4 | Initial Balance hẹp → biến động phần còn lại ngày rộng hơn | ❌ | Ngược hướng rõ ràng (IB rộng mới đi với rest-range rộng hơn) — không dùng "lò xo nén" của Market Profile, dùng volatility clustering (C1) thay thế nếu cần logic tương tự. |

## Bổ sung Nhóm I/J (2026-07-04 → 2026-07-05) — domain "biến động mở rộng tại thời điểm biết trước"

| # | Cơ chế | Trạng thái | Ghi chú |
|---|---|---|---|
| I2 | Biến động mở rộng quanh giờ tin vĩ mô (NFP/CPI/FOMC/Claims/PPI/Retail) | ✅ (cơ chế) | p<1e-100 ở H1, generalize tốt qua 6 loại tin. 4 pattern khai thác khác nhau (I1 continuation, I3 straddle gốc, I3+buffer-entry, I9 fade-whipsaw) đều ❌ Rejected sau verify tick/EA thật. |
| J1 | Biến động mở rộng quanh giờ London Gold Fix (AM 10:30/PM 15:00 London) | ✅ (cơ chế) | p=1,5e-230 (PM, K=1) ở H1 2017-2026 — domain mới, độc lập I2/C1/C2. 2 pattern khai thác (fade, straddle-breakout) đều ❌ Rejected sau verify tick/EA thật (`phase6_london_fix_backtest_report.md`). |

**Phát hiện lặp lại quan trọng (cả I2 lẫn J1):** nhóm sự kiện "cả 2 mức range cùng bị chạm trong 1 bar" (bar-level Python bỏ sót, coi là không vào lệnh) khi EA thật phân giải đúng thứ tự và vẫn vào lệnh, luôn cho PnL **âm mạnh** — 8-43% tùy domain, nhưng luôn cùng dấu. Đây là lý do bar-level Python hệ thống thổi phồng edge cho MỌI chiến lược dạng "bracket-order ngay tại 1 thời điểm biến động cao dự đoán trước" đã thử. **Kết luận cấp pattern-archetype (không chỉ domain riêng lẻ): dừng thử thêm biến thể "bracket/fade ngay tại trigger" (dù trigger là tin tức, giờ fix, hay bất kỳ mốc thời gian cố định nào khác) — đã test đủ 4 lần trên 2 domain độc lập, cùng thất bại cùng lý do. Nếu muốn khai thác biến động mở rộng, cần cơ chế entry khác hẳn (không phải đua theo hướng chạm trước tại đúng bar trigger).**

## Bổ sung Nhóm K/L (2026-07-05) — entry sớm dựa trên tín hiệu đã Confirmed, và seasonality

| # | Cơ chế | Trạng thái | Ghi chú |
|---|---|---|---|
| K1 | E3 (volume spike) dùng làm entry sớm (market order, không bracket) | ❌ | Tránh được lỗi bar-level nhưng thất bại vì lý do khác: E3 chỉ dự báo ĐỘ LỚN biến động, không dự báo HƯỚNG (tương quan dấu return 3 lag không nhất quán, đổi dấu qua lag). |
| L-dow | Day-of-week effect (Monday âm/Friday dương) | ❌ | D1 2014-2026 (12,5 năm), permutation test — không ngày nào p<0,05, Monday gần như 0 (không âm như claim phổ biến). |
| L-month | Month-of-year effect (Tháng 1 tăng mạnh, Tháng 9 giảm mạnh) | ❌ (đóng dứt điểm 2026-07-06) | Tháng 1: p=0,0069 full-sample (không vượt Bonferroni 0,0042), split-half suy yếu (nửa sau 2021-2026 p=0,155). Cross-check DXY (cùng cửa sổ 2021-2026): DXY hoàn toàn phẳng (p=0,847) — không có domain vĩ mô chung nào giải thích; gold tự nó cũng không đạt ý nghĩa trong đúng cửa sổ này (p=0,089), phần dương chủ yếu do 2025-2026 (rally cực đoan đã biết). 3 lớp bằng chứng độc lập (Bonferroni, split-half, cross-asset) đều cùng hướng — đóng Rejected. Đây là candidate mở CUỐI CÙNG của dự án — sau lần này không còn hướng nào mở ngoài Task #43. |
| M | COT positioning (noncommercial net cực trị → đảo chiều tuần sau, contrarian) | ❌ | Domain hoàn toàn mới (vị thế trader thật, CFTC Legacy Report) — không tổ hợp nào trong 4 (extreme long/short × cửa sổ 2/3 năm) đạt ý nghĩa (p=0,61-0,92), tương quan thô z-score vs forward return ≈0. Reject vì hiệu ứng không tồn tại, không phải do trùng pattern-archetype đã biết. Domain đóng lại. |
| N | DXY → Gold lead-lag intraday (M5/H1) | ❌ | Feasibility thành công (`data/dxy_m5.csv`, symbol DXYm Exness). Tương quan đồng thời −0,323 (mạnh, đúng hướng lore) nhưng đây là B1 đã biết không ổn định. Lead-lag thật: dấu đổi chiều liên tục qua 7 lag M5 (dấu hiệu nhiễu, không phải cơ chế thật, khác hẳn decay mượt 1 hướng của E3), effect size cực nhỏ (R²<0,06%), và KHÔNG lag H1 nào (1-3 giờ, khung liên quan EA) có ý nghĩa. Domain đóng lại cho mục đích lead-lag intraday. |

**Ý nghĩa cho việc chọn hướng tiếp theo:** L-month là phát hiện GẦN NHẤT với "có tín hiệu thật" trong toàn bộ phiên 2026-07-05 (7 candidate khác đều Reject rõ ràng) — không đủ để hành động ngay nhưng đáng ưu tiên hơn việc tiếp tục dò biến thể của các pattern đã Reject 6 lần. Xem `phase5_method_filter.md` mục Seasonality/COT cho khảo sát phương pháp rộng hơn (Task #54).

## Bổ sung Nhóm Q/R/S (2026-07-05) — quản lý vốn thật, ML, và candlestick dẫn xuất đúng chuỗi tâm lý

| # | Cơ chế | Trạng thái | Ghi chú |
|---|---|---|---|
| Q | G2-as-strategy narrow SL (0.25x-2x ATR) | ❌ | Đóng dứt điểm G2 như 1 chiến lược độc lập sau 11 biến thể tổng cộng — mọi mức SL đều PnL âm (p=1.0 cả 4 mức). Phát hiện đi kèm quan trọng hơn cả kết luận Reject: SL=2×ATR mặc định trong TOÀN BỘ các test trước đó (G2/O1/O2/P/Q gốc) tương đương rủi ro 11.6-23.1% vốn $200 thật/lệnh — chưa từng được đối chiếu với vốn thật cho tới lúc này. Xem `rule_corrections.md`. |
| R | ML regression (Random Forest) dự đoán PnL liên tục, chọn top 10% | ❌ (sau verify sâu) | Kết quả thô ban đầu trông "thành công" (p=0.0001) nhưng verify thêm phát hiện: (1) tương đương filter đơn giản "chỉ atr_pct" — RF không thêm giá trị thật ngoài C1/C2 đã biết; (2) 100% sự kiện dồn vào 1 giai đoạn biến động 2025-2026 — không robust; (3) tail risk 1 lệnh lỗ vượt toàn bộ vốn $200. Bài học: "số đẹp không tự chứng minh đúng" — luôn verify concentration + tail risk trước khi tin kết quả ML. |
| S | wick_ratio (tỷ lệ bóng nến) dẫn xuất từ Seven Stages Don Norman (Gulf of Evaluation) | ❌ (ĐẢO NGƯỢC 2026-07-07 — xem Nhóm Z5/Z5b) | ~~Confirmed 2026-07-06~~ ĐÃ SAI. Permutation test gốc (Nhóm S/U) chỉ kiểm "R có khác 0 không" — chưa từng đối chiếu với placebo cùng domain (random long, cùng cơ chế thoát 5-bar). Khi làm đúng phép so sánh này (Nhóm Z5/Z5b, N=200 placebo): R gộp thật của wick_ratio_down (+0,0152R) chỉ nằm ở percentile 5,5 trong phân phối null (median placebo +0,0252R) — 94,5% lượt random long cùng cơ chế còn tốt hơn tín hiệu "Confirmed". Nguyên nhân gốc: wick_ratio_down là tín hiệu 100% một chiều (chỉ long) nên hấp thụ toàn bộ drift tăng dài hạn của gold trong giai đoạn test — không phải edge đặc thù của tín hiệu. Replication M15 (Nhóm U) nhiều khả năng chỉ lặp lại CÙNG artifact drift ở khung khác, không phải bằng chứng độc lập thật. Domain-con-nguoi.md (Gulf of Evaluation) vẫn là hướng tư duy đúng — sai ở khâu kiểm định thống kê, không phải sai ở khung lý thuyết. |
| Z6 | G2-as-strategy dưới placebo cùng domain (random fade, giữ đúng tỷ lệ long/short) | ❌ (2026-07-07, dứt điểm hơn cả S) | Áp dụng cùng phép kiểm Z5/Z5b cho G2 (đã Reject ở mục Q nhưng chưa test placebo). G2 thật (SL=2×ATR, n=4400, long/short=2008/2392): R gộp TB=−0,0211R. Placebo N=200 (random bar, giữ đúng tỷ lệ long/short 2008/2392, cùng cơ chế thoát): mean +0,0022R, median +0,0017R. G2 thật nằm ở **percentile 0** — thấp hơn TOÀN BỘ 200 lượt random. Vì G2 vốn cân bằng long/short (fade cả 2 hướng) nên ít bị lộ drift một chiều hơn wick_ratio_down, nhưng kết quả cho thấy filter "volume thấp" đang chọn ra đúng những cú phá vỡ có xu hướng ĐI TIẾP mạnh hơn trung bình (bất lợi cho chiến lược fade) — tệ hơn ngẫu nhiên, không chỉ là "không có edge". **Verify raw code 2026-07-08 (Cowork, đọc trực tiếp `test_group_z6_g2_placebo_check.py`):** cơ chế thoát KHÔNG hoàn toàn y hệt giữa tín hiệu thật và placebo như mô tả tóm tắt — tín hiệu thật dùng giá SWING gốc làm mốc so sánh "đảo chiều xác nhận" (`reversed_now = close < price`), còn placebo dùng chính giá ENTRY làm mốc (code tự chú thích "một cách tương tự công bằng", không phải y hệt) vì không có swing thật để tham chiếu. Không đủ để lật ngược kết luận (percentile 0/200 quá cực đoan để 1 khác biệt nhỏ giải thích hết), nhưng câu "giữ ĐÚNG cơ chế thoát" trong mô tả gốc hơi quá lời — nên đọc là "cơ chế thoát tương tự, có 1 xấp xỉ nhỏ đã biết". Tương tự, đã verify riêng Z1 (RSI/Bollinger) và Z5 (wick_ratio): cả 2 dùng chung 1 hàm `simulate`/`simulate_R` y hệt cho cả tín hiệu thật và placebo — không có xấp xỉ nào, airtight. |
| Z7/Z7b | G2-continuation (đi theo breakout thay vì fade, cùng entry set Z6) | ❌ (2026-07-07, đóng dứt điểm sau verify sâu) | Ban đầu R gộp TB=+0,0336R, percentile 100/200 — con số lớn nhất từng đo trong dự án. Sau 3 kiểm tra bổ sung (đúng loại đã bắt Nhóm R/X): (1) 4/9 năm ÂM, edge dồn vào 2017-2020+2023, số trade cạn về 0 ở năm gần đây vì filter "volume<median toàn mẫu" tự hết hạn khi volume cấu trúc tăng theo thời gian; (2) loại top 1% lệnh thắng lớn nhất (44/4400) → R gộp LẬT DẤU âm — toàn bộ edge nằm trong outlier cực đoan; (3) split-half: nửa sau (2021-2026) chỉ percentile 78/200, không phân biệt được ngẫu nhiên. Cả 3 lớp cùng báo động — đóng dứt điểm, không theo đuổi. Bài học mới: filter dựa trên median TOÀN MẪU LỊCH SỬ có thể tự "hết hạn" nếu biến số nền có xu hướng cấu trúc dài hạn — cần kiểm tra ổn định NGƯỠNG FILTER theo thời gian, không chỉ ổn định KẾT QUẢ. |

**Ý nghĩa phương pháp (quan trọng hơn từng kết luận Reject riêng lẻ):** Nhóm Q/R/S/Z6 cùng minh họa nguyên tắc mới thống nhất với Mduc — tách R-multiple GỘP (đo chất lượng tín hiệu thuần túy, không phụ thuộc $) khỏi R-multiple RÒNG (đo kết quả thực tế sau chi phí cố định + quản lý vốn $200). Nhưng phát hiện quan trọng hơn ở lần rà soát 2026-07-07: **permutation test "khác 0" KHÔNG đủ** để Confirm một tín hiệu — phải luôn đối chiếu với placebo cùng domain/cùng cơ chế thoát (nguyên tắc đã áp dụng đúng cho G1/Y/Z1/Z4 nhưng bị bỏ sót ở chính 2 tín hiệu S và G2 khi test như 1 chiến lược độc lập). Sau khi soát lại cả 2, dự án hiện KHÔNG còn tín hiệu định hướng (directional) nào trong catalog Confirmed — toàn bộ ✅ còn lại (A1-A3, C1-C3/E3, D1, E2/E4) là cơ chế về BIẾN ĐỘNG/THỜI ĐIỂM, không phải HƯỚNG giá. Xem `research_summary.md` phần quản lý vốn và Task #66.

## Bổ sung 2026-07-10 — kiểm chứng ĐẦY ĐỦ ICT/SMC (không chỉ liquidity sweep)

Mduc chỉ ra đúng lỗi: trước đó chỉ test 2 mảnh hẹp (E1/G1 — liquidity sweep) rồi khái quát "ICT/SMC đã bị bác bỏ" — kết luận vội. Research lại đầy đủ (web, 2026-07-10) cho thấy ICT/SMC gồm nhiều mảnh độc lập; đối chiếu và test riêng từng mảnh CHƯA từng đụng tới, dùng đúng rigor dự án (permutation/placebo cùng-domain, outlier-check, split-half, R chuẩn hoá theo ATR — tránh nhiễu do giá vàng tăng 3-4 lần qua 9 năm mẫu 2017-2026):

| Mảnh ICT/SMC | Trạng thái | Ghi chú |
|---|---|---|
| Market Structure (BOS/CHoCH) | Không cần test riêng | Về bản chất giống hệt Tầng 3 hiện tại (đọc swing HH/HL/LH/LL đa khung) — dự án đã làm, chỉ chưa gắn tên |
| Killzone (London/NY overlap) | ✅ đã Confirmed (khác tên) | Trùng hướng A1/A3 (overlap biến động cao hơn) — không cần test lại, tuy định nghĩa khung giờ ICT cụ thể (2-5h/7-10h NY) không khớp 100% A1/A3 |
| Liquidity sweep/stop hunt tại đỉnh/đáy cũ | ❌ Reject (đã có từ trước) | E1, G1 — xem mục "Cấu trúc thị trường" và "Bổ sung sau Phase 5" ở trên |
| **Order Block** (nến đối nghịch cuối trước impulsive move, retest bật lại) | ❌ Reject | `analysis/test_ict_ob_fvg_ote_v2.py`, H1 2017-2026, n=8.631, R chuẩn hoá ATR: mean=-0,013, gần y hệt placebo (-0,021), permutation p=0,712 — KHÔNG có edge. (Bản đầu dùng $ thô cho p=0,024 giả — do nhiễu lạm phát giá vàng theo thời gian, đã sửa) |
| **Fair Value Gap** (imbalance 3 nến, retest lấp gap) | ❌ Không đủ tin cậy | n=10.452, R chuẩn hoá ATR: mean=+0,050 (rất nhỏ), permutation p=0,012 (có ý nghĩa thống kê) nhưng outlier-check LẬT DẤU (-0,008) — hiệu ứng quá nhỏ + không bền, không dùng được thực tế |
| **OTE/Premium-Discount** (Fib 61,8%-78,6%) | ⚠️ Đáng chú ý NHẤT nhưng CHƯA sẵn sàng dùng | n=453 (vùng OTE), R chuẩn hoá %leg: mean=+0,667, outlier-check giữ dấu (+0,615), split-half nhất quán (+0,64/+0,70) — mạnh hơn hẳn OB/FVG. **NHƯNG:** cách phân nhóm hiện tại ("vùng SÂU NHẤT giá từng chạm trong 200 bar sau") chỉ biết được SAU KHI NHÌN LẠI — trader thật KHÔNG thể biết ngay lúc giá chạm 61,8% liệu nó có tiếp tục xuống sâu hơn (rơi vào nhóm "deep") hay dừng lại đó (nhóm "OTE") — cần test lại kiểu "vào lệnh ngay lúc chạm 61,8% bất kể sau đó ra sao" mới kết luận dùng được trong thực tế hay không |

**Kết luận cho `market_first_principles.md` mục 5 và `trading_method_first_principles.md` mục 4:** không đổi kết luận về liquidity sweep (vẫn Reject dứt điểm), nhưng SỬA lại tuyên bố "lõi ICT/SMC đã bị bác bỏ" thành chính xác hơn — chỉ 1 trong nhiều mảnh (liquidity sweep) bị bác bỏ, 2 mảnh khác (OB, FVG) cũng không dùng được (vì lý do khác — không có edge/edge quá nhỏ), còn OTE là hướng duy nhất đáng theo tiếp, có điều kiện.

## Bổ sung 2026-07-10 (lần 2) — test ICT/SMC nhu 1 CHUỖI LẮP RÁP hoàn chỉnh, không phải từng mảnh rời

Mduc chỉ ra đúng lỗi thứ hai: test rời rạc từng mảnh (OB/FVG/OTE độc lập) rồi kết luận độc lập là SAI CÁCH — ICT/SMC dạy như 1 trình tự liên kết (sweep → displacement/Market Structure Shift → Order Block hình thành TẠI đúng displacement đó → hồi về đúng vùng đó → SL ngay sau điểm sweep → TP tại pool thanh khoản đối diện), không phải các tín hiệu độc lập cộng dồn. Research lại đúng trình tự qua web (ICT Reversal Sequence, ICT risk management), lắp ráp thành 1 STRATEGY hoàn chỉnh có SL/TP thật, backtest bằng R-multiple thật (không phải chỉ "$ bật lại"):

`analysis/test_ict_combined_sequence_strategy_v2.py`, H1 2017-2026, n=3.048 lệnh thoả đủ cả chuỗi (sweep xác nhận → displacement ≥1,5×ATR → Order Block tại displacement → retest → SL ngay sau điểm sweep → TP = pool thanh khoản đối diện gần nhất chưa bị phá):

- **R trung bình = -0,2501, tỷ lệ thắng 36,6%** — âm rõ rệt.
- Outlier-check (loại top 1%): -0,3259 — càng âm hơn, không phải do vài lệnh outlier kéo xuống.
- Split-half: -0,2711 (nửa đầu) / -0,2291 (nửa sau) — nhất quán âm cả 2 giai đoạn.
- Placebo (lệnh ngẫu nhiên về bar+hướng, dùng ĐÚNG thuật toán tìm TP như trên): R=-0,0211, thắng 54,9% — gần hoà vốn như kỳ vọng ngẫu nhiên.
- Permutation real vs placebo: diff=-0,2290, **p=0,0000** — chuỗi ICT thật kém hơn NGẪU NHIÊN có ý nghĩa thống kê rõ ràng, không phải chỉ "không có edge" mà còn TỆ HƠN baseline ngẫu nhiên.

**Diễn giải:** SL đặt ngay sau điểm sweep (đúng luật ICT — "invalidate nếu giá quay lại vượt điểm sweep") lại chính là điểm YẾU — vì đây là vùng vừa biến động mạnh (vừa bị quét thanh khoản + displacement ngay sau), xác suất bị quét ngược lại lần nữa cao hơn bình thường, khiến SL kiểu này bị chạm thường xuyên hơn ngẫu nhiên. Kết hợp với việc từng mảnh cấu thành (sweep, OB) đã không có edge độc lập, chuỗi lắp ráp không "cộng dồn" ra edge dương — mà còn cộng dồn rủi ro SL-quá-sát tại đúng vùng dễ bị quét tiếp.

**SỬA 2026-07-10 (lần 3, Mduc chỉ ra đúng — đừng vội chốt/ứng dụng):** kết luận trên chỉ test trên 1 KHUNG DUY NHẤT (H1 cho toàn bộ sweep+displacement+OB+retest). ICT/SMC nguyên bản là phương pháp ĐA KHUNG theo thiết kế (HTF D1/H4 xác định bias + đánh dấu liquidity pool, LTF M15/M5/M1 mới xác nhận CHoCH/displacement và vào lệnh) — test đơn-khung ở trên là 1 PHIÊN BẢN ĐƠN GIẢN HOÁ, chưa phải đúng bản chất phương pháp. KHÔNG coi đây là kết luận cuối/dứt điểm, KHÔNG áp dụng vào hệ thống sống — cần test thêm bản đa khung (HTF cho sweep/pool, LTF cho displacement/entry) trước khi kết luận thật sự. Xem bản đa khung ở mục ngay dưới.

## Bổ sung 2026-07-10 (lần 4) — bản ĐA KHUNG (multi-timeframe) đúng chuẩn ICT, có nguồn xác nhận

Trước khi code, đã research lại tổ hợp khung "chuẩn" ICT dạy (không tự suy luận) — 2 nguồn độc lập cùng khớp: **Daily (bias) → H4 (vùng/premise) → M15 (trigger entry) → M5 (chính xác hoá)**. Thiết kế test: HTF=H4 (resample từ H1, xác định swing/liquidity pool + phát hiện sweep + nguồn TP), LTF=M15 (xác nhận displacement/Market Structure Shift ngay sau sweep H4, tìm Order Block, chờ giá hồi về mới vào lệnh) — đúng 1 phần hợp lệ của tổ hợp chuẩn trên (CHƯA gồm lớp M5 "chính xác hoá" cuối — dữ liệu M5 của dự án chỉ ~16,9 tháng, ngắn hơn cả M15, sẽ làm mẫu quá nhỏ nếu ghép thêm).

`analysis/test_ict_mtf_sequence_strategy.py`, H4 (2017-2026, resample từ H1) + M15 (2022-04→2026-07, do dữ liệu M15 chỉ có khoảng này — mẫu nhỏ hơn hẳn bản H1-only vì giới hạn dữ liệu, không phải giới hạn phương pháp), n=957 lệnh thoả chuỗi:

- **R trung bình = +0,0225** (gần hoà, khác hẳn bản H1-only âm nặng) nhưng outlier-check LẬT DẤU (-0,1078) — không bền.
- Split-half LẬT DẤU: -0,0826 (nửa đầu) / +0,1273 (nửa sau) — không ổn định theo thời gian.
- Win rate 31,5% — vẫn thấp, dựa vào ít lệnh thắng lớn (TP xa, R:R cao kiểu ICT) để gần hoà vốn.
- Placebo (CÙNG thuật toán tìm TP H4): R=+0,1613 — cao HƠN cả bản thật.
- Permutation real vs placebo: diff=-0,1388, **p=0,244 — KHÔNG có ý nghĩa thống kê** (khác bản H1-only có p=0,0000 rõ ràng).

**Kết luận (đã đủ 2 bản — đơn khung H1 và đa khung H4/M15, cả 2 đều không cho kết quả dương):** bản đa khung không "cứu" được ICT/SMC — không thua ngẫu nhiên có ý nghĩa như bản H1-only, nhưng CŨNG không thắng ngẫu nhiên (p=0,244, và bản thân kết quả thật không ổn định qua outlier-check/split-half). Đây là bằng chứng HỘI TỤ (2 cách lắp ráp độc lập, cùng không tìm thấy edge dương) chứ không phải 1 lần test đơn lẻ. Giới hạn còn lại (nói rõ, không giấu): (1) chưa test lớp M5 "chính xác hoá" cuối cùng của tổ hợp chuẩn — dữ liệu không đủ dài; (2) mẫu M15 chỉ 4,25 năm (ngắn hơn H1 9 năm) nên độ mạnh thống kê thấp hơn. Không đủ căn cứ để nói "ICT/SMC chắc chắn vô giá trị dưới MỌI hình thức", nhưng đủ căn cứ để KHÔNG ưu tiên tiếp tục theo hướng này cho hệ thống sống hiện tại — 2/2 phép test độc lập, đúng chuẩn nguồn, đều không cho kết quả dùng được.

## Bổ sung 2026-07-10 (combination xuyên-domain) — mảnh ICT-vị-trí (Rejected riêng lẻ) đứng CẠNH mảnh thật của dự án (3b absorption/E3/session), không phải ICT-nội-bộ

**Câu hỏi Mduc đặt ra (KHÔNG phải Constraint #6 lặp lại):** 3 mảnh ICT/SMC (sweep, Order Block, OTE) đều đã Rejected/không đủ bằng chứng khi đứng MỘT MÌNH (mục "Bổ sung 2026-07-10" ở trên). Nhưng Constraint #6 (`master_strategy_synthesis.md` II.6) nói về việc kết hợp NHIỀU mảnh CÙNG LOẠI (không có gì thật để kết hợp) — ở đây 2 mảnh có VAI TRÒ khác nhau thật: ICT trả lời **Ở ĐÂU** (vị trí cấu trúc), mục 3b/E3/session trả lời **CÓ THẬT KHÔNG** (cơ chế dòng lệnh, đã Confirmed). Theo đúng khung Domain/Pattern/Constraint (`market-truth` skill, `domain-thi-truong.md`): domain "vị trí cấu trúc ICT" có thể vẫn đúng dù pattern "ICT tự đứng một mình" đã Reject — câu hỏi đúng là liệu vị trí đó có PHỐI HỢP được với 1 domain khác đã Confirmed hay không. 3 test độc lập dưới đây trả lời câu hỏi này bằng dữ liệu thật, dùng đúng rigor đã thiết lập (permutation, outlier-check ±1%, split-half theo thời gian, placebo domain-matched).

### Test 1 — Sweep (vị trí, E1/G1) + absorption mục 3b (cơ chế) — `analysis/test_combo_sweep_absorption.py`, M15 2022-2026

Sweep event = giá vượt swing fractal cũ rồi đóng cửa quay lại trong (định nghĩa y hệt `test_ict_combined_sequence_strategy_v2.py`). Absorption = body_ratio dưới tercile thấp nhất trong quần thể volume-spike (công thức y hệt `test_effort_vs_result_informed_liquidity.py`).

| Nhóm | n | mean_R | win% | outlier-check ±1% | split-half |
|---|---|---|---|---|---|
| (a) sweep + absorption (hướng = sweep-hàm-ý) | 268 | +0,0950 | 54,1% | +0,0828 | +0,0960 / +0,0941 |
| (b) sweep, KHÔNG absorption | 14.263 | -0,0161 | 49,0% | -0,0215 | -0,0117 / -0,0205 |
| (c) absorption NGOÀI sweep (baseline 3b, hướng = đảo chiều bar) | 888 | +0,0554 | 53,7% | +0,0589 | +0,0214 / +0,0893 |

Permutation: (a) vs (b) p=0,296; (a) vs (c) p=0,723; (b) vs (c) p=0,233 — không cặp nào có ý nghĩa. **Placebo domain-matched (bar ngẫu nhiên, hướng khớp đúng tỷ lệ long/short của nhóm a):** mean_R=+0,0790 — GẦN BẰNG (a) thật (+0,0950), permutation (a) vs placebo p=0,893. Đây là điểm mấu chốt: phần lớn mean_R dương của (a) đến từ việc hướng nhóm (a) lệch về phía đang có drift thuận lợi trong giai đoạn mẫu (đúng bài học Nhóm Y/S — "cứ đặt lệnh đúng hướng lệch của dữ liệu là đã đẹp, không cần cơ chế gì"), KHÔNG phải giá trị riêng của tổ hợp sweep+absorption. Split-half của (a) rất ổn định (+0,096/+0,094) — nhưng đây là ổn định của "may mắn theo hướng thuận lợi", không phải bằng chứng edge, vì đã bị placebo cùng-hướng bắt kịp gần như hoàn toàn.

**Kết luận Test 1 — KHÔNG Confirm, không Reject dứt điểm (n nhỏ + placebo bắt kịp):** tổ hợp sweep+3b không cho thêm giá trị đo được ngoài base rate hướng đã có trong placebo domain-matched.

### Test 2 — Order Block (vị trí) + E3 volume spike/session overlap (thời điểm, đã Confirmed) — `analysis/test_combo_ob_trigger.py`, H1 2017-2026

OB = nến đối nghịch cuối trước impulsive move ≥1,5×ATR, retest trong 500 bar (định nghĩa y hệt `test_ict_ob_fvg_ote_v2.py`). Trigger thật = E3 volume spike (H1, mean+2std) HOẶC session overlap London/NY (giờ 12-15 GMT, A1/A3).

| Nhóm | n | mean_R | win% | outlier-check ±1% | split-half |
|---|---|---|---|---|---|
| (i) OB + CÓ trigger thật | 3.938 | -0,0182 | 50,7% | -0,0297 | -0,0344 / -0,0020 |
| (ii) OB, KHÔNG trigger | 4.693 | -0,0095 | 51,8% | -0,0033 | -0,0440 / +0,0249 (lật dấu) |

Permutation (i) vs (ii): diff=-0,0087, p=0,803 — trigger thật KHÔNG cải thiện OB, nếu có thì hơi TỆ HƠN. Placebo domain-matched (bar ngẫu nhiên nhưng CÙNG trạng thái trigger): placebo-trigger mean_R=+0,0055 (cao hơn OB+trigger thật), placebo-no-trigger mean_R=+0,0146 (cao hơn OB-không-trigger thật) — cả 2 permutation vs placebo đều không có ý nghĩa (p=0,53 và p=0,40) nhưng dấu đều theo hướng OB thật KÉM HƠN ngẫu nhiên cùng trạng thái trigger, khớp với kết luận Reject gốc của OB đứng một mình.

**Kết luận Test 2 — KHÔNG Confirm, nghiêng Reject:** gắn thêm E3/session (dù là cơ chế thật Confirmed) vào vị trí OB không tạo ra giá trị — bản thân vị trí OB (constraint đã biết: nến đối nghịch không phân biệt được actor nào tạo ra nó, xem `market_first_principles.md` mục 5) không được "cứu" bởi việc đúng lúc có dòng lệnh thông tin thật đi qua.

### Test 3 — OTE viết lại KHÔNG look-ahead + absorption mục 3b — `analysis/test_combo_ote_absorption_nolookahead.py`, H1 2017-2026

**Sửa lỗi phương pháp luận của bản OTE cũ** (`test_ict_ob_fvg_ote_v2.py`): bản cũ phân loại "deep zone" bằng cách nhìn tới 200 bar tương lai để biết giá có đi sâu hơn 78,6% hay không rồi MỚI gán nhãn cho lần chạm 61,8% — đây là look-ahead thật (dùng tương lai để nhãn quá khứ). Bản mới: quét tuần tự từng bar, ghi nhận "chạm OTE" ngay LẦN ĐẦU retrace_pct rơi vào [61,8%, 78,6%), không quan tâm sau đó giá đi đâu (R vẫn đo bằng cách nhìn 5 bar sau, đây là bước đo KẾT QUẢ chuẩn, không phải look-ahead trong PHÂN LOẠI).

| Nhóm | n | mean_R | win% | outlier-check ±1% | split-half |
|---|---|---|---|---|---|
| (a) OTE-touch + absorption đúng bar (hướng=leg) | 69 | -0,1285 | 39,1% | -0,1108 | -0,1045 / -0,1517 |
| (b) OTE-touch, KHÔNG absorption (hướng=leg) | 6.978 | -0,0173 | 51,7% | -0,0142 | -0,0211 / -0,0135 |
| (c) absorption NGOÀI vùng OTE, bất kỳ đâu trong leg (hướng=leg) | 7.436 | -0,0236 | 51,2% | -0,0166 | -0,0349 / -0,0124 |
| Placebo (1 điểm ngẫu nhiên/leg, hướng=leg) | 11.801 | -0,2263 | 38,5% | -0,2137 | — |

Permutation: (a) vs (b) p=0,261 (n=69 quá nhỏ, không đủ phân biệt dù (a) âm hơn nhiều); **(b) vs (c) p=0,671 — GẦN NHƯ TRÙNG NHAU, đây là câu trả lời trực tiếp cho câu hỏi combination: "đứng đúng vùng OTE" KHÔNG thêm giá trị gì so với có tín hiệu 3b ở BẤT KỲ đâu trong leg** — vị trí OTE không khuếch đại/lọc được cơ chế absorption. (c) vs placebo: diff=+0,2027, **p=0,0000** — có ý nghĩa thống kê, nhưng đây KHÔNG phải edge dương (mean_R của (c) vẫn ÂM, -0,0236) — chỉ là "kém âm hơn" 1 baseline ngẫu nhiên rất âm (đặt cược tiếp diễn tại 1 điểm ngẫu nhiên trong leg đang hồi về nói chung tệ, khớp F3 mean-reversion), split-half vẫn âm cả 2 nửa — không đủ để gọi là edge, chỉ là 1 phát hiện phụ về baseline cấu trúc.

**Kết luận Test 3 — KHÔNG Confirm. Vị trí OTE không thêm giá trị đo được ngoài tín hiệu 3b đứng một mình** (p=0,671 giữa (b) và (c), gần như đồng nhất). Nhóm (a) — tổ hợp đầy đủ OTE+absorption — cho kết quả TỆ NHẤT trong 3 nhóm (mean_R=-0,1285, split-half nhất quán âm), nhưng n=69 quá nhỏ để kết luận dứt khoát; không đủ căn cứ Reject dứt điểm, chỉ đủ căn cứ KHÔNG dùng.

### Kết luận chung 3 test (Domain/Pattern/Constraint)

- **Domain "vị trí cấu trúc ICT" (sweep/OB/OTE)** — vẫn KHÔNG có bằng chứng đủ mạnh để coi là domain thật độc lập (đúng kết luận trước đó), và giờ có thêm bằng chứng: KHÔNG "sống lại" khi ghép với 1 domain khác đã Confirmed (absorption 3b, E3, session overlap).
- **Domain "absorption/E3/session"** — KHÔNG bị ảnh hưởng bởi kết luận trên, vẫn giữ nguyên trạng thái Confirmed đã có (mục 3b 1 chiều, E3, A1/A3) — 3 test này chỉ nói về việc GHÉP THÊM vị trí ICT không tạo giá trị mới, không nói gì về giá trị riêng của các mảnh Confirmed đó.
- **Pattern "kết hợp vị trí ICT + cơ chế thật"** — cả 3 cách ghép cụ thể đã thử đều KHÔNG cho kết quả dương ổn định qua placebo domain-matched. Điểm chung xuyên suốt cả 3 test: bất cứ khi nào 1 nhóm "trông đẹp" (Test 1 nhóm a, Test 3 nhóm c-vs-placebo), khi đối chiếu đúng placebo domain-matched (cùng hướng/cùng trạng thái regime), phần "đẹp" đó biến mất hoặc lộ ra là base-rate hướng thuận lợi — đúng bài học Nhóm Y/S/Z lặp lại lần thứ N.
- **Không có tổ hợp nào đủ điều kiện "dừng lại báo cáo xin quyết định tích hợp"** (theo yêu cầu ban đầu) — cả 3 đều KHÔNG Confirm, 2/3 nghiêng Reject (Test 2, Test 3 phần OTE-vị-trí), 1/3 chưa đủ dữ liệu để kết luận dứt điểm (Test 1, n nhỏ). KHÔNG tích hợp gì vào `market_analysis_method.md`/`trading_method_first_principles.md`.
- **Giá trị phụ giữ lại dù không Confirm:** script Test 3 đã sửa đúng 1 lỗi look-ahead thật của `test_ict_ob_fvg_ote_v2.py::test_ote()` (bản cũ dùng tương lai để nhãn quá khứ) — nếu sau này có ai quay lại đo OTE, dùng bản `test_combo_ote_absorption_nolookahead.py` làm chuẩn, không dùng lại bản cũ.

## Bổ sung 2026-07-10 (AMD/Power of Three, sequence theo phiên) — mảnh CUỐI CÙNG đóng hẳn taxonomy ICT/SMC

**Vì sao cần test riêng dù 3 thành phần đã Reject dưới tên khác:** Accumulation (G4 — Initial Balance hẹp), Manipulation (E1/G1 — liquidity sweep/stop hunt), Distribution (F3 — tiếp diễn/momentum sau breakout) đều đã Rejected RIÊNG LẺ từ trước. Nhưng đúng khung Domain/Pattern/Constraint (`domain-thi-truong.md`) và đúng bài học đã áp dụng cho chuỗi sweep→OB→FVG→retest (mục "Bổ sung 2026-07-10 lần 2" ở trên — test rời rạc khác test cả chuỗi lắp ráp): claim CỤ THỂ của AMD không phải "3 hiện tượng này tồn tại độc lập" mà là "3 pha này xảy ra ĐÚNG THỨ TỰ, ĐÚNG KHUNG PHIÊN trong CÙNG 1 ngày, pha sau phụ thuộc kết quả pha trước" — 1 claim về SEQUENCE, chưa từng bị test dưới dạng đó.

**Khung giờ (research web 2026-07-10, 2 nguồn độc lập, không tự suy đoán):**
- Accumulation = phiên Á, **00:00-07:00 GMT** — khớp đúng `asia_hours` đã dùng cho A1/A2b/A3 (`test_group_a_c.py`), và khớp mô tả nguồn ("accumulation phase typically occurs during the Asian session and ends at the beginning of the ICT London Killzone").
- Manipulation = London Open Kill Zone, **07:00-10:00 GMT** — [tradingrage.com](https://tradingrage.com/learn/ict-killzone-explained) và [tradingfinder.com](https://tradingfinder.com/education/forex/ict-kill-zones/) cùng cho GMT 07:00-10:00 (2 nguồn độc lập khớp nhau).
- Distribution = New York AM Kill Zone, **12:00-16:00 GMT** — khớp ĐÚNG `OVERLAP_HOURS`/A1/A3 đã Confirmed của dự án (giờ 12-15) và khớp nguồn web (12:00-15:00 GMT cho forex).

**Định nghĩa (`analysis/test_ict_amd_power_of_three_sequence.py`, tái sử dụng nguyên văn logic sweep-confirm từ `test_ict_combined_sequence_strategy_v2.py`, BREAK_MIN_PCT=0,0005):** accumulation range = high/low toàn bộ bar phiên Á trong ngày; manipulation event = trong London KZ, giá phá qua (high/low) accumulation range rồi đóng cửa quay lại trong range (bar chạm hoặc bar kế tiếp) — phá high → dự đoán distribution SHORT, phá low → dự đoán LONG; distribution = return từ open bar đầu tới close bar cuối NY KZ theo đúng hướng dự đoán, chuẩn hoá ATR14. Chỉ tính ngày có đủ cả 3 pha đúng thứ tự cùng ngày.

**Kết quả — H1 2017-2026 (>=2017-02-27), n=865 ngày thoả đủ chuỗi (LONG=422, SHORT=443):**

| Nhóm | n | mean_R | win% | outlier-check ±1% | split-half |
|---|---|---|---|---|---|
| AMD sequence thật | 865 | -0,0580 | 50,5% | -0,0615 | -0,0450 / -0,0710 |
| Placebo domain-matched (ngày khác, hướng ngẫu nhiên theo đúng tỷ lệ long/short thật, cùng công thức/khung NY KZ) | 865 | +0,0401 | 48,4% | +0,0221 | +0,0281 / +0,0521 |

Permutation (3000 lần, seed=42): observed diff=-0,0981, **p=0,4280 — không có ý nghĩa thống kê**, nhưng AMD thật ÂM trong khi placebo DƯƠNG — hướng dấu ngược lại kỳ vọng, nhất quán ở cả outlier-check (không lật dấu, không bị vài lệnh outlier chi phối) và split-half (âm cả 2 nửa thời gian). Đây là dạng "âm tính sạch" giống hệt 5 lần test ICT trước — không phải trường hợp mơ hồ cần thêm dữ liệu.

**Kết luận theo đúng 3 tầng Constraint #7 (`master_strategy_synthesis.md` II.7), không gộp:**
1. *Rule tự động không gate* — trả lời được: KHÔNG có edge, thậm chí thật còn kém hơn ngẫu nhiên (dù không có ý nghĩa thống kê p=0,428).
2. *Rule + biến ngữ cảnh cụ thể (khung giờ chuẩn ICT cho từng pha, đã research đúng nguồn)* — trả lời được TRONG PHẠM VI đã gate: sequence đúng thứ tự/đúng phiên KHÔNG cứu được 3 mảnh đã Reject riêng lẻ — ghép chuỗi không tạo ra edge mới, khớp đúng kết luận `market_first_principles.md` mục 3c (bằng chứng cascade đa khung chỉ có cho BIẾN ĐỘNG, không có cho HƯỚNG — AMD ngầm giả định London "biết trước" hướng NY sẽ đi, đúng loại giả định cascade-hướng đã bị bác bỏ).
3. *Người kinh nghiệm đọc trực tiếp, tổng hợp ngữ cảnh không mã hoá được* — backtest KHÔNG trả lời được câu này, không riêng AMD.

**Nối với 3 kết luận gốc:** không đổi kết luận G4 (Reject, ngược hướng hoàn toàn), E1/G1 (Reject, không có actor thật đứng sau — xem `market_first_principles.md` mục 5), F3 (Reject, đảo chiều nhẹ chứ không tiếp diễn) — 3 mảnh vẫn đứng độc lập đúng như đã Reject. AMD-như-sequence là phép test THỨ 6 (2 chuỗi ICT-nội-bộ + 3 combo xuyên-domain + AMD) cho cùng 1 kết luận hội tụ: không có cách lắp ráp nào của ICT/SMC — dù đơn khung, đa khung, ghép cơ chế thật, hay đúng sequence theo phiên như nguyên bản dạy — sống sót qua placebo domain-matched.

**Đóng dứt điểm taxonomy ICT/SMC của dự án (bản đầu — xem SỬA LẠI ngay dưới, kết luận không đổi nhưng đặc tả test đã sửa vì phát hiện lỗi vai trò):** đây là mảnh cuối cùng chưa test trong danh sách đã liệt kê ở `trading_method_first_principles.md` mục 4 (Power of Three/AMD, Silver Bullet, Judas Swing, killzone đúng giờ ICT). Silver Bullet và Judas Swing chia sẻ đúng cơ chế gốc đã bác bỏ ở đây (killzone + sweep/reversal, chỉ khác khung giờ cụ thể) — không cần test riêng thêm, cùng lỗ hổng domain-level.

## Bổ sung 2026-07-10 (AMD sửa lại — vai trò trigger, không phải nguồn hướng)

**Lỗi đặc tả của bản test trước (mục ngay trên):** `test_ict_amd_power_of_three_sequence.py` coi manipulation event (sweep tại London KZ) TỰ NÓ sinh ra hướng distribution — tức đối xử AMD như 1 nguồn HƯỚNG độc lập (vai trò Tầng 3). Research web mới (2026-07-10, nguồn writofinance.com/ttrades.com/fluxcharts.com/fxnx.com) xác nhận đây là hiểu sai bản chất: "Power of Three is not a standalone strategy... foundational precondition" — "daily bias has to be set FIRST [từ HTF]... Judas Swing is the trigger that times the entry within that direction". Đúng vai trò AMD/manipulation = **Tầng 2 (TRIGGER thời điểm, như E3)**, KHÔNG PHẢI Tầng 3 (HƯỚNG) — khớp đúng phân tầng đã có ở `market_analysis_method.md` mục 6 ("Tầng 2 = đồng hồ báo thức, KHÔNG PHẢI điểm cộng/hướng" vs "Tầng 3 = LÕI, không có công thức cơ học thay thế").

**Sửa lại đúng vai trò (`analysis/test_ict_amd_as_trigger_not_direction.py`):** hướng phải đến từ Daily Bias xác lập TRƯỚC ở HTF (D1) — vì backtest không có phán đoán người thật ở Tầng 3, dùng **PROXY CƠ HỌC bắt buộc phải ghi rõ giới hạn**: tại đầu mỗi ngày, lấy 2 swing-high D1 và 2 swing-low D1 CONFIRMED gần nhất (fractal 5-bar, `swing_utils.find_fractals`, chỉ dùng swing đã đủ 2 bar xác nhận TRƯỚC ngày đang xét — tránh look-ahead) → HH+HL = Bias LONG, LH+LL = Bias SHORT, hỗn hợp = loại ngày. Manipulation event (tái sử dụng nguyên văn `find_manipulation_event` của bản trước) chỉ đóng vai trò TRIGGER — lọc xem có nên tin Bias ngày đó hay không, không tự sinh hướng.

**3 nhóm so sánh, H1 2017-2026 (>=2017-02-27), cùng tập U (Bias rõ + accumulation hợp lệ + London KZ có dữ liệu + NY KZ hợp lệ, n=1.569 ngày):**

| Nhóm | n | mean_R | win% | outlier-check ±1% | split-half |
|---|---|---|---|---|---|
| (a) Bias + manipulation event ĐÚNG chiều Bias (subset U) | 277 | **-0,5144** | 46,9% | -0,5081 | -0,7432 / -0,2872 |
| (b) Toàn bộ U, hướng = Bias, KHÔNG cần trigger | 1.569 | -0,0708 | 51,1% | -0,0682 | -0,1279 / -0,0137 |
| (c) Placebo domain-matched (ngày khác, hướng ngẫu nhiên theo tỷ lệ nhóm a) | 277 | +0,1164 | 50,2% | +0,1222 | +0,0993 / +0,1333 |

Permutation (a) vs (b): observed diff=-0,4436, **p=0,0040**. Permutation (a) vs (c): observed diff=-0,6307, **p=0,0020**. Cả 2 đều có ý nghĩa thống kê — nhưng theo hướng NGƯỢC kỳ vọng ICT: có trigger khớp Bias (a) KÉM HƠN cả không cần trigger (b) LẪN ngẫu nhiên (c), không phải tốt hơn. Đã verify không phải bug: kiểm tra thủ công dữ liệu thô 1 ngày cực đoan trong nhóm (a) (2019-01-25, Bias SHORT khớp manipulation, nhưng NY KZ giá thật tăng từ 1284,5→1297,4, ATR ngày đó chỉ 1,41 → R=-9,17) xác nhận đây là chuyển động giá THẬT, không phải lỗi tính toán. Outlier-check gần như không đổi (-0,5144→-0,5081) — không phải do vài lệnh outlier, split-half âm cả 2 nửa (dù biên độ khác nhau) — kết quả bền, không phải nhiễu ngẫu nhiên 1 lần.

**Diễn giải (Domain/Pattern/Constraint):** kết hợp "Bias D1 đã trưởng thành (đủ 2 swing xác nhận, tức xu hướng đã chạy được 1 khoảng)" VÀ "London KZ vừa xác nhận đúng hướng đó" nhiều khả năng đang chọn lọc ra đúng nhóm ngày TREND ĐÃ GIÀ/GẦN KIỆT SỨC (late-stage) — đúng cơ chế feedback loop dương tự triệt tiêu đã nói ở `domain-thi-truong.md` (leverage tầng 7, herding/FOMO tự khuếch đại "đến khi kiệt sức"), khiến NY KZ có xu hướng đảo mạnh NGƯỢC lại đúng lúc setup ICT "trông đẹp nhất". Đây KHÔNG phải bằng chứng nên fade ngược nhóm (a) (n=277, chưa đủ rigor để Confirm 1 chiến lược MỚI theo hướng ngược — cần permutation/outlier-check/split-half riêng cho ý tưởng đó, ngoài phạm vi câu hỏi đang trả lời), chỉ là 1 diễn giải cơ chế khả dĩ cho kết quả quan sát được.

**Kết luận — CÂU HỎI ĐÚNG đã được trả lời, kết luận cũ ĐƯỢC CỦNG CỐ MẠNH HƠN, không đảo ngược:** "Manipulation event (trigger) có làm nhóm được lọc TỐT HƠN chỉ-dùng-Bias không?" — KHÔNG, và còn tệ hơn có ý nghĩa thống kê (p<0,01 cả 2 phía). AMD-as-trigger không những "không thêm giá trị ngoài Bias" (giả thuyết Reject nhẹ ban đầu) mà còn PHẢN TÁC DỤNG khi ghép với đúng vai trò Tầng 2/Tầng 3 mà ICT thực sự dạy. Đây không phải kết quả đáng chú ý tích cực (không dừng lại xin tích hợp) — là REJECT, mạnh hơn bản test trước.

**Đóng dứt điểm taxonomy ICT/SMC của dự án (bản cuối):** đã test AMD dưới cả 2 cách hiểu vai trò khả dĩ (nguồn hướng độc lập — Reject; trigger cho Bias HTF — Reject mạnh hơn, có ý nghĩa thống kê ngược hướng). Không còn cách diễn giải AMD nào chưa test. Giữ nguyên kết luận: Silver Bullet/Judas Swing chia sẻ cùng cơ chế killzone+sweep/reversal đã bác bỏ ở cả 2 bản test này, không cần test riêng. Từ nay đóng hẳn hướng nghiên cứu ICT/SMC, không ưu tiên quay lại trừ khi có lý do cụ thể khác biệt hẳn.

## Bổ sung 2026-07-11 (đối chiếu tài liệu research ngoài "Nghiên Cứu Khái Niệm ICT_SMC.md") — hội tụ độc lập, không sửa kết luận cũ

Tài liệu do 1 AI research ngoài tổng hợp (69 nguồn, top-down lý thuyết+phê bình cộng đồng — khác hẳn hướng bottom-up test dữ liệu thật của dự án) — đối chiếu cho thấy **hội tụ độc lập** với 6 lần Reject thực nghiệm ở trên. Ghi lại làm tham chiếu, KHÔNG thay đổi bất kỳ kết luận Confirm/Reject nào đã có.

1. **Xác nhận độc lập gốc Wyckoff của AMD** (đã tự suy ra ở mục AMD-as-trigger phía trên): tài liệu ghi rõ PO3/AMD "kế thừa trực tiếp từ Phương pháp Richard Wyckoff", Liquidity Sweep = Spring/Upthrust của Wyckoff. Không còn là suy luận riêng của dự án — có nguồn ngoài xác nhận.
2. **Xác nhận độc lập nguyên nhân gốc khiến sweep/OB/FVG Reject** (mục "Phản Biện Về Thuật Toán Trung Tâm IPDA"): dưới lăng kính market microstructure thật, narrative "thuật toán cố ý săn stop" phi thực tế — sweep chỉ là phản ứng cơ học của sổ lệnh khi 1 chuỗi cắt lỗ đồng loạt bị kích hoạt trong thanh khoản mỏng (cascading stops), khớp đúng lý giải Kyle/Glosten-Milgrom đã dùng ở `market_first_principles.md` mục 5.
3. **Case cụ thể củng cố cảnh báo "nhiều người có profit ICT thật" cần nghi ngờ mạnh:** người sáng lập ICT (Michael J. Huddleston) từng thổi tài khoản ở giải đấu CÓ KIỂM TOÁN (Robbins World Cup of Trading), bị phát hiện dùng ảnh chỉnh sửa giả sao kê rút tiền, phần lớn thu nhập thật đến từ khoá học/YouTube chứ không phải lợi nhuận trade thật.
4. **Kết luận riêng của tài liệu này** (không được yêu cầu, tự rút ra) trùng gần như nguyên văn với `trading_method_first_principles.md` mục 6-7: ICT không có edge cơ học, giá trị thật là ngôn ngữ mô tả cấu trúc giúp con người kỷ luật hoá phán đoán, không phải công thức. 2 phương pháp độc lập (test thực nghiệm + tổng hợp phê bình) hội tụ cùng 1 kết luận.
5. **Cảnh báo tâm lý mới, đáng nhớ:** mô hình MMXM (giữ lệnh xuyên rung lắc, tin giá sẽ quay lại "Origin Consolidation") là ĐÚNG DẠNG cạm bẫy Constraint #5/Z4 đã Reject ("giữ lệnh vì đà còn tốt" = cược hướng trần trụi đội lốt quản lý lệnh). Nếu sau này thấy mình dùng narrative kiểu MMXM để biện minh giữ lệnh thua, đây là dấu hiệu tự-kiểm, không phải lý do kỹ thuật mới.
6. **Chưa đóng, không vội test:** Trinity Gaps dùng SMT Divergence (phân kỳ liên thị trường, VD Gold vs Silver) thay vì sweep — loại cơ chế xác nhận KHÁC hẳn (đa tài sản) so với toàn bộ 6 test đã làm (chỉ OHLC/volume 1 tài sản) — chưa bị bác bỏ trực tiếp. Ghi nhận để biết, không mở lại hướng nghiên cứu trừ khi có lý do cụ thể.
7. **Từ vựng mới đáng đưa vào "indicator" hiển thị sự kiện (không phải rule để test):** CISD (đổi trạng thái giao hàng dựa thân nến, tín hiệu sớm hơn MSS), Dealing Range/IRL-ERL (định nghĩa sạch cho vị trí giá trong phạm vi hiện tại), NDOG/NWOG (khoảng trống mở phiên ngày/tuần, chưa test).

**Giới hạn trung thực:** tài liệu nguồn có vài claim số liệu không kiểm chứng được (VD "16.000 biến thể backtest", "BPR win rate 60-70%") — đây là claim THỨ CẤP từ chính cộng đồng ICT/nguồn phê bình, KHÔNG phải số liệu tự dự án đo — không dùng làm căn cứ định lượng, chỉ tham khảo định tính.

## Ưu tiên khi bắt đầu Phase 5

Hai phát hiện ❌ có tính "phá khung" nhất, đáng đối chiếu với phương pháp nổi tiếng TRƯỚC (không phải ngẫu nhiên — đây là những điểm dữ liệu nói khác hẳn niềm tin phổ biến):
1. **E1 (liquidity pool/stop hunt bị bác bỏ)** — đối chiếu trực tiếp với rule "Liquidity Sweep", "Stop Hunt", "Old High/Low as Liquidity" của ICT/SMC.
2. **F3 (momentum/tiếp diễn bị bác bỏ, thực ra mean-reversion nhẹ)** — đối chiếu với mọi phương pháp trend-following thuần túy (breakout-and-hold, momentum continuation).

Đây là 2 chỗ dữ liệu thật của XAUUSD nói khác với "lore" phổ biến trong cộng đồng trading — đúng tinh thần ban đầu của dự án (không copy phương pháp nào mà không kiểm chứng).
