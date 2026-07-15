# Khảo sát toàn diện các phương pháp trading phổ biến hiện nay — áp market-truth + đối chiếu dữ liệu thật XAUUSD của dự án

**Ngày:** 2026-07-07. **Mục đích:** trả lời câu hỏi của Mduc — đào sâu các phương pháp trade nổi hiện nay, áp đúng tư duy/logic đã xây (3 lăng kính market-truth: vật chất/thị trường/con người + kỷ luật domain/pattern/constraint), phân tích trade-off, và đánh giá khả thi tự xây hệ thống riêng dựa trên chúng.

**Cách đọc:** mỗi phương pháp được gắn 1 nhãn bằng chứng dựa trên nguồn thật đã tìm (không suy diễn):
- **Học thuật vững** — có nghiên cứu peer-review độc lập xác nhận, biết rõ cơ chế kinh tế.
- **Hỗn hợp/suy giảm** — có bằng chứng ban đầu nhưng suy yếu qua thời gian hoặc phụ thuộc điều kiện.
- **Chỉ có bằng chứng thực hành (practitioner-only)** — phổ biến, có logic hợp lý, nhưng không có nghiên cứu độc lập kiểm chứng.
- **Có bằng chứng phản bác rõ** — nghiên cứu/dữ liệu cho thấy không hoạt động như tuyên bố.

Ở cuối mỗi mục, phần "**Đối chiếu dự án**" trỏ tới hypotheses_to_test.md/confirmed_mechanisms_catalog.md nếu XAUUSD H1 của dự án đã trực tiếp test 1 phần cơ chế đó — đây là phần giá trị nhất vì không phải suy diễn từ nguồn ngoài mà là bằng chứng riêng, thật, trên đúng instrument/khung giờ đang dùng.

---

## 1. Bảng phân loại tổng quan

| Nhóm gốc | Phương pháp | Nhãn bằng chứng |
|---|---|---|
| A. Trường phái cấu trúc thị trường/tường thuật tổ chức | ICT (Inner Circle Trader) | Chỉ có bằng chứng thực hành |
| | SMC (Smart Money Concepts) | Chỉ có bằng chứng thực hành, bị phê bình học thuật trực tiếp |
| | Wyckoff Method | Chỉ có bằng chứng thực hành (lâu đời, có logic supply/demand hợp lý) |
| | Dow Theory / chart pattern cổ điển (head-shoulders, triangle...) | Chỉ có bằng chứng thực hành, hindsight bias cao |
| | Elliott Wave Theory | Bị phê bình học thuật trực tiếp (quá chủ quan) |
| | Harmonic patterns (Gartley/Bat/Butterfly/Crab) | Có bằng chứng phản bác 1 phần (Fibonacci ratio không đặc biệt) |
| | Fibonacci retracement/extension | Có bằng chứng phản bác rõ khi dùng độc lập |
| | Price Action thuần túy (Al Brooks style) | Chỉ có bằng chứng thực hành |
| B. Hệ thống theo xu hướng (systematic trend) | Turtle Trading / Donchian breakout | Hỗn hợp/suy giảm |
| | Moving average crossover | Hỗn hợp/suy giảm (âm sau chi phí ở FX) |
| | Time-series momentum (học thuật, Moskowitz et al.) | Học thuật vững (ở quy mô tháng, KHÔNG phải H1 — dự án đã tự test) |
| C. Mean-reversion / dao động | RSI/Bollinger Band mean-reversion | Hỗn hợp, dễ bị over-tune |
| | Statistical arbitrage / pairs trading | Học thuật vững nhưng suy giảm mạnh (crowding) |
| D. Volume & order-flow (vi cấu trúc tổ chức) | Volume Profile / Market Profile (Steidlmayer) | Chỉ có bằng chứng thực hành |
| | Order flow / Footprint / DOM | Chỉ có bằng chứng thực hành, cần dữ liệu Level 2 (không có ở retail MT5 Standard) |
| | VWAP-based trading | Học thuật vững CHO MỤC ĐÍCH GỐC (benchmark thực thi tổ chức), suy diễn yếu khi dùng làm tín hiệu retail |
| E. Đa khung giờ & phiên | Multi-Timeframe/Triple Screen (Elder) | Chỉ có bằng chứng thực hành |
| | Session/kill-zone timing | Dự án đã Confirmed 1 phần (A1/A3) |
| F. Vĩ mô/cơ bản | News/economic calendar trading | Dự án đã test và Reject các pattern khai thác cụ thể (I/J) |
| | Carry trade / cost-of-carry (real yield) | Học thuật vững về HƯỚNG, nhưng dự án đã Reject dùng DXY/real yield làm tín hiệu ngắn hạn (B1/B3) |
| | COT positioning | Dự án đã Reject (Nhóm M) |
| G. Hiện đại/retail-algo | Grid trading / Martingale EA | Có bằng chứng phản bác toán học rõ (hội tụ về ruin) |
| | ML/AI-based systematic trading | Hỗn hợp, dự án đã tự test và Reject (Nhóm R) |
| | Prop-firm challenge risk framework | Không phải phương pháp sinh tín hiệu — là khung quản lý vốn/rủi ro |

---

## 2. Chi tiết từng phương pháp

### 2.1 ICT (Inner Circle Trader)

**Mô tả:** do Michael J. Huddleston phát triển. Cốt lõi: tổ chức lớn (ngân hàng, quỹ) di chuyển giá qua việc đặt lệnh chiến lược; giá luôn di chuyển VỀ PHÍA thanh khoản (liquidity — nơi dừng lỗ/lệnh chờ tập trung). Công cụ chính: Order Block (nến đối nghịch cuối cùng trước 1 đợt di chuyển mạnh), Fair Value Gap/FVG (khoảng trống giá do di chuyển quá nhanh), Liquidity Pool (đỉnh/đáy bằng nhau, nơi dừng lỗ tập trung), Kill Zone (khung giờ London/New York có thanh khoản cao nhất). [Nguồn: LiteFinance, FXOpen, HowToTrade — xem link cuối tài liệu]

**Nhãn bằng chứng:** chỉ có bằng chứng thực hành — không tìm thấy nghiên cứu học thuật độc lập nào kiểm chứng IPDA (Interbank Price Delivery Algorithm) hay các thuật toán "smart money" cụ thể mà ICT mô tả.

**3 lăng kính:**
- *Vật chất:* nếu tồn tại, kích cỡ edge chưa từng được đo lường độc lập bằng permutation test hay so sánh placebo trong bất kỳ nguồn nào tìm được — chỉ có ví dụ minh họa (cherry-pick biểu đồ).
- *Thị trường:* tuyên bố là domain thật (hành vi tổ chức có chủ đích), nhưng KHÔNG phân biệt được domain với pattern — không có cách nào độc lập xác nhận 1 "order block" là hành vi tổ chức thật chứ không phải bất kỳ vùng hỗ trợ/kháng cự nào được đặt tên lại.
- *Con người:* actor giả định là bàn giao dịch ngân hàng/tổ chức (quy mô lớn, có thể đúng VỀ MẶT KHÁI NIỆM — tổ chức thật sự cần thanh khoản để khớp lệnh lớn), nhưng cơ chế "chủ đích quét thanh khoản retail rồi đảo chiều" không được phân biệt với hành vi thị trường ngẫu nhiên biến động cao quanh mức cũ.

