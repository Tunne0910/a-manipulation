# Phase 3b — Bản đồ domain/pattern/cơ chế trước khi thử hướng mới (2026-07-03)

**Mục đích:** Theo đúng yêu cầu — không vội bỏ phát hiện cũ, mà làm rõ domain chung, pattern quan sát được, và cơ chế hoạt động thật sự đằng sau, cho cả phát hiện cũ lẫn các ứng viên mới, trước khi thiết kế test tiếp theo.

---

## 1. Phát hiện cũ (mean-reversion cấp dấu ở M1/M5) — đào sâu thêm domain, chưa kết luận dứt điểm

Đã xác nhận hiệu ứng tăng theo mức biến động (quartile biến động). Nhưng "biến động cao" tự nó không phải cơ chế — cần hỏi: **CÁI GÌ khiến biến động cao đi kèm nhiều đảo chiều dấu hơn?** Có ít nhất 2 domain khả dĩ, cơ chế khác hẳn nhau:

**Domain A — Volatility clustering hành vi thật (đã Confirmed C1/C2):** biến động cao phản ánh dòng thông tin/tâm lý đám đông thật (tin tức, thanh khoản mỏng, phản ứng dây chuyền) — đây là chuyển động giá THẬT, có thể (về lý thuyết) mang thông tin, dù chưa biết hướng.

**Domain B — Bid-ask bounce / nhiễu vi cấu trúc (Roll 1984, nguồn: Dialnet + MQL5 Articles + Duke/Princeton microstructure papers):** Roll (1984) chứng minh ngay cả thị trường hiệu quả tuyệt đối, riêng việc giá khớp lệnh nảy qua lại giữa bid/ask cũng SINH RA autocorrelation ÂM ở lag 1 — hoàn toàn CƠ HỌC, không mang thông tin gì, độ lớn tỷ lệ với spread. Đây là ứng viên domain khác hẳn: nếu đúng là cái này, hiệu ứng "mean-reversion" không chỉ "chưa biết hướng" mà còn **không có thật** theo nghĩa hành vi thị trường — chỉ là nhiễu đo lường.

**Đã tự test phân biệt 2 domain (chia theo tứ phân vị SPREAD thay vì biến động):**
- M5: spread và biến động tương quan vừa phải (Spearman rho=0.24) — pattern theo spread-quartile GIỐNG pattern theo volatility-quartile (Q1-Q2 không có hiệu ứng, Q3-Q4 có) → **không tách được 2 domain trên M5, cả 2 đều khớp dữ liệu như nhau.**
- M1: spread và biến động GẦN NHƯ ĐỘC LẬP (rho=-0.013, gần 0) — nhưng hiệu ứng vẫn xuất hiện rõ ở mọi spread-quartile (kể cả spread thấp) → **domain B (bid-ask bounce) KHÔNG giải thích được hết hiệu ứng trên M1** — ủng hộ domain A (volatility clustering thật) là driver chính trên M1, ít nhất một phần.

**Kết luận tạm thời (chưa Confirm, cần thêm dữ liệu để tách bạch dứt điểm):** Trên M1, hiệu ứng nhiều khả năng là volatility clustering thật (Domain A), không phải thuần túy nhiễu bid-ask (Domain B) — nhưng dù là domain nào, **cả 2 đều KHÔNG cho biết hướng lệnh**, nên vẫn không phải constraint tradeable. Việc phân biệt 2 domain này có giá trị hiểu biết (map đúng bản chất) nhưng không đổi kết luận thực dụng.

---

## 2. Ứng viên domain MỚI cho hướng lệnh (có nguồn, chưa test) — xếp theo độ tin cậy học thuật

### 2a. Order flow imbalance (Evans & Lyons 2002, market microstructure FX) — bằng chứng MẠNH NHẤT, nhưng KHÔNG test được với dữ liệu hiện có

