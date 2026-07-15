# Prompt Claude Code — Nhóm A-BTC: cấu trúc thời gian của biến động (2026-07-12)

**Điều kiện tiên quyết đã đạt:** Nhóm 0-BTC PASS + Mduc đã duyệt. **Bối cảnh bắt buộc đọc:** `btc_hypotheses_to_test.md` (đặc tả gốc từng test — file này là thẩm quyền, prompt chỉ bổ sung chi tiết thực thi), `market_analysis_method_btc.md` (nguyên tắc số 0), `analysis/test_group_a_filtered.py` (mirror phương pháp thống kê XAUUSD Nhóm A).

**Dữ liệu:** `data/btc_15m.csv` (A3/A5), `data/btc_1h.csv` (A1/A2/A3), `data/btc_1d.csv` (A4) — 2020-01→2026-07, đã audit sạch. Tất cả UTC.

**Kỷ luật chung cho MỌI test:**
1. Báo cáo CẢ effect size lẫn p-value — với n cỡ 56k+ bar, gần như mọi thứ sẽ có p nhỏ; con số quyết định là ĐỘ LỚN (VD benchmark XAUUSD: overlap/Asia = 1,76x). p nhỏ + effect không đáng kể = không đáng dùng, nói thẳng như vậy.
2. Placebo cùng domain theo đúng đặc tả từng test trong `btc_hypotheses_to_test.md` — cửa sổ/mốc thật phải thắng phân phối placebo, không chỉ thắng zero.
3. Robustness theo regime: chạy lại mọi test trên 2 nửa mẫu (2020-01→2022-12 và 2023-01→2026-07) — báo cáo hướng + độ lớn có giữ nguyên không (bài học "filter threshold can expire").
4. KHÔNG suy ra rule trade nào — output là chất liệu Tầng 1 (KHI NÀO), Cowork + Mduc quyết Confirmed/Rejected sau.
5. Báo cáo mọi kết quả kể cả xấu/không như kỳ vọng — không HARK, không chọn lọc.

**Chi tiết thực thi từng test (bổ sung cho đặc tả gốc):**
- **A1/A2:** khung Mỹ = 13:30–20:00 UTC cố định, khung Á = 00:00–07:00 UTC cố định (nhất quán cách XAUUSD dùng GMT cố định). Thêm 1 sensitivity check: dịch khung Mỹ theo DST (14:30–21:00 UTC cho tháng 11-3) — nếu kết luận đổi, báo rõ.
- **A3:** đỉnh/đáy ngày theo giờ, chi-square vs phân bố đều + binomial cho khung Mỹ. BẮT BUỘC chạy 3 ranh giới ngày: 00:00 / +6h / +12h UTC — nếu kết luận đổi mạnh theo ranh giới → ghi "artifact của cách đo", không Confirm.
- **A4:** tách 2 câu hỏi riêng như đặc tả — (a) range/volume trung bình Sat-Sun vs weekday; (b) tail: tỷ lệ bar 15m có range >P99 toàn mẫu rơi vào cuối tuần vs kỳ vọng theo tỷ trọng thời gian. Không gộp 2 kết luận.
- **A5:** so range + volume của 2 bar 15m ngay trước/sau mỗi mốc settlement (00/08/16 UTC) vs baseline các bar cùng giờ-trong-ngày ở ngày khác, và vs 3 mốc placebo 04/12/20 UTC. Dùng `data/btc_funding_binance.csv` xác nhận mốc settlement thật khớp 00/08/16 trước khi chạy.

**Script:** `analysis/test_btc_group_a.py` (1 file, chạy được từng test độc lập qua argument). **Báo cáo lại:** bảng kết quả từng test (effect size, p, placebo comparison, 2-nửa-mẫu), nhận định trung thực test nào đáng đề xuất Confirmed/test nào không, mọi bất thường dữ liệu gặp giữa chừng.
