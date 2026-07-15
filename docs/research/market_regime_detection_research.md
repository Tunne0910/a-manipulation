# Nghiên cứu regime detection (trending vs ranging) — nền tảng cho "nhận định thị trường"

**Ngày tạo:** 2026-07-10. **Lý do:** sau khủng hoảng `scalp_range_revert` (dự án tự chế "net_drift" để phân biệt trend/range mà không hề kiểm chứng — hoá ra không phân biệt được gì cả, xem `scalping_range_revert_checklist.md`), Mduc yêu cầu nghiên cứu lại từ đầu phần **nhận định thị trường** — tiền đề của mọi chiến lược, tách bạch khỏi bản thân chiến lược. Tài liệu này khảo sát các kỹ thuật phân loại regime ĐÃ được kiểm chứng trong giới định lượng (không tự chế), rồi tự test bằng dữ liệu XAUUSD thật của dự án trước khi tin — đúng kỷ luật bằng chứng của `market-truth` skill.

---

## 1. Khảo sát kỹ thuật — cái nào có nền tảng thật, cái nào chỉ là công cụ trading phổ biến

| Kỹ thuật | Nền tảng | Đánh giá |
|---|---|---|
| **Variance Ratio Test (Lo-MacKinlay 1988)** | Kiểm định thống kê học thuật chuẩn, đăng Journal of Finance/Review of Financial Studies. Có tiền lệ áp dụng trực tiếp cho tỷ giá ngoại hối (Liu 1991, *Journal of Finance*, tuần 1974-1989) | **Đáng tin nhất** — có cơ sở toán học rõ (so sánh phương sai return q-kỳ với q lần phương sai 1-kỳ), không phải "công thức trading" tự chế |
| **Hurst Exponent** | Có nền tảng toán học (R/S analysis, Hurst 1951), nhưng nhiều nghiên cứu (kể cả trên arXiv/ResearchGate) cảnh báo **ước lượng không đáng tin trên chuỗi NGẮN** — đúng tình huống cửa sổ 30-45 nến M1 của dự án | Về lý thuyết đo đúng thứ cần, nhưng RỦI RO kỹ thuật cao ở khung thời gian đang dùng — cần thận trọng đặc biệt nếu test |
| **Kaufman Efficiency Ratio, Choppiness Index, ADX** | Công cụ phổ biến trong giới trading thực chiến (Kaufman 1995, Wilder), KHÔNG tìm thấy bằng chứng học thuật bình duyệt (peer-review) so sánh trực tiếp — search trả về chủ yếu diễn đàn/nền tảng trading | **[TA tiêu chuẩn, chưa test riêng]** — không bị bác bỏ bởi bất kỳ Reject nào của dự án, nhưng cũng chưa có nền tảng học thuật mạnh như VR test. Có thể test sau nếu VR không đủ |

**Repo https://github.com/HKUDS/Vibe-Trading** (Mduc yêu cầu xem thử): đã đọc README (627 dòng lấy được, bị cắt so với bản đầy đủ). Đây là framework agent LLM cho nghiên cứu định lượng/backtest cổ phiếu-crypto (Alpha Zoo 456 factor, multi-agent LLM, Shadow Account phân tích hành vi sau giao dịch) — **KHÔNG có module nhận định thị trường sống cho forex/vàng, không có XAUUSD, không hướng tới scalping ngắn hạn**. Phần gần nhất ("market-regime analysis") chỉ là phân tích SAU backtest, không phải công cụ đọc thị trường trước khi vào lệnh. Không áp dụng được cho mục tiêu hiện tại — không tốn thêm thời gian vào repo này.

---

## 2. Test Variance Ratio trên đúng dữ liệu vừa gây khủng hoảng — `analysis/test_variance_ratio_regime_classifier.py`

**Câu hỏi:** trong đúng tập tín hiệu "range-revert đủ điều kiện vào lệnh thật" (đã lọc TP đúng phía + đủ khoảng cách, độ trễ 2 phút — tập này tự nó có avg_R=-0,0087, âm nhẹ), Variance Ratio của đoạn establish_bars (trước khi chạm biên) có phân biệt được setup nào còn edge không?

**Công thức:** VR(q) = Var(tổng return q-kỳ) / (q × Var(return 1-kỳ)), q=5 nến. VR<1 = tự tương quan âm (đảo chiều/mean-reverting theo đúng định nghĩa cổ điển), VR>1 = tự tương quan dương (tiếp diễn).