**Domain:** Trong thị trường FX, dòng lệnh có dấu (signed order flow — tổng khối lượng lệnh mua chủ động trừ lệnh bán chủ động) tương quan THUẬN rất mạnh với biến động tỷ giá — mô hình mở rộng bằng order flow đạt R² gần/vượt 0.5 (Evans & Lyons 2002a, Payne 2003, Bjønnes & Rime 2005). Đây là domain có bằng chứng học thuật mạnh nhất trong 3 ứng viên, và CÓ cho biết hướng (order flow dương → giá tăng).

**Vấn đề:** dữ liệu MT5 hiện có (`tick_volume`) chỉ đếm SỐ LẦN thay đổi giá, KHÔNG phân biệt lệnh mua/bán chủ động (không có aggressor side). `real_volume` trong data hiện tại = 0 với mọi bar (đã kiểm tra) — broker demo này không cung cấp. **Không có cách nào test domain này với nguồn dữ liệu hiện tại** — cần dữ liệu Level 2/order book hoặc tick data có bid/ask riêng biệt (không chỉ OHLC), thường phải trả phí hoặc cần broker khác. Ghi nhận trung thực: đây là domain hứa hẹn nhất nhưng bị chặn bởi hạ tầng dữ liệu, không phải vì không đáng thử.

### 2b. Bid-ask bounce / Roll model — đã bàn ở mục 1, domain có thật nhưng KHÔNG mang thông tin hướng

Không phải ứng viên cho constraint tradeable (tự định nghĩa là nhiễu), chỉ có giá trị loại trừ/hiểu đúng bản chất phát hiện cũ.

### 2c. Volume profile / VWAP mean-reversion — bằng chứng học thuật YẾU HƠN nhiều, gần giống nhóm "lore" (ICT/Wyckoff đã xử lý ở Phase 5)

**Domain tuyên bố:** giá có xu hướng quay về VWAP (giá trung bình theo khối lượng) sau khi lệch xa — lý do đưa ra thường là "thuật toán thực thi tổ chức lớn dùng VWAP làm benchmark, tạo áp lực kéo giá về gần đó". Point of Control (POC — mức giá nhiều khối lượng nhất trong phiên) được coi là vùng hỗ trợ/kháng cự.

**Đánh giá nguồn:** search không tìm được paper học thuật kiểm định TRỰC TIẾP "giá mean-revert về VWAP" — các paper tìm được chủ yếu về dự báo khối lượng để THỰC THI lệnh theo VWAP (mục đích khác hẳn: giảm market impact khi execute, không phải claim về dự báo giá). Đây là dấu hiệu giống các claim ICT/Wyckoff đã gặp ở Phase 5 — phổ biến trong nội dung giáo dục retail, thiếu bằng chứng học thuật độc lập kiểm định trực tiếp. **Xếp mức tin cậy THẤP, cần test với sự hoài nghi tương đương ICT/SMC trước đây, không mặc định đúng.**

**Có thể test được** với dữ liệu OHLCV+tick_volume hiện có (tính VWAP tích lũy theo phiên, đo độ lệch giá-VWAP, kiểm định có mean-revert hơn baseline ngẫu nhiên không — cần đối chứng placebo đúng chuẩn domain/pattern/constraint, không so với baseline thô).

**Đã test (2026-07-03), đối chứng placebo = SMA thường (không trọng số volume, cùng window 50 bar):**

| | M5: ρ(z, return kế tiếp) | M1: ρ(z, return kế tiếp) |
|---|---|---|
| VWAP (có trọng số volume) | -0.0121 (p=1.3e-4) | -0.0239 (p=4.5e-14) |
| SMA (đối chứng, không trọng số) | -0.0117 (p=2.3e-4) | -0.0243 (p=1.6e-14) |
| Chênh lệch VWAP vs SMA | +0.0004 (không đáng kể) | -0.0004 (không đáng kể) |

**Kết luận dứt điểm: VWAP KHÔNG dự báo tốt hơn SMA thường** — 2 hệ số tương quan gần như giống hệt nhau (chênh lệch trong khoảng nhiễu). Trọng số theo khối lượng (bản chất của "volume profile") KHÔNG đóng góp gì thêm ngoài hiệu ứng mean-reversion chung (đã biết ở mục 1) — đúng như lo ngại "giống nhóm lore, thiếu bằng chứng học thuật trực tiếp" đã nêu. **2c bị loại (Rejected) — không phải constraint mới.**