**Đối chiếu dự án:** đây là điểm giá trị nhất — dự án đã **trực tiếp test và Reject dứt điểm** khái niệm nền tảng nhất của ICT/SMC. E1 (chạm swing high/low cũ chưa phá) cho phản ứng THẤP HƠN vùng trống (9.16% vs 13.61%) — ngược hoàn toàn với "liquidity pool" dự đoán. G1 ("sweep-and-reverse" tại mọi mức giá) sau 2 vòng verify (decluster + placebo cùng-domain) cho thấy ~100% hiệu ứng chỉ là volatility clustering (C1/C2) mặc áo khác — không có gì đặc thù cho "liquidity sweep". Đây là 2/24 phương pháp trong tài liệu này có bằng chứng phủ định TRỰC TIẾP từ chính dữ liệu XAUUSD H1 2017-2026 của dự án, không phải suy diễn từ nguồn ngoài.

### 2.2 SMC (Smart Money Concepts)

**Mô tả:** về bản chất là tái đóng gói của ICT với thuật ngữ hơi khác (Break of Structure, Change of Character, Order Block, FVG, Liquidity).

**Nhãn bằng chứng:** bị phê bình học thuật trực tiếp — nguồn earnforex.com (Smart Money Concepts Flaws) chỉ rõ: không có nghiên cứu nào ủng hộ lý thuyết IPDA hay "thuật toán liên ngân hàng phối hợp"; khi bóc tách 1 khái niệm SMC tới bản chất, thường phát hiện đó là khái niệm cổ điển (hỗ trợ/kháng cự, retest, breakout thất bại) được đặt tên mới; hàng nghìn "giáo viên" bán khóa học $500-$5.000 hứa tỷ lệ thắng phi thực tế.

**3 lăng kính:** giống hệt ICT (2.1) — đây thực chất là cùng 1 domain-claim, khác tên.

**Đối chiếu dự án:** cùng bằng chứng phủ định như ICT (E1, G1) vì SMC dùng đúng cơ chế "liquidity sweep/order block".

### 2.3 Wyckoff Method

**Mô tả:** Richard Wyckoff (đầu thế kỷ 20). 3 quy luật nền: cung-cầu, nhân-quả, nỗ lực-kết quả (effort vs result — volume vs price movement). 4 pha thị trường: Accumulation (tổ chức gom hàng âm thầm) → Markup → Distribution (tổ chức bán ra) → Markdown. Entry: mua sau "spring" (giá phá đáy range rồi bật lại nhanh) hoặc breakout có volume cao xác nhận.

**Nhãn bằng chứng:** chỉ có bằng chứng thực hành, nhưng là phương pháp LÂU ĐỜI NHẤT trong nhóm A (hơn 100 năm) và có 1 nguyên lý con — "nỗ lực vs kết quả" (volume cao nhưng giá không di chuyển tương ứng = hấp thụ) — về bản chất logic gần với volatility/volume clustering mà dự án ĐÃ Confirmed thật (C1/C2/C3/E3).

**3 lăng kính:**
- *Vật chất:* không đo lường được edge cụ thể trong nguồn tìm được — chỉ có mô tả định tính pha/schematic.
- *Thị trường:* "effort vs result" là 1 domain claim HỢP LÝ về mặt cơ chế (volume cao + giá không di chuyển = có bên hấp thụ lệnh đối ứng) — đáng chú ý hơn ICT/SMC vì không dựa vào giả định "chủ đích thao túng" mà dựa vào quan sát cung-cầu cơ học.
- *Con người:* actor là nhà đầu tư tổ chức/lớn hoạt động ở quy mô ngày-tuần (accumulation/distribution range thường kéo dài nhiều ngày tới nhiều tuần) — quy mô thời gian phù hợp hơn với D1/H4 hơn là H1 scalp.

**Đối chiếu dự án:** G4 (Initial Balance hẹp → range còn lại rộng hơn, ý tưởng "lò xo nén" tương tự Wyckoff spring/Market Profile) đã bị Reject — ngược hướng hoàn toàn. Nguyên lý "effort vs result" cốt lõi CHƯA được test trực tiếp dưới đúng tên này, nhưng về bản chất cơ chế trùng với C1/C2/C3/E3 đã Confirmed — tức là PHẦN CÓ LÝ của Wyckoff (volume-price divergence) đã được dự án khai thác dưới tên khác (E3: volume spike dẫn trước biến động), còn PHẦN KHÔNG CÓ LÝ (đọc chính xác pha Accumulation/Distribution cụ thể để dự đoán breakout) chưa test và khó test khách quan (định nghĩa pha rất chủ quan).

### 2.4 Dow Theory / Chart pattern cổ điển (Head & Shoulders, Triangle, Flag, Double Top/Bottom)

**Mô tả:** nền tảng phân tích kỹ thuật cổ điển — giá di chuyển theo xu hướng chính/phụ, xác nhận qua volume, và các hình dạng hình học lặp lại (vai-đầu-vai, tam giác, cờ) báo hiệu tiếp diễn/đảo chiều.

**Nhãn bằng chứng:** chỉ có bằng chứng thực hành, hindsight bias cao — nguồn tìm được (về Al Brooks áp dụng head-shoulders) chỉ rõ: "không có bằng chứng các giải thích này đúng, ngay cả khi trader dùng nó có lời"; từ khi sàn giao dịch pit-based biến mất, thị trường ẩn danh khiến việc kiểm chứng bất kỳ giải thích hành vi nào gần như bất khả thi.

**3 lăng kính:**
- *Vật chất:* không có nghiên cứu định lượng riêng cho head-shoulders/triangle được tìm thấy — chỉ có mô tả định tính.
- *Thị trường:* pattern hình học được đặt tên dựa trên HÌNH DẠNG chứ không phải cơ chế — đúng dạng "domain giả" kinh điển (giống lỗi mà G1 mắc phải): bất kỳ hình dạng nào cũng CÓ THỂ xảy ra ngẫu nhiên trong 1 chuỗi giá có volatility clustering, và việc "nhận ra" pattern sau khi nó hoàn thành (hindsight) không chứng minh nó có giá trị dự báo trước.
- *Con người:* không actor cụ thể — dựa vào giả định mơ hồ "tâm lý đám đông tạo hình dạng lặp lại".

**Đối chiếu dự án:** dự án chưa test trực tiếp chart pattern hình học cụ thể nào (khác với ICT/Wyckoff, các pattern cổ điển như H&S/triangle không nằm trong domain map A-Y hiện tại) — đây là 1 khoảng trống thật, nhưng độ ưu tiên thấp vì bằng chứng ngoài đã cho thấy hindsight bias cao và không có cơ chế kinh tế rõ ràng để pre-register giả thuyết đúng cách (bài học domain-con-nguoi.md: phải suy luận được VỠ Ở STAGE NÀO trước khi test, chart pattern hình học không có bias tâm lý cụ thể để bám vào).

### 2.5 Elliott Wave Theory

**Mô tả:** Ralph Nelson Elliott (1930s) — giá di chuyển theo 5 sóng đẩy (impulse) + 3 sóng điều chỉnh (corrective), lặp lại ở nhiều quy mô (fractal).

