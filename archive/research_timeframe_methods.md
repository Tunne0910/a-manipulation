# Nghiên cứu timeframe trong các phương pháp trading — truy ngược bản chất thật

Mục đích: không dừng ở "phương pháp X dùng timeframe kiểu Y" — với mỗi cách kết hợp timeframe phổ biến, tìm domain (cơ chế thị trường thật) mà nó NGẦM GIẢ ĐỊNH là đúng, rồi đối chiếu với những gì dự án này đã tự kiểm chứng (Confirmed/Rejected) hoặc bằng chứng học thuật độc lập tìm được hôm nay.

---

## 1. Ba cách chính các phương pháp hiện nay đưa timeframe vào chiến lược

### (A) Top-down/Multi-Timeframe Confirmation — "timeframe cao = xu hướng thật, timeframe thấp = thời điểm vào lệnh chính xác"

Nguồn gốc: **Triple Screen** của Alexander Elder (1986, tạp chí Futures) — 3 màn hình: timeframe cao xác định xu hướng, timeframe giữa xác nhận setup, timeframe thấp chọn điểm vào chính xác. Đây là khung MTF phổ biến nhất, được **ICT/SMC** dùng nguyên vẹn (weekly/daily = "bias", timeframe thực thi = tìm CHoCH/FVG/order block khớp đúng hướng bias) — nguyên tắc "higher timeframe always has authority over lower timeframe", không bao giờ vào lệnh timeframe thấp ngược hướng bias timeframe cao.

**Domain ngầm giả định:** xu hướng ở timeframe cao là "thật" và bền hơn nhiễu ở timeframe thấp — tức PHẢI có 1 dạng momentum/tiếp diễn thật ở timeframe được coi là "cao" trong hệ thống đó.

**Đối chiếu:**
- Học thuật có 1 phát hiện momentum THẬT, tên gọi chính thức "**time series momentum**" (Moskowitz, Ooi & Pedersen 2012, *Journal of Financial Economics*) — kiểm chứng trên 58 hợp đồng futures/forward (cổ phiếu, tiền tệ, **hàng hóa** gồm vàng, trái phiếu) suốt 1985-2009, Sharpe ~1,28. NHƯNG: lookback **12 tháng**, nắm giữ **1 tháng** — quy mô THÁNG, không phải H4/D1 như "timeframe cao" retail MTF thường dùng cho day-trading.
- Dự án này đã tự test đúng câu hỏi đó ở H1 (F3): dấu return có tự tương quan (momentum thật) hay không — kết quả **Rejected, ĐẢO CHIỀU nhẹ (mean-reversion), nhất quán 10/10 năm**. Tức ở tầng H1, tiền đề "có xu hướng thật để bám theo" không đứng vững cho XAUUSD.
- Độc lập hơn nữa: paper vừa tìm được hôm nay (Mesfin 2026, *Structural Limits of OHLCV-Based Intraday Signals in MNQ Futures*, arXiv 2605.04004) test y hệt ý tưởng continuation ở nhiều dạng (opening range breakout, gap continuation, Asia session expansion continuation) trên MNQ futures 5 phút — **toàn bộ Reject** (T-stat 1,17 đến -10,96), và còn test riêng Ornstein-Uhlenbeck mean-reversion trên **MGC (Micro Gold Futures)** ở cả 5 phút lẫn 60 phút — **cũng Reject toàn bộ** (T=-1,12 đến -4,49).
- **Kết luận:** phần "domain thật" của top-down MTF (momentum tồn tại) chỉ được học thuật xác nhận ở quy mô THÁNG, không phải quy mô H4/D1/H1 mà retail day-trading dùng. Ở đúng quy mô intraday/daily, cả dữ liệu riêng của dự án (F3) lẫn 1 nghiên cứu độc lập khác trên vàng futures đều Reject. Top-down MTF cho day-trading rất có thể đang "mượn" tính hợp lệ của 1 hiện tượng thật (momentum tháng) để áp cho 1 quy mô thời gian khác hẳn — nơi hiện tượng đó không được xác nhận tồn tại.

### (B) Fractal/tự-tương-tự qua các độ (Wyckoff nhiều "degree", Elliott Wave, và nền học thuật — Fractal Market Hypothesis)

