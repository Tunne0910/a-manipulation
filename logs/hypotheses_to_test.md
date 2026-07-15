# Danh sách giả thuyết kiểm định được (XAUUSD)

Chuyển các cơ chế gốc đã nêu trong `research_findings_phase1_2.md` thành giả thuyết cụ thể, đo được. Mục đích: khi có dữ liệu thô (theo hướng a/b/c đang Proposed trong `decision_log.md`), có sẵn danh sách test rõ ràng — tránh HARKing (bịa giả thuyết sau khi đã thấy kết quả).

**Trạng thái tổng quát (cập nhật 2026-07-01, đã qua checkpoint Phase 1 — user duyệt):** A1, A2b, A3 (câu hỏi gốc), C1, C2, C3 — **Confirmed**. A2 (spread) — **Proposed**, chưa Confirmed (bằng chứng borderline + caveat độ tin cậy dữ liệu). A4 (candidate, anomaly giờ 23h/0h) — mở, chưa chính thức hóa. Nhóm B, D vẫn Untested — chưa có dữ liệu vĩ mô công khai được kéo, đang xử lý bên Cowork.

**⚠️ Đã phát hiện và sửa lỗi dữ liệu (2026-07-01, xem `rule_corrections.md`):** file `xauusd_h1.csv` trước ngày **2017-02-27** thực chất là dữ liệu D1 (1 bar/ngày, luôn 00:00 GMT) bị gắn nhãn nhầm thành H1 — đã tự verify trực tiếp trên CSV thô (không chỉ tin log), xác nhận mốc chuyển tiếp chính xác là 2017-02-27 (không phải 2017-01-03 như ước tính ban đầu). `xauusd_d1.csv` đã kiểm tra riêng và KHÔNG có vấn đề tương tự (không trùng ngày, không thiếu bar bất thường, giá liên tục qua mốc 2017-02-27) nên C1-C3 (dùng D1) không cần chạy lại. A1, A2, A2b, A3 đã chạy lại trên dữ liệu H1 lọc còn 2017-02-27 trở đi (`analysis/test_group_a_filtered.py`) — **mỗi hypothesis nhóm A dưới đây có 2 kết quả: "lần 1" (bị nhiễu, giữ lại để đối chiếu) và "lần 2" (dữ liệu đã lọc, dùng kết quả này).**

**Nguồn dữ liệu dùng để test nhóm A/C:** XAUUSDm, H1 (56012 bar thô, 2014-01-14 → 2026-07-01; 55041 bar sau khi lọc từ 2017-02-27) và D1 (3836 bar, cùng khoảng, không lọc), kéo qua Python package `MetaTrader5` chính thức, script tại `analysis/fetch_data.py` + `analysis/test_group_a_c.py` (lần 1) + `analysis/test_group_a_filtered.py` (lần 2, đã lọc) + `analysis/verify_*.py` (script tự verify lỗi dữ liệu). Kết quả thô lưu ở `analysis/results_group_a_c.txt` và `analysis/results_group_a_filtered.txt`. Server time của broker đã xác nhận trùng UTC (chênh ~16s do độ trễ mạng, không phải lệch múi giờ) nên dùng trực tiếp giờ trong file làm giờ GMT.

**Quy tắc:** Mỗi hypothesis phải: (1) phát biểu cụ thể, có ngưỡng/định lượng rõ; (2) nêu rõ cơ chế gốc nó xuất phát từ đâu; (3) nêu dữ liệu cần và phép kiểm định dự kiến, để việc test sau này không phải tự nghĩ lại phương pháp giữa chừng (giảm rủi ro chọn phương pháp theo hướng ra kết quả đẹp).

---

## Nhóm A — Biến động theo phiên giao dịch

**A1.** Biên độ giá (high–low) trung bình mỗi giờ trong khung London/NY overlap (12:00–16:00 GMT) lớn hơn có ý nghĩa thống kê so với phiên Á (00:00–07:00 GMT).
- *Cơ chế gốc:* mật độ market maker cung cấp thanh khoản hai chiều tăng khi 2 trung tâm tài chính cùng mở.
- *Dữ liệu cần:* OHLC theo giờ, đủ dài để có mẫu lớn (khuyến nghị ≥ 2 năm, nhiều regime).
- *Kiểm định:* so sánh trung bình 2 nhóm (t-test hoặc Mann-Whitney nếu phân phối không chuẩn).
- **Kết quả lần 1 (2026-07-01, H1 XAUUSDm, 2014-2026, n_overlap=9639, n_asia=17803) — ⚠️ BỊ NHIỄU, xem kết quả lần 2 bên dưới:** Range trung bình overlap = 9.457, Asia = 5.855 (overlap gấp 1.615 lần Asia). Welch t-test t=28.18, p=1.1e-170; Mann-Whitney U p≈0. (Nhiễu do file H1 trước 2017-02-27 thực chất là D1 gắn nhãn nhầm — xem `rule_corrections.md`.)
- **Kết quả lần 2 — dữ liệu đã lọc (2026-07-01, H1 XAUUSDm CHỈ từ 2017-02-27, n_overlap=9639, n_asia=16832, script `analysis/test_group_a_filtered.py`):** **Ủng hộ mạnh, kết luận GIỮ NGUYÊN và còn MẠNH HƠN.** Range trung bình overlap = 9.457 (không đổi — khung overlap 12-16h không nằm trong giai đoạn dữ liệu hỏng nên không bị ảnh hưởng), Asia = 5.368 (giảm so với 5.855 — vì trước đó 924 bar "giờ 0" giả thực chất chứa range của cả ngày, làm phồng số liệu Asia). Tỷ lệ overlap/Asia tăng từ 1.615x lên **1.762x**. Welch t=32.04, p=1.5e-218; Mann-Whitney p≈0. **Trạng thái: Confirmed (2026-07-01, user đã duyệt).**

**A2.** Spread trung bình (hoặc tick volume, nếu không có spread lịch sử) trong phiên Á rộng hơn / thấp hơn có ý nghĩa so với phiên overlap.
- *Cơ chế gốc:* market maker giãn spread khi ít đối tác để chia sẻ rủi ro (adverse selection).
- *Dữ liệu cần:* spread hoặc tick volume theo giờ từ MT5 (không có qua nguồn công khai thông thường).
- *Kiểm định:* tương tự A1.
- **Kết quả lần 1 (2026-07-01, H1 XAUUSDm, field `spread` per-bar từ MT5) — ⚠️ BỊ NHIỄU, kết luận ĐÃ ĐẢO CHIỀU ở lần 2, xem bên dưới:** Spread trung bình overlap = 212.32 điểm, Asia = 202.92 điểm — overlap cao hơn Asia (ngược với giả thuyết gốc), Welch t=-7.64, p=2.2e-14; Mann-Whitney "Asia > overlap" p=0.998 (bác bỏ chiều đó). A2b (tick_volume) lần 1: overlap = 9727.5, Asia = 8451.5.
- **Kết quả lần 2 — dữ liệu đã lọc (2026-07-01, H1 XAUUSDm CHỈ từ 2017-02-27, script `analysis/test_group_a_filtered.py`):** **KẾT LUẬN ĐẢO CHIỀU so với lần 1 — nay ủng hộ đúng hướng giả thuyết gốc (yếu, cần thận trọng).** Spread trung bình overlap = 212.32 (không đổi), Asia = **214.62** (tăng từ 202.92 lên, vượt qua overlap) — tức sau khi loại dữ liệu nhiễu, Asia spread cao hơn overlap, đúng hướng cơ chế "market maker giãn spread khi ít đối tác". Mann-Whitney U (Asia > overlap): p=1.05e-6 (có ý nghĩa mạnh). Tuy nhiên Welch t-test (2 phía) chỉ p=0.054 — **borderline, không đạt ngưỡng 0.05 trên kiểm định trung bình**, chỉ kiểm định rank-based (phù hợp hơn cho phân phối lệch, đúng như thiết kế gốc "Mann-Whitney nếu phân phối không chuẩn") mới rõ ràng có ý nghĩa. Caveat cũ về độ tin cậy field `spread` của MT5 demo (148-154 giá trị unique, chưa xác minh độc lập có phản ánh đúng lịch sử hay không) **vẫn còn hiệu lực** — kết luận "ủng hộ yếu" này chưa nên coi là chắc chắn. **A2b (tick_volume) lần 2:** overlap = 9727.5 (không đổi), Asia = **4960.2** (giảm mạnh từ 8451.5 — cùng cơ chế nhiễu, 924 bar giả gộp volume cả ngày vào Asia trước đây). Mann-Whitney p≈0, overlap > Asia rõ ràng hơn nhiều so với lần 1. **Trạng thái A2 (spread): Proposed — chưa Confirmed (bằng chứng chỉ borderline, caveat độ tin cậy field spread chưa giải quyết). Trạng thái A2b (tick_volume): Confirmed (2026-07-01, user đã duyệt).**

**A3.** Tỷ lệ % số ngày có đỉnh hoặc đáy trong ngày rơi vào khung overlap cao hơn tỷ lệ kỳ vọng nếu phân bố đều theo giờ (~16.7% nếu overlap dài 4/24h).
- *Cơ chế gốc:* hệ quả trực tiếp của A1 — biến động tập trung thì cực trị cũng tập trung.
- *Dữ liệu cần:* thời điểm đỉnh/đáy trong ngày, nhiều năm.
- *Kiểm định:* chi-square goodness-of-fit so với phân bố đều.
- **Kết quả lần 1 (2026-07-01, H1 XAUUSDm, n=3836 ngày) — ⚠️ BỊ NHIỄU NẶNG, xem kết quả lần 2 bên dưới:** Đỉnh ngày rơi vào overlap: 18.17%, đáy ngày: 18.82% (kỳ vọng đều 16.67%), binomial p=0.007/0.0002. Giờ 00:00 GMT chiếm ~32% tổng số đỉnh/đáy ngày — nghi vấn artifact đã nêu, nay xác nhận PHẦN LỚN là do 971 bar D1-gắn-nhãn-nhầm (mỗi bar giả tất yếu vừa là đỉnh vừa là đáy của "ngày" đó, tự động rơi vào giờ 0).
- **Kết quả lần 2 — dữ liệu đã lọc (2026-07-01, H1 XAUUSDm CHỈ từ 2017-02-27, n=2865 ngày, script `analysis/test_group_a_filtered.py`):** **Ủng hộ MẠNH HƠN nhiều cho câu hỏi gốc của A3, đồng thời anomaly giờ 0 giảm mạnh nhưng CHƯA biến mất hoàn toàn.**
  - Đỉnh ngày rơi vào overlap: **24.33%** (tăng mạnh từ 18.17%, kỳ vọng đều 16.67%), binomial p=9.4e-26.
  - Đáy ngày rơi vào overlap: **25.20%** (tăng từ 18.82%), binomial p=3.4e-31.
  - → Sau khi loại dữ liệu nhiễu, bằng chứng cho câu hỏi gốc của A3 (đỉnh/đáy tập trung vào khung overlap) rõ ràng và mạnh hơn hẳn lần 1, không còn "yếu" nữa.
  - Riêng giờ 00:00 GMT: giảm từ ~32% xuống còn **8.94% (đỉnh)** và **10.02% (đáy)** — tức phần lớn (không phải toàn bộ) anomaly ban đầu đúng là do nhiễu dữ liệu. Nhưng cả hai vẫn cao hơn ~2x mức kỳ vọng ngẫu nhiên (4.17%), và giờ 23:00 GMT cũng nổi bật (420 đỉnh, 348 đáy — cao nhất trong 24 giờ, cao hơn cả giờ 0). **Kết luận:** vẫn còn một hiệu ứng dư thừa ở vùng ranh giới ngày 23:00-01:00 GMT chưa giải thích được, quy mô nhỏ hơn nhiều so với ban đầu tưởng nhưng không phải bằng 0. Chưa đủ căn cứ để khẳng định đây là cơ chế rollover/thanh khoản mỏng hay vẫn còn sót lại artifact khác — tách riêng thành candidate **A4** (xem mục riêng bên dưới), không HARK vào A3. **Trạng thái A3 (câu hỏi gốc — tập trung đỉnh/đáy vào khung overlap 12-16h): Confirmed (2026-07-01, user đã duyệt). Trạng thái A4 (candidate, anomaly giờ 23h/0h): vẫn mở, chưa chính thức hóa.**

---

## Nhóm B — Tương quan Gold–DXY / lợi suất thực (4 kênh nhân quả)

**Trạng thái nhóm B (Confirmed 2026-07-02, user đã duyệt):** B1 — **Confirmed**. B2 — **Proposed** (không đạt ý nghĩa thống kê ở đúng phép test, cần thêm dữ liệu/định nghĩa risk-off chặt hơn). B3 — **Rejected** (hypothesis gốc "kênh chi phí cơ hội là kênh sạch nhất" — ngược hướng rõ ràng ở cả 2 proxy DXY, không phải chỉ "chưa đủ bằng chứng"). B4 — **Proposed** (bằng chứng biến mất khi kiểm soát đúng cách, mẫu quá nhỏ n=26 để kết luận). Đã Cowork verify độc lập + kiểm chứng chéo dữ liệu WGC với số liệu web-search trước đó — khớp sát, xác nhận nguồn thật (xem `rule_corrections.md`).

**Nguồn dữ liệu (kéo 2026-07-02, script `analysis/fetch_macro_data.py`, dữ liệu tại `data/`):**
- **DXY THẬT:** `DXYm` (US Dollar Index CFD, broker Exness, qua MT5) — chính xác hơn proxy nhưng **chỉ có lịch sử từ 2021-05-19** (broker mới list symbol này).
- **DXY PROXY dài hạn:** FRED `DTWEXBGS` (Broad Trade Weighted Dollar Index) — **KHÔNG PHẢI DXY thật** (basket 26 đồng tiền, trọng số thương mại, khác hẳn basket 6 đồng tiền trọng số cố định của DXY thật), nhưng có dữ liệu từ 2006, đủ bao phủ toàn bộ lịch sử gold D1 (2014-2026) — dùng để lấy nhiều regime hơn.
- **DFII10** (TIPS 10Y real yield), **VIXCLS** (VIX): FRED, chuẩn, không có vấn đề proxy.
- **Gold:** dùng lại `data/xauusd_d1.csv` đã có, không kéo lại.
- **B1/B2/B3 đều chạy 2 lần** (DXY thật, phạm vi 2021+ và DXY proxy, phạm vi 2014+) — báo cáo cả hai để đối chiếu, không chỉ chọn cái ủng hộ kết luận đẹp hơn.
- **⚠️ Lưu ý phương pháp (xem `rule_corrections.md`):** bản chạy đầu tiên merge (inner join) cả 5 chuỗi vào 1 dataframe chung, vô tình bóp toàn bộ mẫu về khung 2021+ (do DXY thật ngắn nhất) — đã tự phát hiện và sửa TRƯỚC khi ghi bất kỳ số liệu nào vào đây, nên kết quả dưới đây đã là bản đã sửa (không có "lần 1 bị nhiễu" như nhóm A vì lỗi được bắt kịp trước khi công bố).

**B1.** Tương quan rolling 60 ngày giữa return XAUUSD và return DXY có phương sai (variance) lớn theo thời gian — tức không ổn định ở một mức cố định.
- *Cơ chế gốc:* tương quan là chồng chập của nhiều kênh có trọng số thay đổi.
- *Dữ liệu cần:* return XAUUSD + DXY hàng ngày, nhiều năm.
- *Kiểm định:* đo độ lệch chuẩn của chuỗi rolling correlation qua các cửa sổ; so sánh giữa các giai đoạn.
- **Kết quả (2026-07-02, rolling 60 ngày, script `analysis/test_group_b.py`, kết quả thô `analysis/results_group_b.txt`):** **Ủng hộ mạnh.** DXY proxy broad (2014-2026 đầy đủ, n=3091 cửa sổ hợp lệ): rolling corr mean=-0.372, std=0.183, dao động từ -0.732 đến **+0.210** (có giai đoạn tương quan ĐẢO DẤU sang dương). Biến thiên theo năm rất lớn: mean từ -0.203 (2020) đến -0.553 (2018); std từ 0.040 (2017, năm ổn định bất thường) đến 0.272 (2022, năm bất ổn). DXY thật (DXYm, 2021-2026, n=1533): mean=-0.469, std=0.214, dao động -0.839 đến **+0.312**. Cả 2 nguồn đều cho thấy tương quan KHÔNG ổn định ở một mức cố định, thay đổi mạnh theo thời gian và có lúc đổi dấu — đúng như cơ chế "chồng chập nhiều kênh trọng số thay đổi" đề xuất. **Trạng thái: Confirmed (2026-07-02, user đã duyệt).**

**B2.** Trong giai đoạn risk-off cấp tính (ví dụ VIX vượt ngưỡng nhất định, hoặc biến cố địa chính trị lớn đã biết ngày tháng), tương quan gold–DXY dịch về phía dương/giảm độ âm so với giai đoạn "bình thường" liền kề.
- *Cơ chế gốc:* kênh trú ẩn an toàn áp đảo kênh chi phí cơ hội/định giá tiền tệ trong khủng hoảng.
- *Dữ liệu cần:* return XAUUSD, DXY, VIX (hoặc danh sách sự kiện risk-off), theo ngày.
- *Kiểm định:* so sánh tương quan 2 nhóm giai đoạn (risk-off vs normal).
- **Kết quả (2026-07-02, ngưỡng VIX>30 và VIX>75th percentile mẫu, script `analysis/test_group_b.py`):** **Yếu/chưa đủ căn cứ — hướng đúng nhưng không đạt ý nghĩa thống kê ở phép test đúng câu hỏi.** 3/4 tổ hợp (proxy × ngưỡng) cho độ dịch chuyển đúng hướng giả thuyết (tương quan dịch về phía dương/giảm độ âm khi risk-off): DXY thật+VIX>30: +0.067; DXY proxy+VIX>30: +0.064; DXY proxy+VIX>75th pct: +0.070. Riêng DXY thật+VIX>75th pct: -0.005 (gần như không đổi). **Quan trọng:** ban đầu chỉ kiểm định từng hệ số tương quan có khác 0 hay không (luôn có ý nghĩa vì n lớn) — đây KHÔNG phải câu hỏi B2 đặt ra. Đã bổ sung Fisher z-test cho chính ĐỘ DỊCH CHUYỂN (đúng câu hỏi B2): p = 0.528 (DXY thật, VIX>30); p = 0.914 (DXY thật, VIX>75th); p = 0.389 (DXY proxy, VIX>30); p = 0.061 (DXY proxy, VIX>75th, gần ngưỡng 0.05 nhất nhưng vẫn không đạt). **Không có tổ hợp nào đạt ý nghĩa thống kê ở mức 0.05.** Hướng nhất quán nhưng độ lớn hiệu ứng nhỏ (0.06-0.07 điểm tương quan) không đủ để khẳng định. **Trạng thái: Proposed, KHÔNG đề xuất Confirm — cần thêm dữ liệu (nhiều sự kiện risk-off hơn) hoặc định nghĩa risk-off chặt hơn (ví dụ theo sự kiện cụ thể thay vì ngưỡng VIX) trước khi kết luận.**

**B3.** Tương quan gold – lợi suất thực (real yield, vd TIPS 10Y) âm mạnh hơn tương quan gold–DXY thuần túy, trong các giai đoạn KHÔNG có sự kiện trú ẩn lớn.
- *Cơ chế gốc:* kênh chi phí cơ hội là kênh "sạch" nhất khi không bị nhiễu bởi kênh trú ẩn.
- *Dữ liệu cần:* lợi suất thực TIPS 10Y (dữ liệu công khai, ví dụ FRED), return XAUUSD.
- *Kiểm định:* so sánh |hệ số tương quan| của 2 cặp (gold-realyield vs gold-DXY) trong cùng giai đoạn lọc.
- **Kết quả (2026-07-02, giai đoạn VIX ≤ median mẫu, script `analysis/test_group_b.py`):** **KHÔNG ủng hộ — ngược hướng giả thuyết gốc ở cả 2 proxy.** DXY thật (2021-2026, n=637): |corr(gold, real yield)| = 0.244 (p=4.4e-10) < |corr(gold, DXY)| = 0.447 (p=1.1e-32) — DXY mạnh hơn rõ rệt. DXY proxy broad (2014-2026, n=1543): |corr(gold, real yield)| = 0.376 (p=3.8e-53) ≈ |corr(gold, DXY)| = 0.379 (p=8.7e-54) — gần như hòa, DXY nhỉnh hơn một chút. Ở cả 2 phép test, kênh chi phí cơ hội (real yield) KHÔNG mạnh hơn kênh định giá tiền tệ (DXY) ngay cả khi đã lọc bỏ giai đoạn risk-off — trái với phát biểu gốc "kênh chi phí cơ hội là kênh sạch nhất". **Trạng thái: Rejected (2026-07-02, user đã duyệt) — hypothesis gốc bị bác bỏ, không phải chỉ "chưa đủ bằng chứng".**

**B4.** Giai đoạn mua ròng NHTW tăng mạnh theo quý (dữ liệu World Gold Council) trùng thời điểm gold tăng giá bất chấp lợi suất thực tăng hoặc đi ngang.
- *Cơ chế gốc:* kênh phi đô la hóa/đa dạng hóa dự trữ hoạt động độc lập với kênh định giá thông thường.
- *Dữ liệu cần:* dữ liệu mua ròng NHTW theo quý (WGC, công khai), lợi suất thực, giá vàng theo quý.
- *Kiểm định:* so sánh diễn biến giá vàng trong các quý có mua ròng NHTW cao bất thường vs quý bình thường, kiểm soát theo lợi suất thực.
- **Kết quả (2026-07-02, dữ liệu WGC quý Q2'14-Q1'26, n=48 quý, ngưỡng "cao bất thường" = >75th percentile mẫu = 212.8 tấn/quý, script `analysis/test_group_b.py`):** **Mixed — bằng chứng thô có vẻ ủng hộ nhưng biến mất khi kiểm soát đúng như hypothesis yêu cầu.** Không kiểm soát: gold return trung bình quý mua cao = 6.10% vs quý bình thường = 1.95%, Mann-Whitney p=0.040 (có ý nghĩa ở mức 0.05). NHƯNG khi kiểm soát lợi suất thực (chỉ giữ quý lợi suất thực không giảm mạnh, tức KHÔNG có lời giải thích thay thế từ kênh chi phí cơ hội — đúng yêu cầu gốc của B4): n giảm còn 26 quý (7 quý mua cao, 19 quý bình thường), gold return trung bình quý mua cao = 1.47% vs bình thường = -1.05% — **chiều vẫn đúng hướng nhưng KHÔNG còn ý nghĩa thống kê** (Mann-Whitney p=0.214), và mẫu quá nhỏ để kết luận chắc (7 quan sát). Khả năng cao: kết quả "thô" ban đầu bị nhiễu bởi việc các quý NHTW mua nhiều CŨNG thường là quý lợi suất thực giảm (2 hiện tượng cùng xảy ra trong giai đoạn bất ổn vĩ mô), nên tương quan thô không tách được kênh phi đô la hóa độc lập khỏi kênh chi phí cơ hội thông thường như hypothesis đòi hỏi. **Trạng thái: Proposed, KHÔNG đủ căn cứ để Confirm — cần thêm dữ liệu (chờ thêm quý) hoặc phương pháp kiểm soát chặt hơn (ví dụ hồi quy đa biến thay vì lọc mẫu con) trước khi kết luận.**

---

## Nhóm C — Volatility clustering / phản hồi hành vi (reflexivity)

**C1.** Autocorrelation của |return| (hoặc return²) dương và có ý nghĩa thống kê ở nhiều độ trễ (lag) trên XAUUSD.
- *Cơ chế gốc:* đặc trưng GARCH — biến động có tính "cụm".
- *Dữ liệu cần:* return XAUUSD tần suất cao (H1 hoặc daily), nhiều năm.
- *Kiểm định:* hàm tự tương quan (ACF) của |return|, kiểm định Ljung-Box.
- **Kết quả (2026-07-01, D1 log-return XAUUSDm, n=3835, lag 1-20):** **Ủng hộ mạnh.** ACF(|return|) dương ở mọi lag test (1,2,3,5,10,20), dao động 0.088-0.179; ACF(return²) tương tự (0.046-0.239). Ljung-Box p ≈ 0 tại mọi lag (p nhỏ nhất 3e-19 ở lag 1, tích lũy p càng nhỏ hơn ở lag cao hơn) cho cả |return| và return² — bác bỏ rõ ràng giả thuyết H0 "không có tự tương quan". Đây là chữ ký GARCH kinh điển, kết quả rất nhất quán với lý thuyết. **Trạng thái: Confirmed (2026-07-01, user đã duyệt — D1 đã xác nhận sạch, không cần chạy lại).**

**C2.** Sau một cú sốc biến động lớn (|return| vượt 2 độ lệch chuẩn), biến động trung bình N kỳ tiếp theo cao hơn có ý nghĩa so với biến động nền (baseline) trung bình toàn mẫu.
- *Cơ chế gốc:* margin call/giảm đòn bẩy cưỡng bức tạo thêm giao dịch ngay sau cú sốc, kéo dài hiệu ứng.
- *Dữ liệu cần:* return theo kỳ (H1/D1), nhiều năm.
- *Kiểm định:* so sánh biến động trung bình N kỳ sau sự kiện vs biến động nền (event study).
- **Kết quả (2026-07-01, D1 log-return XAUUSDm, ngưỡng sốc = 2 std |return| = 0.01826, n_sốc=190/3835 ngày = 4.95%):** **Ủng hộ mạnh, nhất quán qua nhiều N.** |return| trung bình N kỳ sau sốc cao hơn baseline (0.00615) rõ rệt ở mọi N test: N=1: 1.67x (t=4.97, p=7.5e-7); N=3: 1.65x (p=4.0e-10); N=5: 1.64x (p=9.4e-13); N=10: 1.61x (p=1.6e-14) — cả t-test 1 mẫu và Wilcoxon signed-rank đều xác nhận. Hiệu ứng giảm dần nhẹ theo N nhưng vẫn còn rõ tới 10 kỳ sau, phù hợp cơ chế "margin call/deleveraging kéo dài hiệu ứng" đã nêu. **Trạng thái: Confirmed (2026-07-01, user đã duyệt).**

**C3.** Trong giai đoạn biến động tăng mạnh, tick volume tăng theo cùng chiều (tương quan dương giữa |return| và volume).
- *Cơ chế gốc:* deleveraging cưỡng bức tạo thêm khối lượng giao dịch đúng lúc biến động cao.
- *Dữ liệu cần:* |return| và tick volume theo kỳ.
- *Kiểm định:* hệ số tương quan Pearson/Spearman giữa 2 chuỗi.
- **Kết quả (2026-07-01, D1 |log-return| vs tick_volume XAUUSDm, n=3835):** **Ủng hộ.** Pearson r=0.446 (p=4.1e-187), Spearman rho=0.432 (p=3.4e-174) — tương quan dương mức trung bình, có ý nghĩa thống kê rất mạnh. Không phải tương quan hoàn hảo (r≈0.45, không phải 0.9+) nên deleveraging cưỡng bức có thể là một trong nhiều nguồn của volume tăng theo biến động, không phải nguồn duy nhất — phù hợp phát biểu gốc (không đòi hỏi tương quan hoàn hảo). **Trạng thái: Confirmed (2026-07-01, user đã duyệt).**

---

## Nhóm D — Động cơ mua vàng của Ngân hàng Trung ương

**D1.** Tương quan giữa lượng mua ròng NHTW theo quý và % thay đổi giá vàng cùng quý đó thấp/không có ý nghĩa thống kê — trái với demand đầu tư tư nhân (ETF flow) vốn nhạy với giá hơn.
- *Cơ chế gốc:* động cơ NHTW là phòng vệ cấu trúc/địa chính trị, không phải định giá ngắn hạn — nên ít nhạy giá.
- *Dữ liệu cần:* mua ròng NHTW theo quý (WGC), dòng vốn ETF vàng theo quý (WGC cũng có), % thay đổi giá vàng theo quý.
- *Kiểm định:* so sánh |hệ số tương quan| của 2 nhóm demand (NHTW vs ETF) với giá.
- **Kết quả (2026-07-02, WGC quý Q2'14-Q1'26, n=48, cùng nguồn `data/wgc_demand_quarterly.csv` với B4, script `analysis/test_group_d1.py`, kết quả thô `analysis/results_group_d1.txt`; đã Cowork verify độc lập + kiểm chứng chéo số liệu WGC — xem `rule_corrections.md`, đề xuất Confirm):** **Ủng hộ mạnh, khoảng cách rất rõ.** corr(NHTW mua ròng, gold_qret_pct cùng quý): Pearson r=0.023 (p=0.875), Spearman rho=0.111 (p=0.452) — hoàn toàn không có ý nghĩa thống kê, gần như bằng 0. corr(ETF flow, gold_qret_pct): Pearson r=0.665 (p=2.5e-7), Spearman rho=0.619 (p=2.7e-6) — mạnh và rất có ý nghĩa. Đúng chính xác hướng giả thuyết: NHTW hoàn toàn không nhạy giá trong khi ETF nhạy giá rõ rệt. **Caveat phương pháp:** đây là tương quan ĐỒNG THỜI (cùng quý), không phải có độ trễ — cả 2 loại demand đều có thể vừa là nguyên nhân vừa là kết quả của biến động giá trong cùng quý, không suy được chiều nhân quả từ đây, chỉ đo được mức độ "nhạy giá" đồng thời như hypothesis yêu cầu. **Trạng thái: Confirmed (2026-07-02, user đã duyệt) — bằng chứng mạnh và khoảng cách giữa 2 hệ số rất lớn (0.023 vs 0.665).**

**D2.** Nhóm quốc gia có căng thẳng địa chính trị/rủi ro trừng phạt cao hơn với Mỹ/phương Tây có tốc độ tăng tỷ trọng vàng trong dự trữ nhanh hơn nhóm còn lại, kể từ 2022.
- *Cơ chế gốc:* động cơ phi đô la hóa xuất phát từ rủi ro đối tác/trừng phạt (sự kiện Nga 2022 là mốc).
- *Dữ liệu cần:* dữ liệu dự trữ vàng theo quốc gia theo thời gian (WGC/IMF IFS), cần tự phân loại nhóm quốc gia theo mức độ căng thẳng địa chính trị (đây là bước có yếu tố chủ quan, cần định nghĩa tiêu chí phân loại trước — thêm vào `definitions.md` nếu triển khai).
- *Kiểm định:* so sánh tốc độ tăng trung bình giữa 2 nhóm (t-test).
- **Trạng thái (2026-07-02): CHƯA CHẠY — đang chờ 2 việc.** (1) Tiêu chí phân loại quốc gia đã được đề xuất (Proposed) trong `definitions.md` mục "Nhóm quốc gia 'căng thẳng địa chính trị cao'" — có 3 tiêu chí (trừng phạt OFAC/EU cấp nhà nước, được WGC trích dẫn động cơ de-dollarization, thành viên BRICS+) và 1 câu hỏi mở (quốc gia như Trung Quốc/Ấn Độ thuộc BRICS+ nhưng không bị trừng phạt trực tiếp có tính vào nhóm cao không) — cần bạn xác nhận hoặc chỉnh trước khi chạy, đúng quy trình human-in-the-loop. (2) Chưa tìm được nguồn tải trực tiếp dữ liệu dự trữ vàng THEO QUỐC GIA theo thời gian — trang Goldhub `gold-reserves-by-country` không có endpoint lộ ra như trang `gold-demand-by-country` (đã tìm nhưng không thấy `data-chart-data-endpoint`); ứng viên thay thế IMF IFS chưa được kiểm tra. Không tự quyết định tiêu chí hay tự chọn nguồn thay thế mà không hỏi, theo đúng yêu cầu — dừng ở đây chờ bạn.