**Nhãn bằng chứng:** bị phê bình học thuật trực tiếp. Benoit Mandelbrot: dự báo sóng "là nghệ thuật mà phán đoán chủ quan của chartist quan trọng hơn phán quyết khách quan, có thể lặp lại của con số", "hồ sơ của nó, như hầu hết phân tích kỹ thuật, tốt nhất là hỗn hợp". David Aronson: "nguyên lý Elliott Wave, như được thực hành phổ biến, không phải 1 lý thuyết hợp pháp, mà là 1 câu chuyện", có "khả năng đáng kinh ngạc là khớp với BẤT KỲ đoạn nào của lịch sử thị trường xuống tới từng biến động nhỏ nhất" — tức là không thể bị bác bỏ (unfalsifiable), dấu hiệu rõ của pseudoscience.

**3 lăng kính:**
- *Vật chất:* không đo lường được — bản chất không thể backtest khách quan (chính thực hành giả thừa nhận "điều này không phù hợp để backtest" do vấn đề chủ quan trong đếm sóng).
- *Thị trường:* claim là fractal/tự đồng dạng qua nhiều quy mô — về mặt khái niệm TRÙNG với Fractal Market Hypothesis (Peters 1991, đã dùng trong `research_timeframe_methods.md`) nhưng Elliott không có cơ sở toán học thống kê nghiêm ngặt như FMH, chỉ là quy tắc đếm sóng chủ quan.
- *Con người:* claim ngầm là "tâm lý đám đông" tạo sóng nhưng không chỉ rõ bias tâm lý cụ thể nào, ở stage nào (vi phạm trực tiếp yêu cầu domain-con-nguoi.md).

**Đối chiếu dự án:** không test trực tiếp (đúng bản chất không thể pre-register khách quan) — độ ưu tiên nghiên cứu thêm: THẤP NHẤT trong toàn bộ danh sách, đây là phương pháp duy nhất mà giới phê bình học thuật đồng thuận cao nhất là không thể kiểm chứng bằng thiết kế.

### 2.6 Harmonic Patterns (Gartley, Bat, Butterfly, Crab, Shark)

**Mô tả:** cấu trúc giá 4-5 điểm xoay (XABCD) với tỷ lệ Fibonacci nghiêm ngặt giữa các đoạn (38.2%, 50%, 61.8%, 78.6%, 127.2%, 161.8%). Gartley (H.M. Gartley, sách "Profits in the Stock Market"), cải tiến bởi Larry Pesavento (thêm tỷ lệ Fibonacci), mở rộng bởi Scott Carney (Bat/Butterfly/Crab/Shark).

**Nhãn bằng chứng:** có bằng chứng phản bác 1 phần — không tìm thấy nghiên cứu định lượng cho RIÊNG harmonic pattern, nhưng nền tảng của nó (tỷ lệ Fibonacci) đã bị phản bác trực tiếp (xem 2.7).

**Đối chiếu dự án:** chưa test — nhưng vì cơ chế nền (Fibonacci ratio) đã có bằng chứng phản bác độc lập, độ ưu tiên thấp.

### 2.7 Fibonacci Retracement/Extension

**Mô tả:** dùng tỷ lệ dãy Fibonacci (23.6%, 38.2%, 50%, 61.8%, 78.6%) để dự đoán vùng giá đảo chiều/tiếp diễn.

**Nhãn bằng chứng:** có bằng chứng phản bác rõ khi dùng độc lập — nghiên cứu peer-review (ScienceDirect, "Automatic identification and evaluation of Fibonacci retracements") tìm thấy: xác suất giá bật lại tại 1 vùng Fibonacci THỐNG KÊ KHÔNG THỂ PHÂN BIỆT với xác suất bật lại tại bất kỳ vùng KHÔNG-Fibonacci nào khác. Kết quả thực nghiệm không ủng hộ việc dùng Fibonacci retracement như 1 rule kỹ thuật độc lập.

**3 lăng kính:**
- *Vật chất:* edge = 0 khi test độc lập (bằng chứng trực tiếp, không phải suy diễn).
- *Thị trường:* đây là ví dụ RÕ NHẤT của "domain giả" — không có cơ chế thị trường nào khiến giá "biết" tỷ lệ toán học 61.8%; nếu có phản ứng, đó là do NHIỀU người cùng nhìn vào cùng mức (self-fulfilling qua hành vi tập thể), không phải quy luật tự nhiên của giá.
- *Con người:* cơ chế thật (nếu có) là hành vi tập thể/anchoring của TRADER RETAIL nhìn vào cùng công cụ phổ biến — không phải "thị trường tuân theo toán học tự nhiên" như tuyên bố phổ biến.

**Đối chiếu dự án:** liên quan gần nhất là E4 (mức giá tròn $10/$50) — Confirmed hiệu ứng nhỏ (+0.65 đến +1.46 điểm %) đúng với cơ chế "anchoring tập thể" (con người chú ý vào mức dễ nhớ), khác hẳn Fibonacci (không có cơ sở toán học tự nhiên). Đây là 1 minh chứng tốt: hiệu ứng "mức giá được nhiều người chú ý" có thể có thật (E4) nhưng phải qua đúng mức NHIỀU NGƯỜI THỰC SỰ DÙNG (số tròn, dễ nhớ) chứ không phải mức được 1 công cụ kỹ thuật ít phổ biến hơn (Fibonacci) chỉ ra.

### 2.8 Price Action thuần túy (trường phái Al Brooks / "naked chart trading")

**Mô tả:** đọc giá trực tiếp qua hành vi nến (không dùng indicator), phân loại thị trường thành trend/range, dùng cấu trúc nến (bar-by-bar) để tìm entry.

**Nhãn bằng chứng:** chỉ có bằng chứng thực hành — nguồn tìm được thừa nhận "không có bằng chứng các giải thích này đúng, ngay cả khi trader dùng nó có lời" và tính ẩn danh của thị trường điện tử khiến việc kiểm chứng "tại sao 1 pattern nến hoạt động" gần như bất khả thi.

**Đối chiếu dự án:** đây là phương pháp dự án đã test NHIỀU NHẤT dưới nhiều tên khác nhau — G5 (candlestick folklore, pin bar/engulfing, Rejected), và quan trọng nhất Nhóm S (wick_ratio, dẫn xuất ĐÚNG chuỗi Don Norman thay vì copy tên pattern) — phát hiện: wick ratio CÓ tương quan thật (nhỏ) nhưng THEO HƯỚNG TIẾP DIỄN, ngược với hầu hết price-action folklore vốn diễn giải wick dài là tín hiệu đảo chiều (giống pin bar). Đây là 1 phát hiện có giá trị thật: price action "đọc bằng mắt" có thể sai cả về HƯỚNG diễn giải, không chỉ về việc "có tín hiệu hay không".

### 2.9 Turtle Trading / Donchian Channel Breakout

**Mô tả:** Richard Dennis/William Eckhardt (1983) — mua breakout 20 ngày, thoát ở đáy 10 ngày (và ngược lại), dùng ATR (N) để định cỡ vị thế.

**Nhãn bằng chứng:** hỗn hợp/suy giảm — thành công lịch sử thập niên 1980 đã tài liệu hóa rõ (thí nghiệm Dennis/Eckhardt). Nghiên cứu hiện đại (SAFEX, futures Nam Phi 2012-2014) cho thấy Donchian cải thiện risk-adjusted return so với benchmark. NHƯNG nhiều backtest độc lập hiện đại cho kết quả không nhất quán theo thị trường/khung giờ, và đa số nghiên cứu cho rằng luật gốc không còn edge như cũ nếu không điều chỉnh cho thị trường hiện đại (thanh khoản/thuật toán cao hơn nhiều so với 1980s).