**Kết quả (n=351 tín hiệu đủ điều kiện, 103 ngày dữ liệu M1):**

- Chia tercile: VR thấp (<0,602) avg_R=-0,128; VR trung bình avg_R=-0,150; VR cao (≥0,845) avg_R=+0,251.
- Ngưỡng VR≥0,8 (n=133): avg_R=+0,151 — **NGƯỢC với trực giác mean-reversion cổ điển** (thị trường CÀNG GẦN random-walk/persistent thì range-revert càng ăn, không phải càng "mean-reverting thật" theo VR).

**Nhưng kiểm tra outlier-dependency cho thấy phát hiện này KHÔNG đáng tin:**
- VR≥0,8: loại đúng **1 lệnh** (top 1%) → avg_R rơi từ +0,151 xuống **+0,018** (giảm 88%).
- VR≥1,0 (n=75): loại 1 lệnh → avg_R **LẬT DẤU** từ +0,171 xuống **-0,065**.
- Bootstrap resample: 24-31% khả năng avg_R thật ra ≤0 — mức độ chắc chắn thấp.
- Split-half (chỉ có ý nghĩa cho VR≥0,8): cả 2 nửa dương (+0,129/+0,172) — điểm cộng duy nhất, nhưng không đủ bù cho outlier-fragility nghiêm trọng.

**Kết luận trung thực:** đây chính xác kiểu thất bại đã giết Nhóm Z7 của dự án — edge dồn vào rất ít lệnh outlier, biến mất/lật dấu khi loại chúng. Variance Ratio Test có nền tảng học thuật thật hơn hẳn "net_drift" tự chế (đã bác bỏ), và CÓ cho thấy 1 hướng phân biệt nhất quán về mặt trung bình thô — nhưng mẫu quá nhỏ (351 tín hiệu "đủ điều kiện" trên 103 ngày, rồi lại chia nhỏ tiếp) để kết luận chắc chắn. **KHÔNG đủ bằng chứng để dùng VR cứu `scalp_range_revert`** — cần nhiều dữ liệu lịch sử hơn (>103 ngày) mới kiểm định lại được nghiêm túc.

---

## 3. Trạng thái sau nghiên cứu này

- `scalp_range_revert` **giữ nguyên trạng thái tạm dừng** (`LIVE_ALERTS_ENABLED=False`) — VR không đủ mạnh để phục hồi.
- **(Cập nhật sau mục 3c)** Variance Ratio Test đã được test ở CẢ 2 khung (M1 cho scalp, H1 cho Tầng 1) — CẢ 2 đều không đủ mạnh/sạch để đưa vào chính thức. VR ở H1 cho hướng đúng khớp F3 nhưng effect size quá nhỏ (~2%) để làm 1 chỉ số sống hữu ích. **KHÔNG khuyến nghị tiếp tục đầu tư vào VR nữa** ở giai đoạn này — đã test đủ 2 mục đích khác nhau, cả 2 đều âm tính/không đủ mạnh.
- Hurst Exponent: KHÔNG khuyến nghị test ở khung M1 (30-45 nến) do rủi ro ước lượng đã biết trong tài liệu. Ở H1/H4 rủi ro thấp hơn (chuỗi dài hơn) nhưng xét kết quả VR ở H1 đã cho effect size rất nhỏ, khả năng Hurst cũng chỉ cho kết quả tương tự (2 kỹ thuật đo cùng 1 loại tự tương quan) — ưu tiên THẤP, không đáng làm ngay.
- Kaufman ER/Choppiness/ADX: chưa test — thiếu nền tảng học thuật, và đo cùng loại thông tin (trend strength) mà VR đã cho thấy effect nhỏ ở H1 — ưu tiên thấp, khó kỳ vọng khác biệt.
- **HMM (Hamilton) vẫn là ứng viên còn lại đáng cân nhắc nhất** nếu muốn tiếp tục nhánh định lượng — vì nó KHÁC VỀ BẢN CHẤT (ước lượng xác suất trạng thái + chuyển trạng thái, không phải 1 ngưỡng tĩnh như VR/Hurst/ER), có thể bắt được thứ VR bỏ lỡ. Nhưng effort implement cao, cần Mduc cân nhắc kỹ trước khi bắt đầu.

## 3b. Vòng nghiên cứu thứ 2 (2026-07-10, theo yêu cầu "nghiên cứu thêm source trên mạng")