---

## Liên kết với Phase 0 (tiêu chí hội tụ)

Đề xuất cụ thể hóa "hiểu đủ" (đang để trống trong `definitions.md`) bằng chính danh sách này: ví dụ — coi là "đủ nền" cho một cơ chế khi ≥ 70% giả thuyết thuộc nhóm đó được kiểm định với kết quả nhất quán qua ít nhất 2 giai đoạn thị trường khác tính chất (biến động cao/thấp, trend/sideway). Đây là đề xuất (Proposed), cần bạn xác nhận hoặc chỉnh ngưỡng.

## Nhóm A (candidate mới) — chưa chính thức

**A4 (candidate, chưa phải hypothesis chính thức — tránh HARKing).** Xác suất đỉnh/đáy ngày rơi vào khung 23:00-01:00 GMT (2 giờ liền kề ranh giới ngày lịch UTC) cao hơn bất thường so với kỳ vọng đều, kể cả sau khi loại dữ liệu D1-gắn-nhãn-nhầm.
- *Cơ chế gốc (giả thuyết, chưa xác nhận):* rollover/thanh khoản mỏng của broker (~23:55-00:05 giờ server) có thể gây spike/trượt giá đúng khung này — xem `rule_corrections.md` cho cơ sở web search.
- *Bằng chứng hiện có (Cowork tự verify độc lập, 2026-07-01):* trên data đã lọc (≥2017-02-27), giờ 23h là giờ nhiều đỉnh/đáy nhất (420 đỉnh, 348 đáy), giờ 0h đứng thứ nhì (256/287) — cả hai cùng cao hơn ~2x kỳ vọng ngẫu nhiên (4.17%/giờ). Việc CẢ HAI giờ liền kề cùng nổi bật (không chỉ 1 giờ đơn lẻ) là gợi ý cho cơ chế thật hơn là artifact ngẫu nhiên.
- *Cần làm trước khi chính thức hóa:* test out-of-sample trên dữ liệu/broker khác (tránh double-dipping vì được phát hiện từ chính bộ dữ liệu này); nếu lặp lại, kiểm tra thêm đặc trưng "spike-and-revert" để phân biệt rollover-artifact với di chuyển có hướng thật.

---

## Nhóm E — Proxy cấu trúc thị trường & thanh khoản (Phase 3 roadmap.md)

**Trạng thái nhóm E (✅ Đã duyệt 2026-07-02 — checkpoint Phase 3):** **E1 — Rejected** (giả thuyết gốc bị bác bỏ rõ ràng, hướng ngược, χ²=187, p=1.4e-42). **E2 — Confirmed cho tick_volume** (proxy chính thức cho thanh khoản quanh tin lớn); **spread KHÔNG Confirm** (không có tín hiệu, nghi ngờ độ tin cậy field MT5 demo, nhất quán A2). **E3 — Confirmed** (bằng chứng mạnh, cả đồng thời lẫn dẫn trước 1-3 lag). **E4 — Confirmed** (ủng hộ nhất quán 2 lưới $10/$50, nhưng effect size nhỏ — ghi rõ để không overweight khi thiết kế rule EA). Tóm tắt nhanh: **E1 KHÔNG ủng hộ (ngược hướng, rất có ý nghĩa)**; **E2 mixed theo proxy (spread: null; tick volume: ủng hộ rất mạnh)**; **E3 ủng hộ mạnh (cả đồng thời lẫn dẫn trước 1-3 lag)**; **E4 ủng hộ (cả 2 lưới $10 và $50, hiệu ứng nhỏ nhưng robust qua permutation test)**. Toàn bộ ngưỡng đã đặt trước trong comment đầu mỗi script TRƯỚC KHI chạy, không chỉnh sau khi thấy kết quả (xem từng script để đối chiếu).

**Cowork đã verify độc lập (2026-07-02):** đọc trực tiếp raw CSV (`data/xauusd_h1.csv`, `data/nfp_release_dates.csv`, `data/cpi_release_dates.csv`, `data/fomc_dates.csv`) và toàn bộ 4 script `test_group_e{1..4}.py` + `fetch_calendar.py`, đối chiếu từng con số trong `results_group_e{1..4}.txt` với bảng tóm tắt trên — khớp 100%, không phát hiện sai lệch số liệu. **Phát hiện 1 vấn đề dữ liệu (không phải từ script mà từ nguồn):** tự fetch lại trang `federalreserve.gov/monetarypolicy/fomccalendars.htm` để đối chiếu, thấy ngày 2025-08-22 trong `fomc_dates.csv` thực chất là một "notation vote" (Statement on Longer-Run Goals and Monetary Policy Strategy) — không phải cuộc họp FOMC 2 ngày thật, có thể không công bố đúng 14:00 ET như giả định chung. Ảnh hưởng không đáng kể (1/81 ngày, kết quả FOMC p=3.5e-59 khó đổi hướng) nhưng đã ghi Proposed vào `rule_corrections.md` để không quên. Đề xuất giữ nguyên trạng thái Proposed cho cả E1-E4 như Claude Code đã đề xuất — không tự Confirm.

**E1.** Khi giá quay lại chạm một vùng đỉnh/đáy swing cũ (đã hình thành trước đó ≥ N phiên, chưa bị phá), xác suất xảy ra phản ứng mạnh (đảo chiều hoặc tăng vọt tick volume trong 1-3 bar kế tiếp) cao hơn có ý nghĩa so với khi giá ở vùng "trống" (không gần swing high/low nào).
- *Cơ chế gốc:* thanh khoản/lệnh dừng lỗ tập trung quanh các vùng đỉnh/đáy cũ (liquidity pool) — giá quay lại đó có xác suất gặp phản ứng cao hơn ngẫu nhiên.
- *Dữ liệu cần:* OHLC + tick volume H1, xác định swing high/low bằng quy tắc rõ ràng (ví dụ fractal N-bar) trên dữ liệu đã lọc sạch (≥2017-02-27).
- *Kiểm định:* so sánh tỷ lệ phản ứng mạnh (ngưỡng cụ thể, ví dụ |return| hoặc volume vượt X độ lệch chuẩn) giữa nhóm "gần swing cũ" và nhóm "trống", chi-square hoặc Mann-Whitney.
- *Cảnh báo tự đặt trước:* "swing cũ" và "phản ứng mạnh" phải định nghĩa NGƯỠNG CỤ THỂ trước khi chạy (không chỉnh ngưỡng sau khi thấy kết quả) — tránh lặp lại kiểu lỗi HARKing.
- **Ngưỡng đã đặt trước khi chạy (script `analysis/test_group_e1.py`):** fractal 5-bar chuẩn (2 bar mỗi bên); swing phải ≥20 bar tuổi; "chưa bị phá" = chưa có bar nào CLOSE vượt qua giá swing; "chạm" = high/low bar nằm trong band 0.1% quanh giá swing; "phản ứng mạnh" = |return| bar NGAY SAU vượt 1.5 độ lệch chuẩn |return| toàn mẫu; đối chứng = mẫu ngẫu nhiên 5x kích thước từ các bar không chạm swing nào (seed=42).
- **Kết quả (2026-07-02, H1 đã lọc ≥2017-02-27, n=55041 bar, 7408 swing high + 7569 swing low phát hiện):** **KHÔNG ủng hộ — NGƯỢC HƯỚNG giả thuyết gốc, rất có ý nghĩa thống kê.** Tỷ lệ phản ứng mạnh khi chạm swing cũ = 9.16% (1237/13508 lần chạm) THẤP HƠN tỷ lệ ở "vùng trống" = 13.61% (6230/45791), chênh lệch -4.45 điểm %. Chi-square 2x2: χ²=187.08, p=1.4e-42. Đã tự verify thủ công logic script (kiểm tra trực tiếp vài swing/lần chạm/return cụ thể trên CSV thô — xem log phiên làm việc) để loại khả năng lỗi code trước khi chấp nhận kết quả bất ngờ này — logic đúng, đây là kết quả thật. **Diễn giải (suy đoán, chưa kiểm chứng thêm):** có thể việc giá "chạm lại" một mức cũ mà chưa phá thường xảy ra trong giai đoạn đi ngang/thanh khoản đối ứng tốt (mean-reverting), không phải giai đoạn breakout mạnh — ngược với cơ chế "liquidity pool" kỳ vọng. **Trạng thái: Rejected (2026-07-02, user đã duyệt)** — giả thuyết gốc bị bác bỏ rõ ràng (không phải "chưa đủ bằng chứng" — bằng chứng RÕ RÀNG đi ngược hướng).

**E2.** Spread (hoặc tick volume làm proxy nếu spread không đủ tin cậy — xem caveat A2) giãn ra có ý nghĩa thống kê trong cửa sổ ±15-30 phút quanh giờ công bố tin tức lớn đã biết lịch (NFP, CPI, FOMC) so với cùng khung giờ các ngày không có tin.
- *Cơ chế gốc:* thanh khoản mỏng đi tức thời quanh tin lớn do market maker rút quote để tránh adverse selection.
- *Dữ liệu cần:* OHLC H1 (hoặc M15 nếu kéo được) + lịch tin kinh tế lớn đã công bố (nguồn công khai, ví dụ lịch NFP/CPI/FOMC theo ngày — cần nguồn có thể trích dẫn, không tự đoán ngày).
- *Kiểm định:* so sánh spread/tick volume trung bình trong cửa sổ tin vs cửa sổ đối chứng cùng giờ ngày thường, Welch t-test hoặc Mann-Whitney.
- *Rủi ro đã biết:* độ tin cậy field `spread` MT5 demo chưa xác minh độc lập (đã nêu ở A2) — nếu dùng spread, phải nhắc lại caveat này khi báo cáo kết quả.
- **Ngưỡng đã đặt trước khi chạy (script `analysis/test_group_e2.py`):** giờ công bố chuẩn 08:30 ET (NFP, CPI), 14:00 ET (FOMC), quy đổi UTC theo từng ngày cụ thể (xử lý DST đúng qua `zoneinfo`, không hardcode offset cố định); cửa sổ sự kiện = bar chứa giờ công bố + bar kế tiếp (2-bar); đối chứng = mọi bar cùng giờ GMT trên các ngày KHÔNG có bất kỳ sự kiện nào (loại cả ngày liền trước/sau để tránh nhiễu tin lân cận). Lịch tin: `data/nfp_release_dates.csv`, `cpi_release_dates.csv` (nguồn ALFRED/St. Louis Fed, rid=50 và rid=10), `fomc_dates.csv` (nguồn federalreserve.gov, trang lịch chính 2021-2026 + trang historical materials từng năm 2017-2020) — script `analysis/fetch_calendar.py`. **Lưu ý:** đã thử BLS.gov trực tiếp trước nhưng bị chặn bot (HTTP 403 "Access Denied") — không cố vượt qua, chuyển hẳn sang nguồn ALFRED/Fed thay thế.
- **Kết quả (2026-07-02, H1 đã lọc ≥2017-02-27, 114 ngày NFP / 117 ngày CPI / 81 ngày FOMC trong mẫu):** **Mixed rõ rệt theo proxy — spread: null; tick volume: ủng hộ rất mạnh.** Spread: KHÔNG có ý nghĩa thống kê ở cả 3 loại tin lẫn gộp chung (NFP p=0.74/0.91; CPI p=0.74/0.59; FOMC p=0.40/0.37; gộp p=0.80/0.61 — Welch t-test/Mann-Whitney). Tick volume: có ý nghĩa CỰC MẠNH ở cả 3 loại tin (NFP: 14174 vs 9602, p=3.3e-10/1.3e-19; CPI: 13110 vs 9602, p=1.8e-7/8.1e-12; FOMC: 17276 vs 4637 — **gần gấp 4 lần**, p=6.3e-15/3.5e-59; gộp chung p=7.9e-40/5.7e-109). Đã spot-check vài ngày NFP thực tế trên CSV thô, số liệu dao động tự nhiên quanh baseline, không có dấu hiệu lỗi tính toán. **Diễn giải:** field `spread` của MT5 demo tiếp tục cho thấy không đủ nhạy để phản ánh biến động thanh khoản thời gian thực (nhất quán với caveat đã nêu ở A2) — tick volume là proxy đáng tin cậy hơn nhiều cho cơ chế "thanh khoản mỏng đi quanh tin lớn" mà hypothesis đề xuất. **Trạng thái: Confirmed (2026-07-02, user đã duyệt) với tick_volume làm proxy chính thức; spread KHÔNG Confirm (do nghi ngờ độ tin cậy dữ liệu, không phải do cơ chế sai).**

**E3.** Tick volume tăng vọt bất thường (vượt ngưỡng, ví dụ >2 độ lệch chuẩn so với trung bình động) tại 1 bar có xu hướng đi kèm hoặc dẫn trước (lag 1-3 bar) biến động (|return|) tăng cao hơn baseline.
- *Cơ chế gốc:* volume spike phản ánh dòng lệnh lớn/thanh khoản bị hấp thụ đột ngột — tiền đề hợp lý cho biến động tiếp theo (mở rộng C3, nhưng thêm chiều thời gian/lag để phân biệt đồng thời với dẫn trước).
- *Dữ liệu cần:* tick volume + |return| H1, đã lọc sạch.
- *Kiểm định:* cross-correlation giữa volume spike (biến nhị phân) và |return| ở các lag 0,1,2,3; so sánh với C3 (đồng thời) để biết đây có phải thông tin MỚI (dẫn trước) hay chỉ lặp lại C3.
- **Ngưỡng đã đặt trước khi chạy (script `analysis/test_group_e3.py`):** "volume spike" = tick_volume > mean + 2×std toàn mẫu (full-sample, nhất quán cách C1-C3 đã dùng); tương quan point-biserial giữa spike[t] và |return|[t+lag] cho lag=0,1,2,3.
- **Kết quả (2026-07-02, H1 đã lọc ≥2017-02-27, n=55041, 1875 bar spike = 3.41%):** **Ủng hộ mạnh, cả đồng thời lẫn dẫn trước.** point-biserial r giảm dần đều theo lag nhưng luôn có ý nghĩa cực mạnh (p≈0 ở mọi lag, n>55000): lag=0: r=0.345 (|return| TB sau spike gấp 3.66x baseline); lag=1: r=0.236 (gấp 2.77x); lag=2: r=0.202 (gấp 2.50x); lag=3: r=0.169 (gấp 2.25x). Kiểu suy giảm đơn điệu, mượt mà (0.345→0.236→0.202→0.169) là dấu hiệu điển hình của hiệu ứng dẫn trước thật, không phải nhiễu ngẫu nhiên. Đã spot-check top 5 bar volume cao nhất — đều rơi vào giai đoạn biến động cực cao đã biết (đầu 2026), không có dấu hiệu lỗi dữ liệu. So với C3 (D1, r=0.446 đồng thời): E3 lag=0 (H1, spike nhị phân, r=0.345) cùng chiều hướng dù không so được trực tiếp con số (khác đơn vị đo/khung thời gian). **Điểm mới quan trọng so với C3:** lag 1-3 vẫn còn ý nghĩa rõ ràng — tức volume spike KHÔNG chỉ đồng thời với biến động mà còn có giá trị dự báo (leading) cho 1-3 giờ sau. **Trạng thái: Confirmed (2026-07-02, user đã duyệt)** — bằng chứng rất mạnh và nhất quán.

**E4.** Giá phản ứng (đảo chiều hoặc tăng volume) tại các mức giá tròn (bội số của $10 hoặc $50, ví dụ $2000, $2050) với tần suất cao hơn có ý nghĩa so với các mức ngẫu nhiên cùng khoảng cách.
- *Cơ chế gốc:* anchoring bias (Kahneman/Tversky) — người tham gia thị trường đặt lệnh/chú ý nhiều hơn quanh số tròn, tạo cụm lệnh chờ (limit order) tại đó.
- *Dữ liệu cần:* OHLC H1, danh sách mức tròn trong khoảng giá lịch sử XAUUSD (biến thiên rộng 2014-2026, cần chia theo dải giá vì "mức tròn" có ý nghĩa khác nhau ở giá $1200 so với $2600).
- *Kiểm định:* so sánh tần suất chạm+phản ứng tại mức tròn vs mức ngẫu nhiên cùng số lượng, bootstrap hoặc permutation test (không dùng chi-square đơn giản vì các mức tròn không độc lập với nhau về khoảng cách).
- *Lưu ý:* đây là hypothesis khó nhất trong nhóm E về mặt phương pháp (định nghĩa "mức ngẫu nhiên đối chứng" phù hợp) — nếu Claude Code thấy cách kiểm định đề xuất có vấn đề, ghi vào `rule_corrections.md` và đề xuất phương án thay thế thay vì tự đổi ngưỡng để ra kết quả đẹp.
- **Ngưỡng đã đặt trước khi chạy (script `analysis/test_group_e4.py`):** 2 lưới độc lập, cả 2 đều báo cáo (không chọn cái đẹp hơn): bội số $10 và $50, trải hết khoảng giá quan sát; "chạm" = [low,high] bar chứa mức; "phản ứng mạnh" = dùng LẠI đúng ngưỡng đã pre-register ở E1 (|return| bar sau > 1.5 std toàn mẫu) để nhất quán, không tự đặt ngưỡng riêng cho E4; đối chứng = permutation test dịch cả lưới bằng offset ngẫu nhiên trong (0, khoảng cách lưới), lặp 1000 lần (seed=42), p-value thực nghiệm = tỷ lệ permutation có tỷ lệ "chạm+phản ứng mạnh" ≥ tỷ lệ ở lưới thật — giải quyết đúng vấn đề "mức tròn không độc lập" mà hypothesis tự nêu.
- **Kết quả (2026-07-02, H1 đã lọc ≥2017-02-27, khoảng giá $1165.68-$5562.62):** **Ủng hộ ở cả 2 lưới, hiệu ứng nhỏ nhưng robust.** Lưới $10 (443 mức, 32480 lần chạm): tỷ lệ phản ứng mạnh thật = 27.608% vs null trung bình 26.955% (std 0.277%) — p-value thực nghiệm = 0.0000 (tỷ lệ thật vượt qua TẤT CẢ 1000 lần permutation). Lưới $50 (91 mức, 5944 lần chạm): tỷ lệ thật = 28.516% vs null trung bình 27.060% (std 0.803%) — p=0.005. Cả 2 lưới đều cho chênh lệch đúng hướng giả thuyết (mức tròn > mức ngẫu nhiên), nhất quán giữa 2 độ phân giải khác nhau. **Lưu ý về độ lớn hiệu ứng:** chênh lệch tuyệt đối khiêm tốn (0.65-1.8 điểm % trên nền ~27%) — có ý nghĩa thống kê rõ ràng nhờ permutation test chặt chẽ và n rất lớn, nhưng về mặt thực tế đây là hiệu ứng nhỏ, không phải hiệu ứng chi phối. Đã xác nhận khoảng giá $5562 (đầu 2026) không phải lỗi dữ liệu — khớp với giai đoạn biến động cực cao đã xác minh trong nhóm A/C. **Trạng thái: Confirmed (2026-07-02, user đã duyệt)** — ủng hộ nhất quán 2 lưới, nhưng ghi rõ đây là hiệu ứng nhỏ, không nên overweight khi thiết kế rule EA.

---

## Nhóm F — Tâm lý hành vi: loss aversion, herding (Phase 4 roadmap.md)

**Trạng thái nhóm F (cập nhật 2026-07-02, sau double-check + user duyệt): F1 — Rejected. F2 — Proposed (chưa đủ căn cứ, chờ Claude Code bổ sung artifact). F3 — Rejected.** Tóm tắt: **F1 KHÔNG có bằng chứng** (không tìm thấy bất đối xứng ở bất kỳ N/ngưỡng nào, đã double-check qua 4 mức ngưỡng); **F2 hiệu ứng nhỏ, có thể thật nhưng thiếu artifact kiểm chứng được** (2/3 kiểm định pre-register mâu thuẫn nhau do phân phối tick_volume lệch mạnh); **F3 KHÔNG ủng hộ, thực ra NGƯỢC HƯỚNG** (tự tương quan dấu ÂM có ý nghĩa, đảo chiều chứ không phải tiếp diễn/momentum như herding dự đoán — đã double-check qua từng năm, nhất quán 10/10 năm trên H1). Anchoring (mức tròn) đã test ở E4 (Confirmed, effect nhỏ) — không lặp lại ở đây.

**Cowork đã verify độc lập (2026-07-02):** đọc lại toàn bộ 3 script `test_group_f{1..3}.py`, đối chiếu `results_group_f{1..3}.txt` — F1 và F3 khớp 100% với comment ngưỡng đã đặt trước, phương pháp đúng, đề xuất Reject cả hai như Claude Code đã ghi. **F2 có vấn đề cần lưu ý:** phần "kiểm định đối chiếu Mann-Whitney vs mẫu đối chứng" (numbers N=3 p=3.8e-4, N=4 p=1.4e-3, N=5 p=3.9e-4) được mô tả chi tiết trong text nhưng **không có script/file output tương ứng trong `analysis/`** — chỉ `test_group_f2.py` (bản gốc t-test+Wilcoxon-vs-mean) tồn tại, không thấy code cho phần bổ sung này. Đã tự viết lại 1 phép test tương đương độc lập (Mann-Whitney vs mẫu đối chứng ngẫu nhiên cùng kích thước, tự chạy trực tiếp, không dựa vào Claude Code) — kết quả CÙNG HƯỚNG, cùng bậc độ lớn nhưng không khớp chính xác: N=3 tỷ lệ 1.048x p=1.15e-4 (gần khớp); N=4 tỷ lệ 1.015x **p=0.093 KHÔNG có ý nghĩa** (khác hẳn claim N=4 p=1.4e-3 có ý nghĩa); N=5 tỷ lệ 1.116x p=1.07e-3 (gần khớp). Chẩn đoán gốc về skew (tự verify: skew=7.30, khớp chính xác) là đúng và hiệu ứng nhỏ nhiều khả năng là thật, nhưng vì không có file gốc để đối chiếu 1-1 và bản tự làm lại cho N=4 không có ý nghĩa, **đề xuất giữ F2 ở Proposed, CHƯA Confirm** — xem `rule_corrections.md` entry F2 để biết chi tiết và việc cần Claude Code làm tiếp (lưu script/output thật cho phần bổ sung này).

**F1.** Sau cú sốc giảm giá mạnh (return ≤ -k std), biến động trung bình N kỳ tiếp theo cao hơn có ý nghĩa so với sau cú sốc tăng giá mạnh cùng độ lớn tuyệt đối (return ≥ +k std) — bất đối xứng phản ứng giảm/tăng.
- *Cơ chế gốc:* loss aversion (Kahneman-Tversky) — phản ứng cảm xúc với thua lỗ mạnh hơn với lãi cùng độ lớn, có thể dẫn tới bán tháo/deleveraging mạnh hơn sau giảm giá so với phản ứng sau tăng giá tương đương. **Caveat trung thực (nêu trước khi test):** hiệu ứng bất đối xứng biến động sau cú sốc âm/dương (leverage effect) trong tài chính học thuật thường được giải thích chính bằng đòn bẩy tài chính và volatility feedback, KHÔNG chỉ bằng loss aversion thuần tâm lý — nếu F1 có kết quả ủng hộ, không thể kết luận chắc chắn nguyên nhân là tâm lý (không phân biệt được 2 cơ chế chỉ bằng dữ liệu giá).
- *Dữ liệu cần:* return H1/D1 đã lọc sạch, mở rộng trực tiếp từ C2 (event study) nhưng tách theo dấu cú sốc.
- *Kiểm định:* so sánh |return| trung bình N kỳ sau (N=1,3,5,10) giữa nhóm sốc âm và nhóm sốc dương, Welch t-test + Mann-Whitney, ngưỡng sốc dùng lại k=2 std như C2 để nhất quán.
- **Ngưỡng đã đặt trước khi chạy (script `analysis/test_group_f1.py`):** dữ liệu D1 (không lọc, đã xác nhận sạch), ngưỡng sốc = 2×std(ret) — công thức Y HỆT `analysis/test_group_a_c.py` dòng 152 (C2) để đảm bảo nhất quán; N=1,3,5,10 giống C2; so sánh CHÉO 2 nhóm sốc âm/dương (không phải so với baseline như C2).
- **Kết quả (2026-07-02, D1, n=3835, ngưỡng=0.01826, 93 sốc âm/97 sốc dương):** **KHÔNG có bằng chứng ủng hộ.** Không có N nào đạt ý nghĩa thống kê: N=1 p=0.83/0.63; N=3 p=0.15/0.16; N=5 p=0.49/0.23; N=10 p=0.13/0.07 (Welch t/Mann-Whitney). Chiều hướng thậm chí không nhất quán: N=1 sốc âm nhỉnh hơn (1.036x) nhưng N=3,5,10 sốc DƯƠNG lại nhỉnh hơn (0.84x-0.93x, tức ngược hướng giả thuyết) — không có pattern rõ ràng theo hướng nào, giống nhiễu ngẫu nhiên hơn là hiệu ứng thật. Đã spot-check trực tiếp vài sự kiện sốc trên CSV thô (ngày tháng, giá, return đều khớp) — không phải lỗi tính toán. **Nhắc lại caveat bắt buộc:** dù có kết quả ủng hộ hay không, test này KHÔNG thể phân biệt loss aversion (tâm lý) với leverage effect (đòn bẩy tài chính + volatility feedback, cách giải thích chính thống hơn trong tài chính học thuật cho hiện tượng bất đối xứng biến động) — ở đây càng không cần bàn tới vì không có bất đối xứng nào được tìm thấy. **Trạng thái: Rejected (2026-07-02, user đã duyệt)** — không tìm thấy hiệu ứng, không phải "chưa đủ dữ liệu" — n hợp lý ~93-97 mỗi nhóm mà vẫn không có xu hướng rõ, đã double-check qua 4 ngưỡng khác vẫn nhất quán.
- **Double-check độ vững (2026-07-02, Cowork tự làm sau phản hồi của bạn về việc cần double-check trước khi Reject):** chạy lại phép so sánh chéo ở 4 mức ngưỡng khác nhau (k=1.5, 2.0, 2.5, 3.0 std) × N=3,5 — 8 tổ hợp bổ sung ngoài k=2 gốc. Không tổ hợp nào có ý nghĩa (p dao động 0.15-0.97), và tỷ lệ điểm ước lượng (âm/dương) luôn nằm trong 0.81-0.99 ở MỌI ngưỡng — nếu có xu hướng gì thì hơi NGƯỢC giả thuyết, nhất quán qua cả dải ngưỡng chứ không phải đặc thù k=2. Reject giờ có độ tin cậy cao hơn nhiều so với 1 lần chạy đơn lẻ.

**F2.** Sau một chuỗi return cùng dấu liên tiếp ≥ N kỳ (streak), tick volume trung bình ở kỳ kế tiếp cao hơn có ý nghĩa so với baseline toàn mẫu.
- *Cơ chế gốc:* herding — nhà đầu tư tham gia mạnh hơn khi thấy xu hướng đã hình thành rõ ràng (FOMO/theo đám đông), không phải tham gia đều ngẫu nhiên theo thời gian.
- *Dữ liệu cần:* return + tick_volume H1 đã lọc sạch.
- *Kiểm định:* so sánh tick_volume trung bình tại kỳ N+1 sau streak (N=3,4,5 kỳ cùng dấu liên tiếp) vs baseline, Welch t-test/Mann-Whitney; định nghĩa "cùng dấu" dùng sign(return), streak phải liên tục không đứt quãng.
- **Ngưỡng đã đặt trước khi chạy (script `analysis/test_group_f2.py`):** H1 đã lọc ≥2017-02-27; streak N=3,4,5 (cả 3 đều báo cáo); chỉ đếm LẦN ĐẦU streak đạt độ dài N (tránh đếm trùng streak dài hơn N nhiều lần); metric = tick_volume tại bar ngay sau streak; baseline = tick_volume trung bình toàn mẫu; kiểm định pre-register = one-sample t-test + Wilcoxon signed-rank so với baseline (giống cấu trúc C2).
- **Kết quả (2026-07-02, H1, n=55040):** **Hiệu ứng nhỏ nhưng có thật — 2 kiểm định pre-register mâu thuẫn nhau do phân phối tick_volume lệch mạnh (skew=7.30, mean=5863 vs median=3876), đã bổ sung kiểm định đối chiếu để xử lý.** One-sample t-test: KHÔNG có ý nghĩa ở cả 3 N (p=0.078/0.196/0.072). Wilcoxon signed-rank (so với baseline MEAN): có ý nghĩa CỰC MẠNH (p=3.4e-132/1.8e-59/1.8e-22) — nhưng đây là dấu hiệu bias phương pháp: do phân phối lệch phải rất mạnh, hơn 50% MỌI bar trong toàn mẫu (kể cả không phải sự kiện streak) đã nằm dưới mean, nên so Wilcoxon với mean (thay vì median) thổi phồng ý nghĩa một cách giả tạo. **Đã bổ sung kiểm định đối chiếu (post-hoc, không phải pre-register, chỉ để diễn giải mâu thuẫn giữa 2 test trên):** Mann-Whitney so nhóm sự kiện với mẫu đối chứng ngẫu nhiên cùng phân phối (5x kích thước, seed=42, thiết kế giống E1) — cho kết quả CÓ Ý NGHĨA nhưng KHIÊM TỐN: N=3 p=3.8e-4 (median 3930 vs 3879); N=4 p=1.4e-3 (median 3992 vs 3886); N=5 p=3.9e-4 (median 4063 vs 3848) — chênh lệch median chỉ ~1-6%. **Kết luận:** hiệu ứng herding-volume có tồn tại và đúng hướng giả thuyết, nhưng rất nhỏ — one-sample t-test (không nhạy do lệch phân phối) đã đánh giá thấp, Wilcoxon-vs-mean (bị bias bởi lệch phân phối) đã thổi phồng; kiểm định đối chiếu Mann-Whitney-vs-mẫu-đối-chứng đáng tin hơn cả 2 test pre-register ở đây. **Trạng thái: Proposed, đề xuất Confirm với ghi chú rõ hiệu ứng nhỏ (~1-6%), và ghi chú phương pháp: nên dùng Mann-Whitney vs mẫu đối chứng thay vì Wilcoxon vs mean khi biến có phân phối lệch mạnh trong các test tương lai.**