**Wyckoff:** đa-timeframe, "degree" càng lớn (daily/weekly) thì schematic càng rõ và biến động sau đó càng lớn — dùng Composite Operator (nhà đầu tư lớn) hoạt động ở nhiều độ khác nhau.

**Elliott Wave:** sóng có "độ" (Grand Supercycle xuống tới Subminuette) — tuyên bố y hệt cấu trúc lặp lại ở mọi tỷ lệ thời gian.

**Nền học thuật thật đứng sau ý tưởng "tự tương tự":** **Fractal Market Hypothesis** (Mandelbrot 1963 khởi xướng toán học, Peters 1991/1994 phát triển thành lý thuyết thị trường) — tuyên bố: chuỗi giá có cấu trúc self-affine, phân bố thống kê của biến động giá TƯƠNG TỰ nhau ở các tỷ lệ thời gian khác nhau, do các nhà đầu tư với horizon khác nhau (ngày/tuần/năm) diễn giải cùng 1 thông tin khác nhau. Đây là 1 giả thuyết học thuật thật (đối lập Efficient Market Hypothesis), không phải folklore trading.

**Đối chiếu:**
- Phần "lõi khoa học" của FMH — cấu trúc biến động tự tương tự qua các tỷ lệ — **thực ra đã được chính dự án này Confirm rồi**, dưới tên khác: **C1/C2 (volatility clustering, GARCH-like)**. Volatility clustering LÀ 1 dạng cụ thể của cấu trúc tự tương tự mà FMH mô tả — không cần đi tìm thêm, dự án đã có bằng chứng thật cho đúng domain này.
- NHƯNG Elliott Wave lấy ý tưởng "tự tương tự" đó và biến thành 1 tuyên bố mạnh hơn nhiều — đếm được sóng cụ thể, dự đoán được điểm đảo chiều. Phê bình học thuật (Aronson: "không phải 1 lý thuyết hợp pháp, mà là 1 câu chuyện", có khả năng khớp bất kỳ đoạn lịch sử nào nhờ luật lỏng lẻo; **chính Mandelbrot** — người sáng lập toán học đằng sau fractal — phê bình Elliott Wave là "nghệ thuật mà phán đoán chủ quan của chartist quan trọng hơn phán quyết khách quan, có thể tái lập của con số") — tức người đặt nền móng toán học cho ý tưởng fractal KHÔNG công nhận cách Elliott Wave vận dụng nó.
- **Kết luận:** đúng cấu trúc domain/pattern/constraint mà dự án đã dùng nội bộ (case G1) — domain thật (biến động tự tương tự qua scale, đã Confirmed dưới tên C1/C2) không tự động biến thành 1 pattern cụ thể đáng tin (đếm sóng Elliott, hay gán nhãn "degree" Wyckoff ở 1 timeframe đơn lẻ) — pattern đó cần bằng chứng riêng, và với Elliott Wave, bằng chứng đó không có (unfalsifiable theo chính lời phê bình của người sáng lập lý thuyết nền).

### (C) Bỏ hẳn "thời gian đồng hồ" — bar theo sự kiện/thông tin (Renko, Range bar, Volume bar, Dollar bar)

**Renko/Range bar** (công cụ thực hành phổ biến): bar mới chỉ xuất hiện khi giá di chuyển đủ 1 ngưỡng cố định (hoặc theo ATR, tự thích ứng biến động) — loại bỏ hẳn khái niệm "1 giờ" hay "15 phút", thay bằng "1 lượng biến động giá".

**Volume bar / Dollar bar / Imbalance bar** (nền học thuật nghiêm túc hơn — Marcos López de Prado, *Advances in Financial Machine Learning*, Wiley 2018, sách giáo trình cao học được trích dẫn rộng rãi trong quant finance): bar mới xuất hiện khi đạt đủ 1 lượng khối lượng giao dịch/giá trị đô la giao dịch/mất cân bằng lệnh mua-bán — không phải theo đồng hồ. Lý do học thuật: hoạt động thị trường không đến đều theo thời gian đồng hồ (dồn dập quanh tin tức/mở phiên, thưa thớt lúc khác) — bar theo đồng hồ cố định lấy mẫu quá dày lúc thị trường im ắng, quá thưa lúc thị trường sôi động, làm hỏng các giả định thống kê (phân phối không chuẩn, phương sai không đều) mà nhiều kiểm định/mô hình cần. Bar theo thông tin cho phân phối gần chuẩn hơn.