**3 lăng kính:**
- *Vật chất:* edge gốc (nếu có) đã suy giảm do "crowding" (quá nhiều người áp dụng cùng luật sau khi công khai) — hiện tượng tương tự đã ghi nhận ở stat arb (2.11).
- *Thị trường:* domain claim = trend/momentum tồn tại thật (được academic time-series momentum ủng hộ ở quy mô DÀI HẠN — 12 tháng, không phải ngày).
- *Con người:* actor gốc là CTA/managed futures fund hoạt động multi-market, multi-decade — quy mô thời gian và danh mục (nhiều thị trường cùng lúc để trung bình hóa) khác hẳn 1 EA đơn-instrument gold $200 vốn.

**Đối chiếu dự án:** T1 (time-series momentum kiểu Moskowitz, lookback 12 tháng) test trên D1 XAUUSD — p=0.076, không đạt ý nghĩa, split-half không nhất quán (nửa sau 2020-2026 mạnh hơn hẳn nửa đầu, dấu hiệu regime-concentration). F3 (tự tương quan dấu return H1) cho thấy ĐẢO CHIỀU nhẹ, không phải tiếp diễn — tức là ở quy mô H1 (khung EA của dự án), bằng chứng THẲNG NGƯỢC với logic breakout-and-hold của Turtle. Turtle-style chỉ có cơ sở lý thuyết mạnh ở quy mô THÁNG (đã academic-confirm qua Moskowitz), không phải H1 — vấn đề actor-timescale kinh điển (bài học Lego: đúng object, sai quy mô thời gian).

### 2.10 Moving Average Crossover

**Mô tả:** tín hiệu mua/bán khi MA ngắn cắt MA dài (ví dụ 50/200 "golden cross/death cross").

**Nhãn bằng chứng:** hỗn hợp/suy giảm — nghiên cứu về DMAC (Duke University, Campbell/Viceira) và các nghiên cứu ETF chỉ ra: phần lớn lợi nhuận tiềm năng bị mất vào chi phí giao dịch; MA strategy có Sharpe/return thấp hơn buy-and-hold trên ETF tradable dù có thể tốt hơn trên index không giao dịch được (do phí/slippage).

**Đối chiếu dự án:** cùng bản chất domain với Turtle (2.9) — trend-following hệ thống. Cùng vấn đề: F3 (H1) không ủng hộ tiếp diễn, T1 (D1, 12 tháng) chỉ yếu/không nhất quán.

### 2.11 Time-series Momentum (học thuật — Moskowitz, Ooi & Pedersen 2012)

**Mô tả:** momentum thời gian (không phải cross-sectional) — return 12 tháng gần nhất dự báo return tháng tới, test trên 58 futures/forward instrument gồm cả hàng hóa, đăng trên Journal of Financial Economics.

**Nhãn bằng chứng:** học thuật vững NHẤT trong toàn bộ nhóm B — đây là nghiên cứu peer-review với mẫu rộng, replication nhiều lần, khác hẳn ICT/SMC/Elliott (chỉ có "practitioner wisdom"). Nhưng bằng chứng CHỈ áp dụng ở quy mô lookback 12 tháng/hold 1 tháng — không phải "higher timeframe" H4/D1 day-trading mà nhiều hệ thống MTF/ICT retail tự nhận là dùng "time series momentum".

**Đối chiếu dự án:** T1 test đúng công thức gốc (lookback 12 tháng, hold 1 tháng, resample D1→tháng) trên XAUUSD — p=0.076, KHÔNG đạt ngưỡng, dù hướng/độ lớn nhất quán qua lookback 6/24 tháng. Đây là bằng chứng học thuật tốt nhất trong toàn bộ khảo sát này CŨNG không replicate rõ ràng trên riêng gold ở mẫu 2014-2026 — có thể do N=138 tháng quá nhỏ để đạt power thống kê (đây là giới hạn mẫu, không phải bằng chứng phủ định dứt khoát, khác các Reject khác trong tài liệu).

### 2.12 Mean-Reversion (RSI/Bollinger Band oscillator)

**Mô tả:** RSI overbought (>70)/oversold (<30), Bollinger Band chạm dải ngoài → kỳ vọng giá quay về trung bình.

**Nhãn bằng chứng:** hỗn hợp — nguồn tìm được cảnh báo rõ: "over-tuning tham số luôn tạo khoảng cách lớn nhất giữa backtest và live" (ví dụ RSI(2)<7 thay vì <10 có thể thổi phồng Sharpe 30-50% trong backtest, biến mất khi live).

**Đối chiếu dự án:** F3 (tự tương quan dấu H1) thực ra ủng hộ 1 dạng mean-reversion NHẸ (đảo chiều nhẹ, nhất quán 10/10 năm) — nhưng dự án CHƯA test trực tiếp RSI/Bollinger cụ thể trên XAUUSD H1. Đây là 1 khoảng trống thật đáng cân nhắc, NHƯNG dự án đã học được bài học quan trọng liên quan (Nhóm S/wick_ratio, Nhóm Q/G2): mọi tín hiệu nhỏ tìm được đều bị chi phí Standard $0.24 xóa sạch — RSI/Bollinger rất có thể sẽ gặp đúng vấn đề tương tự (gross edge nhỏ, net âm) nếu tồn tại, dựa trên pattern lặp lại 100% trong dự án này (Nhóm Q, S, và cả Y2 placebo).

### 2.13 Statistical Arbitrage / Pairs Trading

**Mô tả:** giao dịch market-neutral trên spread giữa 2+ tài sản có đồng liên kết (cointegration), đặt cược spread quay về trung bình.

**Nhãn bằng chứng:** học thuật vững nhưng suy giảm mạnh — Poterba & Summers (1988), Gatev/Goetzmann/Rouwenhorst (2006) báo cáo lợi nhuận mạnh tới 2002; Do & Faff (2010, 2012) ghi nhận suy giảm ĐÁNG KỂ sau khi nghiên cứu công bố — chính bằng chứng học thuật là câu chuyện về "crowding/decay", không phải edge bền vững.

**Đối chiếu dự án:** không áp dụng trực tiếp — dự án giao dịch 1 instrument (XAUUSD) đơn lẻ với $200 vốn, không đủ để mở vị thế market-neutral đa tài sản (cần margin cho ít nhất 2 chân lệnh đồng thời). Ghi nhận đây là 1 domain có nền tảng học thuật thật nhưng KHÔNG PHÙ HỢP vật chất (vốn quá nhỏ để giao dịch cặp).

### 2.14 Volume Profile / Market Profile (Steidlmayer, TPO, Value Area)

**Mô tả:** J. Peter Steidlmayer (CBOT, 1980s) — biểu diễn giá theo thời gian dừng lại ở mỗi mức (TPO) hoặc volume giao dịch tại mỗi mức. Value Area = vùng chứa 70% hoạt động. Chiến lược: giá quay lại Value Area sau breakout = tín hiệu đảo chiều; Initial Balance hẹp = nén, chờ mở rộng.

**Nhãn bằng chứng:** chỉ có bằng chứng thực hành — không tìm thấy nghiên cứu định lượng độc lập cho Value Area/TPO cụ thể.