---

## 3. Kết luận tổng hợp & đề xuất bước tiếp theo

Đã test hết những gì làm được với dữ liệu OHLCV+tick_volume hiện có (mục 1 sign-persistence, mục 2c VWAP) — cả 2 đều quy về CÙNG 1 domain chung (mean-reversion yếu, gắn với biến động, không đặc thù cho volume-weighting hay bất kỳ định nghĩa "vùng giá quan trọng" nào). **Không tìm được constraint mới có hướng từ dữ liệu OHLCV retail.**

Ứng viên còn lại có căn cứ học thuật mạnh nhất (order flow, mục 2a) bị chặn bởi hạ tầng dữ liệu — `tick_volume` không phân biệt mua/bán chủ động, `real_volume`=0 toàn bộ. **Đề xuất bước tiếp theo: kiểm tra xem MT5 broker hiện dùng có cung cấp tick-level data với bid/ask riêng biệt hay không** (qua `mt5.copy_ticks_range`, khác với `copy_rates_from_pos` đã dùng cho OHLC) — nếu có, dù không phải order flow "thật" (vẫn thiếu aggressor side), ít nhất có thể tính proxy tick rule (Lee-Ready algorithm — phân loại tick là mua/bán chủ động dựa trên so sánh với mid-price trước đó, phương pháp chuẩn trong microstructure literature khi không có dữ liệu order book thật) — đây là proxy có căn cứ học thuật, khác hẳn việc tự bịa 1 proxy tùy tiện.

Cần bạn xác nhận: có muốn thử hướng này (cần Claude Code kiểm tra khả năng lấy tick data qua MT5) hay dừng nghiên cứu thêm ở M1/M5 với dữ liệu hiện có?

---

## 4. Kiểm tra tick-level data qua MT5 (Claude Code, 2026-07-03) — CÓ bid/ask nhưng KHÔNG áp dụng được Lee-Ready

**Đã kiểm tra `mt5.copy_ticks_range` cho XAUUSDm, verify trực tiếp qua nhiều ngày rải rác (không chỉ 1 mẫu), trước khi kết luận.**

### Cấu trúc dữ liệu thật

Field trả về: `time, bid, ask, last, volume, time_msc, flags, volume_real`. Có `bid`/`ask` riêng biệt (không chỉ OHLC tổng hợp) — 1 ngày mẫu (2026-07-02) có 318.964 tick.

### Phát hiện mấu chốt — KHÔNG có cách phân biệt buy/sell-initiated

Verify qua 5 ngày rải rác từ tháng 1 đến tháng 6/2026 (tổng 1.209.803 tick, không chỉ 1 mẫu):

1. **`flags` chỉ bao giờ chứa `TICK_FLAG_BID`(2)/`TICK_FLAG_ASK`(4)** (+ 1 bit 128 không có tên hằng số MT5 chuẩn, có thể là cờ nội bộ khác). **`TICK_FLAG_BUY`(32) và `TICK_FLAG_SELL`(64) KHÔNG BAO GIỜ xuất hiện** trong toàn bộ mẫu — broker này (Exness demo) không tự phân loại tick theo hướng lệnh chủ động.
2. **`last` và `volume` LUÔN LUÔN = 0** trên toàn bộ 1.209.803 tick kiểm tra — đây thực chất là **luồng báo giá bid/ask thuần túy (quote stream), KHÔNG có bản ghi giao dịch (trade tape) nào cả.**

**Hệ quả trực tiếp cho Lee-Ready tick rule:** thuật toán Lee-Ready cần phân loại GIÁ GIAO DỊCH (trade price) so với mid-price ngay trước đó. Vì `last` luôn = 0 (không có giá giao dịch nào được ghi lại), **không có gì để áp dụng Lee-Ready vào — không phải vấn đề công thức, mà là thiếu hẳn dữ liệu đầu vào cần thiết (trade price) cho chính thuật toán này.** Đây khác với domain 2a đã ghi nhận trước đó (`real_volume`=0 ở OHLC bars) — giờ xác nhận thêm ở cấp tick: broker demo này không lộ ra bất kỳ dấu vết giao dịch thật nào, chỉ có báo giá.