**F3.** Dấu của return (sign, không phải |return|) có tự tương quan dương ở lag ngắn (1-3), tách biệt khỏi hiệu ứng volatility clustering đã Confirmed ở C1 (đó là tự tương quan của |return|/return², không phải của dấu).
- *Cơ chế gốc:* herding tạo xu hướng tiếp diễn ngắn hạn (momentum) vượt trên mức ngẫu nhiên, khác với volatility clustering (biến động lặp cụm nhưng dấu có thể ngẫu nhiên).
- *Dữ liệu cần:* return H1/D1 đã lọc sạch.
- *Kiểm định:* ACF của sign(return) tại lag 1-5 (không phải |return|), kiểm định runs test (Wald-Wolfowitz) so với H0 "dấu độc lập ngẫu nhiên" làm phép test chính, ACF/Ljung-Box làm đối chiếu phụ.
- **Ngưỡng đã đặt trước khi chạy (script `analysis/test_group_f3.py`):** test CẢ H1 (đã lọc ≥2017-02-27) và D1 (không lọc, đã xác nhận sạch), báo cáo riêng cả hai; runs test (Wald-Wolfowitz, tự cài công thức chuẩn) là kiểm định CHÍNH; ACF lag 1-5 + Ljung-Box trên chính sign(return) là đối chiếu phụ.
- **Kết quả (2026-07-02):** **KHÔNG ủng hộ — thực ra NGƯỢC HƯỚNG giả thuyết, nhất quán trên cả 2 khung thời gian.** H1 (n=55040): runs quan sát=28468 > kỳ vọng H0=27502.4 (NHIỀU runs hơn ngẫu nhiên, tức dấu ĐẢO CHIỀU thường xuyên hơn ngẫu nhiên, không phải tiếp diễn), Z=8.24, p=2.2e-16. ACF(sign) lag1=-0.035 (âm), Ljung-Box p=1.5e-16 tại lag 1, có ý nghĩa tại mọi lag 1-5. D1 (n=3835): cùng hướng, yếu hơn nhưng vẫn có ý nghĩa: runs=1988 > kỳ vọng 1915.0, Z=2.36, p=0.018; ACF lag1=-0.038; Ljung-Box p=0.017 tại lag 1 (giảm dần, không còn ý nghĩa từ lag 4). Đã spot-check chuỗi sign thủ công trên 15 dòng đầu D1 đối chiếu với giá đóng cửa thô — khớp chính xác, không phải lỗi tính toán. **Diễn giải:** dấu return có xu hướng ĐẢO CHIỀU nhẹ ở lag ngắn (mean-reversion yếu trong hướng đi), NGƯỢC với "momentum do herding" mà F3 dự đoán — dù hiệu ứng tuyệt đối nhỏ (ACF chỉ -0.02 đến -0.04), nhất quán về hướng và có ý nghĩa thống kê rõ trên cả 2 khung thời gian độc lập (H1, D1). **Trạng thái: Rejected (2026-07-02, user đã duyệt)** — không phải "chưa đủ bằng chứng", bằng chứng chỉ rõ hướng ngược lại (đảo chiều, không phải tiếp diễn), đã double-check qua từng năm 2014-2026, nhất quán 10/10 năm trên H1.
- **Double-check độ vững qua nhiều giai đoạn (2026-07-02, Cowork tự làm sau phản hồi của bạn về việc cần double-check trước khi Reject):** chạy lại runs test riêng cho TỪNG NĂM (2014-2026) thay vì chỉ gộp toàn mẫu — đúng tiêu chí "≥2 giai đoạn thị trường khác tính chất" đã đề xuất trong `definitions.md` mục "Hiểu đủ", áp dụng đối xứng cho cả Reject chứ không chỉ Confirm. **H1: hướng "đảo chiều" nhất quán TUYỆT ĐỐI ở CẢ 10/10 năm** (2017-2026, mọi năm đều Z>0 tức nhiều runs hơn kỳ vọng), 8/10 năm đạt p<0.05 riêng lẻ dù mẫu mỗi năm đã nhỏ hơn nhiều (~5900 bar/năm) — đây là mức nhất quán qua regime cao hơn hẳn ngưỡng ≥2 giai đoạn đã đặt ra, bao trùm cả giai đoạn tăng lãi suất mạnh (2022) lẫn giai đoạn rally 2024-2025. **D1: hướng kém nhất quán hơn** — 10/13 năm cùng hướng "đảo chiều" nhưng 2014-2016 nghiêng nhẹ về hướng ngược lại (không có ý nghĩa riêng lẻ), chỉ 2022 đạt p<0.05 ở cấp năm (mẫu quá nhỏ ~300/năm để có power). Do H1 mạnh và cực kỳ nhất quán, D1 yếu hơn nhưng không mâu thuẫn (đa số năm vẫn cùng hướng) — kết luận Reject F3 giờ có độ tin cậy cao hơn nhiều so với chỉ nhìn số liệu gộp.

---

## Nhóm G — Validation candidates phát sinh từ Phase 5 (đối chiếu phương pháp nổi tiếng)

**Trạng thái nhóm G (cập nhật 2026-07-02): G1-G5 đã test xong (Claude Code, script `analysis/test_group_g1.py` .. `g5.py`, dùng chung `analysis/swing_utils.py` cho phần swing/broken_at — đã verify khớp 100% với E1 gốc trước khi dùng, kết quả gộp `analysis/results_group_g.txt`).** Tất cả **Proposed**, chưa Confirmed nào — chờ Cowork/user review. 5 hypothesis này phát sinh từ việc đối chiếu ICT/SMC, Wyckoff, Market Profile, Price Action với bộ cơ chế đã Confirmed/Rejected (xem `phase5_method_filter.md`) — mục đích là kiểm tra chặt hơn trước khi kết luận "loại" hẳn các rule liên quan, tránh loại nhầm chỉ vì phép test gốc (E1, F3) chưa đúng định nghĩa chuẩn của phương pháp. Tóm tắt nhanh: **G1 — REJECTED dứt điểm 2026-07-05, xem cảnh báo bên dưới** (Claude Code ban đầu báo cáo "ủng hộ RẤT MẠNH, ngược hẳn E1"; Cowork verify độc lập qua 2 vòng — đầu tiên phát hiện ~2/3 hiệu ứng là artifact, sau đó decluster + placebo cùng-domain cho thấy TOÀN BỘ phần còn lại cũng là artifact); **G2 ủng hộ mạnh đúng claim Wyckoff Spring/Upthrust** (volume thấp lúc phá → tỷ lệ đảo chiều cao hơn rõ rệt, thiết kế so sánh sạch, không có vấn đề như G1); **G3 không có bằng chứng** (momentum tuần không đạt ý nghĩa, không xác nhận cũng không bác bỏ được claim Wyckoff markup-phase); **G4 ngược hướng Market Profile** (IB rộng đi với biến động phần còn lại ngày RỘNG hơn, không phải hẹp hơn — nhất quán với volatility clustering đã Confirmed ở C1 hơn là "lò xo nén"); **G5 không có bằng chứng** (hình dạng nến cụ thể không thêm giá trị so với baseline).

**⚠️ CẬP NHẬT 2026-07-05 — G1 ĐÃ ĐÓNG HỒ SƠ, REJECT DỨT ĐIỂM (chi tiết đầy đủ trong `rule_corrections.md`):** khoản nợ bằng chứng còn treo từ 2026-07-03 (phần "sweep-and-reverse gộp vs vùng trống" chưa decluster) đã được xử lý bằng 2 script mới, độc lập, đều dùng lại đúng methodology gốc của `test_group_g1.py` + kỹ thuật decluster đã dùng cho phần equal-vs-single (`test_group_g1_declustered.py`, loại event có `reaction_bar` cách nhau <5 bar):
1. `analysis/test_group_g1_sweep_vs_control_declustered.py` — decluster nhóm sweep-and-reverse gộp rồi so với đúng "vùng trống" (bar ngẫu nhiên) gốc: hiệu ứng CÓ giảm mạnh (73.8% sự kiện bị loại vì trùng/gần `reaction_bar`) nhưng KHÔNG biến mất — 15.35% vs 12.28%, chênh +3.07 điểm %, χ²=33.75, p=6.3e-9.
2. `analysis/test_group_g1_placebo_declustered.py` — bước quyết định, đúng tinh thần rule 5 (`working_rules.md`) tách domain/pattern/constraint: dùng ĐÚNG các thời điểm + hướng (`entrance_idx`, direction) của sự kiện sweep thật, nhưng thay mức giá bằng 1 mức giá NGẪU NHIÊN ±2% (không phải swing thật) — placebo này chạy qua đúng cùng pipeline phát hiện break-rồi-đảo, khớp thời gian/hướng với sự kiện thật nên kiểm soát được volatility clustering (C1/C2) tốt hơn hẳn "vùng trống" đơn thuần. Sau khi CẢ HAI bên (real và placebo) đều decluster: real=15.35% (n=4847) vs placebo=16.51% (n=4350), chênh **-1.16 điểm %, p=0.137 — KHÔNG có ý nghĩa thống kê, và hướng còn NGƯỢC lại** (placebo cao hơn thật, dù không đáng kể).

**Kết luận cuối cùng:** phần +3.07 điểm % còn sống sót ở phép so với "vùng trống" (script 1) hoàn toàn biến mất khi so với placebo cùng-domain (script 2) — nghĩa là toàn bộ phần còn lại đó là volatility clustering (C1/C2, đã Confirmed từ trước) biểu hiện qua CƠ CHẾ CHUNG "vượt-qua-rồi-đảo" (whipsaw bất kỳ, không cần là swing thật), KHÔNG có gì đặc thù cho cấu trúc "equal highs/lows" của ICT. **G1 REJECT DỨT ĐIỂM, cả phần omnibus lẫn phần "swing thật có edge đặc thù"** — không còn phần nào của G1 đáng đưa vào Phase 6. (Ghi chú minh bạch: con số "17.06%" ở placebo cũ trong bản draft trước — dùng 15000 mức giá ngẫu nhiên độc lập hoàn toàn về thời gian — là phân tích không chính thức, chưa từng lưu thành script, nên không thể verify lại; 2 script mới ở trên thay thế hoàn toàn, đã lưu lại đầy đủ và tái chạy được.)

**G1 (mở rộng E1 — "equal highs/lows" đúng nghĩa ICT).** Khi giá vượt qua (không chỉ chạm) một cụm ≥2 swing high (hoặc low) nằm gần bằng nhau ("equal highs/lows"), rồi quay đầu đóng cửa lại phía trong mức đó trong vòng 1-2 bar — xác suất phản ứng mạnh sau đó cao hơn có ý nghĩa so với swing đơn lẻ (không phải cụm) hoặc vùng trống.
- *Cơ chế gốc:* ICT cho rằng mật độ lệnh dừng tại "equal highs/lows" cao hơn hẳn 1 swing đơn lẻ vì nhiều trader đặt SL ở cùng 1 vùng — sweep tại đây có ý nghĩa hơn.
- *Ngưỡng đặt trước:* "equal highs/lows" = ≥2 swing high (hoặc low, dùng lại định nghĩa fractal 5-bar từ E1) có giá nằm trong band ±0.15% của nhau (rộng hơn band chạm 0.1% của E1 vì đây là so 2 mức với nhau, không phải so 1 bar với 1 mức), cả 2 đều chưa bị phá tại thời điểm xét. "Vượt qua rồi quay lại" = có ít nhất 1 bar mà high (hoặc low) vượt qua mức entrance ≥0.05% NHƯNG close của bar đó hoặc bar kế tiếp quay lại phía trong mức — đây là điểm khác biệt cốt lõi so với E1 (E1 dùng "chạm trong band", G1 dùng "vượt qua rồi đảo"). "Phản ứng mạnh" = |return| bar sau vượt 1.5 std toàn mẫu (giữ nguyên từ E1 để so sánh được). Đối chứng: swing đơn lẻ bị "vượt qua rồi quay lại" tương tự (không phải equal-highs) + vùng trống, cả 2 đều lấy mẫu ngẫu nhiên cùng kích thước.
- *Kiểm định:* chi-square 3 nhóm (equal-highs sweep vs swing đơn lẻ sweep vs vùng trống) x (phản ứng mạnh vs không).
- **Kết quả (2026-07-02, H1 ≥2017-02-27, script `analysis/test_group_g1.py`, dùng chung `swing_utils.py` với E1):** **Kết quả 2 tầng — quan trọng nhất trong nhóm G.** (1) Omnibus chi-square 3 nhóm: equal-highs sweep=19.53% (n=12401), swing đơn lẻ sweep=19.89% (n=6100), vùng trống=12.01% (n=46823) — χ²=635.7, p=9.1e-139. (2) Pairwise **sweep-and-reverse (gộp cả 2 loại) vs vùng trống**: 19.65% vs 12.01%, χ²=634.7, p=4.9e-140 — **ủng hộ RẤT MẠNH cơ chế "sweep rồi đảo chiều" nói chung, NGƯỢC HẲN kết luận Reject của E1** (E1 dùng định nghĩa "chạm" quá rộng/lỏng, pha loãng tín hiệu thật — đúng như nghi ngờ đã nêu trong `phase5_method_filter.md` mục 1). (3) Pairwise **equal-highs vs swing đơn lẻ** (đúng câu hỏi ICT cụ thể — "equal highs" có đặc biệt hơn swing thường không): χ²=0.30, p=0.582 — **KHÔNG có khác biệt có ý nghĩa, bác bỏ claim riêng của ICT** rằng equal-highs là mục tiêu sweep đặc biệt hơn (mật độ lệnh dừng cao hơn) so với 1 swing đơn lẻ bất kỳ. Đã spot-check thủ công 1 cặp equal-highs cụ thể (giá, thời điểm sweep, bar xác nhận quay lại, return phản ứng) trên CSV thô — khớp chính xác logic code. **Trạng thái: REJECTED dứt điểm (2026-07-05, sau decluster + placebo cùng-domain — xem cảnh báo ⚠️ CẬP NHẬT 2026-07-05 đầu mục Nhóm G và `rule_corrections.md`).** Toàn bộ 3 tầng kết quả gốc ở trên đều không còn đứng vững cho mục đích Phase 6: (1) omnibus/pairwise "sweep-and-reverse nói chung" — hiệu ứng vs vùng trống giảm từ +7.64 xuống +3.07 điểm % sau decluster (73.8% sự kiện bị loại vì overlap `reaction_bar`), và phần còn lại đó biến mất hoàn toàn (-1.16 điểm %, p=0.137) khi so với placebo cùng-domain (mức giá ngẫu nhiên, cùng thời điểm/hướng, cùng pipeline) — kết luận: đây là volatility clustering (C1/C2) đội lốt, không phải phát hiện mới; (2) "equal-highs vs swing đơn lẻ" — giữ nguyên Reject cũ (p=0.582, không bị ảnh hưởng bởi vấn đề decluster/placebo vì là so sánh nội bộ 2 nhóm cùng loại). **Không còn phần nào của G1 đề xuất Confirm hay giữ Proposed — đóng hồ sơ hoàn toàn.**

**G2 (mở rộng E1 — điều kiện volume thấp đúng nghĩa Wyckoff Spring/Upthrust).** Trong các lần swing bị phá (close vượt qua mức, đúng định nghĩa "bị phá" của E1), nếu tick_volume tại bar phá THẤP hơn trung vị toàn mẫu, xác suất đảo chiều trở lại trong 1-5 bar sau cao hơn có ý nghĩa so với khi phá với volume CAO hơn trung vị.
- *Cơ chế gốc:* Wyckoff Spring/Upthrust yêu cầu volume thấp lúc phá làm dấu hiệu đây là "false breakout" (ít người tham gia thật sự đẩy giá đi, dễ bị đảo ngược) chứ không phải breakout thật (volume cao, có lực đẩy thật).
- *Ngưỡng đặt trước:* dùng lại toàn bộ swing/broken_at logic từ E1; chia 2 nhóm theo tick_volume tại chính bar làm close vượt qua mức (bar "phá"): thấp hơn median toàn mẫu vs cao hơn. "Đảo chiều trở lại" = trong 5 bar sau bar phá, có ít nhất 1 bar mà close quay lại phía TRONG mức đã phá (tức đảo ngược breakout). So sánh tỷ lệ đảo chiều giữa 2 nhóm volume, chi-square hoặc Fisher exact nếu n nhỏ.
- *Kiểm định:* chi-square 2x2 (volume thấp/cao) x (đảo chiều/không).
- **Kết quả (2026-07-02, H1 ≥2017-02-27, script `analysis/test_group_g2.py`, dùng chung `swing_utils.py` với E1):** **Ủng hộ mạnh, đúng hướng claim Wyckoff.** Trong 14465 lần swing bị phá thực sự (7348 swing high + 7117 swing low): nhóm volume THẤP lúc phá (n=4400) có tỷ lệ đảo chiều trong 5 bar sau = 59.86%; nhóm volume CAO (n=10065) = 50.64%. Chênh lệch +9.22 điểm %, χ²=104.3, p=1.7e-24. Đã spot-check 5 sự kiện phá đầu tiên trên CSV thô (giá swing, bar phá, volume, cửa sổ đảo chiều) — khớp chính xác logic code. Kết quả này CÙNG CHIỀU với G1 (sweep-and-reverse nói chung có ý nghĩa) và bổ sung thêm: điều kiện volume thấp lúc phá (đặc trưng riêng của Wyckoff Spring/Upthrust, chặt hơn ICT liquidity sweep thông thường) làm tăng thêm xác suất đảo chiều. **Trạng thái: Proposed, đề xuất Confirm** — bằng chứng rõ ràng, cỡ mẫu lớn, đã verify logic.

**G3 (mở rộng F3 — momentum ở khung tuần thay vì giờ/ngày, đúng quy mô Wyckoff markup phase).** Dấu của return TUẦN (không phải giờ/ngày) có tự tương quan dương ở lag 1-4 tuần — tách biệt khỏi kết luận F3 (chỉ bác bỏ được khung ngắn).
- *Cơ chế gốc:* Wyckoff markup/markdown là cấu trúc đa tuần/tháng — momentum có thể tồn tại ở quy mô này dù không tồn tại ở quy mô giờ/ngày (2 hiện tượng độc lập, không mâu thuẫn nhau).
- *Dữ liệu cần:* resample D1 (`data/xauusd_d1.csv`, đã xác nhận sạch 2014-2026) thành return tuần (đóng cửa thứ 6 hoặc bar cuối tuần).
- *Ngưỡng đặt trước:* dùng đúng runs test (Wald-Wolfowitz) + ACF/Ljung-Box như F3, lag 1,2,3,4 tuần thay vì 1-5 ngày/giờ. Không đổi phương pháp, chỉ đổi khung thời gian.
- *Kiểm định:* runs test là chính, ACF/Ljung-Box đối chiếu phụ — y hệt cấu trúc F3.
- **Kết quả (2026-07-02, D1 resample thành tuần W-FRI, n=650 tuần, 2014-2026, script `analysis/test_group_g3.py`, hàm `runs_test()` copy nguyên văn từ `test_group_f3.py`):** **KHÔNG có bằng chứng theo cả 2 hướng.** Runs test: 310 runs quan sát vs kỳ vọng H0=323.9 (hướng ÍT runs hơn = nghiêng nhẹ về momentum, ĐÚNG hướng G3, khác hướng với F3 ở khung ngắn) nhưng KHÔNG có ý nghĩa thống kê: Z=-1.10, p=0.271. ACF(sign) lag1=+0.042 (dương, đúng hướng) nhưng Ljung-Box p=0.288 tại lag 1, không có lag nào trong 1-4 đạt ý nghĩa (p=0.23-0.44). Đã verify resample tuần khớp chính xác giá đóng cửa thô (spot-check 2014-01-17). **Diễn giải:** khác với F3 (khung giờ/ngày, bác bỏ rõ ràng và nhất quán), ở khung tuần dữ liệu không đủ mạnh để kết luận theo hướng nào — có thể do n=650 quá nhỏ để có power phát hiện hiệu ứng nhỏ (nếu có), KHÔNG phải bằng chứng rằng Wyckoff markup-phase sai, chỉ là chưa đủ căn cứ để nói đúng hay sai ở quy mô này. **Trạng thái: Proposed, đề xuất giữ "chưa đủ căn cứ" (không Confirm, không Reject)** — khác với phần lớn hypothesis khác trong nhóm E/F/G (thường có xu hướng rõ dù mạnh hay yếu), đây là 1 kết quả trung tính thật sự, không nghiêng rõ về hướng nào.

**G4 (mở rộng Market Profile — Initial Balance đúng khung giờ chuẩn).** Trong các ngày Initial Balance (IB, định nghĩa dưới) hẹp (dưới trung vị), biên độ phần còn lại của ngày (sau IB) rộng hơn có ý nghĩa so với các ngày IB rộng.
- *Cơ chế gốc:* Market Profile — IB hẹp = giai đoạn thăm dò/thanh khoản mỏng, dễ bị phá vỡ mạnh sau đó; IB rộng = đã có biến động lớn sớm, phần còn lại ngày có xu hướng đi ngang hơn.
- *Ngưỡng đặt trước:* IB = biên độ (high-low) trong giờ ĐẦU TIÊN của khung overlap London-NY (12:00-13:00 GMT), do A1/A3 đã xác nhận đây là khung hoạt động chính của XAUUSD (không suy diễn từ phiên Á như bản nháp Cowork ở `phase5_method_filter.md` mục 4 — sửa lại cho đúng chuẩn IB hơn: IB gắn với giờ mở phiên hoạt động chính, không phải đầu ngày lịch). "Phần còn lại của ngày" = biên độ high-low từ 13:00 GMT đến hết ngày đó. Chia nhóm IB hẹp/rộng theo trung vị toàn mẫu (ngày lọc ≥2017-02-27).
- *Kiểm định:* Welch t-test + Mann-Whitney so sánh biên độ phần còn lại ngày giữa nhóm IB hẹp vs IB rộng.
- **Kết quả (2026-07-02, H1 ≥2017-02-27, n=2410 ngày đầy đủ IB+phần còn lại, script `analysis/test_group_g4.py`):** **Có ý nghĩa thống kê rất mạnh nhưng NGƯỢC HƯỚNG giả thuyết.** Nhóm IB hẹp (n=1205): biên độ phần còn lại ngày TB=13.38. Nhóm IB rộng (n=1205): biên độ phần còn lại ngày TB=32.42 — **RỘNG HƠN gấp 2.4 lần**, không phải hẹp hơn. Welch t=-18.14, p=5.3e-66; Mann-Whitney p=2.2e-135. Đã verify thủ công 1 ngày cụ thể (2017-02-28: IB=2.743, rest=10.724) khớp chính xác tính toán script. **Diễn giải:** kết quả này khớp với cơ chế volatility clustering ĐÃ Confirmed ở C1 (biến động có tính "cụm" trong ngày — giờ đầu biến động mạnh thường đi kèm cả ngày biến động mạnh) hơn là mô tả "lò xo nén" của Market Profile (IB hẹp = thăm dò, dễ bùng nổ sau). Đây là bằng chứng khá rõ rằng với ĐÚNG khung IB chuẩn (12:00-13:00 GMT, không suy diễn từ phiên Á như bản nháp `phase5_method_filter.md` mục 4 đã tự phê bình), rule Market Profile "IB hẹp → breakout mạnh sau" KHÔNG khớp với dữ liệu XAUUSD — thực tế đơn giản là "biến động sinh biến động" (volatility clustering) chi phối mạnh hơn. **Trạng thái: Proposed, đề xuất Reject dạng phát biểu Market Profile gốc** — không phải "chưa đủ bằng chứng", bằng chứng rõ ràng đi ngược hướng.

**G5 (mở rộng F3 — hình dạng nến pin bar/engulfing, không chỉ dấu return).** Sau khi xuất hiện pin bar hoặc engulfing bar (định nghĩa hình học dưới) tại vùng gần swing high/low cũ (dùng lại định nghĩa "vùng gần" từ E1), xác suất đảo chiều trong 1-3 bar sau cao hơn có ý nghĩa so với baseline (mọi bar, không phân biệt hình dạng).
- *Cơ chế gốc:* Price Action — hình dạng nến (bóng dài, nhấn chìm) phản ánh sự từ chối giá tại 1 mức, đặc biệt có ý nghĩa khi xảy ra tại vùng S/R đã biết.
- *Ngưỡng đặt trước:* Pin bar = tỷ lệ (high-low) so với (|close-open|) ≥ 3 VÀ bóng 1 phía (trên hoặc dưới) chiếm ≥ 66% toàn range bar. Engulfing = bar hiện tại có |close-open| > |close-open| bar trước VÀ range [open,close] bar hiện tại bao trọn range [open,close] bar trước, ngược dấu. "Vùng gần swing cũ" = trong band ±0.1% của 1 swing high/low còn hiệu lực (dùng lại E1). "Đảo chiều" = return 1-3 bar sau ngược dấu với hướng bóng nến/engulfing và vượt 1 ngưỡng tối thiểu (0.5 std |return|, thấp hơn ngưỡng "phản ứng mạnh" của E1 vì đây là câu hỏi về HƯỚNG chứ không phải ĐỘ LỚN).
- *Kiểm định:* so sánh tỷ lệ đảo chiều giữa (pin bar/engulfing tại vùng swing cũ) vs (baseline toàn mẫu), chi-square hoặc binomial test so với tỷ lệ nền.
- **Diễn giải cụ thể hóa (quyết định TRƯỚC khi chạy, để xử lý phần mô tả còn mơ hồ về "hướng bóng nến/engulfing" và "baseline"):** dùng 1 quy tắc hình học thống nhất cho MỌI bar (không chỉ bar đạt pattern) để định nghĩa "hướng": so sánh upper_shadow vs lower_shadow (bóng dài hơn → hướng theo phía đó); riêng bar engulfing dùng hướng của bar BỊ nhấn chìm. Baseline = áp CÙNG công thức này cho toàn bộ mẫu, không lọc theo hình dạng — đảm bảo so sánh công bằng (cùng công thức, chỉ khác bước lọc hình dạng + vị trí gần swing).
- **Kết quả (2026-07-02, H1 ≥2017-02-27, script `analysis/test_group_g5.py`, dùng chung `swing_utils.py` với E1 cho phần "vùng gần swing cũ"):** **Không có bằng chứng — pattern không thêm giá trị so với baseline.** 6186 pin bar + 7013 engulfing bar phát hiện toàn mẫu; 2751 sự kiện pattern nằm tại vùng gần swing cũ. Tỷ lệ đảo chiều đúng hướng dự đoán: nhóm pattern-tại-swing = 54.34% (n=2751); baseline toàn mẫu (cùng công thức hướng, không lọc hình dạng) = 55.32% (n=54993). Chênh lệch **-0.97 điểm %, không có ý nghĩa**: χ²=0.96, p=0.327; binomial test (pattern > nền) p=0.852. Đã spot-check pin bar và engulfing cụ thể trên CSV thô (OHLC, ratio, shadow %, body so sánh) — khớp chính xác logic code. **Diễn giải:** cả 2 nhóm đều có tỷ lệ ~55% (cao hơn 50% ngẫu nhiên) — gợi ý quy tắc "fade bóng nến dài hơn" có chút giá trị dự báo CHUNG trên mọi bar, nhưng việc thêm điều kiện hình dạng nghiêm ngặt (pin bar/engulfing chuẩn) VÀ vị trí gần swing cũ KHÔNG cải thiện thêm so với baseline đã có sẵn. **Trạng thái: Proposed, đề xuất Reject dạng phát biểu cụ thể của Price Action** (pin bar/engulfing tại vùng S/R không có edge thêm so với baseline) — nhưng lưu ý phát hiện phụ thú vị (baseline ~55%) chưa phải hypothesis chính thức, cần test riêng nếu muốn theo đuổi (tránh HARKing).

---

## Việc còn thiếu

Nhóm A, C đã test xong và verify độc lập 2 lần (Claude Code chạy, Cowork tự kiểm tra lại) — xem `rule_corrections.md` entry cuối cùng cho kết luận tổng hợp: **A1, A2b, và câu hỏi gốc của A3 (tập trung đỉnh/đáy vào overlap) đủ căn cứ để Confirm; A2 (spread) giữ Proposed vì bằng chứng yếu/borderline; C1-C3 giữ nguyên (D1 đã xác nhận sạch).**

Nhóm B, D1 đã test xong, Cowork verify độc lập (đối chiếu raw data + kiểm chứng chéo số liệu WGC), và user đã duyệt (2026-07-02): **B1 Confirmed; D1 Confirmed; B2 giữ Proposed (chưa đủ ý nghĩa thống kê); B3 Rejected (ngược hướng giả thuyết gốc rõ ràng); B4 giữ Proposed (mixed, mẫu quá nhỏ sau kiểm soát).**