**Đối chiếu dự án:** **đã test trực tiếp và Reject** — G4 (Initial Balance hẹp → range còn lại RỘNG HƠN, ý tưởng "lò xo nén" cốt lõi của Market Profile) cho kết quả NGƯỢC HƯỚNG hoàn toàn với dự đoán. Đây là 1 trong số ít phương pháp có bằng chứng phủ định trực tiếp từ dữ liệu riêng của dự án.

### 2.15 Order Flow / Footprint Chart / DOM (Depth of Market)

**Mô tả:** phân tích khối lượng mua/bán thực thi tại từng mức giá theo thời gian thực (footprint chart), Delta (chênh lệch mua chủ động - bán chủ động).

**Nhãn bằng chứng:** chỉ có bằng chứng thực hành — nguồn tìm được chủ yếu là nội dung hướng dẫn thực hành (prop firm, nhà cung cấp phần mềm), không có nghiên cứu peer-review.

**Vật chất — giới hạn cứng quan trọng nhất:** dữ liệu Level 2/DOM/footprint yêu cầu kết nối dữ liệu tick-by-tick với thông tin bid/ask thực thi chi tiết — **retail MT5 Standard account của Exness không cung cấp dữ liệu này** (chỉ có OHLCV tick_volume tổng hợp, không phải volume mua/bán tách biệt thật). Đây là giới hạn vật chất cứng, không phải vấn đề ý tưởng — dự án ĐÃ thử proxy gần nhất (Lee-Ready proxy trên tick data Dukascopy, Phase 3b) và không đủ độ tin cậy để dùng làm nền tảng chiến lược.

**Đối chiếu dự án:** không khả thi thực hiện đầy đủ với broker/account type hiện tại — không đáng đầu tư thêm thời gian trừ khi đổi loại tài khoản/broker cung cấp Level 2 (thường chỉ có ở CME futures qua sàn chuyên dụng, không phải retail FX/CFD gold).

### 2.16 VWAP (Volume-Weighted Average Price)

**Mô tả:** giá trung bình theo trọng số volume trong phiên, dùng làm benchmark thực thi tổ chức (mua dưới VWAP = tốt, bán trên VWAP = tốt). ~20% khối lượng thuật toán tại Mỹ dùng VWAP.

**Nhãn bằng chứng:** học thuật vững CHO MỤC ĐÍCH GỐC (đo lường chất lượng thực thi lệnh lớn) — nhưng đây là 1 điểm quan trọng cần phân biệt: VWAP hiệu quả NHƯ MỘT BENCHMARK THỰC THI (tổ chức tự đo lường mình so với VWAP), không phải NHƯ MỘT TÍN HIỆU DỰ BÁO GIÁ cho trader retail. Dùng VWAP làm đường hỗ trợ/kháng cự retail là suy diễn khác hẳn mục đích gốc.

**3 lăng kính:** actor đúng là tổ chức thực thi lệnh LỚN (hàng trăm nghìn cổ phiếu/hợp đồng chia nhỏ theo volume trong ngày) — hoàn toàn khác quy mô 0.01 lot của $200 vốn. Dùng VWAP tại quy mô nhỏ là sai actor-context kiểu Lego (đúng object, sai "phòng" — công cụ đo lường thực thi lệnh lớn, không phải tín hiệu định hướng bán lẻ).

**Đối chiếu dự án:** chưa test — độ ưu tiên thấp vì lý do actor-mismatch nêu trên, không phải vì thiếu dữ liệu.

### 2.17 Multi-Timeframe Analysis / Triple Screen (Alexander Elder)

**Mô tả:** dùng khung dài xác định xu hướng, khung trung xác định setup, khung ngắn xác định entry chính xác.

**Đối chiếu dự án:** đã research kỹ trong `research_timeframe_methods.md` (phiên trước) — kết luận: đây là 1 quy tắc TỔ CHỨC PHÂN TÍCH hợp lý (giảm nhiễu, tăng tín hiệu/nhiễu), không phải bản thân 1 domain sinh edge — giá trị của nó phụ thuộc HOÀN TOÀN vào chất lượng tín hiệu ở từng khung được chọn. Dự án đã áp dụng đúng tinh thần này ở Nhóm W (cascade 3 tầng: khung giờ + trigger + hướng) — kết quả tốt nhất dự án về mặt R gộp/ròng, dù chưa đạt ý nghĩa thống kê (mẫu nhỏ).

### 2.18 Session/Kill-zone Timing

**Đối chiếu dự án:** đã Confirmed 1 phần — A1 (range overlap London/NY > Asia, 1.762x), A3 (đỉnh/đáy ngày tập trung vào overlap 24-25% vs kỳ vọng 16.7%). Đây là phần DUY NHẤT của "ICT Kill Zone" concept có bằng chứng thật độc lập từ dữ liệu dự án — tách biệt hoàn toàn khỏi phần liquidity-sweep (đã Reject).

### 2.19 News/Economic Calendar Trading

**Đối chiếu dự án:** test kỹ nhất trong toàn dự án — I2/J1 Confirmed cơ chế (biến động mở rộng thật quanh tin/London Fix, p cực nhỏ), nhưng 4 pattern khai thác cụ thể (continuation, straddle gốc, straddle+buffer, fade-whipsaw) đều Reject sau verify tick-level thật — nguyên nhân hệ thống: lỗi "cả 2 mức bị chạm trong 1 bar" luôn cho PnL âm 8-43% khi giải quyết đúng thứ tự tick thật. Kết luận cấp pattern-archetype: dừng thử biến thể "bracket/fade ngay tại trigger cố định" dưới bất kỳ hình thức nào.

### 2.20 Carry Trade / Cost-of-Carry (Real Yield Driver)

**Mô tả:** vàng không sinh lợi tức (zero-yield asset) → khi lãi suất thực (real yield, TIPS 10Y) tăng, chi phí cơ hội giữ vàng tăng → tương quan âm với giá vàng. Nguồn 2026 xác nhận: Fed giữ lãi suất 3.50-3.75% suốt nửa đầu 2026 gây áp lực giảm giá vàng ngắn hạn; các yếu tố khác (NHTW mua ròng, đồng USD yếu, rủi ro tài khóa) đồng thời hỗ trợ giá tăng mạnh 2025-2026.

**Nhãn bằng chứng:** học thuật vững về HƯỚNG dài hạn (cơ chế kinh tế rõ ràng, được nhiều nguồn 2026 xác nhận nhất quán) — nhưng đây là 1 domain vĩ mô CHẬM (tháng-quý), không phải tín hiệu ngày/giờ.

**Đối chiếu dự án:** **đã test và Reject dùng làm tín hiệu ngắn hạn** — B3 (kênh real yield KHÔNG "sạch" hơn kênh DXY), B1 (tương quan Gold-DXY không ổn định theo thời gian, có lúc đổi dấu). Cơ chế vĩ mô có thể ĐÚNG ở quy mô tháng-quý (khớp với các nguồn 2026 tìm được) nhưng dự án đã chứng minh riêng: không dùng được làm rule giao dịch H1 vì (1) tương quan không ổn định đủ để làm điều kiện lọc máy móc, (2) đây là domain hoạt động ở quy mô actor-timescale khác (quỹ vĩ mô, chu kỳ chính sách tiền tệ — tháng/quý) so với EA H1 (giờ/ngày) — đúng vấn đề Lego actor-timescale mismatch.

### 2.21 COT (Commitment of Traders) Positioning