### Độ sâu lịch sử thật (đã verify bằng dò nhị phân qua nhiều mốc ngày)

**~6 tháng**, từ **2026-01-01 23:05:00 UTC** (tick đầu tiên xác nhận qua `copy_ticks_from`) đến hiện tại (2026-07-02/03) — dài hơn hẳn M1 (3,4 tháng), ngắn hơn M5 (16,9 tháng). Đã xác nhận ranh giới thật (không phải nghỉ cuối tuần/lễ): 2025-12-31 (thứ Tư, ngày giao dịch bình thường) trả về 0 tick, trong khi 2026-01-02 có dữ liệu — đây là giới hạn lưu trữ thật của broker, không phải trùng hợp ngày nghỉ.

### Quyết định: KHÔNG kéo/lưu toàn bộ 6 tháng tick data

Theo đúng yêu cầu ("nếu không có cách nào phân biệt buy/sell-initiated — báo cáo trung thực ngay, đừng cố lưu 1 file không dùng được"): dữ liệu này **không phục vụ được mục đích ban đầu** (proxy order flow qua Lee-Ready, domain 2a) vì thiếu hẳn trade price. Ước tính quy mô nếu kéo toàn bộ: ~300-700 nghìn tick/ngày × ~130 ngày giao dịch ≈ **30-50 triệu tick, khả năng vài GB** nếu lưu CSV — không đáng bỏ công sức lưu trữ này cho 1 mục đích đã xác nhận không khả thi.

**Đã lưu 1 mẫu nhỏ (không phải toàn bộ) để tham khảo/verify:** `data/xauusd_ticks_sample_2026-07-02.csv` — 1 ngày đầy đủ (318.964 tick, field `time, bid, ask, flags` — đã bỏ `last`/`volume`/`volume_real` vì luôn = 0, không mang thông tin), phòng khi Cowork muốn tự kiểm tra cấu trúc hoặc thử hướng khác (ví dụ nghiên cứu trực tiếp động lực bid-ask, không qua phân loại buy/sell) mà không cần Claude Code kéo lại.

**Đề xuất:** domain 2a (order flow, Evans-Lyons) coi như **bị chặn hoàn toàn bởi hạ tầng dữ liệu của broker này** — không chỉ ở cấp OHLC (`real_volume`=0) mà cả ở cấp tick (`last`=0, không có `TICK_FLAG_BUY/SELL`). Muốn theo đuổi domain này cần đổi nguồn dữ liệu (broker khác cung cấp trade tape thật, hoặc nguồn Level 2 trả phí) — ngoài phạm vi hạ tầng hiện có. Cần bạn/Cowork quyết định: (a) dừng hẳn domain 2a, quay lại các domain khác đã khám phá (mục 1-2), hay (b) tìm nguồn dữ liệu khác (cần xác nhận trước, có thể tốn phí/thời gian setup).

---

## 5. Cập nhật — Nhóm H (continuation theo volume, mục 2 mở rộng) đã test cả 3 khung, và kết luận tổng hợp toàn Phase 3b tính đến 2026-07-03

Sau khi domain 2a bị chặn, đã thử 1 hướng mới không cần dữ liệu thêm: mở rộng phát hiện G2 (Confirmed) sang đo continuation (MFE chuẩn hóa ATR) thay vì chỉ đảo chiều nhị phân — gọi là Nhóm H (chi tiết đầy đủ ở `hypotheses_to_test.md`). Kết quả: hiệu ứng có thật về thống kê, nhất quán ở cả H1/M5/M1 (không phải nhiễu riêng khung nào) — nhưng khi đối chiếu với chi phí spread thật (field `spread` trong dữ liệu), hiệu ứng **thua hoặc chỉ ngang chi phí giao dịch**, và tệ dần khi tăng tần suất (M1 tệ nhất: spread ≈ cả ATR trung bình).

