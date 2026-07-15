# Phase 1 & 2 — Kết quả nghiên cứu qua tài liệu công khai (KHÔNG phải tính toán trực tiếp trên dữ liệu thô)

## Giới hạn quan trọng — đọc trước khi dùng bất kỳ số liệu nào dưới đây

- Không có nguồn dữ liệu giá thô: không dùng TradingView (theo yêu cầu rõ ràng của bạn), không có file dữ liệu XAUUSD nào được cung cấp.
- Toàn bộ nội dung dưới đây đến từ **web search các bài viết/nghiên cứu đã công bố**, KHÔNG phải kết quả tôi tự chạy volatility clustering/autocorrelation trên chuỗi giá XAUUSD thật.
- Đây là **bằng chứng thứ cấp** — có giá trị tham khảo, nhưng không thay thế việc tự kiểm định trên dữ liệu thật khi có nguồn (đúng theo `working_rules.md` — phải phân biệt rõ fact có nguồn với thứ chưa kiểm chứng).

## Phân loại độ tin cậy nguồn

- **Cao:** World Gold Council, CME Group (OpenMarkets), Interactive Brokers Campus, ScienceDirect/arXiv (peer-reviewed hoặc preprint học thuật), phân tích trên Investing.com/MacroMicro.
- **Trung bình–thấp:** blog giáo dục của broker forex (acy.com, nordfx.com, justmarkets, tmgm, quantvps...) — nội dung marketing, không trích dẫn nghiên cứu gốc, các con số cụ thể không có nguồn thống kê rõ ràng.

---

## 1. Biến động theo phiên giao dịch

**Độ tin cậy (biểu hiện quan sát): trung bình–thấp** (chủ yếu từ blog broker, chưa kiểm chứng độc lập)

- Phiên Á (00:00–07:00 GMT): thanh khoản và biến động thấp nhất.
- Phiên London và chồng lấn London/New York (~12:00–16:00 GMT): biến động và khối lượng cao nhất.
- Claim "khoảng 70% số ngày có đỉnh/đáy hình thành trong khung chồng lấn" — không có nguồn dữ liệu gốc, coi là **giả thuyết chưa kiểm chứng**, không phải fact.
- Biên độ ngày thường ~200–500+ pip, ngày có tin lớn (NFP/CPI/FOMC) có thể vượt 1000 pip — cùng mức độ tin cậy trung bình, cần tự kiểm chứng.

**Cơ chế gốc (bản chất — suy luận từ lý thuyết market microstructure đã được công nhận, không phải đo lường nhân quả trực tiếp):**
Biến động cao khi London/NY chồng lấn không phải ngẫu nhiên "nhiều người giao dịch hơn thì biến động hơn" một cách mơ hồ — cơ chế cụ thể là: số lượng market maker/ngân hàng cung cấp thanh khoản hai chiều (bid/ask) tăng vọt khi cả hai trung tâm tài chính cùng hoạt động. Ngoài khung giờ này, market maker giãn spread và giảm khối lượng báo giá vì sợ rủi ro đối nghịch thông tin (adverse selection — họ không biết ai đang giao dịch có thông tin tốt hơn mình khi thanh khoản mỏng), theo mô hình lý thuyết Kyle (1985) / Glosten-Milgrom. Kết quả: thông tin mới (tin tức, dòng lệnh lớn) chủ yếu được "hấp thụ" vào giá trong khung giờ nhiều thanh khoản; ngoài khung đó, lệnh lớn dễ gây trượt giá/gap thay vì được hấp thụ êm. Đây là lý do gốc — không phải "buổi sáng châu Á lười biếng", mà là cấu trúc thanh khoản theo giờ hoạt động của các trung tâm tài chính.

## 2. Tương quan với DXY và lợi suất thực

**Độ tin cậy: khá tốt cho xu hướng chung, nhưng bằng chứng rõ ràng cho tính KHÔNG ổn định**

- Tương quan lịch sử (thập kỷ qua): hệ số khoảng -0.5 đến -0.8 tùy giai đoạn đo.
- 2023–2024: hiện tượng bất thường — vàng và DXY cùng tăng mạnh cùng lúc, do nhu cầu trú ẩn (xung đột Nga-Ukraine, Trung Đông) cộng với mua vào NHTW mạnh, bất chấp DXY mạnh.
- 2025: DXY giảm ~12.5% trong 3 quý đầu (tệ nhất >20 năm) trong khi vàng lập kỷ lục, vượt $4000 rồi lên $5595 (29/1/2026).
- Tương quan rolling 60 ngày (tại thời điểm nguồn) dao động mạnh từ -0.72 tới gần 0 trong vòng 1 năm.
- **Kết luận quan trọng nhất:** DXY vẫn là driver quan trọng nhưng không còn là yếu tố chi phối duy nhất — vàng giờ chịu ảnh hưởng từ tập hợp driver rộng hơn (mua NHTW, lo ngại nợ công, địa chính trị). Đây chính là bằng chứng thực tế cho mục 4.2 trong tài liệu gốc của bạn ("thị trường tự thay đổi") — ngay cả tương quan nổi tiếng nhất cũng không cố định.