**Đối chiếu dự án:** đã test và Reject dứt điểm (Nhóm M) — không tổ hợp nào (extreme long/short × cửa sổ 2/3 năm) đạt ý nghĩa, tương quan z-score vs forward return ≈0.

### 2.22 Grid Trading / Martingale EA

**Mô tả:** đặt nhiều lệnh ở các mức giá cách đều (grid) hoặc tăng gấp đôi khối lượng sau mỗi lệnh thua (martingale thuần), không cần dự báo hướng — chỉ cần giá dao động đủ để "trung bình giá" có lời.

**Nhãn bằng chứng:** có bằng chứng phản bác toán học RÕ RÀNG NHẤT trong toàn bộ danh sách — martingale thuần có drift kỳ vọng = 0 theo định nghĩa toán học, tổng lỗ lũy kế sau n bước thua liên tiếp = 2^n (tăng theo cấp số nhân); grid 2 chiều không tăng gấp đôi nhưng tích lũy thêm 1 lệnh thua ở MỖI mức grid bị giá đi qua — hệ thống grid không ràng buộc hội tụ toán học về ruin (phá sản), mô hình điển hình: lãi đều đặn nhiều tuần/tháng, rồi lỗ thảm khốc xóa sạch trong vài ngày.

**3 lăng kính:**
- *Vật chất:* đây là điểm CỰC KỲ quan trọng cho $200 vốn — grid/martingale nhân xác suất ruin lên rất nhanh khi vốn nhỏ (nguồn xác nhận trực tiếp: "chạy cùng risk setting trên tài khoản nhỏ đẩy xác suất ruin cao hơn hẳn tài khoản vendor lớn"). $200/1:1000 leverage là ĐÚNG kiểu tài khoản nhỏ mà cảnh báo này áp dụng trực tiếp nhất.
- *Thị trường:* không dựa vào edge định hướng nào — bản chất là đánh cược "giá sẽ dao động đủ hẹp trong đủ lâu", tương đương bán quyền chọn ẩn (short volatility/short tail) mà không được trả phí premium rõ ràng.
- *Con người:* KHÔNG liên quan tới bất kỳ actor/bias tâm lý thị trường nào — đây là vấn đề THUẦN TOÁN HỌC QUẢN LÝ VỐN, không phải domain thị trường.

**Đối chiếu dự án:** dự án CHƯA và KHÔNG NÊN thử grid/martingale — phù hợp hoàn toàn với nguyên tắc đã thiết lập từ đầu dự án (tách bạch signal quality khỏi money management, ưu tiên hiểu cơ chế trước khi khai thác) và với thực tế vốn $200 thật. Đây là phương pháp DUY NHẤT trong toàn bộ 24 mà khuyến nghị rõ ràng là KHÔNG THEO ĐUỔI DƯỚI BẤT KỲ HÌNH THỨC NÀO, không phải vì thiếu bằng chứng mà vì có bằng chứng toán học phản bác trực tiếp kết hợp với constraint vốn thật.

### 2.23 ML/AI-based Systematic Trading

**Mô tả:** dùng mô hình học máy (regression/classification/deep learning) để dự đoán hướng/độ lớn di chuyển giá từ nhiều feature.

**Nhãn bằng chứng:** hỗn hợp — nguồn 2026 xác nhận: "90% trader algo retail không vượt qua được buy-and-hold trong năm đầu live"; hệ thống lai ML+rule vượt trội ML thuần túy do tránh overfitting; kỳ vọng thực tế: win rate 50-60%, Sharpe ratio mục tiêu >1.5 (không phải các tuyên bố marketing "300% trong 30 ngày" — thường là cherry-pick/survivorship bias/gian lận).

**Đối chiếu dự án:** đã tự test 2 lần (Nhóm P classification, Nhóm R regression) và Reject cả 2 sau verify sâu — phát hiện quan trọng nhất: kết quả "đẹp" ban đầu (p=0.0001) hóa ra chỉ là filter đơn giản atr_pct (C1/C2 đội lốt), tập trung 1 giai đoạn hẹp, và tail risk vượt 100% vốn $200. Đây là bằng chứng THỰC NGHIỆM RIÊNG của dự án khớp chính xác với cảnh báo chung của ngành (ML dễ tự lừa dối bằng con số đẹp nếu không verify sâu).

### 2.24 Prop-firm Challenge Risk Framework

**Mô tả:** không phải phương pháp sinh tín hiệu — là khung quản lý vốn/rủi ro phổ biến hiện nay (2026): mục tiêu lợi nhuận cố định (8-10%), giới hạn lỗ ngày (3-5%), giới hạn lỗ tổng (8-10%), thưởng cho tính NHẤT QUÁN lặp lại thay vì 1 lần vượt qua.

**Ý nghĩa cho dự án:** đây là 1 khung tư duy quản lý vốn đáng tham khảo RIÊNG cho phần quản lý vốn (Track B) của dự án — không phải vì cần "pass challenge" (Mduc dùng vốn thật $200, không phải tài khoản prop firm) mà vì logic "ưu tiên nhất quán/giới hạn lỗ ngày nghiêm ngặt hơn là tối đa hóa lợi nhuận 1 lần" phù hợp trực tiếp với thực tế vốn nhỏ, rủi ro tail-risk đã phát hiện nhiều lần trong dự án (Nhóm R: 1 lệnh lỗ vượt 100% vốn; Nhóm Q: SL=2xATR = 11.6-23.1% vốn/lệnh).

---

## 3. Bảng so sánh trade-off toàn diện