**Tổng hợp 3 ứng viên domain đã test trong Phase 3b (mục 2):**

| Domain | Bằng chứng học thuật | Kết quả test | Trạng thái |
|---|---|---|---|
| 2a. Order flow (Evans-Lyons) | Mạnh nhất (R²~0.5 trong literature) | Không test được — hạ tầng dữ liệu broker chặn (không có aggressor side ở cả OHLC lẫn tick) | Bị chặn (không phải Rejected) |
| 2b. Bid-ask bounce (Roll 1984) | Có, nhưng không mang thông tin hướng | Không giải thích hết hiệu ứng M1 (ủng hộ domain A/volatility clustering thật là driver chính) | Không phải constraint tradeable (tự định nghĩa) |
| 2c. VWAP/volume-profile reversion | Yếu, giống lore ICT | VWAP không dự báo tốt hơn SMA thường (chênh lệch trong nhiễu) | Rejected |
| Nhóm H (continuation theo volume, mở rộng G2) | Trung bình (tự phát hiện, đã qua placebo G1-style) | Có thật thống kê ở 3 khung, nhưng thua/ngang chi phí spread ở mọi khung, tệ hơn khi tăng tần suất | Thống kê Confirm-được, kinh tế Rejected (M1/M5); biên ở H1 |

**Ý nghĩa tổng hợp — điểm mấu chốt chưa từng đặt câu hỏi cho tới giờ:** mọi kết luận "không khả thi kinh tế" ở trên đều dựa vào field `spread` trong dữ liệu lịch sử do Claude Code kéo từ MT5 — đây là spread ghi lại tại thời điểm thu thập dữ liệu (khả năng là tài khoản demo), **CHƯA từng xác minh có khớp với spread thật trên tài khoản $200 thật (real capital, 1:1000 leverage) mà bạn sẽ giao dịch hay không**. Đây chính là mục 2 còn bỏ ngỏ trong roadmap.md Phase 3b ("Đánh giá thực tế hạ tầng thực thi... backtest M1 dễ lạc quan giả nếu không mô phỏng đúng") — và giờ nó không còn là việc "nên làm cho chắc" nữa, mà là **yếu tố quyết định duy nhất** giữa việc Nhóm H có cửa sống ở H1 (biên) hay bị đóng hẳn, và toàn bộ hướng tần suất cao (M1/M5) có đáng theo đuổi tiếp hay nên dừng.

**Quyết định (tự đề xuất theo nguyên tắc "propose, don't ask for prioritization"):** thay vì tiếp tục tìm cơ chế mới trên cùng 1 bộ dữ liệu demo (rủi ro tốn công vô ích nếu chi phí thật khác biệt), bước tiếp theo hợp lý nhất là xác minh chi phí giao dịch THẬT trên tài khoản real ($200, 1:1000) trước — nếu spread thật xấu tương đương hoặc tệ hơn demo, đóng hẳn hướng tần suất cao (M1/M5), chỉ giữ H1 làm khung khả dĩ nhất (dù cũng biên); nếu spread thật tốt hơn đáng kể (ví dụ do account type khác, giờ giao dịch khác), có thể mở lại M1/M5 cho Nhóm H. Đã soạn prompt gửi Claude Code kiểm tra trực tiếp (xem `prompt_claude_code_real_spread.md`).

**Liên quan:** hypotheses_to_test.md (nhóm H, mục H2), roadmap.md (Phase 3b mục 2), decision_log.md

---

## 6. Domain HOÀN TOÀN KHÁC (2026-07-03) — Tin tức vĩ mô theo lịch (event-time), không phải price-action/swing

Theo yêu cầu "tìm domain hoàn toàn khác" — tất cả 4 ứng viên ở mục 2 (order flow, bid-ask bounce, VWAP, Nhóm H) đều thuộc 1 họ domain chung: suy luận từ HÀNH VI GIÁ/KHỐI LƯỢNG thuần túy (price-action), trigger là 1 mức giá hoặc swing cụ thể. Domain mới này khác hẳn về BẢN CHẤT trigger: **thời điểm được lên lịch trước** (scheduled event-time), không phụ thuộc gì vào hình dạng giá trước đó.