**Cơ chế gốc (bản chất — đây là phần quan trọng nhất, giải thích TẠI SAO tương quan lại bất ổn định, không chỉ ghi nhận rằng nó bất ổn định):**
Cái mọi người gọi là "tương quan vàng-DXY" thực chất là **kết quả cộng gộp của ít nhất 4 kênh nhân quả khác nhau**, hoạt động đồng thời với trọng số thay đổi theo thời kỳ:
1. *Kênh chi phí cơ hội:* vàng không sinh lãi. Khi lợi suất thực (lãi suất danh nghĩa trừ lạm phát) tăng, chi phí cơ hội của việc giữ vàng tăng → cầu giảm → giá giảm. Đây là cơ chế kinh tế thật (lý thuyết chi phí cơ hội), không phải trùng hợp thống kê.
2. *Kênh định giá theo đồng tiền:* vàng định giá bằng USD; USD mạnh lên khiến vàng đắt hơn với người mua ngoài Mỹ, làm giảm cầu và kéo giá USD của vàng xuống — hiệu ứng kế toán/giá tương đối thuần túy, không liên quan "giá trị thật" của vàng.
3. *Kênh trú ẩn an toàn:* trong khủng hoảng cấp tính (chiến tranh, khủng hoảng ngân hàng), CẢ USD và vàng đều được tìm đến như tài sản an toàn cùng lúc — kênh này có thể áp đảo kênh 1/2 và tạo tương quan dương tạm thời.
4. *Kênh phi đô la hóa / đa dạng hóa dự trữ:* NHTW (đặc biệt các nước có rủi ro địa chính trị với Mỹ) mua vàng để giảm phụ thuộc dự trữ USD (phòng rủi ro bị đóng băng tài sản như trường hợp Nga 2022) — đây là nhu cầu mang tính cấu trúc, gần như không nhạy với giá/lợi suất ngắn hạn.

**Bản chất thật sự:** tương quan quan sát được là **chồng chập (superposition)** của 4 kênh này. Khi kênh 1-2 chi phối (thời kỳ bình thường) → tương quan âm mạnh. Khi kênh 3 chi phối (khủng hoảng) → tương quan gãy/đảo chiều. Khi kênh 4 chi phối (siêu chu kỳ đa dạng hóa dự trữ như 2023-2025) → vàng tăng bất chấp lợi suất/DXY. Tương quan "bất ổn định" không phải vì "thị trường ngẫu nhiên khó đoán" một cách mơ hồ — mà vì đang đo một đại lượng tổng hợp từ nhiều cơ chế có logic riêng, và độ chi phối của từng cơ chế phụ thuộc chế độ vĩ mô (regime) tại thời điểm đó. Đây là khác biệt giữa "biết tương quan là gì" và "hiểu tại sao tương quan lại như vậy" — đúng tinh thần "quy luật SINH RA giá" trong tài liệu gốc của bạn.

## 3. Volatility clustering / GARCH

**Độ tin cậy: cao về mặt hiện tượng học thuật, nhưng CHƯA áp dụng riêng cho dữ liệu của bạn**

- Volatility clustering (biến động tương quan dương theo thời gian) là hiện tượng đã được chứng minh rộng rãi trong tài chính định lượng (nền tảng: mô hình GARCH, Bollerslev 1986).
- Có nghiên cứu học thuật áp dụng GARCH(1,1) cho giá vàng kết hợp DXY, lợi suất trái phiếu, giá dầu — xác nhận hiện tượng "cụm" và "dai dẳng" của biến động tồn tại ở vàng.
- **Lưu ý:** đây là xác nhận hiện tượng tồn tại nói chung qua tài liệu, KHÔNG phải tôi tự chạy mô hình trên dữ liệu XAUUSD thật theo khung thời gian bạn cần.

**Cơ chế gốc (bản chất):**
Volatility clustering không phải một "tính chất toán học ngẫu nhiên" của giá — nó bắt nguồn từ vòng phản hồi trong hành vi con người/tổ chức: một cú sốc thông tin (tin NFP bất ngờ, phát biểu Fed...) gây phản ứng ban đầu → quỹ/tổ chức tái cân bằng vị thế → hệ thống quản trị rủi ro (VaR limit) tự động buộc giảm đòn bẩy khi biến động đo được tăng lên, tạo thêm giao dịch đúng lúc biến động đã cao → thuật toán momentum/theo xu hướng khuếch đại tiếp. Đây chính là **reflexivity** (Soros) đã nhắc ở lượt trước: biến động giá tự nó thay đổi hành vi tiếp theo (margin call, cắt lỗ, giảm đòn bẩy theo mô hình), tạo ra chính hiện tượng "cụm biến động" mà GARCH đo được — tức là GARCH mô tả hiện tượng, còn phản hồi hành vi con người/tổ chức mới là cơ chế sinh ra nó.

## 4. Mua vào của ngân hàng trung ương