**Hidden Markov Model (Hamilton 1989 — nền tảng gốc của toàn bộ trường phái regime-switching):** đây là kỹ thuật MẠNH HƠN Variance Ratio về mặt lý thuyết — thay vì 1 ngưỡng tĩnh, HMM ước lượng XÁC SUẤT thị trường đang ở trạng thái nào (trending-up/ranging/trending-down) và xác suất CHUYỂN trạng thái, tự thích nghi qua thời gian (walk-forward). Có tiền lệ học thuật thật ở đúng khung thời gian ta cần: 1 paper arXiv (2006.08307) test HMM trên dữ liệu e-mini S&P500 tần suất **1 phút** (đúng khung M1 của range-revert), báo cáo Sharpe >2,0 trước phí — không phải diễn đàn trading, là paper có phương pháp rõ ràng. Đây là ứng viên nghiêm túc nhất để thay thế ATR-tercile đơn giản đang dùng ở Tầng 1, NHƯNG phức tạp hơn nhiều để tự implement đúng (cần EM algorithm, walk-forward retrain) — chưa test bằng dữ liệu dự án, đây là việc TỐN effort thật, cần cân nhắc trước khi bắt tay vào.

**Multi-timeframe analysis (nền tảng của Tầng 3a hiện tại) — cảnh báo trung thực:** search chuyên sâu KHÔNG tìm được bằng chứng học thuật bình duyệt nào ủng hộ hiệu quả của phân tích đa khung thời gian top-down — hầu hết nguồn là tài liệu đào tạo trading, không phải nghiên cứu. Điều này KHÔNG mới với dự án — `market_analysis_method.md` mục 3a đã tự ghi nhận đúng điều này từ trước ("giá trị của nó phụ thuộc vào chất lượng tín hiệu ở từng khung, không tự nó tạo ra edge"). Vòng nghiên cứu này chỉ CỦNG CỐ thêm (không phải phát hiện mới) rằng Tầng 3a nên tiếp tục được coi là "nguyên tắc tổ chức" chứ không phải bản thân 1 nguồn edge đã chứng minh.

**Vĩ mô gold (real yield/DXY/NHTW) — đối chiếu chéo củng cố phát hiện cũ:** search xác nhận độc lập đúng phát hiện B1 (Reject) của dự án — nguồn ngoài (không liên quan gì tới dự án) ghi nhận *"Gold and the dollar broke their traditional inverse correlation in 2023 and 2024"* — khớp chính xác với kết luận B1 "tương quan Gold-DXY KHÔNG ổn định theo thời gian". Đây là 1 dạng đối chiếu chéo có giá trị (2 nguồn độc lập cùng kết luận) — tăng độ tin cậy cho B1 Reject đã có, không cần làm gì thêm. Kênh real yield (B3) cũng đã test và Reject trong dự án — không cần lặp lại.

## 3c. Test VR ở H1 cho Tầng 1 (2026-07-10) — `analysis/test_variance_ratio_h1_regime_context.py`

**Mục đích:** khác hẳn mục 2 (M1, phục vụ scalp) — ở đây hỏi câu lõi nhất cho Tầng 1: XAUUSD H1 hiện tại nói chung đang persistent (trend thật) hay mean-reverting? Có đối chiếu chéo được với F3 (Confirmed — đảo chiều nhẹ H1 lag 1-3h) bằng 1 phương pháp độc lập không?

**Dữ liệu:** `data/xauusd_h1.csv`, CUTOFF=2017-02-27 (chuẩn dự án), n=55.041 bar.

**Kết quả VR(q) không điều kiện (đúng công thức Lo-MacKinlay, đã demean):** VR dao động 0,978-0,986 cho q=1-12 giờ (LUÔN dưới 1, tức đảo chiều nhẹ) — chuyển sang 1,02 ở q=24h (tiếp diễn rất nhẹ). **Hướng đúng khớp F3** (đảo chiều ở khung giờ ngắn), nhưng độ lớn RẤT NHỎ (0,98 so với 1,00 — chênh 2%), không phải hiệu ứng mạnh.

**Vấn đề trung thực phát hiện khi test sâu hơn:** thử thêm 1 phép đo bổ trợ (tương quan Pearson giữa return lùi 3h và return tới 3h, gần cách F3 làm) — kết quả **NGƯỢC HẲN** với VR: cho tương quan DƯƠNG (+0,01, "tiếp diễn"), không phải âm như kỳ vọng. Split-half theo thời gian còn cho 2 dấu KHÁC NHAU (nửa đầu -0,0175 đảo chiều, nửa sau +0,0131 tiếp diễn) — không ổn định. **Nghi ngờ đây là lỗi phương pháp** (phép đo dùng chênh lệch giá thô, có thể bị nhiễm bởi drift tăng dài hạn của gold suốt 2017-2026, không demean đúng cách như VR test chuẩn) — KHÔNG kết luận đây là bằng chứng mâu thuẫn F3, chỉ là phép đo bổ trợ của tôi chưa đủ sạch để tin.