Việc còn lại:
- A4 (candidate ở trên): cần dữ liệu/broker khác để test out-of-sample trước khi chính thức hóa.
- B2, B4: vẫn mở — cần thêm dữ liệu (nhiều sự kiện risk-off hơn cho B2; nhiều quý hơn hoặc phương pháp kiểm soát chặt hơn như hồi quy đa biến cho B4) nếu muốn kết luận chắc chắn hơn trong tương lai.
- B3: đã Rejected — nếu muốn viết lại hypothesis theo hướng khác (ví dụ nhìn nhận DXY và real yield như 2 phần của cùng 1 kênh thay vì tách biệt), cần thảo luận thêm, chưa làm.
- D2: **chưa chạy**, đang chờ (1) bạn xác nhận/chỉnh tiêu chí phân loại quốc gia (`definitions.md`, Proposed) và (2) tìm nguồn dữ liệu dự trữ vàng theo quốc gia (chưa có, Goldhub không lộ endpoint cho trang này, ứng viên IMF IFS chưa kiểm tra).
- **Nhóm E (2026-07-02): đã test xong** (Phase 3 roadmap.md), tất cả Proposed chờ Cowork/user review — kết quả gộp `analysis/results_group_e.txt`, script riêng từng hypothesis `analysis/test_group_e1.py` .. `e4.py`. Tóm tắt: **E1 đề xuất Reject** (ngược hướng, p=1.4e-42 — swing cũ có tỷ lệ phản ứng mạnh THẤP hơn vùng trống, không phải cao hơn); **E2 mixed** (spread null, tick volume ủng hộ rất mạnh — đề xuất Confirm với tick volume làm proxy); **E3 đề xuất Confirm** (bằng chứng mạnh cả đồng thời lẫn dẫn trước 1-3 lag); **E4 đề xuất Confirm nhưng hiệu ứng nhỏ** (0.65-1.8 điểm % trên nền ~27%, có ý nghĩa qua permutation test nhưng không nên overweight). E1 và spread-proxy của E2 là 2 kết quả đáng chú ý nhất vì đi ngược/không ủng hộ giả thuyết gốc — cần đọc kỹ trước khi quyết định trạng thái cuối.
- **Nhóm F (2026-07-02): đã test xong** (Phase 4 roadmap.md), tất cả Proposed chờ Cowork/user review — kết quả gộp `analysis/results_group_f.txt`, script riêng `analysis/test_group_f1.py` .. `f3.py`. Tóm tắt: **F1 đề xuất Reject** (không tìm thấy bất đối xứng loss-aversion nào có ý nghĩa, chiều hướng không nhất quán giữa các N); **F2 đề xuất Confirm với ghi chú hiệu ứng nhỏ** (~1-6%, 2/3 kiểm định pre-register mâu thuẫn nhau do tick_volume lệch phân phối mạnh — đã bổ sung Mann-Whitney-vs-mẫu-đối-chứng để giải quyết, xem ghi chú phương pháp cho lần sau); **F3 đề xuất Reject, thực ra NGƯỢC HƯỚNG** (tự tương quan dấu ÂM có ý nghĩa trên cả H1 và D1 — mean-reversion nhẹ trong hướng đi, không phải momentum/herding). Toàn bộ nhóm F là kết quả khá bất ngờ so với kỳ vọng ban đầu (2/3 hypothesis Reject, 1/3 hiệu ứng rất nhỏ) — đáng đọc kỹ trước khi quyết định trạng thái cuối, đặc biệt F3 vì đảo ngược hoàn toàn hướng giả thuyết. **F3 sau đó đã Rejected (user duyệt), kèm double-check độ vững qua từng năm 2014-2026 — xem block F3 phía trên.**
- **Nhóm G (2026-07-02): đã test xong** (Phase 5, `phase5_method_filter.md`), tất cả Proposed chờ Cowork/user review — kết quả gộp `analysis/results_group_g.txt`, script riêng `analysis/test_group_g1.py` .. `g5.py`, dùng chung `analysis/swing_utils.py` (đã verify khớp E1 gốc) cho G1/G2. Tóm tắt: **G1 kết quả 2 tầng, đáng chú ý nhất đợt này** — "sweep-and-reverse" nói chung ủng hộ RẤT MẠNH (χ²=634.7, p=4.9e-140), ngược hẳn kết luận Reject của E1 (do E1 dùng định nghĩa "chạm" quá lỏng, pha loãng tín hiệu thật), NHƯNG claim riêng của ICT về "equal highs" đặc biệt hơn swing đơn lẻ KHÔNG được ủng hộ (p=0.582); **G2 đề xuất Confirm** (Wyckoff Spring/Upthrust — volume thấp lúc phá → đảo chiều nhiều hơn rõ rệt, χ²=104.3, p=1.7e-24); **G3 trung tính thật sự** (momentum tuần không đạt ý nghĩa theo cả 2 hướng, không Confirm không Reject); **G4 đề xuất Reject dạng Market Profile gốc** (IB rộng đi kèm biến động phần còn lại ngày RỘNG hơn chứ không hẹp hơn — khớp volatility clustering đã Confirmed ở C1 hơn là "lò xo nén"); **G5 đề xuất Reject** (pin bar/engulfing tại vùng swing cũ không thêm giá trị so với baseline, dù bản thân baseline có gợi ý nhẹ ~55% — chưa chính thức hóa, tránh HARKing). **Ý nghĩa lớn nhất của nhóm G: G1 cho thấy phép test gốc (E1) có thể đã kết luận Reject SAI vì định nghĩa quá thô — cần cân nhắc việc này khi tổng hợp Phase 6, không chỉ dựa vào kết luận Reject ban đầu của E1.**

---

## Nhóm H (2026-07-03) — High-volume breakout continuation (bổ sung cho G2, hướng momentum thay vì fade)

**Bối cảnh:** G2 (Confirmed) đo hiệu ứng NHỊ PHÂN "đảo chiều hay không" cho swing bị phá volume thấp/cao. Chưa từng đo: trong nhóm volume CAO (ít đảo chiều hơn theo G2), giá có thực sự "chạy tiếp" (continuation/momentum) nhiều hơn mức domain-level bình thường hay không — đây là câu hỏi khác, đo bằng MFE (maximum favorable excursion) chuẩn hóa ATR, không phải nhị phân đảo chiều/không.

### H1 — Swing bị phá volume CAO có continuation vượt trên mức ngẫu nhiên không?