**Độ tin cậy: cao** (World Gold Council là nguồn chính thức cho dữ liệu demand vàng toàn cầu)

- 2022–2024: mua ròng NHTW toàn cầu tăng hơn gấp đôi, vượt 1000 tấn/năm, dẫn đầu bởi Trung Quốc, Ấn Độ, Nhật Bản và thị trường mới nổi.
- 2025: mua ròng đạt 863.3 tấn, giảm 21% so với 2024 nhưng vẫn cao hơn nhiều trung bình 2010–2021 (473 tấn/năm).
- 57% lượng mua là "unreported" theo ước tính của World Gold Council — tức có độ bất định lớn ngay trong nguồn dữ liệu tốt nhất hiện có.
- Khảo sát WGC: 95% NHTW được hỏi kỳ vọng dự trữ vàng toàn cầu tăng trong 12 tháng tới.

**Cơ chế gốc (bản chất):**
Động cơ mua vàng của NHTW không phải "giá đang tốt nên mua" (tức không phải động cơ định giá ngắn hạn) — mà là hai rủi ro mang tính cấu trúc: (a) rủi ro đối tác/trừng phạt khi giữ tài sản định giá bằng ngoại tệ của nước khác — sự kiện Nga bị đóng băng dự trữ ngoại hối năm 2022 là hồi chuông cảnh tỉnh khiến nhiều NHTW ở thị trường mới nổi coi dự trữ USD/EUR là có rủi ro chính trị, không chỉ rủi ro tài chính; (b) rủi ro mất giá trị dự trữ do thâm hụt ngân sách/nợ công không bền vững của các nước phát hành tiền dự trữ chính. Vì động cơ là phòng vệ cấu trúc/địa chính trị chứ không phải định giá, nhu cầu này **gần như không nhạy cảm với giá vàng đã tăng bao nhiêu** — đây là cơ chế gốc giải thích tại sao vàng vẫn lập kỷ lục bất chấp lợi suất thực ở mức cao (phá vỡ mô hình định giá truyền thống dựa trên chi phí cơ hội ở mục 2).

---

## Việc CHƯA làm được — cần bạn quyết định hướng xử lý

- Chưa tính được autocorrelation/volatility clustering thực tế trên chuỗi giá XAUUSD theo khung thời gian cụ thể (H1/H4/D1) — cần dữ liệu thô, hiện không có nguồn khả dụng.
- Chưa kiểm chứng độc lập các con số hành vi phiên giao dịch ở mục 1 (chỉ từ nguồn marketing broker).
- Ba hướng xử lý (xem entry Proposed trong `decision_log.md`): (a) bạn xuất dữ liệu lịch sử từ MT5 rồi đưa qua Claude Code để phân tích trên máy có MT5 thật; (b) chỉ ra một nguồn dữ liệu công khai tải được (link file CSV/API công khai) để tôi fetch qua WebFetch; (c) tạm chấp nhận dùng bằng chứng thứ cấp ở trên làm nền, với hiểu biết rõ giới hạn độ tin cậy của từng phần.

## Nguồn

- [Best Time to Trade Gold: XAU/USD Volatility by Session and News Drivers](https://acy.com/en/market-news/education/best-time-trade-gold-xauusd-sessions-news-091755/)
- [US Dollar Index Trends Show Decoupling From Treasury Yields and Gold — Investing.com](https://www.investing.com/analysis/us-dollar-index-trends-show-decoupling-from-treasury-yields-and-gold-200668670)
- [Gold and the U.S. Dollar: An Evolving Relationship? — CME Group OpenMarkets](https://www.cmegroup.com/openmarkets/metals/2025/Gold-and-the-US-Dollar-An-Evolving-Relationship.html)
- [Gold and the U.S. Dollar: An Evolving Relationship? — Interactive Brokers Campus](https://www.interactivebrokers.com/campus/traders-insight/securities/commodities/gold-and-the-u-s-dollar-an-evolving-relationship/)
- [Gold / US Dollar / 10Y Yield — MacroMicro](https://en.macromicro.me/charts/81733/Gold-Price-vs-US5-Year-Real-Yield)
- [The U.S. Dollar Index Is the Key Driver of Gold Prices — TradingKey](https://www.tradingkey.com/analysis/commodities/metal/251328451-usd-index-key-driver-gold-prices-dxy-gld-analysis-tradingkey)
- [GARCH modeling and risk measurement of gold price](https://www.shs-conferences.org/articles/shsconf/pdf/2025/16/shsconf_icfmde2025_02007.pdf)
- [Volatility Clustering in Financial Markets: Empirical Facts — R. Cont](http://rama.cont.perso.math.cnrs.fr/pdf/clustering.pdf)
- [Gold Demand Trends: Q4 and Full Year 2025 — World Gold Council](https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-full-year-2025)
- [Central Banks — World Gold Council](https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-full-year-2025/central-banks)
- [Central bank gold buying cooled in 2025 but stayed far above historical norms — Equiti](https://www.equiti.com/sc-en/news/market-insights/central-bank-gold-buying-cooled-in-2025-but-stayed-far-above-historical-norms/)