**Điều kiện hoá theo VR cục bộ (cửa sổ trượt 60 bar ~2,5 ngày):** chia tercile VR cục bộ, xem hiệu ứng đảo chiều có mạnh hơn khi VR thấp không — **KHÔNG có mẫu hình rõ ràng** (cả 3 tercile đều cho tương quan dương theo phép đo bổ trợ đã nghi ngờ ở trên, không đơn điệu theo tercile).

**Kết luận trung thực:** VR ở H1 CÓ hướng nhất quán, nhỏ, khớp định tính với F3 đã Confirmed — nhưng KHÔNG đủ mạnh/sạch để trở thành 1 chỉ số sống mới cho Tầng 1 lúc này. Phép đo bổ trợ dùng để điều kiện hoá bị lỗi phương pháp, cần làm lại đúng cách (log-return đã demean, không dùng chênh lệch giá thô) trước khi thử lại — CHƯA đáng để đầu tư thêm effort ngay, vì ngay cả nếu sửa đúng, VR(q) không điều kiện đã cho thấy effect size rất nhỏ (~2%), khó tạo ra 1 chỉ số hữu ích thực chiến.

**Đối chiếu với văn hoá dự án:** đây là bằng chứng RÀNG BUỘC lại đúng kết luận đã ghi trong `CLAUDE.md`: "dự án hiện KHÔNG còn tín hiệu hướng nào Confirmed — Tầng HƯỚNG do con người+AI đọc trực tiếp, không có công thức thay thế." Cả 2 vòng test VR (M1 cho scalp, H1 cho Tầng 1) đều KHÔNG đủ mạnh để trở thành ngoại lệ cho kết luận này. Đây không phải thất bại của nghiên cứu — là kết quả trung thực, tiết kiệm effort không đổ tiếp vào hướng này.

## 4. Việc tiếp theo (chưa làm — cần Mduc xác nhận hướng đi)

1. Test lại Variance Ratio ở khung H1/H4 (không phải M1) — mục đích KHÁC: làm 1 lớp ngữ cảnh MỚI cho Tầng 1 (`market_analysis_method.md`), trả lời câu hỏi rộng hơn "D1/H4 hiện tại đang persistent (trend) hay mean-reverting" — tách bạch khỏi việc cứu scalp_range_revert.
2. Cân nhắc mở rộng dữ liệu M1 lịch sử (hiện chỉ ~103 ngày) nếu muốn tiếp tục điều tra risk-revert — không làm ngay vì đây là quyết định tốn effort, cần Mduc xác nhận có đáng làm không trước khi dồn thêm thời gian.
3. Nếu muốn tiếp tục "rebuild nhận định thị trường" đúng như yêu cầu — bước tiếp theo tự nhiên là xem lại toàn bộ Tầng 1 (`context_snapshot.py`: session/volatility regime/volume spike/mức tròn) dưới góc nhìn: có kỹ thuật định lượng nào tốt hơn tercile ATR hiện tại để đo "biến động regime" không, và có nên thêm 1 lớp "persistent vs mean-reverting" (từ VR) song song với lớp "biến động cao/thấp" (ATR) hiện có.
4. **(Thêm sau vòng nghiên cứu 2)** Hidden Markov Model — ứng viên mạnh nhất về lý thuyết (có tiền lệ academic đúng khung M1, Sharpe>2.0 pre-cost trên e-mini S&P500) nhưng effort implement cao nhất (EM algorithm, walk-forward retrain, không đơn giản như VR/ATR). Nên xếp SAU khi đã thử VR ở H1/H4 (mục 1) — nếu VR vẫn không đủ, HMM là bước leo thang hợp lý tiếp theo, không phải bước đầu tiên.
5. Đa khung thời gian (Tầng 3a) đã được củng cố (không phải lung lay) bởi vòng nghiên cứu này — không cần hành động, chỉ xác nhận tiếp tục coi đây là "nguyên tắc tổ chức" như đã ghi.
6. Vĩ mô gold (DXY/real yield/NHTW) — không cần làm gì thêm, đã Reject có cơ sở, vừa được củng cố chéo bởi nguồn ngoài.