**Đối chiếu — đây là điểm khác biệt nhất so với (A) và (B):** (A) và (B) là tuyên bố về TÍN HIỆU (có xu hướng/sóng thật hay không). (C) là tuyên bố về **CẤU TRÚC DỮ LIỆU** (domain vật chất, tầng 10 Meadows) — không nói "giá sẽ đi đâu", chỉ nói "cách chia bar hiện tại có thể đang che giấu tín hiệu thật". Điều thú vị: chính cơ chế mà López de Prado dùng để biện minh cho bar-theo-khối-lượng — hoạt động thị trường dồn cục theo thông tin, không đều theo đồng hồ — **CHÍNH LÀ những gì dự án này đã tự Confirm dưới tên khác**: A1/A2b/A3 (biến động dồn vào phiên overlap), E2/E3 (volume tăng đột biến quanh tin tức và DẪN TRƯỚC biến động), C3 (tương quan |return|-volume dương). Tức lý do học thuật đằng sau volume/dollar bar không phải xa lạ — nó là chính domain mà dự án đã kiểm chứng, chỉ chưa từng được dùng để ĐỊNH NGHĨA LẠI đơn vị "1 bar" là gì.

---

## 2. Phát hiện phụ quan trọng nhất — paper Mesfin (2026) xác nhận độc lập nhiều kết luận của dự án này

Đây không phải 1 nguồn phụ, mà là 1 nghiên cứu falsification có phương pháp rất gần với cách dự án này đang làm (test nhiều signal family, permutation test, walk-forward, log quyết định có ID, "không revisit nếu không có bằng chứng mới") — trên MNQ futures + đối chiếu MGC (gold futures), độc lập hoàn toàn về nguồn dữ liệu/tác giả/thời điểm:

| Phát hiện của Mesfin (2026), MNQ/MGC 5 phút | Phát hiện tương ứng của dự án này |
|---|---|
| "Liquidity grab reversal" (6.442 sự kiện) — CẢ 2 hướng (fade lẫn continuation) đều âm rõ (T=-14,12 và -13,24); tín hiệu có nội dung hướng thật (0,2-0,8 điểm) nhưng quá nhỏ so với phí | E1/G1 (ICT/SMC liquidity sweep) — Rejected 2 vòng, kể cả sau decluster+placebo |
| Volume spike momentum/dry-up — T-stat gần 0 ở cả 4 biến thể, mẫu lớn (>2000 lệnh) | Volume đơn lẻ (không kèm điều kiện khác) không dự báo hướng — khớp việc dự án phải kết hợp volume+breakout (G2) mới ra tín hiệu, volume một mình không đủ |
| News-event drift — biến động thật dồn hết vào 1-5 bar đầu tiên sau tin, hết sạch từ bar+6 trở đi | I2/J1 — "biến động mở rộng dồn vào đúng bar sự kiện", bracket-order tại trigger luôn thất bại (bài học lặp lại 4 lần trên 2 domain của dự án) |
| MGC (gold futures) Ornstein-Uhlenbeck mean-reversion — Reject toàn bộ ở 5 phút VÀ 60 phút | Không phải cùng phép test, nhưng cùng kết luận: gold không có mean-reversion/momentum khai thác được ở bar resolution ngắn |
| **"Gross edge ceiling"** — mọi signal family OHLCV đơn-bar chỉ đạt biên độ gộp 0,07-1,50 điểm, KHÔNG BAO GIỜ đủ vượt phí cố định 2 điểm | **Chính xác cùng cấu trúc phát hiện Track A/B của dự án** — G2/wick_ratio_down: R gộp nhỏ (gần 0 tới dương nhẹ), R ròng bị phí cố định $0,24 đẩy âm |
| 2 tín hiệu SỐNG SÓT (positive control) đều dùng **regime classification** (không so khớp pattern giá thô) + **giữ lệnh 12-15 bar** (60-75 phút), không phải 1-6 bar | Dự án đã thử đổi TP/SL (Nhóm O2 — tệ hơn) nhưng CHƯA thử đơn thuần KÉO DÀI thời gian giữ lệnh (giữ nguyên logic entry/exit-on-reversal, chỉ tăng REVERSAL_WINDOW từ 5 lên 10-20 bar) |