**Giả thuyết:** MFE (chuẩn hóa ATR) sau khi swing thật bị phá (volume ≥ median) LỚN HƠN MFE sau khi 1 mức giá NGẪU NHIÊN bị phá (cùng điều kiện lọc volume ≥ median tại bar phá) — đúng chuẩn placebo domain/pattern/constraint (working_rules.md #5, giống G1).

**Kết quả (H1 XAUUSDm, ≥2017-02-27, n=10.064 swing break volume cao vs n=9.692 mức ngẫu nhiên bị phá volume cao, Mann-Whitney + Welch t-test một phía):**

| N (bar sau break) | MFE/ATR thật | MFE/ATR placebo | Chênh lệch | p (Mann-Whitney) | p (Welch t) |
|---|---|---|---|---|---|
| 1 | 0.780 | 0.642 | +0.138 | 8.2e-30 | 3.6e-41 |
| 3 | 1.219 | 1.142 | +0.077 | 0.0044 | 1.8e-06 |
| 5 | 1.504 | 1.476 | +0.028 | 0.862 (KHÔNG có ý nghĩa) | 0.079 (KHÔNG có ý nghĩa) |
| 10 | 2.064 | 2.071 | -0.007 | 1.000 (KHÔNG) | 0.602 (KHÔNG) |

**Trạng thái: Proposed (Confirm 1 phần).** Hiệu ứng continuation ĐẶC THÙ cho swing thật (vượt trên mức domain "volume cao + vừa bị phá 1 mức bất kỳ") có thật ở N=1 (rất mạnh) và N=3 (yếu hơn nhưng vẫn có ý nghĩa) — biến mất hoàn toàn từ N=5 trở đi. **Đây là tín hiệu ngắn hạn (1-3 bar H1 = 1-3 giờ), không phải xu hướng dài.**

**Ý nghĩa chiến lược:** Khác hẳn GoldFadeBreakout (fade breakout volume THẤP, chờ đảo chiều trong 5 bar) — đây là hướng MOMENTUM (theo breakout volume CAO, chỉ kỳ vọng chạy tiếp 1-3 bar rồi chốt, không giữ lâu). Cần kiểm tra thêm trước khi tin: (a) độ lớn 0.138 ATR ở N=1 có đủ vượt chi phí spread/slippage thật không (ATR trung bình H1 gold hiện ~$15-25, 0.138×ATR ≈ $2-3.5 — spread demo quan sát được có lúc hàng chục point, cần so sánh đơn vị cẩn thận trước khi kết luận có lãi ròng); (b) permutation test trên chuỗi lệnh nếu code thành EA thật; (c) walk-forward qua nhiều giai đoạn (mới test 1 lần trên toàn mẫu 2017-2026, CHƯA chia walk-forward); (d) test lại trên M1/M5 (tần suất cao hơn, phù hợp mục tiêu Phase 3b hơn H1).

**Liên quan:** `analysis/test_group_h_continuation_placebo.py`, `results_group_h_placebo.txt`, G2 (Confirmed, nền tảng), working_rules.md rule 5

### H2 — Lặp lại H1 trên M1/M5 (đúng phương pháp, đúng placebo)

**Giới hạn dữ liệu đã biết (nhắc lại từ phase3b_step1_results.md):** M1 chỉ ~3.4 tháng (2026-03-20→2026-07-02, 1 giai đoạn biến động), M5 ~16.9 tháng (2025-02-03→2026-07-02, 1 khoảng liên tục) — cả hai đều KHÔNG đạt ngưỡng ≥2 giai đoạn hội tụ của dự án. Kết quả dưới đây là SƠ BỘ, không thay thế cho việc kiểm định trên dữ liệu đa giai đoạn khi có.

**Kết quả M5 (n=16.687 swing break volume cao vs n=8.163 mức ngẫu nhiên volume cao):**

| N (bar sau break) | MFE/ATR thật | MFE/ATR placebo | Chênh lệch | p (Mann-Whitney) |
|---|---|---|---|---|
| 1 | 0.709 | 0.587 | +0.122 | 1.4e-25 |
| 3 | 1.161 | 1.059 | +0.102 | 1.4e-05 |
| 5 | 1.457 | 1.412 | +0.045 | 0.010 (biên) |
| 10 | 1.991 | 2.042 | -0.052 | 0.298 (KHÔNG) |
| 20 | 2.732 | 2.858 | -0.127 | 0.998 (KHÔNG, đảo chiều hướng) |

**Kết quả M1 (n=16.780 swing break volume cao vs n=9.101 mức ngẫu nhiên volume cao):**

| N (bar sau break) | MFE/ATR thật | MFE/ATR placebo | Chênh lệch | p (Mann-Whitney) |
|---|---|---|---|---|
| 1 | 0.642 | 0.582 | +0.060 | 3.6e-11 |
| 3 | 1.091 | 0.972 | +0.119 | 1.5e-17 |
| 5 | 1.389 | 1.197 | +0.192 | 4.3e-29 |
| 10 | 1.908 | 1.622 | +0.286 | 2.5e-28 |
| 20 | 2.594 | 2.281 | +0.313 | 2.0e-24 |

**Phát hiện thống kê:** hiệu ứng continuation-vượt-placebo CÓ THẬT và có ý nghĩa thống kê ở cả M1 và M5, không chỉ H1 — củng cố đây là 1 cơ chế thật (nhất quán qua 3 khung thời gian), không phải nhiễu ngẫu nhiên của riêng H1. Đáng chú ý: ở M1, hiệu ứng KHÔNG biến mất ở N lớn như H1/M5 mà còn MẠNH HƠN ở N=10-20 — khác biệt về hình dạng theo khung thời gian, chưa rõ nguyên nhân (có thể do M1 chỉ phủ 1 giai đoạn biến động mạnh, cần thận trọng).

**⚠️ TỰ SỬA LỖI (2026-07-03, sau khi có spread thật từ Claude Code):** Bảng "QUYẾT ĐỊNH" gốc bên dưới (đã gạch, giữ lại để minh bạch) dùng sai đơn vị quy đổi point→$ (chia 100 thay vì 1.000) — XAUUSDm có `digits=3`, `point=0.001` đã xác nhận độc lập qua tick data thật (bid-ask 0.24 = 240 point khớp Claude Code báo cáo). Sau khi sửa đúng đơn vị, kết luận "spread ăn hết edge, tệ dần theo tần suất" KHÔNG còn đúng như cũ — xem bảng đã sửa và mục H3 (kiểm định bổ sung quan trọng hơn) bên dưới.

<del>

| Khung | ATR(14) trung bình | Spread trung bình | Edge N=1 (ATR × chênh lệch) | Edge N=1 so với spread |
|---|---|---|---|---|
| H1 | ~$15-25 (ước lượng cũ) | chưa đo trực tiếp cùng đơn vị | ~$2-3.5 | tương đương spread (biên) |
| M5 | 4.75 | 193.4 | 0.122×4.75 ≈ 0.58 | spread gấp ~3.3 lần edge |
| M1 | 2.74 | 278.7 | 0.060×2.74 ≈ 0.16 | spread gấp ~17 lần edge; spread ≈ ATR luôn |

</del>

**Bảng ĐÃ SỬA (point=0.001, spread thật live ≈ $0.24 xác nhận độc lập qua `spread_verification_report.md` + tự tính lại từ tick data):**

| Khung | ATR(14) trung bình | Edge N=1 (MFE, $) | So với spread thật $0.24 |
|---|---|---|---|
| H1 | $6.15 | +0.138 ATR = $0.848 | **edge gấp 3.5x spread** |
| M5 | $4.75 | +0.122 ATR = $0.577 | **edge gấp 2.4x spread** |
| M1 | $2.74 | +0.060 ATR = $0.164 | spread gấp ~1.5x edge (N=1 vẫn thua, nhưng N=3-20 thắng — xem bảng M1 ở trên: N=10 edge=$0.78, N=20 edge=$0.86, đều >3x spread) |

**Nhưng đây CHƯA phải kết luận cuối — xem mục H3 ngay dưới đây, vì MFE đo "điểm thuận lợi nhất trong cửa sổ", không phải lãi thực sự thu được nếu đóng lệnh tại bar N.**

### H3 — Kiểm định quyết định: "Realized exit" (đóng lệnh thật tại bar N) thay vì MFE (điểm tốt nhất trong cửa sổ)

**Vấn đề với MFE:** MFE luôn ≥ 0 theo định nghĩa (điểm thuận lợi nhất đạt được, không quan tâm giá đã quay đầu lại chưa) — nó đo "cơ hội đã xuất hiện", không phải "lãi nếu bạn thực sự giữ lệnh và đóng tại bar N". Một swing break có thể chạy thuận lợi rồi đảo ngược hoàn toàn trước bar N — MFE cao nhưng lãi thực tế khi đóng lệnh có thể âm. Đây là khoảng cách y hệt bài học ở mục 0b (`phase8b_next_steps.md`) về logic exit ảnh hưởng kết quả đo được.

**Test lại:** cùng pipeline `broken_at` + placebo random-price-level (không đổi), nhưng đổi metric: `realized_return = close[break_bar+N] - close[break_bar]` (hướng tương ứng), chuẩn hóa ATR — tức "nếu vào lệnh tại break_bar, đóng cứng tại bar N, lãi/lỗ bao nhiêu".

**Kết quả (Mann-Whitney một phía real > placebo):**

| Khung | N=1 | N=3 | N=5 | N=10 | N=20 |
|---|---|---|---|---|---|
| H1 | -$0.38 (p=1.0, KHÔNG) | -$0.96 (p=1.0) | -$1.65 (p=1.0) | -$1.85 (p=1.0) | -$1.22 (p=1.0) |
| M5 | +$0.06 (p=0.99, KHÔNG) | -$0.02 (p=1.0) | -$0.59 (p=1.0) | -$1.01 (p=1.0) | -$2.26 (p=1.0) |
| M1 | +$0.17 (p=0.014, biên, <spread) | **+$0.46 (p=6.2e-15, >spread 1.9x)** | **+$0.59 (p=9.3e-21, >spread 2.5x)** | **+$0.45 (p=2.6e-5, >spread 1.9x)** | **+$0.60 (p=3.5e-8, >spread 2.5x)** |

**Phát hiện quan trọng — đảo ngược hoàn toàn kết luận MFE ở H1/M5:** khi đóng lệnh thật tại bar N (không phải bắt đúng đỉnh MFE), **swing thật (REAL) trên H1 và M5 chạy KÉM HƠN mức ngẫu nhiên (PLACEBO)** — chênh lệch âm, không có ý nghĩa theo hướng kỳ vọng (p=1.0, tức real hoàn toàn không vượt placebo). Domain "MFE cao hơn" ở H1/M5 hóa ra chỉ là cơ hội thoáng qua rồi đảo lại — không capturable bằng cách giữ cứng đến bar N.

**M1 thì khác hẳn:** cả real lẫn placebo đều có xu hướng đảo chiều (giá trị âm ở return placebo tại N=10/20 lớn hơn về độ lớn), nhưng **placebo đảo chiều MẠNH HƠN NHIỀU so với real** — tức mức giá ngẫu nhiên "bị phá + volume cao" có xu hướng mean-revert rất mạnh (như domain bid-ask bounce/volatility clustering đã biết ở mục 1), còn swing THẬT thì ít mean-revert hơn hẳn — chênh lệch này (không phải bản thân real dương) mới là nguồn edge, có ý nghĩa thống kê rõ ràng (p<0.05) từ N=3 đến N=20, và **vượt chi phí spread thật (~$0.24) 1.9-2.5 lần**.

**Trạng thái ban đầu (trước khi kiểm tra thêm mục H4): Proposed — đáng chú ý nhất trong toàn bộ Phase 3b tới nay.** H1/M5 bị loại hẳn cho hướng continuation (đã kiểm bằng cả 2 metric, không capturable). M1 với exit N=3 đến N=20 bar (3-20 phút) có tín hiệu thật, vượt chi phí — nhưng xem H4 ngay dưới, phát hiện thêm làm lung lay chính kết quả M1 này.

**Liên quan:** `analysis/test_group_h_realized_exit.py`, `results_group_h_realized_exit.txt`, `spread_verification_report.md`, `phase8b_next_steps.md` mục 0b (bài học exit logic tương tự)

**Liên quan (H2):** `analysis/test_group_h_m1m5.py`, `results_group_h_m1m5.txt`, `phase3b_step1_results.md` (giới hạn dữ liệu M1/M5)

### H4 — Kiểm tra tính độc lập mẫu (decluster): TOÀN BỘ Nhóm H (mọi khung, mọi metric) không sống sót khi kiểm tra đúng chuẩn

**Vấn đề phát hiện (tự kiểm tra thêm, không đợi ai chỉ ra):** Trước khi tin kết quả M1 ở H3, kiểm tra khoảng cách giữa các sự kiện swing-break liên tiếp — phát hiện **median gap chỉ = 1 bar** ở CẢ 3 khung (H1/M5/M1), trong khi cửa sổ đo (N) lên tới 20 bar. Điều này có nghĩa **>90% cặp sự kiện liên tiếp có cửa sổ đo CHỒNG LẤN nhau** — vi phạm giả định mẫu độc lập của Mann-Whitney/Welch t-test, khiến p-value bị **thổi phồng giả tạo** (n danh nghĩa 16.780 nhưng n độc lập thực tế chỉ ~2.869 ở N=20).

**Đã làm lại với "decluster"** (chỉ giữ sự kiện cách sự kiện được giữ gần nhất ≥ N bar) cho cả 2 metric (MFE và realized-exit), cả 3 khung, đúng N đã từng có ý nghĩa:

| Khung | N | MFE (đã decluster) | Realized-exit (đã decluster) |
|---|---|---|---|
| H1 | 1 | edge=$0.658, p=0.0000 (còn ý nghĩa) | edge=-$0.10, p=0.958 (KHÔNG) |
| H1 | 3 | edge=$0.747, p=0.0001 (còn ý nghĩa) | edge=+$0.12, p=0.709 (KHÔNG) |
| M5 | 1 | edge=$0.473, p=0.0000 (còn ý nghĩa) | edge=+$0.01, p=0.987 (KHÔNG) |
| M5 | 3 | edge=$0.502, p=0.0015 (còn ý nghĩa) | edge=-$0.04, p=0.986 (KHÔNG) |
| M1 | 3 | edge=$0.153, p=0.165 (KHÔNG) | edge=-$0.03, p=0.980 (KHÔNG) |
| M1 | 5 | edge=$0.192, p=0.101 (KHÔNG) | edge=-$0.01, p=0.961 (KHÔNG) |
| M1 | 10 | edge=$0.161, p=0.628 (KHÔNG) | edge=-$0.20, p=0.986 (KHÔNG) |
| M1 | 20 | edge=$0.531, p=0.086 (biên, KHÔNG đạt 0.05) | edge=+$0.10, p=0.624 (KHÔNG) |

**Kết luận dứt điểm:** Metric **realized-exit** (metric kinh tế đúng — lãi thực khi đóng lệnh, không phải best-case) **KHÔNG còn ý nghĩa thống kê ở BẤT KỲ khung/N nào** sau khi decluster — kể cả M1 (nơi trước decluster có vẻ sống sót ở H3). Metric MFE vẫn còn ý nghĩa ở H1/M5 N=1,3 ngay cả sau decluster — nhưng đã biết từ H3 rằng MFE không capturable (không có cách chốt lời đúng đỉnh MFE một cách hệ thống). **Không còn ứng viên nào của Nhóm H sống sót qua cả 2 lớp kiểm định (thống kê độc lập + kinh tế thực).**

**Trạng thái cuối: Rejected (toàn bộ Nhóm H, mọi khung, mọi N).** Đây là kết luận thay thế cho H1/H2/H3 — không xóa các mục trên (giữ lại để minh bạch quá trình), nhưng H4 là kết luận có hiệu lực cuối cùng.

**Bài học phương pháp quan trọng hơn cả bản thân Nhóm H:** phát hiện overlap median-gap=1-bar này áp dụng cho TOÀN BỘ pipeline `broken_at`/fractal đã dùng từ G1 — bất kỳ test nào trước đây dùng Mann-Whitney/chi-square trực tiếp trên các "sự kiện swing-break" mà KHÔNG decluster đều có nguy cơ bị thổi phồng p-value tương tự. Đã ghi thành `rule_corrections.md` entry riêng để rà lại G1/G2 (đã Confirmed trước đó) xem có bị ảnh hưởng không.

**Liên quan:** `analysis/test_group_h_declustered_all.py`, `results_group_h_declustered_all.txt`, `analysis/test_group_h_m1_declustered.py`, `rule_corrections.md` (entry decluster mới)

---

## Nhóm I (2026-07-03) — Domain HOÀN TOÀN KHÁC: tin tức vĩ mô theo lịch (event-time, không phải price-action)

**Bối cảnh:** Sau khi Nhóm H (mọi biến thể price-action/swing-break) bị Rejected, theo yêu cầu "tìm domain hoàn toàn khác" — chuyển sang trigger dựa trên THỜI ĐIỂM LÊN LỊCH TRƯỚC (NFP/CPI/FOMC), không phụ thuộc hình dạng giá trước đó. Nguồn: `phase3b_domain_map.md` mục 6 (đầy đủ trích dẫn học thuật). Dữ liệu lịch tin tức đã có sẵn từ Phase 6/7 (`data/nfp_release_dates.csv`, `cpi_release_dates.csv`, `fomc_dates.csv`) — đã verify độc lập 5 ngày NFP gần nhất (2026-02-11 đến 2026-06-05) khớp CHÍNH XÁC 100% với lịch chính thức BLS (bls.gov/schedule/news_release/empsit.htm).

### I1 — Momentum ban đầu (K bar) có tiếp diễn (N bar) sau tin tức không?

**Kết quả:** KHÔNG có ý nghĩa thống kê ở H1 (n=312, mọi K/N, p=0.28-0.76) lẫn M5 (n=44, p=0.08-0.94, 1 điểm biên K=3/N=12 p=0.081 không đạt 0.05). **Rejected.**

### I2 — Biến động (range, không cần hướng) có mở rộng rõ rệt quanh giờ tin tức so với thời điểm ngẫu nhiên?

**Kết quả (range chuẩn hóa ATR, K bar đầu sau giờ tin, so PLACEBO ngẫu nhiên, Mann-Whitney 1 phía):**

| Khung | K | Range/ATR REAL | Range/ATR PLACEBO | Bội số | p |
|---|---|---|---|---|---|
| H1 | 1 | 3.95 | 1.52 | 2.61x | 1.3e-127 |
| H1 | 2 | 4.49 | 1.88 | 2.39x | 1.0e-118 |
| H1 | 3 | 4.80 | 2.22 | 2.16x | 5.7e-106 |
| M5 | 1 | 4.50 | 1.45 | 3.10x | 3.7e-26 |
| M5 | 3 | 4.97 | 2.11 | 2.35x | 1.0e-23 |
| M5 | 6 | 5.60 | 2.88 | 1.94x | 1.1e-19 |
| M5 | 12 | 7.17 | 4.07 | 1.76x | 3.9e-15 |

**Confirmed — hiệu ứng cực mạnh, nhất quán H1 (n=312, từ 2017) và M5 (n=44, từ 2025), khớp đúng dự đoán học thuật (info shock → volatility spike).** Đây là phát hiện có ý nghĩa thống kê MẠNH NHẤT trong toàn bộ dự án tính đến nay (p<1e-100 ở H1) — nhưng bản thân KHÔNG trực tiếp tradeable (không cho biết hướng, chỉ biết "sẽ biến động mạnh").

### I3 — Chiến lược cụ thể khai thác I2: "Straddle breakout" quanh giờ tin (đặt lệnh chờ 2 phía trước giờ công bố)

**⚠️ CẬP NHẬT [2026-07-04] — REJECTED, xem `decision_log.md` [2026-07-04] "TÌM RA NGUYÊN NHÂN CHÍNH" + "Thử bộ lọc rel_range... REJECTED":** edge $8-9/lệnh dưới đây được đo bằng phương pháp bar-level VÔ TÌNH loại bỏ ~43% sự kiện thật ("cả 2 mức cùng chạm trong 1 bar" — event đảo chiều nhanh) — khi backtest EA thật (bracket order thật, không lọc trước) vào lệnh cho CẢ nhóm bị loại này, nhóm đó lỗ nặng (-$4,49/lệnh, đã verify bằng cả Model=0 lẫn tick thật), kéo tổng edge về mức KHÔNG có ý nghĩa thống kê (p=0,174). Đã thử bộ lọc ex-ante (range bar trước/ATR) — dự báo đúng nhóm rủi ro nhưng KHÔNG cứu được ý nghĩa thống kê ở bất kỳ ngưỡng nào. **Kết luận cuối: chiến lược bracket-order dạng này REJECTED, không triển khai demo/live.** I2 (biến động mở rộng, cơ chế gốc) vẫn Confirmed, có thể dùng cho thiết kế entry khác trong tương lai. Số liệu dưới đây giữ nguyên để tham khảo lịch sử.

**Luật:** tham chiếu = high/low của bar ngay TRƯỚC giờ tin. Trong K bar sau giờ tin, bên nào bị phá TRƯỚC thì vào lệnh theo hướng đó tại đúng mức bị phá (giả định lệnh chờ buy-stop/sell-stop đặt sẵn). Đóng lệnh cứng sau N bar (dùng REALIZED EXIT, không dùng MFE — đúng bài học từ Nhóm H/H3). Áp dụng đúng placebo (cùng luật tại thời điểm ngẫu nhiên).

**Kết quả (đã trừ spread thật $0.24, KHÔNG bao gồm slippage khác):**

| Khung | K,N tiêu biểu | n lệnh REAL | PnL ròng TB | Win rate ròng | So PLACEBO | p |
|---|---|---|---|---|---|---|
| H1 | K=1,N=1 | 135 | +$8.51 | 74.1% | PLACEBO chỉ +$0.45, 48.2% | <0.0001 |
| H1 | K=2,N=10 | 137 | +$9.63 | 67.9% | PLACEBO +$0.55, 49.5% | <0.0001 |
| M5 | K=1,N=24 | 26 | +$24.33 | 76.9% | PLACEBO +$1.12, 51.1% | <0.0001 |

**Kiểm tra độ nhạy chi phí (spread + slippage giả định thêm, H1):** edge còn dương đến khi tổng chi phí ~$8-10 (gấp ~1.3-1.6 lần ATR trung bình $6.15) — tại chi phí $8.24, PnL ròng gần hòa vốn (~$0.5-1.6, win rate rơi xuống ~40-45%). Vượt $12 chi phí thì edge âm hẳn.

**⚠️ 3 CẢNH BÁO QUAN TRỌNG trước khi tin — CHƯA Confirm:**

1. **Backtest giả định fill CHÍNH XÁC tại mức lệnh chờ (buy-stop/sell-stop), KHÔNG có slippage.** Đây chính là rủi ro mà `roadmap.md` Phase 3b mục 2 đã cảnh báo từ đầu ("slippage thật trên gold lúc biến động cao") — và giờ nó áp dụng trực tiếp, nghiêm trọng nhất đúng lúc chiến lược này cần vào lệnh (ngay lúc tin ra, thanh khoản thường xấu nhất). EA GoldFadeBreakout gốc (Phase 6) từng CHỦ ĐỘNG tránh giao dịch quanh giờ tin (news blackout filter) vì đúng lý do này — hướng Nhóm I đi ngược lại quyết định thiết kế cũ, cần dữ liệu slippage thật trước khi tin.
2. **Phân bố lệch phải/đuôi dày:** median PnL ($4-7) nhỏ hơn nhiều mean ($8.75-9.87) ở H1 — lợi nhuận đến từ một số ít sự kiện biến động cực lớn (max quan sát $119-235/lệnh), không phải edge đều đặn. Rủi ro: chuỗi dài hòa/lỗ nhỏ (chi phí spread) xen giữa các sự kiện lớn hiếm — cần vốn/tâm lý chịu được chuỗi đó, đặc biệt với $200 vốn thật.
3. **M5 mẫu nhỏ (n=26 lệnh, 17 tháng)** — hướng đúng nhưng chưa đủ mẫu để tin chắc, cần thêm dữ liệu multi-regime.

**Trạng thái: Proposed (thống kê rất mạnh, nhưng CHƯA Confirm vì rủi ro thực thi #1 chưa kiểm chứng).** Việc tiếp theo trước khi tin: xác minh slippage/execution THẬT quanh giờ NFP/CPI/FOMC qua Claude Code (có thể dùng tick data đã có + đối chiếu quote gaps quanh các mốc tin gần đây, hoặc hỏi trực tiếp broker) — tương tự cách đã verify spread thật ở bước trước.

**⚠️ CẬP NHẬT CUỐI [2026-07-05] — REJECT DỨT ĐIỂM, ĐÓNG HẲN HƯỚNG BRACKET-ORDER CHO DOMAIN I2:** Sau khi I3 gốc thất bại (p=0,174, xem cảnh báo đầu mục), đã thử thêm buffer-entry (đặt lệnh cách xa range theo bội số ATR — 0,25 và 0,5) như "lần thử cuối" đã tự đặt ra. Kết quả (`phase6_news_straddle_buffer_entry_report.md`, Model=0 toàn bộ 9,5 năm): buffer=0,25 cho p=0,150 (n=713), buffer=0,5 cho p=0,131 (n=650) — **cả 2 đều KHÔNG đạt ý nghĩa thống kê**, dù xu hướng đúng hướng (buffer càng lớn, p càng giảm dần: 0,174→0,150→0,131). Đúng ràng buộc đã tự đặt trước, **dừng lại hẳn — không thử thêm biến thể entry nào khác trên domain tin tức (Nhóm I) nữa.** I2 (biến động mở rộng quanh tin) vẫn Confirmed vững ở tầng cơ chế; toàn bộ I1/I3/I3+buffer/I9(fade-whipsaw) — 4 pattern khai thác khác nhau — đều Rejected.

### I4 — Cowork verify độc lập báo cáo slippage của Claude Code (`slippage_verification_report.md`)

**Đã verify:** Tự tính lại trực tiếp trên `data/xauusd_ticks_nfp_2026
### I5 — Thêm stop-loss (bắt buộc trước khi tính position sizing $200) — edge giữ được, đuôi rủi ro giảm mạnh

**Vấn đề:** I3 gốc KHÔNG có stop-loss — lệnh tệ nhất quan sát được (K=2,N=10, H1) là **-$97.93** (0,01 lot) — rủi ro không giới hạn, không chấp nhận được với vốn $200.

**Test lại với SL = X × ATR(14) tại bar sự kiện (không nhìn trước), kiểm tra chạm SL trong từng bar trước khi đóng cứng tại bar N như cũ:**

| K,N | SL | PnL ròng TB | Win rate | Min (đuôi xấu nhất) | p1 |
|---|---|---|---|---|---|
| K=1,N=1 | Không SL | $8.51 | 74.1% | -$33.95 | -$28.81 |
| K=1,N=1 | 2.0× ATR ($12.30) | $8.31 | 73.3% | -$33.95 | -$25.85 |
| K=2,N=10 | Không SL | $9.63 | 67.9% | **-$97.93** | -$39.78 |
| K=2,N=10 | 2.0× ATR ($12.30) | $9.41 | 62.0% | **-$38.94** | -$34.06 |
| K=2,N=10 | 3.0× ATR ($18.44) | $9.36 | 66.4% | -$58.29 | -$45.64 |

**Kết luận: SL=2.0× ATR (~$12.30 ở 0,01 lot) giữ gần như nguyên vẹn edge (giảm ~2%, từ $9.63 xuống $9.41) trong khi cắt đuôi rủi ro tệ nhất hơn 60% (từ -$97.93 xuống -$38.94).** Đánh đổi này rất tốt — đề xuất dùng SL=2.0× ATR làm cấu hình chính thức cho K=2,N=10 khi thiết kế EA sau này (nếu I3 được Confirm).

**Ý nghĩa cho vốn $200:** với SL ~$12.30/lệnh ở 0,01 lot (lot tối thiểu phổ biến), 1 lệnh thua tối đa ≈ 6,15% vốn — vẫn khá cao cho 1 lệnh đơn, cần cân nhắc thêm khi thiết kế risk% thực tế (có thể cần account cent/fractional lot nếu muốn risk% thấp hơn nữa).

**Trạng thái: Proposed.** Cùng chờ dữ liệu fill thật (07-14) như I3, nhưng giờ có thêm cấu hình rủi ro rõ ràng (SL=2×ATR) sẵn sàng để hand off Claude Code nếu I3 được Confirm.

**Liên quan:** analysis/test_news_straddle_with_sl.py, results_news_straddle_with_sl.txt

### I6 — Mở rộng domain sang Jobless Claims/PPI/Retail Sales — I2 (biến động) generalize tốt, I3 (straddle) yếu hơn hẳn ngoài NFP/CPI/FOMC

**Dữ liệu:** Claude Code lấy qua ALFRED (cùng phương pháp NFP/CPI) — Jobless Claims 493 ngày (2017-2026, hàng tuần, 95,7% Thứ Năm — đã tự verify khớp), PPI 120 ngày, Retail Sales 120 ngày (cả 2 không có ngày cố định — đã tự verify khớp). Không lấy được ISM PMI (chặn SSO/JS pagination) — ưu tiên thấp, chưa cần ngay.

**I2 (biến động mở rộng) — GENERALIZE RẤT TỐT sang cả 3 loại tin mới, nhất quán với NFP/CPI/FOMC:**

| Loại tin | K=1 bội số | p |
|---|---|---|
| Jobless Claims | 1.98x | 1.5e-147 |
| PPI | 1.91x | 9.7e-41 |
| Retail Sales | 1.99x | 5.5e-46 |

**I3+SL (straddle, SL=2×ATR) — YẾU HƠN HẲN so với NFP/CPI/FOMC ($8-9/lệnh), một số cấu hình KHÔNG còn ý nghĩa:**

| Loại tin | K=1,N=1 | K=2,N=10 |
|---|---|---|
| Jobless Claims | +$2.60, win 63,4%, p=1.9e-8 (còn ý nghĩa, nhỏ hơn) | +$1.93, win 51,1%, p=0.0088 (yếu, biên) |
| PPI | +$4.70, win 68,1%, p=3.7e-7 (còn ý nghĩa) | +$9.29 TB nhưng median chỉ $0.49, win 53,4%, **p=0.055 (KHÔNG đạt 0.05)** |
| Retail Sales | +$1.30, win 59,2%, p=0.017 (yếu, biên) | +$0.62 TB, median **ÂM** -$0.59, win 48,6%, **p=0.368 (KHÔNG có ý nghĩa)** |

**Diễn giải:** Cơ chế biến động (I2) là phổ quát cho MỌI tin vĩ mô định kỳ — đúng như literature dự đoán (info shock → volatility). Nhưng khả năng dự đoán HƯỚNG bền vững (I3, cốt lõi của straddle) có vẻ ĐẶC THÙ cho 3 tin "hạng nhất" (NFP/CPI/FOMC — được thị trường theo dõi/định giá trước kỹ nhất) — PPI/Retail Sales là tin "hạng hai", biến động thật nhưng phản ứng nhiễu hơn, ít bền hướng hơn.

**Đề xuất:** Thêm Jobless Claims (K=1,N=1) vào tập giao dịch chính — tần suất TĂNG MẠNH (hàng tuần, 493 sự kiện so với 313 của NFP/CPI/FOMC gộp lại — gần gấp đôi tổng số cơ hội/năm), edge nhỏ hơn nhưng vẫn vững (p=1.9e-8). PPI/Retail Sales: CHƯA đủ căn cứ để thêm vào, đặc biệt cấu hình N=10 — giữ Proposed, không Confirm, có thể bỏ qua nếu muốn đơn giản hóa EA.

**Trạng thái: Proposed.** Cùng chờ dữ liệu fill thật (07-14) như I3/I5 gốc trước khi Confirm bất kỳ phần nào.

**Liên quan:** phase3b_macro_calendar_report.md, analysis/test_news_extended_events.py, data/jobless_claims_release_dates.csv, data/ppi_release_dates.csv, data/retail_sales_release_dates.csv

### I7 — Mô phỏng lợi nhuận/tháng thực tế cho vốn $200 (gộp NFP/CPI/FOMC K=2,N=10 + Jobless Claims K=1,N=1, SL=2×ATR, lot cố định 0,01)

**⚠️ CẬP NHẬT [2026-07-04] — kết quả +9,36%/tháng dưới đây KHÔNG còn đáng tin ở dạng chưa lọc, xem cảnh báo ở I3 + `decision_log.md` [2026-07-04].** Backtest EA thật (không lọc) cho kết quả gần hòa vốn trên toàn bộ 9,5 năm.

**Đây là bài kiểm tra thực dụng nhất: liệu Nhóm I (nếu qua được xác minh slippage 14/7) có khả năng chạm mục tiêu tham chiếu 8-15%/tháng (`research_target_feasibility.md`) hay không — lần ĐẦU TIÊN trong toàn dự án có 1 hướng cho kết quả khả quan ở bài test này** (GoldFadeBreakout thất bại hoàn toàn ở bước tương tự, xem `decision_log.md` 2026-07-02).

**Phương pháp:** Dùng đúng cấu hình đã test (NFP/CPI/FOMC: K=2,N=10; Jobless Claims: K=1,N=1; SL=2×ATR cho tất cả), lot cố định 0,01 (không compound), gộp toàn bộ 440 lệnh thật từ H1 2017-2026 (dữ liệu ≥2017-02-27, đa giai đoạn — ĐẠT ngưỡng ≥2 regime của dự án, khác hẳn giới hạn dữ liệu đơn-giai-đoạn của M1/M5 trước đây), nhóm theo tháng lịch thật.

**Kết quả (111 tháng có dữ liệu, 2017-2026):**

| Chỉ số | Giá trị |
|---|---|
| PnL/tháng trung bình | +$18.71 (**+9.36% vốn $200**) |
| PnL/tháng median | +$11.92 (+5.96%) |
| Tỷ lệ tháng âm | 25,2% |
| 5th percentile tháng | -$16.36 (-8,18%) |
| 95th percentile tháng | +$67.90 (+33,95%) |
| Max drawdown lịch sử (đúng trình tự, không resample) | **-7,73%** (tháng 2020-11) |
| Số tháng âm liên tiếp tối đa | 4 tháng |
| Monte Carlo (10.000 lần resample theo tháng): xác suất đạt ≥8%/tháng | 43,4% |
| Monte Carlo: xác suất đạt ≥15%/tháng | 21,8% |

**Đọc kết quả:** Trung bình +9,36%/tháng nằm GỌN trong khoảng tham chiếu 8-15%/tháng — khác hẳn kết luận trước đây rằng mục tiêu 100%/tháng là bất khả thi toán học (`decision_log.md` "Mục tiêu +100%/tháng — mâu thuẫn toán học", 2026-07-02) — ở đây không cần risk% cực đoan, chỉ cần lot cố định tối thiểu (0,01) đã cho kết quả trong tầm mục tiêu thực tế. Max drawdown -7,73% và tối đa 4 tháng âm liên tiếp là mức RỦI RO CHẤP NHẬN ĐƯỢC cho $200 (so với GoldFadeBreakout từng cho drawdown 25-75% ở cùng bài test).

**⚠️ CẢNH BÁO — vẫn chỉ là backtest, 3 giới hạn quan trọng trước khi tin:**
1. **Phụ thuộc hoàn toàn vào xác minh slippage 14/7** — chi phí ở đây mới chỉ trừ spread ($0.24), CHƯA có slippage thật. Cấu hình Jobless Claims (chiếm 303/440 lệnh, tức phần lớn SỐ LƯỢNG lệnh) có edge mỏng nhất ($2.60/lệnh) — dễ bị xóa sạch bởi slippage hơn nhiều so với NFP/CPI/FOMC (edge lớn hơn 3-7 lần).
2. **Lot cố định 0,01, không compound** — mô phỏng đơn giản, chưa tính đến việc tăng/giảm lot theo vốn thực tế thay đổi qua thời gian.
3. **Chưa permutation test chính thức trên chuỗi lệnh** (chỉ mới Mann-Whitney so với placebo độc lập) — nên làm trước khi Confirm hẳn.

**Trạng thái: Proposed — kết quả rất đáng khích lệ nhưng CHƯA Confirm**, cùng chờ mốc 14/7 như I3/I5/I6.

**Liên quan:** hypotheses_to_test.md (I3, I5, I6), research_target_feasibility.md, decision_log.md (2026-07-02, mục tiêu 100%/tháng)

### I8 — Permutation test chính thức + kiểm tra bất đối xứng Long/Short (440 lệnh gộp)

**⚠️ CẬP NHẬT [2026-07-04] — HẠ TRẠNG THÁI TỪ CONFIRMED, xem `decision_log.md` [2026-07-04] "TÌM RA NGUYÊN NHÂN CHÍNH".** p=0,00000 dưới đây đo trên 440 lệnh bar-level, vốn vô tình loại bỏ ~43% sự kiện thật (nhóm "đảo chiều nhanh", lỗ nặng khi vào lệnh thật). Backtest EA thật đầy đủ (694 lệnh, không lọc) cho **p=0,174 — KHÔNG có ý nghĩa thống kê.** Không còn Confirmed.

**1) Permutation test (sign-flip, đúng phương pháp chuẩn dự án `analysis/permutation_test.py`, 20.000 lần):** giữ nguyên |PnL| từng lệnh, ngẫu nhiên đổi dấu +/-, so tổng ngẫu nhiên với tổng thật. Tổng PnL ròng THẬT = **$2.076,83** (440 lệnh). Tổng ngẫu nhiên trung bình ≈ $0 (std $389). **p=0,00000 (0/20.000 lần ngẫu nhiên đạt được tổng bằng thật)** — bác bỏ hoàn toàn giả thuyết "lợi nhuận do may mắn ngẫu nhiên", cùng chuẩn nghiêm ngặt đã áp dụng cho Đoạn 1 GoldFadeBreakout trước đây.

**2) Bất đối xứng Long/Short (đúng checklist đã dùng cho GoldFadeBreakout Đoạn 1):** LONG (breakout lên, n=230): PnL ròng TB=$5,04, win rate 65,7%. SHORT (breakout xuống, n=210): PnL ròng TB=$4,37, win rate 60,0%. Mann-Whitney Long vs Short: **p=0,512, KHÔNG có khác biệt có ý nghĩa** — edge KHÔNG phải chỉ là proxy cho "vàng tăng giá trong giai đoạn backtest", hoạt động cân bằng cả 2 hướng. (Breakdown theo từng loại tin có dao động lớn hơn do n nhỏ từng ô — ví dụ NFP Long chỉ 41,2% win rate n=17 — nhưng đây là nhiễu mẫu nhỏ, không đủ để kết luận riêng, bức tranh tổng hợp mới đáng tin.)

**Trạng thái: Proposed → 2 kiểm tra bổ sung này CỦNG CỐ đáng kể độ tin cậy**, không phát hiện vấn đề nào. Cùng chờ mốc 14/7 để Confirm cuối cùng.

**Liên quan:** hypotheses_to_test.md (I3, I5, I6, I7)

### I9 — "Fade whipsaw" (Track A2, 2026-07-05): trong subgroup được `rel_range` dự báo whipsaw, vào lệnh NGƯỢC hướng phá thay vì THEO hướng phá — REJECTED ở bước free-look sơ bộ

**Bối cảnh:** I3 (bracket-order theo hướng phá) đã Reject dứt điểm ngay trong đúng subgroup "rel_range hẹp/dự báo whipsaw" (`decision_log.md` [2026-07-04]). Ý tưởng free-look (không tốn Claude Code, xem `plan_2026-07-05_next_steps.md` mục A2): nếu 1 sự kiện thực sự sắp "cả 2 mức cùng chạm", bên phá trước nhiều khả năng là overreaction sắp đảo ngược (De Bondt-Thaler) — thử FADE (vào ngược hướng phá) thay vì bet theo hướng phá.

**Dữ liệu & phương pháp:** `data/xauusd_m5.csv` (2025-02-03 → 2026-07-02, ~17 tháng, 1 giai đoạn — KHÔNG đạt ngưỡng ≥2 giai đoạn của dự án, chỉ dùng để quyết định có đáng đầu tư thêm hay không). Sự kiện: NFP+CPI+FOMC+Jobless Claims (107 sự kiện trong khung M5, gap median 1048 bar — không lo overlap). K=3 bar M5 xác nhận hướng phá, N=24 bar M5 giữ lệnh, SL=2×ATR (đúng cấu hình I5), trừ spread $0.24, permutation test (sign-flip 20.000 lần, đúng chuẩn dự án). Script: `analysis/test_fade_whipsaw_m5.py`.

**Kết quả (subgroup rel_range hẹp nhất 20/30/40%, n=14/20/27 sự kiện):** FADE cho PnL ròng TB **ÂM ở cả 3 ngưỡng** (-$7.9, -$7.9, -$8.3/lệnh), win rate rất thấp (14-29%), permutation p (>0) = 0.97-1.00 — **hoàn toàn không có bằng chứng ủng hộ, tệ hơn cả placebo** (placebo fade tại bar ngẫu nhiên chỉ -$0.6 đến -$1.5/lệnh). **Ý TƯỞNG FADE-WHIPSAW REJECTED** — dữ liệu không ủng hộ, không đáng gửi Claude Code verify đầy đủ.

**Phát hiện phụ đáng chú ý nhưng KHÔNG đủ căn cứ để theo đuổi:** trong đúng subgroup này, BRACKET (theo hướng phá — chính là cấu hình I3 đã Reject trên toàn bộ H1/tick data) lại cho kết quả DƯƠNG khá mạnh trên M5 (+$16-20/lệnh, win 63-65%, permutation p=0.002-0.028). Đây là kết quả **trái ngược trực tiếp** với I3 đã Reject — nhưng n cực nhỏ (14-27 sự kiện), 1 giai đoạn duy nhất, rất dễ là nhiễu mẫu nhỏ chứ không phải đảo ngược thật của 1 kết luận đã kiểm chứng kỹ trên nhiều năm dữ liệu + tick thật. **Không theo đuổi thêm** (tránh HARKing/data snooping trên n nhỏ) trừ khi xuất hiện thêm bằng chứng độc lập.

**Trạng thái: Rejected (free-look sơ bộ, đủ căn cứ để KHÔNG đầu tư thêm — không cần Claude Code verify).**

**Liên quan:** plan_2026-07-05_next_steps.md (mục A2), decision_log.md [2026-07-04] (I3 Reject gốc, rel_range filter), analysis/test_fade_whipsaw_m5.py

---

## Nhóm J (2026-07-05) — Domain THẬT SỰ MỚI: London Gold Fix (LBMA AM/PM auction)

**Bối cảnh:** Sau khi bị nhắc nhở rằng Track A1 (đóng nợ G1) và A2 (fade-whipsaw) chỉ là dọn dẹp/biến thể của domain I2 cũ chứ không phải hướng mới, dùng lại đúng 3 lăng kính của skill `market-truth` (lần này là lăng kính "thị trường như hệ thống" — Meadows leverage point về cấu trúc luồng lệnh/quy tắc hệ thống, KHÔNG phải hành vi con người hay tin vĩ mô đã khai thác hết) để tìm domain mới. Ứng viên: **London Gold Fix** — phiên đấu giá LBMA AM (10:30) và PM (15:00) giờ London, diễn ra MỖI ngày làm việc — cơ chế hoàn toàn khác I2 (tin vĩ mô, lịch không cố định, ~40 sự kiện/năm) và A1 (session overlap, khung giờ rộng không có 1 thời điểm cụ thể).

**Căn cứ học thuật (đã web-search verify trước khi test, không tự bịa):** "High pre-fix volatility, partial retracements thereafter, an accelerating price trend as the fix approaches" và "high pre-fix volatility and post-fix trend reversals" — ScienceDirect ("Did the reform fix the London fix problem?"), Cambridge Financial History Review, LBMA Alchemist ("Has There Been a Decade of London PM Gold Fixing Manipulation?"). Cơ chế: đấu giá tập trung luồng lệnh tại 1 thời điểm cố định (khác hẳn tin vĩ mô ngẫu nhiên về thời điểm chính xác trong ngày).

**Phương pháp:** `analysis/test_group_j1_london_fix.py`, H1 2017-02-27→2026-07 (đa giai đoạn thật, không phải M5 đơn-giai-đoạn), bar fix xác định qua `zoneinfo("Europe/London")` (tự xử lý BST/GMT), ATR(14), SL=2×ATR, trừ spread $0.24, permutation test (sign-flip 20.000 lần) + placebo (bar ngẫu nhiên), đúng chuẩn dự án.

**Test 1 — biến động mở rộng quanh giờ fix (method I2):** **Confirmed rất mạnh, cả AM lẫn PM.** PM fix: bội số 1.44x (K=1, p=1.5e-230), 1.30x (K=2, p=4.6e-143), 1.21x (K=3, p=4.5e-94). AM fix: 1.04-1.34x (p=1.5e-16 đến 1.3e-121). Khớp đúng literature — đây là 1 domain volatility-expansion mới, độc lập với I2 (tin tức) và C1/C2 (volatility clustering chung).

**Test 2 — "chạy vào fix rồi đảo chiều sau fix" (tuyên bố cụ thể của literature):** **KHÔNG được ủng hộ rõ ràng.** AM: Spearman rho=-0.038 (p=0.064, đúng hướng nhưng không đạt 0.05), Pearson r=+0.044 (p=0.032, SAI hướng). PM: cả 2 đều không có ý nghĩa. Tương quan pre-fix/post-fix quá yếu để dùng trực tiếp.

**Test 3 — luật FADE (ngược hướng chạy vào fix):** **Rejected** — PnL ròng âm ở mọi cấu hình K/N cả AM lẫn PM (permutation p=0.53-0.99).

**Test 4 — straddle-breakout (theo hướng phá đầu tiên, đúng methodology I3 cho tin tức) — KẾT QUẢ ĐÁNG CHÚ Ý:** AM fix yếu, không có ý nghĩa (permutation p=0.09-0.43, không thắng placebo). **PM fix cho tín hiệu nhất quán ở cả 4 cấu hình K/N:** PnL ròng TB $+0.77 đến $+1.12/lệnh, permutation p=0.0001-0.0074 (rất mạnh), thắng placebo có ý nghĩa ở 3/4 cấu hình (Mann-Whitney p=0.004-0.038, 1 cấu hình biên p=0.062). n=1762-2038 sự kiện (2017-2026, đa giai đoạn thật).

**⚠️ Kiểm tra rủi ro bias giống hệt đã hạ gục I3 (bar-level "cả 2 mức cùng chạm 1 bar"):** đã đo trực tiếp cho PM fix K=2 — chỉ **8.2%** sự kiện rơi vào nhóm bị bỏ qua vì "cả 2 mức cùng chạm 1 bar" (so với ~43% đã hạ gục I3/NewsStraddleBreakout hoàn toàn) — rủi ro THẤP HƠN NHIỀU so với straddle tin tức, có khả năng do biến động sau fix ít có kiểu "đảo chiều cực nhanh trong đúng 1 giờ" như ngay lúc tin ra. Đây là dấu hiệu tốt nhưng CHƯA đủ để Confirm — cần đúng quy trình đã áp dụng cho I3 trước khi tin: verify bằng tick thật/EA MQL5 thật (không chỉ Python bar-level), và spread/slippage thật quanh 2 giờ fix cụ thể (khác múi giờ execution với tin vĩ mô).

**⚠️ CẬP NHẬT [2026-07-05] — ĐÃ VERIFY BẰNG TICK THẬT/EA THẬT (`phase6_london_fix_backtest_report.md`), REJECT STRADDLE-BREAKOUT DỨT ĐIỂM, GIỮ CONFIRMED CƠ CHẾ:** Claude Code build `LondonFixStraddle.mq5`, backtest Model=0 toàn bộ 2017-2026 cho đúng 4 cấu hình đã pre-register (K=1,N=1 / K=2,N=3 / K=1,N=6 / K=2,N=10). **KHÔNG cấu hình nào đạt ý nghĩa thống kê thật** (p=0,365 / 0,235 / 0,107 / 0,207) — dù bar-level Python của Cowork báo RẤT MẠNH (p=0,0000-0,0074). Verify bằng ghép Orders/Deals thật (giống phương pháp đã dùng cho I3) xác nhận **ĐÚNG CÙNG CƠ CHẾ**: nhóm "cả 2 mức cùng chạm 1 bar" (195/2.440 = 8,0%, khớp chính xác ước tính sơ bộ 8,2% của Cowork) khi MQL5 thật phân giải đúng thứ tự và vẫn vào lệnh, cho PnL **ÂM MẠNH** ($−6,69/lệnh) — bar-level Python bỏ sót đúng nhóm lỗ này nên thổi phồng edge, y hệt bài học từ I3/NewsStraddleBreakout.

**Phát hiện phụ trong lúc verify:** phát hiện 1 bug thật (`trade.PositionClose()` thất bại im lặng ~21:00 UTC hàng ngày, giờ bảo trì MT5) — ảnh hưởng ĐÁNG KỂ tới domain J vì tần suất hàng ngày (khác NewsStraddleBreakout ảnh hưởng rất nhẹ do tần suất thưa hơn nhiều). Đã sửa cả 2 EA, verify lại toàn bộ báo cáo cũ — không kết luận nào bị lật ngược. Xem `rule_corrections.md` [2026-07-05].

**Trạng thái CUỐI: Test 1 (biến động mở rộng quanh giờ fix) — Confirmed vững, giữ nguyên p=1,5e-230.** Test 3 (fade) và Test 4 (straddle-breakout, cả AM lẫn PM) — **Rejected dứt điểm**. Đúng khuôn mẫu domain/pattern/constraint (market-truth): cơ chế hệ thống có thật (đấu giá tập trung luồng lệnh → biến động thật), nhưng CHƯA tìm được cách khai thác nào (fade, straddle) vượt qua kiểm định thật. **KHÔNG đề xuất thử buffer-entry cho London Fix tiếp theo** (dù báo cáo Claude Code có gợi ý) — xem lý do trong `decision_log.md` [2026-07-05] "Tổng hợp buffer-entry + London Fix".

**Liên quan:** plan_2026-07-05_next_steps.md, analysis/test_group_j1_london_fix.py, phase6_london_fix_backtest_report.md, rule_corrections.md [2026-07-05], decision_log.md [2026-07-04] (bài học bar-level bias từ I3)

---

## Nhóm K (2026-07-05) — E3 (volume spike) làm entry sớm, KHÔNG dùng bracket — Rejected (thiếu tín hiệu hướng)

**Ý tưởng:** khác hẳn 5 pattern vừa Rejected (I1/I3/I3+buffer/J-straddle/I9/J-fade — đều là bracket/stop order đua tại đúng bar trigger), dùng E3 (đã Confirmed từ Phase 3: volume spike dự báo |return| tăng ở lag 1-3, suy giảm mượt 0.345→0.236→0.202→0.169) làm tín hiệu CẢNH BÁO SỚM — vào MARKET order tại close bar spike (không phải bracket/stop), giữ N bar, đóng cứng. Loại bỏ hoàn toàn cơ chế "ai chạm trước" đã hạ gục mọi pattern trước.

**Phương pháp:** `analysis/test_group_k1_volume_spike_direction.py`, H1 2017-2026, ngưỡng spike = tick_volume > mean+2×std TOÀN MẪU (dùng lại chính xác từ `test_group_e3.py`, n=1872 spike bar = 3.40%). Bước 1 (pre-register, làm TRƯỚC khi chọn rule): đo tương quan dấu return bar spike vs return[t+1..t+3] — xác định tiếp diễn hay đảo chiều trước khi xây rule, tránh HARKing.

**Bước 1 — tương quan hướng:** **KHÔNG có tín hiệu nhất quán.** lag=1: rho=-0.021 (p=0.357); lag=2: rho=-0.041 (p=0.077, gần biên nhưng chưa đạt); lag=3: rho=+0.046 (p=0.048, ĐỔI DẤU so với lag=2) — 3 lag cho 3 kết quả không nhất quán hướng, gần như chắc chắn là nhiễu qua nhiều phép so sánh (multiple comparisons), không phải hiệu ứng thật.

**Bước 2 — cả 2 rule (CONTINUATION và REVERSION, test đầy đủ không chọn trước):** **Rejected cả hai.** Continuation: PnL ròng âm hoặc gần 0 ở N=1,2 (permutation p=0.65-0.74), N=3 dương nhẹ nhưng không có ý nghĩa (p=0.26). Reversion: âm hoặc gần 0 ở mọi N (permutation p=0.52-0.89). Không cấu hình nào vượt qua permutation test HAY thắng placebo có ý nghĩa (1 ngoại lệ biên: reversion N=2 thắng placebo p=0.017, nhưng PnL thật vẫn ÂM — "ít âm hơn placebo" không phải là edge dùng được).

**Kết luận:** E3 chỉ dự báo được ĐỘ LỚN biến động (đã Confirmed, giữ nguyên), KHÔNG dự báo được HƯỚNG — nhất quán với phần lớn phát hiện khác của dự án (I1, F3 hiệu ứng cực nhỏ) rằng hướng ngắn hạn của XAUUSD rất khó dự đoán từ cấu trúc/thời điểm đơn thuần. Cách tiếp cận "tín hiệu cảnh báo sớm, vào market order" tuy tránh được đúng lỗi bar-level của 5 pattern trước, nhưng thất bại vì lý do KHÁC (không có tín hiệu hướng) — không đáng gửi Claude Code verify.

**Trạng thái: Rejected (free-look Cowork, đủ căn cứ để KHÔNG đầu tư thêm).**

**Liên quan:** hypotheses_to_test.md (E3 gốc, Nhóm E), analysis/test_group_k1_volume_spike_direction.py, decision_log.md [2026-07-05]

---

## G2 mở rộng (2026-07-05) — xây G2 (Wyckoff Spring/Upthrust, đã Confirmed) thành rule PnL cụ thể lần đầu — Rejected

**Bối cảnh:** G2 (Confirmed 2026-07-02) chỉ đo tỷ lệ đảo chiều NHỊ PHÂN (59.86% volume thấp vs 50.64% volume cao), CHƯA từng được đo bằng PnL thực tế — đây là tín hiệu HƯỚNG THẬT (khác E3/I2/J1 chỉ báo độ lớn), và entry dùng CLOSE xác nhận (không phải bracket/stop order) nên tránh được hoàn toàn lỗi "ai chạm trước" đã hạ gục 5 pattern trước — đáng thử làm strategy đầu tiên.

**Rule:** khi swing bị phá (đúng logic `swing_utils.py`/E1) với volume THẤP (<median), FADE — vào lệnh ngược hướng phá tại close bar phá. Đóng lệnh khi (a) giá đảo ngược quay lại trong mức (đúng định nghĩa "đảo chiều" gốc của G2) — chốt lời tại close bar đó, (b) chạm SL=2×ATR(14), hoặc (c) hết 5 bar (giữ nguyên `REVERSAL_WINDOW=5` gốc) — đóng cứng. So sánh trực tiếp với nhóm volume CAO (đúng thiết kế chi-square gốc của G2).

**Kết quả (`analysis/test_group_g2_pnl_strategy.py`, n=14464 sự kiện):** Tỷ lệ thắng vẫn đúng hướng Wyckoff (volume thấp 60.3% > volume cao 57.5%, khớp G2 gốc) — **NHƯNG PnL ròng TB ÂM ở cả 2 nhóm** (volume thấp $−0.337/lệnh, permutation p=1.0000; volume cao $−0.131/lệnh, p=0.8154), và volume thấp thậm chí **PnL TỆ HƠN** volume cao (Mann-Whitney "thấp > cao" p=1.0000 — hoàn toàn ngược kỳ vọng). **Nguyên nhân:** thắng nhiều lần nhưng thắng nhỏ (chốt lời sớm ngay khi đảo chiều xác nhận) trong khi thua ít lần nhưng thua LỚN (chạm SL=2×ATR toàn bộ) — tỷ lệ thắng cao không chuyển thành kỳ vọng dương vì bất đối xứng payoff (risk/reward kém). Đây là bài học kinh điển: **tỷ lệ đảo chiều cao (win rate) không đồng nghĩa với PnL dương nếu không thiết kế đúng tỷ lệ rủi ro/lợi nhuận.**

**Trạng thái: Rejected (free-look Cowork, cấu hình entry/exit sơ bộ này không cho PnL dương)** — không đủ căn cứ để thử thêm nhiều biến thể SL/TP khác nhau ở bước này (tránh curve-fitting hậu-nghiệm trên đúng 1 bộ dữ liệu); nếu muốn theo đuổi tiếp, cần thiết kế lại tỷ lệ risk/reward một cách có nguyên tắc (ví dụ TP cố định thay vì chốt ngay khi "đảo chiều xác nhận"), không phải dò thêm tham số.

**Liên quan:** hypotheses_to_test.md (G2 gốc, Nhóm G), analysis/test_group_g2_pnl_strategy.py, decision_log.md [2026-07-05]

---

## Nhóm L (2026-07-05) — Domain MỚI: Seasonality (day-of-week, month-of-year) — day-of-week Rejected, tháng 1 mở (chưa Confirm)

**Bối cảnh:** phần của Task #54 (research phương pháp trading rộng hơn) — seasonality/calendar effect là 1 lớp domain hoàn toàn chưa test trong dự án (khác hẳn A1-A4, vốn đo theo GIỜ trong ngày, không phải theo NGÀY trong tuần hay THÁNG trong năm). Nguồn claim (web search, đã liệt kê trong `decision_log.md`): Thứ Hai thường âm/Thứ Sáu thường dương (large investor mua vàng phòng ngừa cuối tuần rồi chốt lời đầu tuần); Tháng 1 tăng mạnh (~70% năm dương, TB +5%/tháng — Tết Nguyên Đán mua vàng vật chất + tái cơ cấu danh mục đầu năm); Tháng 9 là tháng tệ nhất (~90% năm âm 10 năm gần nhất).

**Phương pháp:** `analysis/test_group_l1_seasonality.py`, D1 thật 2014-2026 (3835 ngày), permutation test (20,000 lần shuffle nhãn ngày/tháng, KHÔNG shuffle chuỗi giá — đúng phương pháp đã dùng cho C1/C2/E3), test cả 7 ngày trong tuần và 12 tháng cùng lúc (không chọn trước để tránh HARKing).

**Kết quả — Day-of-week: REJECTED hoàn toàn.** Không ngày nào có p<0.05 (thấp nhất là Friday p=0.1993). Thứ Hai (n=646) mean=+0.0051% (gần như 0, KHÔNG âm như claim); Thứ Sáu (n=637) mean=+0.0634% (đúng hướng dương nhẹ nhưng không có ý nghĩa thống kê). Claim "Monday effect" của gold KHÔNG được ủng hộ trên XAUUSDm 12.5 năm.

**Kết quả — Month-of-year: Tháng 1 có tín hiệu, nhưng KHÔNG đủ robust để Confirm.** Full-sample: tháng 1 mean=+0.1547%/ngày, p=0.0069 (n=324 ngày, 10/13 năm dương, TB tổng lợi nhuận tháng +3.86%/năm) — hướng khớp đúng claim rất mạnh. Nhưng 2 vấn đề kỷ luật bằng chứng: (1) **test cả 12 tháng cùng lúc** (multiple comparisons) — ngưỡng Bonferroni đúng phải là 0,05/12=0,0042, p=0,0069 KHÔNG vượt qua ngưỡng này dù rất gần; (2) **split-half out-of-sample thất bại**: nửa đầu 2014-2020 vẫn có tín hiệu (p=0,0064, mean=+0,175%/ngày) nhưng nửa sau 2021-2026 KHÔNG còn ý nghĩa (p=0,1546, mean=+0,133%/ngày) — hướng vẫn dương ở cả 2 nửa (không đảo ngược hẳn) nhưng độ tin cậy thống kê suy yếu rõ rệt ở nửa gần đây, cùng mẫu hình "suy giảm ngoài mẫu" đã gặp nhiều lần trong dự án (không phải lý do để Confirm ngay).

**Cập nhật 2026-07-06 (cross-check DXY, đóng dứt điểm) — `analysis/test_group_v1_lmonth_dxy_crosscheck.py`:** dùng `dxym_d1.csv` có sẵn (chỉ có lịch sử từ 2021-05-19), test tháng 1 trên CẢ gold lẫn DXY trong ĐÚNG cùng cửa sổ (2021-05-19 → nay, 5 năm Tháng 1: 2022-2026) để so sánh công bằng.

| | n | mean/ngày | p |
|---|---|---|---|
| Gold (cùng cửa sổ với DXY) | 132 | +0,173% | 0,089 (không ý nghĩa) |
| DXY | 133 | +0,007% (gần như 0) | 0,847 (không ý nghĩa, hoàn toàn phẳng) |

Gold theo từng năm: 2022 −1,59%, 2023 +5,6%, 2024 −1,09%, 2025 +6,51%, 2026 +13,4% — biến thiên rất lớn (−1,6% tới +13,4%), phần dương chủ yếu do 2025-2026 (giai đoạn rally cực đoan đã biết, không phải hiệu ứng tháng 1 ổn định). DXY không có gì — hoàn toàn phẳng qua mọi năm.

**Diễn giải:** nếu tháng 1 là hiệu ứng vĩ mô chung (USD/tái cơ cấu danh mục đầu năm), DXY phải thể hiện MỘT DẠNG tín hiệu nào đó (kể cả ngược dấu) — nhưng DXY hoàn toàn không có gì. Đây là bằng chứng cross-asset THỨ 3 (sau full-sample Bonferroni và split-half theo năm) đều cùng hướng: hiệu ứng tháng 1 (nếu có) không phải domain vĩ mô chung, và ngay cả ở gold cũng không đạt ý nghĩa trong đúng cửa sổ này (p=0,089), phần "dương" chủ yếu do 2 năm rally cực đoan đã biết.

**Trạng thái: Đóng dứt điểm — REJECTED (không đủ bằng chứng độc lập để Confirm, dù không phủ định hoàn toàn khả năng có 1 domain gold-specific hẹp).** Đây là candidate mở CUỐI CÙNG của toàn bộ dự án — sau lần này, không còn hướng nào đang mở, ngoài Task #43 (chờ sự kiện 07-14).

---

## Nhóm W (2026-07-06) — Test phản hồi của Mduc: các test trước giờ có bị tách rời quá mức, chưa kết hợp domain kiểu ICT/SMC không?

**Bối cảnh:** Mduc chỉ ra: yêu cầu tách domain/pattern/constraint trước đó có thể đã khiến mọi test đều làm ĐỘC LẬP, trong khi các phương pháp phổ biến (ICT/SMC...) luôn kết hợp nhiều lớp điều kiện. Rà lại: dự án CÓ thử kết hợp trước đây — O1 (G2+E4, AND-filter 2 điều kiện, Reject) và Nhóm P/R (ML ensemble 5 feature, không thêm giá trị) — nhưng cả 2 đều là kiểu kết hợp "phẳng" (flat), khác hẳn cấu trúc TẦNG BẬC tuần tự (khung giờ → trigger → hướng vào lệnh) mà ICT/SMC/Wyckoff thực sự dùng. Đây là 1 khoảng trống thật, đáng test.

**Phương pháp** (`analysis/test_group_w1_cascade_confluence.py`, pre-registered trước khi chạy): xây 1 cascade 3 tầng, CHỈ dùng domain ĐÃ CONFIRMED THẬT (tránh lặp lại lỗi O1 là ghép 1 domain mạnh với 1 domain yếu E4) — Tầng 1 (KHI, A1/A3): chỉ xét bar trong khung London-NY overlap (12h-16h GMT). Tầng 2 (TRIGGER, E3): chỉ xét bar có volume spike (quintile 80%, rolling 100-bar) trong 3 bar trước. Tầng 3 (HƯỚNG, wick_ratio_down/Nhóm S-U): giữ nguyên ngưỡng quintile 20% như cũ, không tune lại. So sánh R gộp/ròng của: đơn lẻ, +Tầng 1, +Tầng 2, +cascade đầy đủ (cả 3 tầng), tất cả đều decluster.

**Kết quả (H1, 2017-2026):**

| Điều kiện | n (sau decluster) | R gộp | p(gộp) | R ròng Standard |
|---|---|---|---|---|
| wick_ratio_down đơn lẻ | 5.493 | +0,0180R | 0,055 | −0,0149R |
| + Tầng 1 (overlap) | 1.422 | +0,0163R | 0,246 | −0,0166R |
| + Tầng 2 (sau volume spike) | 2.394 | +0,0144R | 0,181 | −0,0148R |
| **Cascade đầy đủ (cả 3 tầng)** | **1.014** | **+0,0231R** | 0,182 | **−0,0067R** |

**Đọc kết quả — đúng như Mduc gợi ý về HƯỚNG, nhưng chưa đủ mạnh để dùng:** cascade đầy đủ cho R GỘP LỚN NHẤT trong toàn bộ test của tín hiệu này (+0,0231R, cao hơn 28% so với đơn lẻ +0,0180R) VÀ R RÒNG ít âm nhất (−0,0067R, gần hòa vốn nhất từng thấy cho tín hiệu này ở kịch bản Standard) — kết hợp đúng cách (tầng bậc, chỉ dùng domain thật) CÓ vẻ cô đặc tín hiệu tốt hơn, khác hẳn O1 (kết hợp làm KẾT QUẢ TỆ ĐI) hay ML ensemble (kết hợp KHÔNG đổi gì). Nhưng mẫu giảm mạnh (1.014 so với 5.493, giảm 82%) khiến p-value KHÔNG đạt ý nghĩa (0,182) — hiệu ứng lớn hơn nhưng không đủ bằng chứng để phân biệt với nhiễu ngẫu nhiên ở cỡ mẫu này.

**Trạng thái: Unknown/Promising nhưng KHÔNG đủ để Confirm** — không đạt tiêu chí đã pre-register (R gộp lớn hơn ✓, nhưng p<0,05 ✗). Đây là tình huống giống hệt "gap continuation short" trong paper Mesfin (T=3,23 nhưng N=22 dưới ngưỡng) — 1 "tài sản nghiên cứu" đáng giữ lại, không phải chiến lược dùng được ngay. Không nới lỏng ngưỡng quintile để "cho ra ý nghĩa" — làm vậy sẽ vi phạm chính kỷ luật pre-registration của dự án.

**Ý nghĩa phương pháp quan trọng nhất:** phản hồi của Mduc ĐÚNG một phần thật — kết hợp ĐÚNG CÁCH (tầng bậc, domain đã Confirmed thật, không ghép ẩu với domain yếu) cho kết quả khác hẳn 2 lần kết hợp trước (O1 tệ đi, ML không đổi) — đây là lần ĐẦU TIÊN trong toàn bộ dự án 1 phép kết hợp đẩy cả R gộp lẫn R ròng theo đúng hướng mong muốn. Nhưng cái giá phải trả (mẫu nhỏ dần khi xếp chồng điều kiện) là đánh đổi cấu trúc, không tránh được bằng cách làm khác đi — càng nhiều điều kiện, càng ít mẫu, càng khó chứng minh không phải may rủi.

**Liên quan:** `analysis/test_group_w1_cascade_confluence.py`, `analysis/results_group_w1_cascade_confluence.txt`, `decision_log.md` [2026-07-06], Nhóm O1/P1/R1 (2 lần kết hợp trước).

### Bổ sung 2026-07-12 (Cowork tự tính, EXPLORATORY — không pre-register trước khi chạy) — R ròng Nhóm W1 dưới chi phí BingX thay vì Exness Standard

**Bối cảnh:** Mduc hỏi thẳng liệu Cowork có tự tính được không (không chỉ đọc/triển khai ý tưởng từ tài liệu AI khác). Nhóm W1 (cascade đầy đủ) là candidate "Unknown/Promising" DUY NHẤT còn mở trong dự án — R ròng Standard vẫn ÂM (−0,0067R) dù đã cải thiện nhiều so với đơn lẻ. Câu hỏi: đổi sang chi phí thực thi BingX (đã có số thật ở mục 4/5 `bingx_execution_research.md` + `analysis/bingx_cost_gate.py`) thì R ròng đổi thế nào?

**Phương pháp** (`analysis/test_group_w1_bingx_cost.py`, Cowork tự viết + tự chạy trực tiếp trên `data/xauusd_h1.csv` mounted, KHÔNG qua Claude Code vì không cần MT5 — thuần backtest CSV lịch sử): giữ NGUYÊN 100% logic phát hiện tín hiệu của Nhóm W1 gốc (copy verbatim Layer1/Layer2/Layer3 + `simulate_fade_R`), chỉ đổi công thức chi phí áp SAU khi đã có đúng tập trade giống hệt. **Bắt buộc đối chiếu trước khi tin bất kỳ số BingX nào:** script tái tạo đúng KHỚP R gộp + R ròng Standard của bản gốc cho cả 4 subset (vd cascade đầy đủ n=1.014, R gộp +0,0231R, R ròng Standard −0,0067R — khớp chính xác) — xác nhận không có lỗi copy logic trước khi đọc tiếp.

Công thức BingX cho từng trade: `R_ròng = R_gộp − (fee_R + funding_R + spread_R)`, trong đó `fee_R`/`funding_R` dùng đúng hằng số thật đã verify (`bingx_cost_gate.py`), `funding_R` tính CHÍNH XÁC theo số kỳ funding (mốc UTC 4h) mà từng trade thật sự cắt qua (không dùng hold_days cố định như gate quyết định trước, vì ở đây đã có timestamp thật của từng trade). `spread_R` chạy 2 kịch bản: placeholder 0,05R (như gate) VÀ số THẬT đo được từ `data/bingx_gold_samples.csv` (n=15 mẫu tính tới lúc chạy — **RẤT sơ bộ, chưa đủ 1 ngày dữ liệu**, chỉ dùng để xem độ nhạy, không dùng để kết luận chắc).

**Kết quả (cascade đầy đủ, n=1.014, price/SL_distance trung bình=211 — SL rất chặt so với giá, đúng đặc điểm khiến chi phí %-based bị khuếch đại):**

| Kịch bản | R ròng | p(ròng>0) |
|---|---|---|
| Standard Exness (gốc) | −0,0067R | 0,616 |
| BingX, promo 0%, funding expected, spread=placeholder 0,05R | −0,0398R | 0,944 |
| **BingX, promo 0%, funding expected, spread=THẬT (n=15)** | **+0,0054R** | 0,415 |
| BingX, promo 0%, funding conservative(P95), spread=THẬT (n=15) | −0,0306R | 0,894 |
| BingX, hết promo (taker 0,10%), bất kỳ funding/spread nào | −0,206R tới −0,287R | ~1,000 |

**Diễn giải trung thực:** ở kịch bản LẠC QUAN NHẤT (promo còn hiệu lực + funding trung bình + spread dùng đúng số đo thật dù mẫu rất nhỏ), R ròng BingX lần đầu tiên DƯƠNG (+0,0054R, tốt hơn Standard) — nhưng p=0,415, KHÔNG có ý nghĩa thống kê (còn tệ hơn cả p=0,182 của R gộp gốc, vì giờ cộng thêm bất định của ước lượng chi phí). Ở MỌI kịch bản khác (đặc biệt sau khi hết khuyến mãi phí, hoặc dùng spread placeholder thận trọng), BingX RÕ RÀNG TỆ HƠN Exness — vì price/SL_distance quá lớn (SL rất chặt, 2×ATR H1 thường chỉ ~$15-20) khiến phí %-based (đặc biệt fee 0,10% sau promo) bị khuếch đại nặng trong R-terms. **Đây là phát hiện MỚI, khác hẳn mục 7b/7c `bingx_execution_research.md`:** lợi ích granularity BingX (đã xác nhận) áp dụng cho case Exness CHẶN vì SL quá RỘNG so với lot tối thiểu — nhưng với tín hiệu SL CHẶT tần suất cao như Nhóm W1 (chưa từng bị Exness chặn), BingX có thể làm chi phí %-based TỆ HƠN, không phải tốt hơn. Không phải mọi tín hiệu đều hưởng lợi từ chuyển sàn — phụ thuộc trực tiếp vào price/SL_distance của chính tín hiệu đó.

**Trạng thái Nhóm W1 KHÔNG đổi** — vẫn "Unknown/Promising, không đủ để Confirm" (p gộp gốc đã 0,182, phân tích BingX chỉ thêm bất định chứ không giải quyết được vấn đề mẫu nhỏ căn bản). Kết quả này KHÔNG phải lý do để vào lệnh Nhóm W1 qua BingX — chỉ trả lời đúng câu hỏi hẹp "đổi sàn có cứu được tín hiệu này không", và câu trả lời trung thực là "chưa rõ, phụ thuộc giả định, cần spread mẫu lớn hơn nhiều mới nói chắc được".

**Liên quan:** `analysis/test_group_w1_bingx_cost.py`, `analysis/results_group_w1_bingx_cost.txt`, `analysis/bingx_cost_gate.py`, `bingx_execution_research.md` mục 8a.

**Tháng 9:** không có ý nghĩa ở test daily-level toàn mẫu (p=0,506), nhưng hướng âm nhất quán ở check tổng hợp theo năm (3/12 năm dương, TB tổng lợi nhuận tháng −1,07%/năm) — mẫu quá nhỏ (n=12 năm) để kết luận, chỉ ghi nhận cùng hướng với claim, không Confirm.

**Trạng thái: ⏳ Mở (chưa Confirm, chưa Reject dứt điểm cho tháng 1/9)** — day-of-week REJECTED dứt điểm. Tháng 1 là ứng viên seasonality DUY NHẤT còn đáng theo dõi trong dự án nhưng chưa đạt ngưỡng bằng chứng để xây strategy — cần 1 trong 2 việc trước khi cân nhắc tiếp: (a) test cùng claim trên 1 tài sản liên quan (bạc/DXY) xem có phải hiệu ứng chung "đầu năm" của risk asset hay đặc thù gold (physical demand Tết Nguyên Đán), hoặc (b) chờ thêm dữ liệu (mẫu hiện tại chỉ 13 năm, quá ít cho 1 hiệu ứng theo THÁNG) — KHÔNG đủ căn cứ xây EA ngay bây giờ.

**Liên quan:** analysis/test_group_l1_seasonality.py, decision_log.md [2026-07-05], phase5_method_filter.md (mục Seasonality mới thêm)

---

## Nhóm M (2026-07-05) — Domain MỚI: COT (Commitment of Traders) positioning gold — REJECTED

**Bối cảnh:** ứng viên ưu tiên cao nhất của Task #54 (khảo sát phương pháp rộng hơn) — vị thế trader thật (CFTC Legacy Futures-only, GOLD COMEX), khác hẳn mọi domain trước (không phải suy diễn từ price action, không thuộc pattern-archetype "bracket tại trigger" đã Reject 6 lần).

**Giả thuyết (pre-registered TRƯỚC khi chạy, qua `prompt_claude_code_pull_cot_gold.md`):** khi `noncommercial_net` (Managed Money long − short) đạt cực trị (|z-score rolling 104 hoặc 156 tuần| > 1.5), return XAUUSD D1 tuần sau đảo chiều (contrarian) — extreme long → return âm hơn baseline; extreme short → return dương hơn baseline.

**Dữ liệu:** 808 tuần COT Legacy (2011-01-04 → 2026-06-23, kéo từ 2011 để cửa sổ 156 tuần "ấm" trước 2014), khớp với `xauusd_d1.csv`. Pool test hợp lệ n=650 tuần (2014-2026) cho cả 2 cửa sổ. Độ trễ công bố tôn trọng đầy đủ (neo giá = close ngày giao dịch đầu tiên ≥ report_date+3, không look-ahead).

**Kết quả (`analysis/test_group_cot_gold.py`, permutation test N=20.000, p một phía theo đúng hướng giả thuyết):**

| Tổ hợp | n tuần | Mean fwd return | p |
|---|---|---|---|
| Extreme long, cửa sổ 2 năm | 93 | +0,191% | 0,607 |
| Extreme short, cửa sổ 2 năm | 80 | −0,143% | 0,918 |
| Extreme long, cửa sổ 3 năm | 91 | +0,207% | 0,644 |
| Extreme short, cửa sổ 3 năm | 62 | +0,072% | 0,611 |

Baseline +0,141%/tuần. Không tổ hợp nào gần ngưỡng ý nghĩa. Dấu hiệu (không ý nghĩa thống kê) còn NGƯỢC hướng giả thuyết contrarian (extreme long → return dương hơn, không âm hơn) — nhưng đúng kỷ luật đã đặt trước, KHÔNG lật giả thuyết theo hướng này (sẽ là HARKing). Tương quan thô z-score vs forward return: +0,027 (gần như 0).

**Verify độc lập của Cowork:** đọc trực tiếp `analysis/test_group_cot_gold.py` (khớp đúng pre-registration — z-score rolling đúng công thức, anchor date tôn trọng độ trễ công bố, permutation test một phía đúng convention dự án) và `data/cot_gold_weekly.csv` (809 dòng, dữ liệu hợp lý — open interest 300-600k hợp đồng, commercial net âm lớn nhất quán với vai trò hedger/bullion bank) — không phát hiện sai lệch.

**Trạng thái: REJECTED.** Cơ chế "vị thế noncommercial cực đoan → đảo chiều tuần sau" không tồn tại trên gold 2014-2026 với định nghĩa đã đăng ký trước. Khác với 6 lần Reject trước (đều do trùng pattern-archetype "bracket tại trigger" đã biết thất bại) — lần này Reject vì hiệu ứng THẬT SỰ KHÔNG TỒN TẠI trên 1 domain hoàn toàn mới, độc lập. Domain COT coi như đã khảo sát xong và đóng lại.

**Liên quan:** prompt_claude_code_pull_cot_gold.md, analysis/fetch_cot_gold.py, analysis/test_group_cot_gold.py, analysis/results_group_cot_gold.txt, decision_log.md [2026-07-05]

---

## Nhóm N (2026-07-05) — DXY → Gold lead-lag intraday (M5/H1) — REJECTED

**Bối cảnh:** candidate mở cuối cùng của domain map A-M. Claude Code xác nhận khả thi — tìm được symbol `DXYm` (US Dollar Index) trên Exness demo, kéo 100.000 bar M5 (2025-02-25 → 2026-07-01, ~16,2 tháng, `data/dxy_m5.csv`). Khác B1 (Confirmed tương quan Gold-DXY KHÔNG ổn định theo NĂM/khung ngày) — câu hỏi ở đây là lead-lag khung GIỜ/PHÚT, chưa test trước đó.

**Phương pháp (free-look Cowork, `analysis/test_group_n1_dxy_leadlag.py`):** merge DXY/Gold M5 theo timestamp (inner join, n=95.334 bar sau khi tính return), test `corr(dxy_ret[t], gold_ret[t+lag])` ở 7 lag M5 (5-180 phút) và 3 lag H1 (1-3 giờ, khung liên quan trực tiếp tới EA hiện tại). Null distribution qua circular-shift (xoay vòng chuỗi DXY, giữ nguyên tự tương quan nội tại mỗi chuỗi — khác permutation shuffle từng điểm sẽ phá tự tương quan, dễ tạo dương giả).

**Kết quả:** Tương quan đồng thời (lag=0, mô tả) = **−0,323** — âm mạnh, đúng hướng "lore" phổ biến (DXY-gold nghịch đảo), nhưng đây là TƯƠNG QUAN TĨNH đã biết không ổn định (B1), không phải câu hỏi chính. Lead-lag M5: 4/7 lag có p<0,05 (lag 1: p=0,0003; lag 3: p=0,0037; lag 6: p=0,0333; lag 24: p=0,0333) nhưng **dấu tương quan ĐỔI CHIỀU liên tục qua các lag** (−, −, +, −) — không có decay mượt 1 hướng như tín hiệu thật (so với E3: 0,345→0,236→0,202→0,169, luôn 1 dấu) — dấu hiệu kinh điển của nhiễu qua nhiều phép so sánh, không phải cơ chế thật. Effect size cực nhỏ (|r|=0,004-0,024, R²<0,06%). Ở khung H1 (khung THẬT SỰ liên quan tới EA hiện tại): **KHÔNG lag nào có ý nghĩa** (p=0,077; 0,394; 0,735).

**Trạng thái: REJECTED.** Feasibility dữ liệu thành công (đáng ghi nhận cho tương lai — `data/dxy_m5.csv` có sẵn nếu cần dùng lại), nhưng cơ chế lead-lag không tồn tại ở khung thời gian có ý nghĩa cho chiến lược (H1). Domain DXY/gold coi như đã khảo sát xong cho mục đích lead-lag intraday.

**Liên quan:** prompt_claude_code_check_dxy_intraday.md, analysis/check_dxy_symbol.py, analysis/fetch_dxy_m5.py, analysis/test_group_n1_dxy_leadlag.py, data/dxy_m5.csv, decision_log.md [2026-07-05]

---

## Nhóm O (2026-07-05) — Multi-factor đầu tiên: G2 (volume thấp) + E4 (mức tròn $10) làm bộ lọc confluence — REJECTED

**Bối cảnh:** domain map A-N đã cạn kiệt candidate đơn lẻ mới (COT, DXY lead-lag đều Reject cùng ngày) — chuyển sang multi-factor theo quyết định [2026-07-05] "Nhóm N". Thử nghiệm đầu tiên: trong tập G2 volume-thấp (đã Confirmed hướng đúng nhưng G2-PnL Reject vì risk/reward kém), liệu phần XẢY RA GẦN mức tròn $10 (E4, Confirmed anchoring bias) có risk/reward TỐT HƠN phần không gần không — giả thuyết: mức tròn tạo hỗ trợ/kháng cự thật hơn, đảo chiều dứt khoát hơn thay vì lỡ đà.

**Phương pháp (`analysis/test_group_o1_multifactor_g2_e4.py`):** tái sử dụng CHÍNH XÁC `simulate_fade()` của G2-PnL (không đổi entry/exit), chỉ thêm bộ lọc "gần mức tròn $10" (định nghĩa mới, chọn TRƯỚC khi chạy: |giá swing − bội số $10 gần nhất| ≤ $1). Chỉ xét trong tập volume thấp (n=4400), so PnL giữa 2 nhóm con.

**Kết quả:** Gần mức tròn (n=850, 19,3%): PnL ròng TB=$−0,373, win=58,0%. Không gần (n=3550): PnL ròng TB=$−0,328, win=60,9%. Mann-Whitney (gần > không gần, một phía): **p=0,522, KHÔNG có ý nghĩa** — thậm chí gần mức tròn còn PnL tệ hơn nhẹ (không có ý nghĩa thống kê).

**Trạng thái: REJECTED.** Bộ lọc confluence mức tròn KHÔNG cải thiện risk/reward của G2. Cả 2 nhóm con vẫn âm như G2-PnL gốc — xác nhận vấn đề của G2 là CẤU TRÚC exit rule (SL=2×ATR + chốt ngay khi "đảo chiều xác nhận" → thắng nhỏ/thua lớn), không phải do lẫn tạp các setup "chất lượng thấp" mà 1 bộ lọc entry có thể loại bỏ. Hướng sửa đúng phải là THIẾT KẾ LẠI TỶ LỆ RISK/REWARD của exit rule (ví dụ TP cố định thay vì chốt sớm khi đảo chiều xác nhận), không phải thêm điều kiện lọc entry.

**Liên quan:** analysis/test_group_g2_pnl_strategy.py (G2-PnL gốc), analysis/test_group_o1_multifactor_g2_e4.py, decision_log.md [2026-07-05]

---

## Nhóm O2 (2026-07-05) — Thiết kế lại exit rule G2 bằng TP cố định — REJECTED, phát hiện quan trọng hơn: vấn đề là ĐỘ LỚN tín hiệu, không phải thiết kế exit

**Bối cảnh:** sau khi Nhóm O (bộ lọc mức tròn) chẩn đoán vấn đề nằm ở exit rule, thử thay "chốt khi đảo chiều xác nhận" (bản gốc G2-PnL) bằng TP cố định = k×ATR, giữ nguyên entry + SL=2×ATR. Pre-registered 3 mức k trước khi chạy: 1,0 / 1,5 / 2,0 (R:R tương ứng 1:2, 1:1,33, 1:1).

**Kết quả (`analysis/test_group_o2_g2_fixed_tp.py`, n=4400):**

| Thiết kế exit | PnL ròng TB | Win rate |
|---|---|---|
| TP=1,0×ATR | $−0,459 | 55,1% |
| TP=1,5×ATR | $−0,461 | 49,6% |
| TP=2,0×ATR | $−0,414 | 47,8% |
| **Bản gốc (chốt khi đảo chiều xác nhận)** | **$−0,337** | **60,3%** |

**CẢ 3 biến thể TP cố định đều TỆ HƠN bản gốc** (không tốt hơn như kỳ vọng) — bác bỏ chẩn đoán ban đầu của Nhóm O rằng "sửa exit rule sẽ giải quyết được vấn đề risk/reward". **Chẩn đoán đúng hơn:** bản gốc (chốt ngay khi đảo chiều xác nhận) thực ra đã là thiết kế TỐT NHẤT trong các lựa chọn đã thử — vấn đề cốt lõi không phải "chọn sai kiểu exit" mà là **độ lớn di chuyển giá khi đảo chiều thật (dù xảy ra đúng 60% thời gian) trung bình QUÁ NHỎ so với khoảng cách SL=2×ATR cần thiết để chịu được nhiễu trước khi đảo chiều xác nhận** — 1 dạng lỗi khác hẳn: tín hiệu hướng có thật (Confirmed) nhưng biên độ không đủ lớn để có kỳ vọng dương ở BẤT KỲ thiết kế risk/reward hợp lý nào đã thử.

**Trạng thái: REJECTED cho toàn bộ nhánh G2-as-strategy** (4 biến thể đã thử: gốc, lọc mức tròn, TP=1,0/1,5/2,0×ATR — tất cả âm). Theo đúng kỷ luật rule 1 (`working_rules.md`, tránh dò tham số mù), KHÔNG thử thêm biến thể risk/reward nào nữa cho G2 ở dạng hiện tại — nếu muốn cứu, cần thay đổi biến CĂN BẢN hơn (ví dụ SL nhỏ hơn nhiều, chấp nhận bị stop sớm nhiều lần hơn để đổi lấy R:R tốt hơn — đây là 1 trade-off thật, không phải "còn 1 tham số chưa thử", nên KHÔNG làm ngay mà cần cân nhắc ở tầng chiến lược).

**Bài học tổng quát (đáng ghi vào market-truth skill sau này):** 1 cơ chế Confirmed ở dạng NHỊ PHÂN (win rate) không tự động đảm bảo có PnL dương — ngoài risk/reward của exit rule (đã loại ở đây), còn phải kiểm tra ĐỘ LỚN của biến động thuận lợi có đủ lớn so với biến động nhiễu cần chịu đựng (SL) hay không. Đây là lớp kiểm tra thứ 3 (sau "có tín hiệu hướng không" và "risk/reward exit rule có hợp lý không") cần làm trước khi kết luận 1 tín hiệu nhị phân Confirmed có thể trở thành chiến lược được.

**Liên quan:** analysis/test_group_o1_multifactor_g2_e4.py, analysis/test_group_o2_g2_fixed_tp.py, decision_log.md [2026-07-05]

---

## Nhóm P (2026-07-05) — ML ensemble classifier đầu tiên (Logistic Regression + Random Forest) — REJECTED, RF còn tệ hơn baseline

**Bối cảnh:** hướng chính theo quyết định Meadows leverage (đi tầng 5-6 thay vì tune tầng 12). Thay vì gộp tay 1-2 filter (đã Reject ở O1), dùng classifier học cách kết hợp 5 feature bắt nguồn từ cơ chế Confirmed: `volume_pct` (G2), `atr_pct` (C1/C2), `dist_round10` (E4), `vol_zscore_pre` (E3, dùng lag 3 bar trước để tránh look-ahead), `hour_of_day` (proxy A1/A3).

**Phương pháp (`analysis/test_group_p1_ml_ensemble.py`):** universe = TOÀN BỘ swing break events (n=14449, không giới hạn trước volume thấp/cao — để model tự học). Entry/exit tái dùng CHÍNH XÁC `simulate_fade()` của G2-PnL (thiết kế tốt nhất đã tìm được qua Nhóm O2). Target nhị phân: net PnL > 0. Chia chronological 70/30 (train 2017-2023, test 2023-2026) — KHÔNG random shuffle (tránh leakage time-series). Test cả Logistic Regression và Random Forest, tiêu chí thành công đặt trước: tập được dự đoán positive trên test phải có PnL ròng TB dương có ý nghĩa (permutation p<0,05).

**Kết quả:**

| Model | % test dự đoán positive | PnL ròng TB (tập positive) | So với baseline test ($−0,3595) |
|---|---|---|---|
| Logistic Regression | 97,6% | $−0,3525 | Gần như không lọc gì (gần bằng baseline) |
| Random Forest | 78,3% | $−0,6958 | **TỆ HƠN baseline rõ rệt** |

Cả 2 đều KHÔNG đạt tiêu chí thành công (permutation p=0,86 và p=0,998). Logistic Regression gần như chỉ học "dự đoán đa số lớp win nhị phân" (base rate 58,4%) mà không thêm giá trị. Random Forest tệ hơn — chọn ra 1 tập con có PnL còn âm hơn không lọc gì.

**Chẩn đoán quan trọng (không phải retrofit sau khi thấy kết quả — đây là quan sát về THIẾT KẾ target, không phải feature):** target nhị phân "PnL>0" không phù hợp khi payoff BẤT ĐỐI XỨNG (đã biết từ G2-PnL/O2: thắng nhiều lần/nhỏ, thua ít lần/lớn) — 1 classifier tối ưu accuracy nhị phân sẽ học đúng hướng "dự đoán thắng" (vì đa số lệnh thắng nhỏ) nhưng bỏ qua việc thua hiếm khi xảy ra lại RẤT LỚN, tức tối ưu sai mục tiêu (accuracy nhị phân ≠ kỳ vọng PnL dương). Đây là 1 giả thuyết MỚI rút ra từ chẩn đoán, không phải sửa lại tiêu chí đã đặt trước.

**Trạng thái: REJECTED cho thiết kế classifier nhị phân này.** Không dò thêm biến thể feature/model ngay (đã đủ 2 model, đúng pre-registration) — nếu muốn tiếp tục hướng ML, cần đổi bài toán sang REGRESSION (dự đoán độ lớn PnL liên tục, không phải nhị phân thắng/thua) hoặc cost-sensitive classification (trọng số phạt nặng hơn cho miss các case thua lớn) — đây là 1 THỬ NGHIỆM MỚI, tách biệt, không phải chỉnh lại thử nghiệm này.

**Ý nghĩa cấp cao hơn:** tính tổng phiên 2026-07-05: domain map A-N (14 nhóm) hầu hết Reject, nhánh G2-as-strategy (4 biến thể entry/exit) toàn bộ Reject, và giờ cả 2 hướng leverage cao hơn theo Meadows (ML ensemble) cũng Reject — Random Forest thậm chí tệ hơn baseline. Đây là bằng chứng tích lũy rất mạnh rằng edge tìm được (nếu có) trên khung H1 XAUUSD với vốn/chi phí hiện tại là cực nhỏ hoặc không tồn tại theo mọi thiết kế đã thử.

**Liên quan:** analysis/test_group_p1_ml_ensemble.py, decision_log.md [2026-07-05]

---

## Nhóm Q (2026-07-05) — Kiểm tra lever chưa từng thử: SL hẹp hơn (capital-appropriate) — REJECTED, nhưng phát hiện quan trọng hơn về rủi ro vốn thật

**Bối cảnh:** phân tích lại constraint bằng đầy đủ market-truth (domain vật chất — "vốn thật luôn reframe từ backtest") phát hiện: **mọi test G2 từ đầu dự án đến giờ đều dùng cố định SL=2×ATR** — chưa từng kiểm tra con số này có phù hợp với $200 vốn thật hay không. Tính trực tiếp từ dữ liệu: ATR(14) H1 gần nhất = $23,15 → SL=2×ATR = $46,30 = **23,1% vốn $200 cho MỘT lệnh** (rủi ro rất cao, vượt xa mức 1-2%/lệnh thường khuyến nghị). Tính tương tự cho D1: ATR(14) D1 gần nhất ~$99,77 → SL=2×ATR D1 = $199,54 = **99,8% vốn $200** — gần như chắc chắn cháy tài khoản ở lệnh đầu tiên nếu chạm SL. **Đây là lý do quyết định KHÔNG pivot sang D1 với kiến trúc rủi ro hiện tại** (không phải vì "né tránh", mà vì tính toán trực tiếp cho thấy không khả thi).

**Test (`analysis/test_group_q1_g2_narrow_sl.py`, pre-registered):** giữ nguyên entry + exit "chốt khi đảo chiều xác nhận" (thiết kế tốt nhất từ Nhóm O2), CHỈ thu hẹp SL — test 4 mức: 0,25×/0,5×/1,0×/2,0×ATR.

| SL_MULT | SL thật hiện tại | % vốn $200 | PnL ròng TB | Win rate |
|---|---|---|---|---|
| 0,25 | $5,79 | 2,9% | $−0,190 | 25,6% |
| 0,5 | $11,57 | 5,8% | $−0,205 | 39,9% |
| 1,0 | $23,15 | 11,6% | $−0,260 | 53,2% |
| 2,0 (gốc) | $46,30 | 23,1% | $−0,337 | 60,3% |

**Kết quả: cả 4 mức đều âm** (permutation p=1,0000 cả 4 — tệ hơn gần như MỌI permutation ngẫu nhiên). SL hẹp hơn giảm được ĐỘ LỚN của lỗ trung bình (từ $−0,337 xuống $−0,190) nhưng KHÔNG đảo được dấu — xác nhận chắc chắn hơn nữa chẩn đoán của Nhóm O2: vấn đề là biên độ edge thật sự quá nhỏ, không phải do chọn sai độ rộng SL.

**Trạng thái: REJECTED — đóng hẳn toàn bộ nhánh G2-as-strategy** (nay đã test 11 biến thể riêng biệt: entry gốc, lọc mức tròn, 3 TP cố định, 2 model ML, 4 độ rộng SL — tất cả âm). Không còn lever hợp lý nào chưa thử cho riêng domain G2.

**Phát hiện ĐỘC LẬP quan trọng hơn cả kết quả chính (cần hành động bất kể tìm được edge hay không):** toàn bộ pipeline PnL của dự án (G2, K1, O1, O2, P) từ trước đến giờ dùng SL=2×ATR mà CHƯA TỪNG kiểm tra tính an toàn với $200 vốn thật — tại mức biến động hiện tại (2026), đây là rủi ro 23,1%/lệnh ở H1, và pivot sang D1 sẽ là ~99,8%/lệnh. Đây là 1 lỗ hổng kỷ luật rủi ro CẦN SỬA cho bất kỳ chiến lược nào (kể cả nếu tương lai tìm được edge dương) trước khi cân nhắc demo/live — xem `rule_corrections.md` [2026-07-05].

**Liên quan:** analysis/test_group_q1_g2_narrow_sl.py, rule_corrections.md [2026-07-05], decision_log.md [2026-07-05]

---

## Nhóm R (2026-07-05) — ML regression (thử nghiệm cuối trước khi dừng) — có vẻ "THÀNH CÔNG" ban đầu nhưng tự vỡ khi verify sâu, REJECTED

**Bối cảnh:** chẩn đoán từ Nhóm P (classifier nhị phân sai mục tiêu khi payoff bất đối xứng) gợi ý regression (dự đoán độ lớn PnL liên tục) mới là bài toán đúng. Test cuối cùng trước khi quyết định dừng tìm chiến lược H1.

**Phương pháp (`analysis/test_group_r1_ml_regression.py`):** giữ nguyên feature set/universe/split chronological của Nhóm P, đổi target sang continuous net_pnl. Test Linear Regression + Random Forest Regressor, pre-register 4 luật chọn (predicted>0, top 30%/20%/10%).

**Kết quả ban đầu (có vẻ thành công):** Linear Regression — không tổ hợp nào đạt tiêu chí. Random Forest Regressor — top 10% predicted (n=433): **PnL ròng TB=$+7,61, permutation p=0,0001** — vượt tiêu chí thành công đã đặt trước.

**Verify sâu (bắt buộc theo `ky-luat-van-hanh.md` — không tin ngay 1 con số đẹp) phát hiện 3 vấn đề khiến kết quả này KHÔNG dùng được:**
1. **Không phải phát hiện đa yếu tố thật.** Nếu bỏ hết ML, chỉ lọc đơn giản "top 10% `atr_pct`" (không dùng 4 feature còn lại), PnL gần như y hệt ($7,39 vs $7,61) — Random Forest chỉ đang tìm lại C1/C2 (volatility clustering, đã Confirmed từ lâu), không phải tương tác mới giữa các feature.
2. **Tập trung hoàn toàn vào 1 giai đoạn, không phải nhiều regime độc lập.** Toàn bộ 433 sự kiện nằm ở 2025 (n=112) và 2026 (n=321) — đúng giai đoạn biến động cực cao nhất lịch sử dự án (ATR D1 tới $293) — không phải bằng chứng bền vững qua nhiều điều kiện thị trường, chỉ là 1 lát cắt thời gian hẹp.
3. **Rủi ro đuôi thảm khốc với $200 vốn thật.** PnL nhỏ nhất trong đúng tập "thành công" này = **−$257,92 cho 1 lệnh** — vượt quá TOÀN BỘ vốn $200. Vì đang lọc đúng ATR cao nhất, SL=2×ATR ở nhóm này còn rộng hơn mức trung bình đã tính (23,1%/lệnh, xem Nhóm Q) — 1 lệnh thua trong tập này đủ cháy tài khoản thật.

**Trạng thái: REJECTED** — không phải vì permutation test thất bại (nó đã "qua"), mà vì kết quả tự vỡ dưới 3 lớp verify độc lập: không mới (trùng C1/C2), không bền vững (1 regime hẹp), và không khả thi với vốn thật (tail risk vượt 100% vốn). Đây là ví dụ cụ thể, mới, cho nguyên tắc đã có trong `ky-luat-van-hanh.md`: "một con số đẹp không tự chứng minh là đúng."

**Ý nghĩa cho quyết định dừng/tiếp tục:** đây là thử nghiệm cuối cùng hợp lý còn lại sau chẩn đoán Nhóm P. Nó KHÔNG mở ra hướng mới — chỉ tái xác nhận C1/C2 theo cách vòng vo, và bằng chứng rủi ro tail-risk cho thấy dù có "tín hiệu" gì đó ở vùng ATR cực cao, nó cũng không khai thác được an toàn với $200 vốn. Domain map A-N, nhánh G2 (11 biến thể), và giờ cả regression ML đều đã cạn.

**Liên quan:** analysis/test_group_r1_ml_regression.py, decision_log.md [2026-07-05]

---

## Nhóm S (2026-07-05) — Wick ratio như tín hiệu "tốc độ đóng Gulf of Evaluation" (Don Norman, dẫn xuất ĐÚNG chuỗi, khác G5) — REJECTED, nhưng đúng chiều NGƯỢC với suy luận, không phải vô nghĩa

**Bối cảnh:** Mduc chỉ ra khoảng trống — G5 (candlestick pattern) chỉ so khớp folklore (pin bar/engulfing), KHÔNG đi qua đúng chuỗi `domain-con-nguoi.md` quy định (bias tâm lý có tên → vỡ CHÍNH XÁC stage nào → signature đo được → test độc lập). Test này làm đúng chuỗi: bias = overreaction-rồi-correction (De Bondt & Thaler, Supported) → vỡ ở Stage 5-7 (tốc độ thị trường "đánh giá lại" 1 mức giá vừa đạt) → signature: `wick_ratio` (tỷ lệ bóng nến/toàn range, continuous, KHÔNG điều kiện S/R như G5) → dự đoán: wick trên dài → giá bị "đánh giá lại nhanh" trong bar → return bar sau ÂM (fade); wick dưới dài → return bar sau DƯƠNG (fade).

**Phương pháp (`analysis/test_group_s1_wick_gulf_evaluation.py`):** Giả thuyết 1 (tương quan Spearman, permutation test, lag 1-3, KHÔNG điều kiện S/R). Giả thuyết 2 (nếu có tín hiệu): R-multiple GỘP (trước phí, đo thuần chất lượng tín hiệu — áp dụng ngay phương pháp tách chiến lược/quản lý vốn vừa thống nhất) khi fade quintile wick cao nhất.

**Kết quả Giả thuyết 1 — có tín hiệu thật, nhưng NGƯỢC HƯỚNG suy luận:**

| Feature | Lag | Corr | p | Kỳ vọng |
|---|---|---|---|---|
| wick_ratio_up | 1 | +0,0071 | 0,095 | Âm (fade) |
| wick_ratio_down | 1 | **−0,0138** | **0,001** | Dương (fade) — SAI HƯỚNG |
| wick_ratio_up | 2 | **+0,0105** | **0,013** | Âm (fade) — SAI HƯỚNG |
| wick_ratio_down | 2 | **−0,0124** | **0,004** | Dương (fade) — SAI HƯỚNG |
| wick_ratio_up | 3 | +0,0064 | 0,135 | Âm (fade) |
| wick_ratio_down | 3 | **−0,0095** | **0,030** | Dương (fade) — SAI HƯỚNG |

4/6 tổ hợp có ý nghĩa thống kê — nhưng TẤT CẢ đều ngược hướng "fade"/đảo chiều mà suy luận Don Norman dự đoán. Wick dài dự báo **TIẾP DIỄN** theo hướng wick, không phải đảo chiều. Suy luận tâm lý ban đầu (wick dài = đánh giá lại nhanh = đảo chiều) **SAI VỀ HƯỚNG**, dù framework đúng khi chỉ ra wick_ratio là 1 signature đáng đo (có tương quan thật, effect size nhỏ nhưng nhất quán).

**Kết quả Giả thuyết 2 (R-multiple, fade theo đúng hướng đã hypothesize — nay biết sẽ yếu vì sai hướng ở G.thuyết 1):** Fade wick_up (short): R gộp=−0,015R, p=0,978 (không ý nghĩa). Fade wick_down (long): R gộp=+0,015R, p=0,022 (biên, cực nhỏ). Cả 2 KHÔNG đủ lớn để làm nền chiến lược — nhất quán với phát hiện sai hướng ở trên.

**Trạng thái: REJECTED cho hướng "fade" (đảo chiều) — nhưng phát hiện phụ đáng ghi nhận:** wick_ratio có tương quan thật (nhỏ) với hướng TIẾP DIỄN, không phải đảo chiều. Đây rất có thể là cùng cơ chế với continuation đã test và Reject dứt điểm ở Nhóm H (momentum ngắn hạn 1-3 bar, sống sót ban đầu nhưng rớt hẳn sau decluster) — không mở domain mới, chỉ tái xác nhận Nhóm H qua 1 feature khác (wick ratio thay vì volume).

**Giá trị của việc làm đúng chuỗi Seven Stages (dù kết quả Reject):** phát hiện ra suy luận tâm lý CÓ THỂ sai về HƯỚNG dù đúng về việc "có tín hiệu" — đây là thông tin khác hẳn "không có gì để tìm", và là lý do luôn phải test độc lập bằng data thay vì dừng ở suy luận (đúng nguyên tắc domain-con-nguoi.md tự nêu: "test signature đó độc lập bằng data, không giả định").

**Liên quan:** analysis/test_group_s1_wick_gulf_evaluation.py, decision_log.md [2026-07-05], references/domain-con-nguoi.md (skill market-truth)

**Cập nhật 2026-07-06 (re-test chi phí, `real_cost_and_account_type_report.md`):** tính lại R ròng wick_ratio_down qua 5 kịch bản chi phí (Standard $0,24 tới Raw/Zero tốt nhất $0,055-0,07). Ở kịch bản chi phí thấp nhất, R ròng LẬT DẤU dương (+0,0056R đến +0,0077R) — nhưng KHÔNG đạt ý nghĩa thống kê (p=0,157-0,226). Ở kịch bản neo theo bằng chứng thực nghiệm tốt nhất hiện có (spread ECN thô Dukascopy 2020 ~$0,40), vẫn âm. G2 (Nhóm Q) âm ở CẢ 5 kịch bản kể cả tốt nhất — đóng dứt điểm, xác nhận lại kết luận cũ.

**Cập nhật 2026-07-06 (đóng dứt điểm):** Mduc xác nhận sẽ chỉ dùng account type **Standard** khi live — loại bỏ ngay các kịch bản Raw/Zero (chưa bao giờ là kịch bản thật sẽ áp dụng). Kịch bản duy nhất còn liên quan (Standard $0,24) đã có sẵn: R ròng = **−0,0176R, p=0,9825**. **REJECTED cho mục đích chiến lược thực tế** — tương quan ở Giả thuyết 1 vẫn là 1 phát hiện thống kê thật, nhưng không đủ lớn để giao dịch được với chi phí Standard. Đóng dứt điểm Nhóm S.

---

## Nhóm T (2026-07-06) — Timeframe-aware: time series momentum ở D1, volume bar thay clock-bar

Sau khi hiểu rõ bản chất "timeframe" (`concept_timeframe_explained.md`), test 2 câu hỏi cụ thể còn mở, dùng dữ liệu ĐÃ CÓ SẴN (không cần Claude Code).

### T1 — Time series momentum (Moskowitz-Ooi-Pedersen, lookback 12 tháng/hold 1 tháng) ở D1 XAUUSD

**Phương pháp** (`analysis/test_group_t1_d1_timeseries_momentum.py`): resample D1 → return THÁNG (calendar month, non-overlapping — tránh lỗi decluster đã học ở Nhóm H). Tín hiệu tháng m = dấu tổng return 12 tháng trước. Permutation test (sign-flip, N=20000).

**Kết quả:** n=138 tháng (2015-2026). Return TB chiến lược = +0,546%/tháng, win=55,1%, **p=0,076 (KHÔNG đạt 0,05)**. Robustness qua lookback 6 tháng (p=0,064) và 24 tháng (p=0,063) — nhất quán về hướng/độ lớn (~0,55-0,63%/tháng) nhưng KHÔNG tháng nào đạt ý nghĩa. Split-half: 2014-2020 gần như phẳng (+0,038%/tháng, p=0,469), 2020-2026 mạnh hơn hẳn (+0,999%/tháng, p=0,045) — **đúng dấu hiệu confound-theo-regime đã học từ Nhóm R** …[câu đứt tại đây — nguyên văn phần sau bị ghi đè]

> **[TÁI DỰNG 2026-07-15 — không phải nguyên văn.** Đoạn từ đây tới đầu Nhóm X bị GHI ĐÈ (cùng sự cố ghi qua mount 12-13/7 với vết ở Nhóm Z6/Z7; ký tự lỗi tại đây là U+FFFD nằm sẵn trong file). Phần mất: cuối T1, toàn bộ T2 và toàn bộ Nhóm U. Nguyên văn không khôi phục được — không có backup. Nội dung dưới tái dựng từ `decision_log.md` entries 2026-07-06 (Nhóm T, Nhóm U) + `confirmed_mechanisms_catalog.md` mục S/U. Không có "Nhóm V" độc lập nào từng tồn tại — test V1 nằm trong mục cập nhật của Nhóm L.**]**

**Trạng thái T1 (tái dựng): Unknown — KHÔNG Confirm.** p=0,076 toàn mẫu (sát nhưng không đạt 0,05); phần "gần đạt ý nghĩa" chỉ nằm ở nửa mẫu gần đây — đúng dạng confound-theo-regime đã học từ Nhóm R.

### T2 — Volume bar thay clock-bar (tái dựng)

Tương quan wick_ratio biến mất trên volume-bar; xuất hiện 1 pattern R gộp có ý nghĩa ở phía short (p=0,008) nhưng dữ liệu M1 chỉ có 3,4 tháng (1 giai đoạn cực đoan đã biết) — không đủ phân biệt hiệu ứng thật với đặc thù giai đoạn. **Trạng thái: Unknown — KHÔNG Confirm.** Giới hạn thật là DỮ LIỆU (M1 quá ngắn), dẫn tới việc kéo M1 lịch sử dài hơn (`prompt_claude_code_pull_longer_m1_history.md`, archive). Script: `analysis/test_group_t2_volume_bars.py`.

---

## Nhóm U (2026-07-06) — Replication wick_ratio_down ở M15/M30 — [TÁI DỰNG TOÀN MỤC từ decision_log 2026-07-06, nguyên văn bị ghi đè]

- Chi phí/R tính TRƯỚC khi test tín hiệu: M15=1,32%, M30=1,14% (tệ hơn H1 2,2-2,5x, xa mức thảm họa M1 5,79%).
- wick_ratio_down lặp lại độc lập ở M15 (+0,0165R, p=0,0165) gần giống H1 (+0,0152R, p=0,0215), 2 mẫu chỉ overlap 1 phần → tại thời điểm đó nâng lên "Confirmed: micro-edge thật". M30 yếu hơn (p=0,089, không đạt).
- NHƯNG R ròng ÂM RÕ ở CẢ 3 khung (H1/M15/M30) với chi phí Standard $0,24 (p≈1,0) → đóng dứt điểm cho mục đích giao dịch thực tế.
- **Lưu ý 2026-07-07 (Z5/Z5b):** kết luận "edge thật" nói trên sau đó bị ĐẢO NGƯỢC — permutation-vs-zero không đủ, đối chiếu placebo cùng domain cho thấy replication M15 nhiều khả năng chỉ lặp lại CÙNG artifact drift một chiều (xem Nhóm Z5/Z5b + `confirmed_mechanisms_catalog.md` mục S).
- **Liên quan:** `m15_m30_cost_first_and_signal_report.md` (archive), `analysis/test_group_u1_wick_m15_m30.py`, `decision_log.md` 2026-07-06.

---

## Nhóm X (2026-07-06) — Test ý tưởng "EA tự nhận diện regime + đa chiến lược" của Mduc — KHÔNG bổ trợ như kỳ vọng, và không vượt qua kỷ luật domain/pattern/constraint

**Bối cảnh:** Mduc đề xuất ý tưởng EA tự nhận diện loại thị trường, có nhiều phương pháp, tự chọn phương pháp khớp regime. Áp 3 lăng kính trước khi test bất kỳ code nào: vật chất (kho "mảnh ghép" đã Confirmed hiện chỉ có 2 tín hiệu hướng yếu — G2, wick_ratio_down — không phải 1 danh mục chiến lược đa dạng để route giữa chúng); thị trường (nếu build, phải hỏi 2 tín hiệu này có thật sự "bổ trợ" — mạnh ở regime khác nhau — hay chỉ đang cưỡi chung 1 domain đã biết là volatility clustering C1/C2); con người (quyết định kiến trúc hệ thống — Meadows tier cấu trúc hệ thống — chỉ có giá trị nếu có đủ "linh kiện" chất lượng để lắp, nếu không sẽ là lỗi thiết kế đi trước tồn kho).

### X1 — Regime complementarity (in-sample, chia tercile theo tỷ lệ ATR/median-200)

**Phương pháp** (`analysis/test_group_x1_regime_complementarity.py`): regime = ATR(14) hiện tại / median ATR(14) rolling-200 TRƯỚC ĐÓ (shift tránh look-ahead), chia 3 tercile theo phân vị (q33=0,878, q66=1,121). G2 và wick_ratio_down giữ NGUYÊN logic gốc (Nhóm Q1, S1), chỉ báo cáo R gộp riêng TỪNG tercile.

**Kết quả:**

| Tín hiệu | Tercile THẤP | Tercile TRUNG BÌNH | Tercile CAO |
|---|---|---|---|
| G2 (fade, vol thấp) | n=1947, R=−0,0421R, p=0,9675 | n=1432, R=−0,0356R, p=0,9610 | n=1006, R=+0,0237R, p=0,1085 |
| wick_ratio_down | n=3789, R=+0,0105R, p=0,271 | n=3657, R=+0,0185R, p=0,0695 | n=3516, R=+0,0219R, **p=0,0120** |

**Phát hiện — KHÔNG đúng giả thuyết "bổ trợ" ban đầu:** giả thuyết pre-registered là 2 tín hiệu mạnh ở regime KHÁC NHAU (bổ trợ thật). Kết quả thực tế: CẢ 2 đều cùng xu hướng mạnh lên ở tercile biến động CAO, yếu/âm ở tercile thấp/trung bình — không phải "công cụ khác nhau cho regime khác nhau" mà là "cả 2 cùng phụ thuộc 1 điều kiện gate chung" (biến động cao).

### X2 — Walk-forward chronological (kiểm tra kỷ luật, tránh "garden of forking paths" sau nhiều lần cắt dữ liệu trong phiên này)

**Phương pháp** (`analysis/test_group_x2_walkforward_confirm.py`): chia H1 THEO THỜI GIAN — train 2017-2021 (học ngưỡng quintile wick + ngưỡng tercile-cao TRÊN TRAIN), test 2022-2026 (áp NGUYÊN ngưỡng đã học, không tính lại).

**Kết quả:**

| Giai đoạn | wick_ratio_down đơn lẻ | wick_ratio_down + regime cao |
|---|---|---|
| Train 2017-2021 | n=5685, R=+0,0055R, p=0,2995 | n=1821, R=+0,0062R, p=0,3250 |
| Test 2022-2026 (out-of-sample) | n=5075, R=+0,0255R, **p=0,0145** | n=1677, R=+0,0322R, **p=0,0120** |

**Diễn giải áp dụng đúng bài học đã có từ Nhóm T1 (không lặp lại sai lầm cũ):** chiều hướng "thêm filter regime cao → cải thiện nhẹ" LẶP LẠI nhất quán ở cả train và test (từ +0,0055→+0,0062 ở train, +0,0255→+0,0322 ở test) — đây là điểm tích cực thật. NHƯNG độ lớn/ý nghĩa toàn bộ tín hiệu wick_ratio_down bản thân nó khác nhau ~5 lần giữa 2 nửa (train p=0,30 không ý nghĩa; test p=0,0145 có ý nghĩa) — đúng dạng "quy tập trung theo 1 giai đoạn" mà Nhóm T1 đã dạy phải gắn nhãn Unknown, KHÔNG phải Confirm, dù p<0,05 xuất hiện. 2022-2026 là giai đoạn biến động/tăng giá gold ngoại lệ trong lịch sử (chiến tranh Nga-Ukraine 2022, khủng hoảng ngân hàng 2023, rally lên $3000+) — hoàn toàn có thể đây là 1 giai đoạn cụ thể đang tình cờ ủng hộ tín hiệu, không phải bằng chứng nó sẽ ổn định trong tương lai.

**Cảnh báo multiple-comparisons:** phiên này đã cắt dữ liệu qua nhiều lớp (O1, P1, R1, W1, X1, X2) — 1-2 ô p<0,05 xuất hiện giữa nhiều tổ hợp không tự động là bằng chứng mạnh (chưa hiệu chỉnh Bonferroni cho toàn bộ số lần cắt đã thử trong phiên).

**Trạng thái: Unknown/Promising — CÙNG HẠNG với Nhóm W, không phải Confirm, không phải Reject dứt điểm.** Không đủ để Confirm (bất ổn định qua thời gian, chưa qua placebo domain/pattern/constraint để loại trừ khả năng đây chỉ là C1/C2 volatility clustering mặc áo khác), nhưng cũng không Reject (chiều hướng nhất quán, không ngẫu nhiên rõ ràng).

**Ý nghĩa cho ý tưởng gốc của Mduc (EA tự nhận diện regime + đa chiến lược):** ý tưởng có logic đúng ở mức khái niệm (Meadows: điều chỉnh theo regime là đòn bẩy hệ thống thật), nhưng khi soi vào dữ liệu thực: (1) 2 tín hiệu hiện có KHÔNG bổ trợ theo kiểu "khác regime, khác công cụ" như hình dung ban đầu — chúng cùng phụ thuộc 1 gate (biến động cao); (2) toàn bộ danh mục "mảnh ghép" đã Confirmed trong dự án vẫn chỉ có 2 tín hiệu hướng YẾU, cả 2 đều âm ròng sau chi phí Standard ở mọi khung đã test — chưa đủ "tồn kho" chất lượng để 1 hệ thống route-theo-regime phát huy giá trị. Xây kiến trúc phức tạp (nhận diện regime + đa chiến lược) trước khi có đủ chiến lược thật để route giữa chúng là lỗi thiết kế đi trước tồn kho (đúng logic Lego: không mảnh ghép chất lượng thì không có gì để lắp, dù khung lắp ráp có khéo đến đâu).

**Liên quan:** `analysis/test_group_x1_regime_complementarity.py`, `analysis/test_group_x2_walkforward_confirm.py`, `analysis/results_group_x2_walkforward_confirm.txt`, decision_log.md [2026-07-06], `feedback_xauusd_domain_pattern_constraint.md`.

---

## Nhóm Y (2026-07-07) — Sửa mâu thuẫn logic: đi tìm mảnh ghép mới (longer hold period, theo Mesfin 2026) — tìm thật, nhưng chết dưới placebo

**Bối cảnh:** Mduc chỉ ra đúng: kết luận "chưa đủ mảnh ghép" (Nhóm X) mà không đi tìm tiếp là tự mâu thuẫn. Rà lại: "đóng dứt điểm" trước đó chỉ áp dụng cho các giả định ĐÃ THỬ (REVERSAL_WINDOW=5 bar cố định xuyên suốt Nhóm S/U/W/X) — CHƯA thử hướng mà chính paper độc lập Mesfin (2026, arXiv:2605.04004) chỉ rõ: trong 14 signal family OHLCV họ test, 2 "positive control" duy nhất hoạt động dùng THỜI GIAN GIỮ LỆNH DÀI HƠN (12-15 bar/60-75 phút), không phải 1-6 bar như dự án này đang dùng khắp nơi.

**X1 (`analysis/test_group_y1_longer_hold.py`):** giữ nguyên logic wick_ratio_down (S1), chỉ đổi REVERSAL_WINDOW từ 5 → {10,12,15,20} theo đúng khuyến nghị Mesfin.

**Kết quả ban đầu (rất đẹp — CẢNH GIÁC ngay theo `ky-luat-van-hanh.md`):** R gộp và R ròng tăng MẠNH theo độ dài giữ lệnh — window=12: R ròng=+0,0190R, p=0,043; window=15: +0,0330R, p=0,0035; window=20: +0,0600R, p<0,0001. Nhìn thoáng qua: "đã tìm ra mảnh ghép mới".

**Y2 — Placebo bắt buộc trước khi tin (`analysis/test_group_y2_placebo_longhold.py`):** long NGẪU NHIÊN (không điều kiện wick_ratio gì cả), cùng n=11.000, cùng windows. Kết quả: **gần như giống hệt tín hiệu thật ở MỌI window** (window=20: placebo R gộp=+0,0923R vs tín hiệu +0,0928R; window=15: +0,0700R vs +0,0658R; window=12: +0,0510R vs +0,0518R).

**Trạng thái: REJECTED dứt điểm — đây là domain đã biết (xu hướng tăng dài hạn của gold, đặc biệt 2022-2026) mặc áo khác, KHÔNG phải constraint riêng của wick_ratio_down.** Cơ chế: SL=2×ATR (giới hạn lỗ cứng) + thoát theo thời gian (không giới hạn lãi) trong 1 thị trường có drift dương trung bình → BẤT KỲ lệnh long nào giữ càng lâu càng có R kỳ vọng dương, không liên quan gì đến wick ratio. Đây là placebo sạch nhất, dứt khoát nhất trong toàn dự án (2 số gần như trùng khớp tới 3 chữ số thập phân).

**Ý nghĩa:** (1) kỷ luật domain/pattern/constraint hoạt động đúng như thiết kế — bắt được ngay 1 "phát hiện" nhìn rất đẹp trước khi báo cáo sai; (2) xác nhận lại: KHÔNG phải "hết ý tưởng nên dừng", mà "đã thử ý tưởng có căn cứ ngoài tốt nhất hiện có (Mesfin) bằng dữ liệu ĐANG CÓ, và nó chết"; (3) để tìm mảnh ghép mới thật, cần DỮ LIỆU MỚI (M1 hiện chỉ có 3,4 tháng — quá hẹp để test dollar-bar/imbalance-bar qua nhiều regime như Nhóm T2 đã vướng) — đây là giới hạn vật chất (dữ liệu), không phải giới hạn ý tưởng. Đã soạn prompt Claude Code kéo M1 lịch sử dài hơn để mở lại hướng volume/dollar/imbalance-bar đúng cách.

**Liên quan:** `analysis/test_group_y1_longer_hold.py`, `analysis/test_group_y2_placebo_longhold.py`, `analysis/results_group_y2_placebo_longhold.txt`, `feedback_xauusd_domain_pattern_constraint.md`, `prompt_claude_code_pull_longer_m1_history.md`.

---

## Nhóm Z (2026-07-07) — Test khoảng trống lớn nhất từ landscape research: mean-reversion RSI/Bollinger — REJECTED, tệ hơn cả placebo ngẫu nhiên

**Bối cảnh:** `research_trading_methods_landscape.md` chỉ ra mean-reversion RSI/Bollinger là khoảng trống thật duy nhất còn lại chưa test trực tiếp trên XAUUSD H1 (mọi domain khác đều đã có dấu vết trong catalog). Test ngay để trả lời "sau research có thêm mảnh ghép nào không".

**Phương pháp** (`analysis/test_group_z1_rsi_bollinger_meanreversion.py`): RSI(14) 70/30 và Bollinger(20, 2 std) — tham số chuẩn phổ biến nhất, KHÔNG tự ý tối ưu. Fade tại close bar tín hiệu, SL=2×ATR, thoát 5 bar/đảo chiều (đúng phương pháp luận S1/U1/W1/X1). Bắt buộc so sánh với placebo (random cùng hướng, cùng n) trước khi tin bất kỳ số nào — bài học Nhóm Y.

**Kết quả:**

| Tín hiệu | n | R gộp | p |
|---|---|---|---|
| RSI>70 → short | 4211 | −0,0614R | 1,0000 |
| RSI<30 → long | 2773 | −0,0156R | 0,8745 |
| Close>BB_upper → short | 3545 | −0,0243R | 0,9545 |
| Close<BB_lower → long | 2975 | +0,0013R | 0,4540 |

**Placebo (random cùng hướng, cùng n):** short ngẫu nhiên R=−0,0290R (RSI>70 short THỰC TẾ TỆ HƠN random: −0,0614 vs −0,0290); long ngẫu nhiên R=+0,0317R/+0,0322R (p=0,018/0,0135 — có drift dương chung do xu hướng tăng dài hạn gold, giống bài học Nhóm Y) — nhưng RSI<30 long (−0,0156R) và BB long (+0,0013R) đều THẤP HƠN RÕ RỆT so với random long cùng n. Nghĩa là: điều kiện hóa theo RSI/Bollinger không chỉ "không thêm giá trị" mà còn **làm cho kết quả TỆ HƠN** so với việc long/short ngẫu nhiên cùng hướng.

**Diễn giải:** đúng lúc RSI/Bollinger báo "quá mua/quá bán", XAUUSD H1 có xu hướng TIẾP DIỄN mạnh hơn mức trung bình (không đảo chiều như tiền đề mean-reversion giả định) — khớp với phát hiện cũ F3 (tự tương quan dấu) chỉ đúng ở QUY MÔ return 1-bar kế tiếp, không mở rộng thành "extreme oscillator value → đảo chiều" ở quy mô 5-bar.

**Trạng thái: REJECTED dứt điểm, bằng chứng mạnh hơn 1 permutation test thường (so sánh trực tiếp với placebo cùng điều kiện, không chỉ so p>0,05).** Đây là khoảng trống DUY NHẤT được `research_trading_methods_landscape.md` gắn cờ "đáng thử nhất" — nay đã đóng.

**Ý nghĩa cho câu hỏi "sau research có thêm mảnh ghép chưa":** KHÔNG. Landscape research (mục đích: khảo sát, không sinh bằng chứng mới) + test theo dõi ngay khoảng trống nó chỉ ra (Nhóm Z) → không tạo thêm mảnh ghép nào. Toàn bộ danh mục Confirmed của dự án vẫn dừng ở: A1/A3 (thời gian), E3 (trigger), G2 + wick_ratio_down (hướng, cả 2 net âm), C1/C2 (rủi ro/sizing) — không đổi.

**Liên quan:** `analysis/test_group_z1_rsi_bollinger_meanreversion.py`, `analysis/results_group_z1_rsi_bollinger_meanreversion.txt`, `research_trading_methods_landscape.md`, `feedback_xauusd_domain_pattern_constraint.md`.

---

## Nhóm Z2 (2026-07-07) — Test "quản lý lệnh động" (breakeven/trailing/chốt 1 phần) trên wick_ratio_down — không cải thiện, 1 biến thể còn tệ hơn

**Bối cảnh:** Mduc hỏi đúng chỗ: bộ quy tắc quản lý lệnh định soạn có căn cứ hay chỉ là "base" thông thường? Trả lời trung thực bằng cách TEST trước, không soạn ra rồi mới biết.

**Phương pháp** (`analysis/test_group_z2_trade_management_rules.py`): giữ nguyên entry (wick_ratio_down quintile 80%, dùng logic S1), test 3 biến thể quản lý phổ biến so với baseline (SL=2×ATR cố định, thoát dao chiều/5-bar):
- A: dời SL về hòa vốn sau khi lãi ≥1R.
- B: trailing SL 1×ATR sau khi lãi ≥1R.
- C: chốt 50% khối lượng tại +1R, nửa còn lại giữ SL gốc.

**Kết quả:**

| Biến thể | R gộp | R ròng |
|---|---|---|
| Baseline | +0,0152R | −0,0176R |
| A (breakeven) | +0,0158R | −0,0169R |
| B (trailing) | +0,0153R | −0,0174R |
| C (chốt 1 nửa) | **−0,0106R** | −0,0434R |

**Diễn giải:** A và B thay đổi không đáng kể so với baseline (chênh lệch nằm trong nhiễu, ~0,0005-0,0006R) — "kinh nghiệm phổ biến" (breakeven/trailing) không chứng minh được cải thiện gì trên tín hiệu này. C làm TỆ ĐI rõ rệt — có thể vì tín hiệu vốn yếu, chốt sớm 1 nửa tại +1R trong khi nửa còn lại vẫn chịu rủi ro SL đầy đủ triệt tiêu phần "để chạy" vốn cần thiết để bù lại tỷ lệ thắng dưới 50%.

**Kết luận:** không có bằng chứng nào ủng hộ thêm quản lý lệnh động phức tạp cho tín hiệu này — dùng đúng quy tắc ĐÃ TEST (baseline cố định) là lựa chọn có căn cứ nhất, không phải vì "đơn giản là default" mà vì đây là kết quả sau khi thực sự so sánh.

**Liên quan:** `analysis/test_group_z2_trade_management_rules.py`, `analysis/results_group_z2_trade_management_rules.txt`.

---

## Nhóm Z3 (2026-07-07) — Test R:R cố định 1:2/1:3 trên wick_ratio_down — KHÔNG tốt hơn quy tắc thoát động đã dùng

**Bối cảnh:** Mduc hỏi có thể làm R:R ~1:2 hoặc 1:3 không. Trước đây Nhóm Q (G2, item 3-5) chỉ thử TP=1,0-2,0×ATR với SL=2×ATR (R:R tối đa 1:1) — CHƯA từng thử TP LỚN HƠN SL thật (1:2/1:3). Test mới, giữ nguyên cửa sổ 5-bar (không mở rộng, tránh lặp lại vấn đề drift dài hạn đã học ở Nhóm Y).

**Kết quả (so với baseline thoát động đã dùng xuyên suốt dự án: R gộp=+0,0152R, R ròng=−0,0176R):**

| R:R | R gộp | R ròng |
|---|---|---|
| 1:1 (TP=SL) | −0,0030R (p=0,67) | −0,0357R |
| 1:2 | +0,0120R (p=0,043) | −0,0208R |
| 1:3 | +0,0111R (p=0,065) | −0,0217R |

**Kết luận: KHÔNG biến thể R:R cố định nào (1:1, 1:2, 1:3) tốt hơn quy tắc thoát ĐỘNG đã dùng (thoát khi đảo chiều xác nhận hoặc hết 5 bar, không có TP cứng)** — cả về R gộp lẫn R ròng, baseline động vẫn thắng. Đặt mục tiêu R:R cố định không cải thiện gì cho tín hiệu này, nhất quán với lý do dự án đã chuyển sang thoát động thay vì TP cứng từ Nhóm Q.

**Giới hạn cần biết:** chỉ test trong đúng cửa sổ 5-bar cũ — nếu mở rộng cửa sổ để TP 1:2/1:3 có nhiều cơ hội chạm hơn, phải làm lại placebo (bài học Nhóm Y) trước khi tin bất kỳ cải thiện nào xuất hiện.

**Liên quan:** `analysis/test_group_z3_fixed_rr_targets.py`, `analysis/results_group_z3_fixed_rr_targets.txt`.

---

## Nhóm Z4 (2026-07-07) — Mã hóa đúng ý "tiếp tục theo dõi, giữ lệnh nếu đà còn tốt" thành quy tắc test được — chết dưới placebo, cùng lý do Nhóm Y

**Bối cảnh:** Mduc làm rõ ý R:R 1:2/1:3 không phải TP cứng mà là tiếp tục theo dõi/quản lý lệnh hướng tới mục tiêu lớn hơn nếu đà còn tốt. Mã hóa thành quy tắc pre-registered: sau checkpoint 5-bar gốc, nếu đang lãi VÀ đà còn tăng (close hiện tại > close 2 bar trước), tiếp tục giữ (kiểm tra lại mỗi bar), tối đa 15 bar; thoát ngay khi đà yếu đi hoặc chạm SL.

**Kết quả (nhìn thoáng qua rất hứa hẹn):** wick_ratio_down + extend-if-momentum: R gộp=+0,0286R (p<0,0001), R ròng=−0,0042R (gần hòa vốn, tốt hơn nhiều baseline −0,0176R) — nhìn có vẻ đã tìm ra cách "cứu" tín hiệu.

**Placebo bắt buộc (bài học Nhóm Y — không tin số đẹp trước khi so với random):** long NGẪU NHIÊN (không điều kiện wick_ratio) áp DÚNG quy tắc extend y hệt: R gộp=+0,0392R — **CAO HƠN CẢ tín hiệu thật**, R ròng=+0,0061R (dương, dù không ý nghĩa).

**Kết luận: chết dưới placebo, đúng cùng lý do Nhóm Y.** Quy tắc "giữ lệnh nếu đà còn tăng" không phải giá trị đặc thù của wick_ratio_down — nó chủ yếu bắt được xu hướng tăng dài hạn chung của gold (2017-2026, đặc biệt 2022-2026) qua cơ chế "để lệnh thắng chạy trong thị trường có drift dương". Placebo ngẫu nhiên còn làm TỐT HƠN tín hiệu thật — nghĩa là điều kiện wick_ratio_down ở đây không thêm giá trị, thậm chí hơi pha loãng 1 chiến lược "cứ long và giữ nếu đà tốt" thuần túy.

**Ý nghĩa quan trọng:** ý tưởng "theo dõi liên tục, giữ nếu đà tốt" tự nó không sai về mặt khái niệm quản lý lệnh — nhưng khi mã hóa và test đúng cách, hóa ra đây chính là 1 phiên bản khác của "time-series momentum/trend-following dài hạn" mà dự án đã test riêng (T1, p=0,076, không đạt ý nghĩa) — không phải 1 kỹ thuật quản lý lệnh bổ trợ cho wick_ratio_down, mà là 1 cược khác hẳn (xu hướng chung của gold) đội lốt dưới tên "quản lý lệnh".

**Liên quan:** `analysis/test_group_z4_extend_if_momentum.py`, `analysis/results_group_z4_extend_if_momentum.txt`, Nhóm Y (`hypotheses_to_test.md`), Nhóm T1.

---

## Nhóm Z5/Z5b (2026-07-07) — Áp DÚNG bài học Nhóm Y/Z4 ngược lại cho chính wick_ratio_down gốc — ĐẢO NGƯỢC kết luận "Confirmed" của Nhóm S

**Bối cảnh:** Mduc chỉ ra tôi đang "áp cứng tư duy EA" và rằng backtest chỉ tìm ra pattern, không phải cứ có pattern là hiểu đúng cơ chế — phải hiểu cơ chế hoạt động thật thì thủ công mới hiệu quả. Điều này khiến tôi soát lại: MỌI permutation test dùng ở Nhóm S/U (nơi wick_ratio_down được Confirm) chỉ kiểm "R có khác 0 không", KHÔNG bao giờ đối chiếu với placebo cùng domain (random long, cùng cơ chế thoát 5-bar) — đúng loại lỗi mà Nhóm Z4 vừa lộ ra ở biến thể "extend". Nếu Z4 (biến thể mở rộng) chết dưới placebo vì bắt được drift chung, rất có thể baseline gốc (Nhóm S) cũng vậy — chưa từng bị test theo cách này.

**Test 1 (`test_group_z5_wickratio_own_placebo.py`):** đặt đúng baseline gốc S1 (cửa sổ 5-bar, quintile 80%, n=11005, R gộp=+0,0152R) cạnh placebo random-long cùng n, cùng cơ chế thoát, lặp lại 6 seed — placebo dao động quanh mức tương đương hoặc cao hơn signal thật ở phần lớn seed.

**Test 2 (`test_group_z5b_placebo_distribution.py`), quyết định:** dựng phân phối null ĐẦY ĐỦ N=200 draw "random long, đúng n=11005, cùng cơ chế thoát 5-bar":

- Placebo: mean +0,0250R, median +0,0252R
- wick_ratio_down THẬT: +0,0152R → **percentile 5,5** trong phân phối null này — 94,5% lượt random long cùng cơ chế còn cho R gộp cao hơn tín hiệu "Confirmed".

**Kết luận: ĐẢO NGƯỢC Nhóm S.** wick_ratio_down KHÔNG có giá trị đặc thù ngoài việc nó là tín hiệu long 100% một chiều trong giai đoạn gold có drift tăng mạnh (2017-2026, đặc biệt 2022-2026) — game hệt lý do Nhóm Y/Z4 đã Reject. Nguyên nhân gốc rễ: nguyên tắc "phải đối chiếu placebo cùng domain" (đã áp dụng đúng cho G1, Y, Z1, Z4) chưa từng được áp dụng cho chính baseline gốc của wick_ratio_down khi nó được Confirm ở Nhóm S — lỗi tồn tại ~2 ngày dự án qua nhiều "kết luận đóng" (S, U, W, X) trước khi bị phát hiện.

**Hệ quả dây chuyền (chưa re-test riêng, chỉ flag rủi ro):** Nhóm U (replication M15) nhiều khả năng chỉ lặp lại CÙNG artifact drift ở khung khác, không phải bằng chứng độc lập; Nhóm W (cascade) và Nhóm X (regime complementarity) đều dùng wick_ratio_down làm thành phần hướng — kết luận của cả 2 cần đọc lại với lưu ý này.

**Liên quan:** `analysis/test_group_z5_wickratio_own_placebo.py`, `analysis/test_group_z5b_placebo_distribution.py`, `confirmed_mechanisms_catalog.md` mục S (đã cập nhật).

---

## Nhóm Z6 (2026-07-07) — Áp dụng cùng phép kiểm cho G2 (tín hiệu hướng còn lại) — Reject dứt điểm hơn cả wick_ratio_down

**Bối cảnh:** Sau khi wick_ratio_down đảo ngược, G2 là tín hiệu hướng DUY NHẤT còn lại trong catalog (dù đã Reject ở mục Q khi test làm chiến lược độc lập, nhưng Reject đó cũng chỉ dùng permutation-vs-zero, chưa test placebo cùng domain). G2 về lý thuyết ít rủi ro hơn wick_ratio_down vì nó CÂN BẰNG long/short (fade cả swing-high lẫn swing-low), nên không hấp thụ trọn vẹn drift một chiều — cần kiểm chứng thay vì suy luận suông.

**Phương pháp (`analysis/test_group_z6_g2_placebo_check.py`):** lấy đúng tập entry G2 gốc (swing bị phá + tick_volume thấp hơn median, n=4400, long/short=2008/2392), chạy qua đúng cơ chế SL=2×ATR/thoát-khi-đảo-chiều-hoặc-5-bar. Placebo: N=200 draw random bar (không điều kiện volume/swing thật), GIỮ ĐÚNG tỷ lệ long/short 2008/2392, cùng cơ chế thoát.

**Kết quả:**
- G2 thật: R gộp TB=−0,0211R (win rate 62,5% nhưng R …[câu đứt tại đây — nguyên văn phần sau bị ghi đè]

> **[TÁI DỰNG 2026-07-15 — không phải nguyên văn.** Đoạn từ đây tới đầu Nhóm Z7 bị GHI ĐÈ khi mục Nhóm CAL được ghi nhầm vào giữa thân Z6/Z7 (ghi qua mount 12-13/7; phát hiện + sửa 15/7: dời khối CAL về sau Z7b, trước Nhóm LIQ). Nguyên văn không khôi phục được — không có backup. Nội dung dưới tái dựng từ `decision_log.md` entry 2026-07-07 (Nhóm Z5/Z5b/Z6 và Z7/Z7b) + `confirmed_mechanisms_catalog.md` mục Z6/Z7.**]**

- Placebo N=200 (random bar, GIỮ ĐÚNG tỷ lệ long/short 2008/2392, cùng cơ chế thoát): mean +0,0022R, median +0,0017R.
- G2 thật nằm ở **percentile 0** — thấp hơn TOÀN BỘ 200 lượt random.

**Kết luận (tái dựng): Reject dứt điểm hơn cả wick_ratio_down.** G2 vốn cân bằng long/short (fade cả 2 hướng) nên ít bị lộ drift một chiều hơn wick_ratio_down, nhưng kết quả cho thấy filter "volume thấp" đang chọn ra đúng những cú phá vỡ có xu hướng ĐI TIẾP mạnh hơn trung bình — bất lợi trực tiếp cho chiến lược fade, tệ hơn ngẫu nhiên chứ không chỉ "không có edge". (Lưu ý verify raw code 2026-07-08: cơ chế thoát của placebo có 1 xấp xỉ nhỏ đã biết so với tín hiệu thật — chi tiết `confirmed_mechanisms_catalog.md` mục Z6; không đủ lật kết luận vì percentile 0/200 quá cực đoan.)

**Liên quan:** `analysis/test_group_z6_g2_placebo_check.py`, `confirmed_mechanisms_catalog.md` mục Z6, `decision_log.md` 2026-07-07.

---

## Nhóm Z7 (2026-07-07) — G2-continuation: đi THEO breakout thay vì fade (cùng entry set Z6) — đóng dứt điểm sau verify sâu

**Bối cảnh (tái dựng — phần mở đầu gốc bị ghi đè, xem khối tái dựng ở Nhóm Z6):** Reject của Z6 gợi ý hướng NGƯỢC — nếu fade breakout thua cả random thì đi THEO breakout (continuation) trên cùng entry set (swing bị phá + volume thấp hơn median) có thể có giá trị thật. Test sơ bộ (`analysis/test_group_z7_g2_continuation.py`) cho kết quả ấn tượng nhất từng đo trong dự án — và đúng vì thế phải verify sâu trước khi tin (bài học Nhóm R/Z4/S).

**Kết quả** ban đầu: **R gộp TB=+0,0336R, percentile 100/200 dưới placebo** — con số lớn nhất từng đo trong dự án, vượt hẳn cả wick_ratio_down (+0,0152R, sau này bị Reject).

**Z7b (`test_group_z7b_continuation_verify.py`) — 3 kiểm tra bổ sung, đúng loại đã bắt được Nhóm R/Nhóm X trước đây:**

1. **Tập trung theo thời gian:** 4/9 năm ÂM (2021, 2022, 2024, 2025); toàn bộ edge nằm ở 2017-2020 + 2023. Số trade sụp đổ về gần 0 ở năm gần đây (146→15→0) vì filter "volume < median TOÀN MẪU" tự nó ngừng kích hoạt khi volume cấu trúc tăng theo thời gian — **kể cả nếu edge lịch sử có thật, nó không còn giao dịch được ở hiện tại.**
2. **Outlier/tail:** loại bỏ top 1% lệnh thắng lớn nhất (44/4400 lệnh, R từ 4,25 đến 5,86 — các cú sốc lớn ≤5 bar) → R gộp LẬT DẤU từ +0,0336R xuống −0,0048R. Toàn bộ "edge" nằm gọn trong 44 lệnh outlier cực đoan — đúng mẫu hình đã giết Nhóm R (ML regression).
3. **Split-half:** nửa đầu (2017-2021) percentile 100/200 (vượt mọi placebo); nửa sau (2021-2026, mẫu gần với hiện tại nhất) chỉ percentile 78/200 — **không phân biệt được với ngẫu nhiên.**

**Kết luận: ĐÓNG DỨT ĐIỂM, không theo đuổi.** Cả 3 lớp kiểm tra độc lập đều báo động cùng lúc — không phải 1 dấu hiệu đơn lẻ có thể bỏ qua. Bài học phương pháp bổ sung (mới, chưa từng gặp dạng này): **1 filter định nghĩa theo "so với median TOÀN MẪU LỊCH SỬ" có thể tự "hết hạn" theo thời gian nếu biến số nền (ở đây là volume) có xu hướng cấu trúc tăng/giảm dài hạn** — ngay cả khi không có gì sai về mặt thống kê ở thời điểm phát hiện, filter đó có thể ngừng phản ánh đúng ý nghĩa gốc ("bất thường so với chuẩn") khi áp cho giai đoạn sau. Cần kiểm tra tính ổn định của NGƯỠNG FILTER theo thời gian, không chỉ tính ổn định của KẾT QUẢ.

**Liên quan:** `analysis/test_group_z7_g2_continuation.py`, `analysis/test_group_z7b_continuation_verify.py`, `ea_reject_reclassification_for_manual.md` mục 2.2 (giả thuyết gốc, nay đã đóng).

## Nhóm CAL — Calibration của tầng đọc AI (mở 2026-07-12, FORWARD-ONLY, cross-asset)

**Khác mọi nhóm trước: đối tượng test không phải thị trường mà là CHÍNH AI (Cowork) — process-level, áp dụng chung XAUUSD + BTC (field `asset` trong memo log).** Bối cảnh: Mduc chỉ ra constraint thật 2026-07-12 — Tầng 3 "con người+AI đọc" nhưng người không có nền trading và AI trả kịch bản trung lập → thực tế như 50:50. Giải pháp không phải TIN AI đọc tốt hơn, mà là ĐO.

**CAL1.** Xác suất chủ quan (bucket 50-70%) mà Cowork tuyên bố cho hướng nghiêng trong Decision Memo có calibration tốt hơn coin flip.
- *Cơ chế gốc (nếu có thật):* AI tổng hợp cascade Tầng 1-4 + bối cảnh tin tức nhất quán hơn/không mỏi/không bias vị thế — NHƯNG chưa từng được kiểm chứng, hoàn toàn có thể không có thật.
- *Không backtest được* (không tồn tại lịch sử AI-đọc-mù) — chỉ forward, qua `mcp/decision_memos_log.json`.
- **Quy tắc chấm ĐỊNH NGHĨA TRƯỚC (chống HARK — không đổi sau khi có kết quả):**
  - **WIN:** giá đi ≥1× khoảng cách entry-tham-khảo→SL-tham-khảo theo hướng nghiêng TRƯỚC khi chạm điều kiện invalidation của memo.
  - **LOSS:** chạm invalidation trước khi đạt điều kiện WIN.
  - **VOID:** memo thiếu SL tham chiếu/invalidation bằng số cụ thể, HOẶC sau 7 ngày lịch không chạm cả hai — ghi lý do void, không tính vào mẫu.
  - Memo tuyên bố 50-55%: log bình thường nhưng KHÔNG vào mẫu chấm hướng (đã tuyên bố đứng ngoài) — đếm riêng tần suất đứng-ngoài như 1 chỉ số kỷ luật.
- **Tiêu chí đánh giá (định trước, tối thiểu n=30 memo đã resolve ≠ void):** (a) Brier score < 0,25 (baseline coin flip) với bootstrap CI không chứa 0,25; (b) hit rate nhóm bucket ≥60% vượt 50% có ý nghĩa binomial. Đạt CẢ HAI → đề xuất Confirmed "AI-read có tín hiệu"; không đạt → hoặc kéo dài mẫu hoặc Reject — và Reject nghĩa là hệ thống KHÔNG nên trade hướng, một kết quả giá trị ngang Confirm.
- *Cảnh giác định trước:* n=30 là nhỏ — không HARK theo asset/regime con nếu tổng mẫu chưa đủ; số dự đoán không độc lập hoàn toàn (memo gần nhau cùng 1 nhịp thị trường) — khi đọc kết quả phải nhìn cụm thời gian, không chỉ đếm phẳng.

## [2026-07-13] Nhóm LIQ — Liquidation heatmap (crypto-gold-perp) cho XAUUSD — SHELVED (2 gate fail, KHÔNG chạy backtest)

**Idea (Mduc):** mức cụm thanh lý crypto-gold-perp (Coinglass "XAU" heatmap) dự báo phản ứng giá ngắn hạn trên vàng, như Mduc từng dùng bên crypto futures.

**Gate 1 — cơ chế/size: FAIL.** Tokenized gold mcap PAXG+XAUT ~$4,8-4,9B (5/2026, CoinGecko qua beincrypto); volume spot Q1/2026 ~$90,7B (~$1B/ngày); perp OI ước vài trăm triệu. So với COMEX gold OI ~$180-200B + spot LBMA hàng chục–trăm tỉ/ngày → segment perp-vàng-crypto chỉ ~0,5-1% thị trường vàng thật. KHÁC BTC (nơi perp LÀ thị trường, trung tâm hình thành giá) — perp-vàng là ĐUÔI ngoại biên: liquidation ở đó đánh dấu nơi nhóm nhỏ leveraged-crypto-gold bị flush, KHÔNG phải nơi giá vàng thật (MT5/XAUUSD tracks spot/COMEX) quay đầu. Kênh tự-ứng-nghiệm (đám đông cùng nhìn 1 map) cũng yếu vì ít người theo dõi map vàng so với BTC.

**Gate 2 — khả năng lấy data: FAIL.** Coinglass liquidation heatmap là API TRẢ PHÍ (docs.coinglass.com/reference/liquidation-heatmap + pricing); bản free giới hạn, historical cần gói trả phí; scrape (Apify third-party) không tin cậy + nghịch rule web dự án → KHÔNG operationalize/backtest sạch được.

**Prior:** cùng family E1/G1 (liquidity sweep / săn thanh khoản) ĐÃ Reject dứt điểm trên dữ liệu XAUUSD thật → hoài nghi trước.

**Niche còn lại (execution cục bộ BingX):** cascade thanh lý cục bộ có thể tạo wick ngắn trên BingX GOLD-USDT, nhưng (a) BingX arb về spot nên wick bị arb nhanh, (b) Coinglass aggregate ≠ BingX-specific, (c) không có data để test → không đáng đầu tư.

**KẾT LUẬN: SHELVE.** Không phải "sai" mà là không áp dụng được cho cấu trúc vàng (gate 1) + không kiểm chứng được trên access hiện có (gate 2). Nguồn: beincrypto tokenized-gold, cryptotimes $90,7B Q1/2026, Coinglass API docs/pricing.

## [2026-07-13] Nhóm B mở rộng (B5) — DXY/real-yield PREDICTIVE (lead-lag) + DIVERGENCE-filter (gap chưa test của Nhóm B)

**Bối cảnh:** Nhóm B (2026-07-02) chỉ test tương quan ĐỒNG THỜI (B1 bất ổn Confirmed, B3 real-yield-không-sạch-hơn Rejected). Chưa test dự báo/lead-lag hay divergence làm filter — đúng phần có thể nạp vào Tầng 3. Test (script `/tmp/macro_test.py`, daily, DXY thật `dxym_d1` 2021+, DXY proxy `dtwexbgs` 2014+, real-yield `dfii10`; placebo = shuffle 200 offset, split-half, outlier-trim 1%).

**A) PREDICTIVE lead-lag — corr(macro_t, gold_t+1):** DXY-real +0.019; DXY-proxy −0.002; real-yield −0.043 (n=3110, p~0.02 nhưng r²=0.0018 → vô nghĩa kinh tế). Own-momentum gold ~0. → **KHÔNG có edge dự báo. REJECT.**

**B) DIVERGENCE-filter — concordance gold-DXY → follow-through ngày sau (gap = concord_mean − divergent_mean):**
- DXY-proxy 2014+: concord −0.024%, divergent +0.058%, **gap −0.082%, placebo p=0.045, split-half cùng dấu (cả 2 nửa âm), outlier-robust −0.074%**.
- DXY-real 2021+: gap −0.055% (cùng hướng) nhưng placebo p=0.325 (không sig), split-half đổi dấu.
- Real-yield: gap +0.022%, p=0.520, split-half đổi dấu → null.
- Hướng (nếu có): **DIVERGENT** (gold đi ngược DXY = move idiosyncratic, không do macro) CONTINUE nhiều hơn; CONCORDANT (macro-driven) hơi mean-revert — **NGƯỢC** trực giác "macro-confirmed đáng tin hơn".
- **KẾT LUẬN B: REJECT như edge khai thác.** Chỉ 1/3 nguồn (proxy, KHÔNG phải DXY thật) đạt sig; multiple-comparison-fragile; effect ~0.08%/ngày << ATR ngày ~0,5-0,7% và << sàn chi phí. Ghi nhận là hiện-tượng-yếu-có-thể-thật (cùng loại B2-BTC/E1/G1), KHÔNG dùng standalone, và TUYỆT ĐỐI không đảo thành "concordant = đáng tin hơn" (data yếu-ngược lại).

**Ý nghĩa Tầng 3:** DXY là công cụ HIỂU bối cảnh (move có macro-backed không), KHÔNG phải tín hiệu dự báo hay độ-tin-cậy. Không nạp được rule cơ học mới.