| Phương pháp | Yêu cầu dữ liệu | Khớp timeframe H1 ($200/Standard) | Độ chặt bằng chứng | Nhạy cảm chi phí GD | Rủi ro đặc thù | Tự động hóa EA |
|---|---|---|---|---|---|---|
| ICT/SMC | OHLCV cơ bản | Tuyên bố có, dữ liệu bác bỏ (E1/G1) | Rất thấp | Cao (nhiều lệnh nhỏ) | Ảo tưởng "đọc được tổ chức" | Khó (định nghĩa order block chủ quan) |
| Wyckoff | OHLCV + volume | Vừa (pha kéo dài ngày-tuần, lệch khỏi H1) | Thấp (nhưng effort/result có lõi hợp lý — trùng C1/C2/E3 đã Confirmed) | Trung bình | Định nghĩa pha chủ quan | Khó |
| Dow/chart pattern cổ điển | OHLCV | Thấp (hindsight bias) | Rất thấp | Cao | Diễn giải chủ quan | Khó |
| Elliott Wave | OHLCV | Không phù hợp (không thể pre-register) | Rất thấp (unfalsifiable) | N/A | Không thể kiểm chứng | Không khả thi |
| Harmonic/Fibonacci | OHLCV | Thấp (nền tảng đã bác bỏ) | Thấp/Rejected | Cao | Ảo tưởng độ chính xác | Được (nhưng vô nghĩa) |
| Price Action thuần | OHLCV | Đã test 1 phần (G5, S — Reject/mixed) | Thấp, trừ khi dẫn xuất đúng chuỗi (Nhóm S) | Cao | Diễn giải sai hướng (Nhóm S minh chứng) | Trung bình |
| Turtle/Donchian/MA crossover | OHLCV | Thấp ở H1 (F3 mâu thuẫn), tốt hơn ở tháng | Trung bình-cao (ở đúng quy mô tháng) | Cao ở H1 | Actor-timescale mismatch | Dễ |
| Time-series momentum (học thuật) | OHLCV dài hạn | Yếu ở D1 XAUUSD riêng (T1: p=0.076) | Cao (nhưng chưa replicate rõ trên gold) | Thấp (hold dài) | Cần vốn đủ chịu drawdown dài | Dễ |
| Mean-reversion RSI/BB | OHLCV | Chưa test riêng, nhưng dự đoán gặp vấn đề net giống Nhóm S/Q | Trung bình | Cao (nếu tần suất cao) | Over-tuning tham số | Dễ |
| Stat arb/pairs | 2+ instrument, margin đôi | Không khả thi ($200 đơn instrument) | Cao nhưng suy giảm | Trung bình | Cần vốn lớn hơn nhiều | Khó ở quy mô nhỏ |
| Volume/Market Profile | OHLCV + volume | Đã test 1 phần (G4 — Reject) | Thấp | Cao | Diễn giải chủ quan Value Area | Trung bình |
| Order flow/Footprint/DOM | Level 2 tick — KHÔNG CÓ ở Standard MT5 | Không khả thi | Thấp (thực hành only) | N/A | Không có dữ liệu | Không khả thi với broker hiện tại |
| VWAP | OHLCV + volume | Actor-mismatch (thiết kế cho lệnh lớn) | Cao (đúng mục đích gốc) nhưng sai ngữ cảnh khi dùng bán lẻ | Trung bình | Nhầm công cụ đo lường thành tín hiệu | Dễ nhưng vô nghĩa ở quy mô nhỏ |
| Multi-timeframe/Triple Screen | OHLCV nhiều khung | Đã áp dụng đúng tinh thần (Nhóm W) | Phụ thuộc chất lượng từng khung | Giảm nếu lọc đúng (Nhóm W) | Giảm mẫu khi ghép nhiều điều kiện | Đã làm (Nhóm W) |
| Session/kill-zone | OHLCV | Đã Confirmed (A1/A3) | Cao (bằng chứng riêng) | Thấp (chỉ là filter thời gian) | Không đáng kể | Dễ, đã dùng |
| News/economic calendar | OHLCV + lịch tin | Cơ chế Confirmed, pattern khai thác Rejected 4 lần | Cao (cơ chế) / Thấp (khai thác) | Rất cao (spread giãn quanh tin) | Lỗi bar-level hệ thống | Đã test kỹ, đóng |
| Carry trade/real yield | Dữ liệu vĩ mô (TIPS, DXY) | Sai actor-timescale (tháng-quý vs giờ) | Cao ở quy mô tháng | N/A ở H1 | Tương quan không ổn định (B1) | Đã test, Rejected cho H1 |
| COT positioning | Báo cáo CFTC tuần | Sai tần suất (tuần vs giờ) | Đã Reject thực nghiệm | N/A | Không có edge đo được | Đã test, Rejected |
| Grid/Martingale | Chỉ cần giá | Không phụ thuộc timeframe | Phản bác toán học trực tiếp | Không nhạy cảm (đó là vấn đề — lời đều rồi lỗ hết) | **Ruin risk cực cao ở vốn nhỏ** | Dễ tự động — ĐÂY LÀ VẤN ĐỀ |
| ML/AI systematic | Nhiều feature, cần verify sâu | Đã test, Rejected 2 lần (P/R) | Trung bình nhưng dễ tự lừa dối | Cao | Tail risk nếu không kiểm tra kỹ | Đã làm, đóng |
| Prop-firm risk framework | Không phải signal — chỉ risk mgmt | Trực tiếp áp dụng được cho Track B | N/A (đây là khung quản lý vốn) | N/A | Giúp giảm rủi ro, không sinh edge | Dễ tích hợp vào EA hiện có |

---

## 4. Bản đồ đối chiếu: phương pháp phổ biến ↔ dữ liệu thật của dự án

| Khái niệm cốt lõi của phương pháp | Đã test trong dự án? | Kết quả thật (không suy diễn) |
|---|---|---|
| Liquidity sweep/stop hunt (ICT/SMC) | Có (E1, G1) | ❌ Rejected — hướng ngược lại hoặc chỉ là volatility clustering đội lốt |
| Effort vs result / volume-price divergence (Wyckoff) | Có, dưới tên khác (C1-C3, E3) | ✅ Confirmed (dạng volume spike dẫn trước biến động) |
| Initial Balance nén → mở rộng (Market Profile) | Có (G4) | ❌ Rejected — ngược hướng |
| Wick/candlestick tâm lý (Price Action) | Có (G5 folklore, Nhóm S dẫn xuất đúng) | Hỗn hợp — có tín hiệu thật nhưng SAI HƯỚNG diễn giải phổ biến |
| Trend continuation/momentum ngắn hạn (Turtle/MA) | Có (F3, Nhóm H) | ❌ Rejected ở H1 — thực ra mean-reversion nhẹ |
| Time-series momentum dài hạn (học thuật) | Có (T1) | ⏳ Yếu/không đạt ý nghĩa trên riêng D1 XAUUSD (N nhỏ) |
| Round-number psychology (Fibonacci-adjacent) | Có (E4) | ✅ Confirmed nhưng rất nhỏ |
| Session/kill-zone timing | Có (A1, A3) | ✅ Confirmed |
| News volatility expansion | Có (I2, J1) | ✅ Confirmed cơ chế / ❌ Rejected mọi pattern khai thác |
| Real yield/DXY carry driver | Có (B1, B3, N) | ❌ Rejected làm tín hiệu ngắn hạn (đúng hướng dài hạn, sai actor-timescale) |
| COT positioning | Có (Nhóm M) | ❌ Rejected |
| ML đa yếu tố | Có (Nhóm P, R) | ❌ Rejected sau verify sâu |
| Grid/Martingale | Chưa test (không nên test — phản bác toán học) | N/A — khuyến nghị không theo đuổi |
| Order flow/Footprint | Không thể test (thiếu dữ liệu Level 2) | N/A — giới hạn vật chất |
| Elliott Wave | Không thể test (unfalsifiable by design) | N/A — giới hạn thiết kế |
| Stat arb/pairs | Không thể test ($200 đơn instrument) | N/A — giới hạn vốn |
| Harmonic/Fibonacci độc lập | Chưa test riêng (nền tảng đã bác bỏ ngoài) | Không ưu tiên |
| Dow/chart pattern hình học cổ điển | Chưa test | Khoảng trống thật nhưng ưu tiên thấp (hindsight bias cao, không pre-register được rõ ràng) |
| Mean-reversion RSI/Bollinger cụ thể | Chưa test riêng (nhưng F3 gợi ý hướng đúng tồn tại) | Khoảng trống thật, đáng thử nhất trong các khoảng trống còn lại |

**Quan sát tổng hợp quan trọng nhất:** trong 19 khái niệm cốt lõi có thể test, dự án đã trực tiếp test 13/19 (68%) bằng dữ liệu XAUUSD H1/D1 thật của chính mình — không phải suy luận lý thuyết. Trong số đã test: 8 bị Reject rõ ràng, 2 Confirmed nhưng rất nhỏ (E4, session timing), 1 Confirmed cơ chế nhưng mọi cách khai thác đều Reject (news), 1 yếu/không đạt ý nghĩa (T1 momentum), 1 hỗn hợp sai hướng diễn giải (wick/price action). **Không có phương pháp phổ biến nào trong toàn bộ khảo sát này có bằng chứng Confirmed VÀ đủ lớn để vượt chi phí giao dịch Standard ở vốn $200** — đây là phát biểu tổng kết trung thực nhất, không phải bi quan vô căn cứ mà là tổng hợp của 70 task/nhiều nhóm test độc lập.