**Ý nghĩa lớn nhất của bảng này:** phát hiện "tín hiệu gộp có thật nhưng quá nhỏ so với phí cố định" mà dự án tưởng là đặc thù của XAUUSD/G2/wick_ratio — **thực ra là 1 hiện tượng cấu trúc chung của thị trường thanh khoản cao ở độ phân giải bar ngắn**, không phải dấu hiệu dự án làm sai gì. Lý giải kinh tế học của Mesfin: thị trường cạnh tranh sẽ arbitrage bất kỳ pattern OHLCV nào tới khi biên độ gộp còn lại chỉ vừa đủ cho người tham gia có CHI PHÍ THẤP NHẤT (định chế, không phải retail) — nghĩa là "sàn chi phí cân bằng" của thị trường nằm DƯỚI mức chi phí thật của 1 tài khoản retail $200/Standard, không phải trên. Đây là lý do cấu trúc (không phải may rủi) khiến retail khó tìm được tín hiệu đơn-bar khai thác được, bất kể tìm bao lâu.

---

## 3. Tổng hợp — nếu muốn thử tiếp trong không gian "timeframe" (Track A, chưa đóng)

Không đề xuất mở lại H1/D1 (đã đóng, đúng lý do). Trong các hướng còn mở đã liệt kê ở `research_summary.md` mục 8 (M15/M30), nghiên cứu hôm nay bổ sung thêm 2 điểm cụ thể, có căn cứ hơn hẳn "thử ngẫu nhiên 1 timeframe khác":

1. **Volume/dollar bar thay vì clock-bar cố định** — có căn cứ mạnh nhất vì gắn trực tiếp với domain ĐÃ Confirmed của chính dự án (C3, E3, A1/A3) — không phải vay mượn ý tưởng ngoài, mà là dùng đúng cơ chế đã biết để định nghĩa lại đơn vị đo. Đây là 1 kiểu "timeframe" hoàn toàn khác — event-driven, không phải chọn 1 con số phút khác.
2. **Kéo dài thời gian giữ lệnh (không đổi entry/exit-price logic)** — gợi ý trực tiếp từ 2 tín hiệu sống sót của Mesfin (giữ 60-75 phút thay vì 5-30 phút) — rẻ để thử lại trên G2/wick_ratio_down nếu muốn (dù 2 tín hiệu này đã đóng cho phạm vi hiện tại — có thể coi đây là 1 chiều CHƯA thử trước khi đóng hẳn, nếu Mduc muốn xem lại).

Cả 2 đều RẺ hơn nhiều so với mở 1 domain hoàn toàn mới, và có căn cứ rõ ràng hơn "M15/M30 nói chung" — vì chúng nhắm thẳng vào đúng cơ chế (Track A/B, phí cố định ăn mòn R nhỏ) mà dự án đã xác định là nút thắt thật, thay vì hy vọng 1 timeframe khác tình cờ có R gộp lớn hơn.

---

## Nguồn

- Mesfin, M. (2026). *Structural Limits of OHLCV-Based Intraday Signals in MNQ Futures: A Systematic Falsification Study*. arXiv:2605.04004.
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). Time Series Momentum. *Journal of Financial Economics*, 104(2), 228-250. (SSRN 2089463)
- López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. (Chương 2 — Financial Data Structures: standard bars, information-driven bars)
- Peters, E. E. (1991, 1994). Fractal Market Hypothesis — tổng quan qua CEPR VoxEU, MDPI *Mathematics* review, Edgar Peters blog.
- Elder, A. (1986). Triple Screen Trading System, *Futures Magazine*; mở rộng trong *Trading for a Living*.
- Các bài tổng quan MTF/ICT/SMC, Wyckoff, Elliott Wave criticism (Aronson, Mandelbrot) — nguồn thứ cấp tổng hợp qua WebSearch, xem link đầy đủ trong log hội thoại.