**Cơ chế học thuật (đã research, có nguồn):**
- Thông báo vĩ mô định kỳ (NFP, CPI, FOMC) là nguồn thông tin công khai gây ra "spike" thanh khoản/biến động ngay sau công bố — cơ chế chuẩn trong market microstructure (information arrival → intense trading + volatility spike).
- Nghiên cứu định lượng cụ thể trên vàng: cú sốc chính sách tiền tệ (FOMC) làm biến động vàng tăng rõ rệt ở 5 và 10 phút sau công bố, mức điều chỉnh ở phút thứ 10 gấp ~3 lần phút thứ 5 — tức biến động KHÔNG dừng ngay lập tức mà tiếp tục mở rộng trong vài phút đầu (Nguồn: ScienceDirect, "How do the gold intra-day returns and volatility react to monetary policy shocks?").
- Thông tin vĩ mô được "hấp thụ" hoàn toàn vào giá trong khoảng 60 phút sau công bố theo nghiên cứu tổng hợp 62 sự kiện vĩ mô từ 3 khu vực giao dịch vàng chính (Trung Quốc/Eurozone/Mỹ) (Nguồn: ScienceDirect, "How do macroeconomic news surprises affect round-the-clock price discovery of gold?").
- Có bằng chứng về "price drift" TRƯỚC công bố chính thức (thông tin cá nhân/tổ chức lớn) — góc nhìn khác, chưa test (Nguồn: ECB Working Paper Series No. 1901, "Price drift before U.S. macroeconomic news: private information?").
- Riêng biến động nội-ngày của kim loại quý (5-phút, 15+ năm dữ liệu) có tính chu kỳ rõ rệt theo giờ trong ngày (session), không chỉ quanh tin tức (Nguồn: PMC/NCBI, "Stylized facts of intraday precious metals").

**Dữ liệu sẵn có (không cần Claude Code kéo thêm):** `data/nfp_release_dates.csv` (861 ngày NFP), `data/cpi_release_dates.csv` (947 ngày CPI), `data/fomc_dates.csv` (82 ngày FOMC) — đã có sẵn từ Phase 6/7 (dùng cho news-blackout filter của GoldFadeBreakout), phủ đủ giai đoạn dữ liệu H1 (2017-2026)/M5 (2025-2026)/M1 (2026, ít sự kiện hơn do chỉ 3.4 tháng). Giờ công bố cố định theo ET (NFP/CPI 8:30 ET, FOMC 14:00 ET) — quy đổi UTC DST-aware đã có sẵn logic trong `gen_news_blackout.py`.

**Ưu điểm quan trọng so với Nhóm H:** sự kiện tin tức lên lịch THƯA (NFP/CPI mỗi tháng 1 lần, FOMC ~8 lần/năm) — về bản chất KHÔNG bị lỗi chồng lấn/overlap vừa phát hiện ở mục H4 (Nhóm H), vì khoảng cách giữa 2 sự kiện tin tức luôn hàng trăm/nghìn bar, không phải 1 bar như swing-break.

**Giả thuyết cụ thể sẽ test (N1 — chưa test, sắp làm ngay sau mục này):** Momentum ban đầu (hướng đi trong K phút đầu sau công bố) có tiếp diễn (continuation) trong N phút tiếp theo hay không — so với đối chứng placebo (thời điểm ngẫu nhiên KHÔNG phải giờ tin tức, đo y hệt logic). Đây là hướng tận dụng được cả 2 nguồn học thuật trên (biến động mở rộng dần trong 5-10 phút đầu = có thể có momentum thật trong cửa sổ đó, không phải random walk ngay từ đầu).

**Liên quan:** analysis/gen_news_blackout.py, data/nfp_release_dates.csv, data/cpi_release_dates.csv, data/fomc_dates.csv