---

## 5. Đánh giá khả thi tự xây hệ thống riêng (logic Lego)

Áp đúng logic đã thống nhất (`feedback_xauusd_domain_pattern_constraint.md` — Lego: vật chất=kích cỡ thật, thị trường=vai trò cấu trúc, con người=actor-timescale khớp) vào câu hỏi cụ thể: **có thể tự lắp 1 hệ thống dựa trên các phương pháp phổ biến này không?**

**Những gì thật sự có sẵn để lắp (đã Confirmed, có vai trò rõ):**
- Vai trò "KHI NÀO" (time-context): A1/A3 (session overlap) — thật, nhỏ, ổn định.
- Vai trò "SẮP CÓ GÌ" (trigger/timing): E3 (volume spike dẫn trước biến động) — thật, đây là phần "có lý" nhất của Wyckoff effort-vs-result mặc áo khác.
- Vai trò "HƯỚNG NÀO" (directional): G2 (false-breakout+volume thấp), wick_ratio_down (continuation) — thật nhưng CỰC NHỎ, cả 2 đều net âm sau chi phí Standard ở mọi khung.
- Vai trò "RỦI RO/KÍCH CỠ": C1/C2 (volatility clustering, dùng cho ATR-based sizing) — thật, ổn định nhất trong toàn dự án.

**Những gì KHÔNG có sẵn (dù rất phổ biến trong các phương pháp trên):** không có 1 mảnh "hướng" nào đủ lớn/vượt chi phí; hầu hết domain claim nền tảng của ICT/SMC/Market Profile/Fibonacci đã bị chính dữ liệu bác bỏ; harmonic/Elliott không thể tích hợp (không pre-register được); order flow/DOM và stat arb bị chặn bởi giới hạn vật chất (dữ liệu, vốn).

**Kết luận khả thi — trung thực, không tô hồng:** CÓ THỂ lắp 1 hệ thống "riêng" theo đúng nghĩa Lego (không sao chép mù quáng ICT/SMC/Wyckoff mà lấy đúng phần có bằng chứng thật của mỗi trường phái, gắn đúng vai trò, đúng actor-timescale) — và dự án ĐÃ LÀM ĐIỀU NÀY ở Nhóm W (cascade: A1/A3 thời gian + E3 trigger + wick_ratio_down hướng) — đây CHÍNH LÀ "hệ thống riêng" mà câu hỏi đang tìm kiếm, không phải 1 ý tưởng mới cần xây từ đầu. Vấn đề KHÔNG phải "chưa biết cách lắp" (kiến trúc Nhóm W đã đúng, đã cho kết quả tốt nhất dự án) mà là **mảnh ghép "hướng" (directional) — mảnh quan trọng nhất, quyết định lời/lỗ — hiện vẫn quá nhỏ và mẫu quá hẹp để đạt ý nghĩa thống kê** (Nhóm W: p=0.182). Đây là giới hạn vật chất thật (chưa tìm được 1 tín hiệu hướng đủ lớn), không phải giới hạn tư duy lắp ráp.

**Đường đi hợp lý tiếp theo (không phải "xây từ đầu 1 phương pháp mới"):** (1) tiếp tục tìm mảnh "hướng" tốt hơn qua các domain CHƯA test (mean-reversion RSI/Bollinger cụ thể — khoảng trống thật lớn nhất còn lại theo bảng mục 4); (2) chờ dữ liệu M1 dài hơn (đã gửi Claude Code) để mở lại volume/dollar-bar qua nhiều regime; (3) khi/nếu tìm được 1 mảnh hướng mới đủ mạnh, LẮP NÓ VÀO ĐÚNG KIẾN TRÚC Nhóm W đã có (thời gian + trigger + hướng), không phải thiết kế lại từ đầu.

---

## 6. Nguồn tham khảo

- [ICT Trading Strategy — LiteFinance](https://www.litefinance.org/blog/for-beginners/trading-strategies/ict-trading-strategy/), [FXOpen ICT concepts](https://fxopen.com/blog/en/what-are-the-inner-circle-trading-concepts/)
- [Smart Money Concepts Flaws — EarnForex](https://www.earnforex.com/guides/smart-money-concepts-flaws/)
- [Wyckoff Method — Wyckoff Analytics](https://www.wyckoffanalytics.com/wyckoff-method/), [TrendSpider Wyckoff](https://trendspider.com/learning-center/chart-patterns-wyckoff-accumulation/)
- [Elliott Wave principle — Wikipedia](https://en.wikipedia.org/wiki/Elliott_wave_principle), [Debunking criticisms — MCO Global](https://mcoglobal.com/debunking-5-common-criticisms-of-elliott-wave-theory/)
- [Harmonic Patterns — TradingSim](https://www.tradingsim.com/blog/harmonic-patterns-in-stock-trading)
- [Fibonacci retracement empirical evidence — ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0957417421012495)
- [Price action trading — Wikipedia](https://en.wikipedia.org/wiki/Price_action_trading)
- [Donchian channel breakout testing — Academia.edu](https://www.academia.edu/68475740/Testing_a_price_breakout_strategy_using_Donchian_Channels)
- [Moving average crossover ETF study — ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0927539819300830), [Duke DMAC](https://people.duke.edu/~charvey/Teaching/BA453_2002/CCAM/CCAM.htm)
- [Mean reversion strategies — QuantInsti](https://blog.quantinsti.com/mean-reversion-strategies-introduction-building-blocks/)
- [Market profile — Wikipedia](https://en.wikipedia.org/wiki/Market_profile)
- [Order flow analysis — Apex Trader Funding](https://www.apextraderfunding.global/cms-default-country/trading-education/order-flow-analysis)
- [VWAP institutional benchmark — TradeAlgo](https://www.tradealgo.com/trading-guides/technical-analysis/vwap-trading-strategy-the-institutional-benchmark-every-trader-should-know)
- [Grid EA research — MQL5 Articles](https://www.mql5.com/en/articles/21833)
- [Gold vs real yields — LongtermTrends](https://www.longtermtrends.com/gold-vs-real-yields/), [Gold 2026 outlook — Forex.com](https://www.forex.com/en-us/news-and-analysis/gold-2026-outlook-fundamental-xau-usd-analysis/), [World Gold Council 2026 outlook](https://www.gold.org/goldhub/research/gold-outlook-2026)
- [Prop firm trends 2026 — FinanceMagnates](https://www.financemagnates.com/forex/retail-trading-prop-firms-in-2025-five-defining-trends-and-one-prediction-for-2026/)
- [ML trading 2026 reality check — Lunefi](https://lunefi.com/blog/machine-learning-trading-strategies-2026-trends-stats-insights)
- [Statistical arbitrage decay — Micro Alphas](https://microalphas.com/statistical-arbitrage/), [Pairs trading profitability — Yale](https://economics.yale.edu/sites/default/files/2024-05/Zhu_Pairs_Trading.pdf)

**Liên kết nội bộ dự án:** `confirmed_mechanisms_catalog.md`, `hypotheses_to_test.md` (Nhóm A-Y), `research_timeframe_methods.md`, `feedback_xauusd_domain_pattern_constraint.md`, `feedback_xauusd_track_a_track_b_separation.md`.
