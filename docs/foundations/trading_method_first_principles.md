# Bản chất "phương pháp trade" — nền tảng gốc cho tầng CHIẾN LƯỢC (nối tiếp `market_first_principles.md`)

**Ngày tạo:** 2026-07-10. **Vì sao cần file này:** `market_first_principles.md` trả lời "thị trường VẬN HÀNH thế nào" (actor nào, dòng lệnh loại gì). File này trả lời câu hỏi KHÁC HẲN: "biết thị trường vận hành thế nào rồi thì làm CỤ THỂ GÌ để có kỳ vọng lãi dương" — đây là tiền đề Mduc chỉ ra đúng: nhận định thị trường sai thì chiến lược sụp; nhưng nhận định ĐÚNG cũng chưa tự động ra chiến lược đúng — cần thêm 1 tầng lý luận riêng, dùng đúng first-principles thinking (không copy khung có sẵn, kể cả ICT/SMC — xem mục 4).

---

## 1. "Phương pháp trade" LÀ GÌ về bản chất — không phải tập hợp rule, mà là 1 hệ thống có edge

**Định nghĩa gốc (nhất quán qua mọi nguồn học thuật/thực hành nghiêm túc):** một phương pháp trade hợp lệ = một hệ thống tạo ra **kỳ vọng dương (positive expectancy)** một cách LẶP LẠI ĐƯỢC. Công thức gốc:

```
EV = (Xác suất thắng × Số tiền thắng trung bình) − (Xác suất thua × Số tiền thua trung bình)
```

Không cần tỷ lệ thắng cao nếu R:R đủ lớn (trend-following: thắng ít lần nhưng thắng to), và không cần R:R lớn nếu tỷ lệ thắng đủ cao — đây là 2 đòn bẩy duy nhất [1][3]. Điểm mấu chốt: **EV dương phải có LÝ DO CƠ CHẾ đứng sau nó** (đây là cầu nối trực tiếp với `market_first_principles.md`) — nếu không có actor/dòng lệnh thật tạo ra sự bất cân xứng đó, con số "thắng nhiều hơn thua" đo được trong quá khứ chỉ là nhiễu ngẫu nhiên trông giống edge (đúng bài học Z5/Z6/Z7 của chính dự án).

## 2. Tại sao "nhận định thị trường" KHÔNG tự động ra "phương pháp" — 2 câu hỏi khác nhau

- Nhận định thị trường trả lời: **"Dòng lệnh ngay lúc này nhiều khả năng mang thông tin thật hay chỉ là thanh khoản?"** (câu hỏi trạng thái).
- Phương pháp phải trả lời thêm 3 câu hỏi mà nhận định thị trường KHÔNG trả lời: **"Vào khi nào chính xác (entry)? Thoát khi nào chính xác (exit)? Đặt bao nhiêu (sizing)?"**

Sai lầm phổ biến (và cũng là sai lầm cũ của chính dự án ở Giai đoạn 3, xem mục 5): tách 3 câu hỏi này ra thành 3 module độc lập, thử từng module riêng rẽ. First-principles thinking + bằng chứng thực hành nói ngược lại.

## 3. Các mảnh ghép bắt buộc — và tại sao chúng PHẢI xuất phát từ CÙNG 1 cơ chế, không phải ghép rời rạc

Theo khung của Van Tharp (`Trade Your Way to Financial Freedom`) và Perry Kaufman — 2 tác giả nền tảng nhất về thiết kế hệ thống trade có hệ thống [3]:

| Mảnh ghép | Vai trò | Sai lầm thường gặp nếu tách rời |
|---|---|---|
| **Edge/cơ chế nguồn** | Lý do THẬT (actor/dòng lệnh) khiến 1 điều kiện cụ thể có xác suất/payoff lệch khỏi ngẫu nhiên | Không có bước này = mọi thứ phía sau chỉ là số đẹp tình cờ (đúng bài học Z5-Z7) |
| **Entry rule** | Bắt đúng THỜI ĐIỂM cơ chế nguồn đang hoạt động | Setup entry chỉ chiếm **~10% giá trị hệ thống** theo Tharp — sai lầm phổ biến nhất là dồn hết công sức tìm entry "đẹp" trong khi đây là phần ít quan trọng nhất [3] |
| **Exit rule** | Đóng lệnh ĐÚNG LÚC cơ chế nguồn dự kiến hết tác dụng | Theo Tharp: **exit quyết định lợi nhuận nhiều hơn entry** — kiểm soát thua lỗ + quản lý lệnh thắng là động lực thật của kết quả, không phải điểm vào [3] |
| **Sizing rule** | Đặt số lượng TỶ LỆ THUẬN với độ mạnh của edge đo được (không phải cảm tính) | Theo Tharp: **sizing quan trọng hơn cả tìm entry tốt nhất** — quyết định drawdown, quản lý rủi ro, tối đa hoá lợi nhuận dài hạn [3]. Kelly Criterion là công thức gốc: cỡ lệnh tỷ lệ thuận trực tiếp với xác suất thắng và payoff đo được — KHÔNG phải % vốn cố định tuỳ ý [2] |
| **Invalidation** | Biết khi nào GIẢ THUYẾT (không phải giá) đã sai | Thiếu bước này → giữ lệnh theo cảm xúc, không theo logic (đúng nội dung Giai đoạn 3 hiện tại) |

**Nguyên tắc quan trọng nhất rút ra (và đây là câu trả lời trực tiếp cho phê bình của Mduc):** cả 5 mảnh ghép PHẢI cùng bám vào **1 cơ chế nguồn duy nhất** — vì exit "đúng lúc" nghĩa là đúng lúc CƠ CHẾ ĐÓ hết tác dụng, và size "đúng mức" nghĩa là tỷ lệ với ĐỘ MẠNH CỦA CHÍNH CƠ CHẾ ĐÓ. Nếu risk management (Giai đoạn 2) và quản lý lệnh (Giai đoạn 3) được thiết kế TÁCH RỜI khỏi cơ chế entry cụ thể — như hiện trạng dự án — chúng buộc phải dùng luật chung chung (% vốn cố định theo "conviction" cảm tính, R:R cố định...), và đây CHÍNH XÁC là dạng rule đã bị Reject 4 lần liên tiếp ở Giai đoạn 3 (xem mục 5).

## 4. Vì sao KHÔNG dùng khung có sẵn (ICT/SMC hay bất kỳ trường phái đóng gói nào khác)

Nếu đi theo 1 phương pháp đóng gói sẵn (ICT/SMC, Wyckoff nguyên bản, Elliott Wave...), bước "edge/cơ chế nguồn" bị THAY THẾ bằng niềm tin có sẵn của trường phái đó — đúng sai lầm dự án đã tự đặt ra nguyên tắc tránh từ đầu ("không copy phương pháp có sẵn mà không kiểm chứng bằng dữ liệu thật", `CLAUDE.md`). Nguyên tắc áp dụng CHUNG cho mọi trường phái khác trong tương lai: **lấy từ nguồn nào cũng phải quy về "cơ chế nguồn có actor thật đứng sau không" (mục 3), không lấy vì phổ biến.**

**Sửa 2026-07-10 (Mduc chỉ ra đúng 2 lỗi liên tiếp):**

Lỗi 1: bản đầu viết "đã kiểm chứng ICT/SMC và bị bác bỏ dứt điểm" — SAI, vì lúc đó mới test 1 mảnh hẹp (liquidity sweep, E1/G1).

Lỗi 2 (Mduc chỉ ra ngay sau khi sửa lỗi 1): sau đó test riêng rẽ 3 mảnh còn lại (Order Block, Fair Value Gap, OTE) rồi kết luận RIÊNG LẺ cho từng mảnh — cũng SAI CÁCH, vì ICT/SMC dạy như 1 CHUỖI LẮP RÁP liên kết (sweep → displacement/Market Structure Shift → Order Block hình thành tại đúng displacement → hồi về đúng vùng đó → SL ngay sau điểm sweep → TP tại pool thanh khoản đối diện), không phải tín hiệu độc lập cộng dồn. Đã research lại đúng trình tự (kể cả phần risk management: SL theo ICT = ngay sau điểm invalidation, TP = liquidity pool đối diện, sizing = % vốn cố định chuẩn ngành không phải phát minh riêng) và lắp ráp thành 1 STRATEGY hoàn chỉnh, backtest bằng R-multiple thật:

`analysis/test_ict_combined_sequence_strategy_v2.py`, H1 2017-2026, n=3.048 lệnh thoả đủ cả chuỗi — **R trung bình=-0,2501, thắng 36,6%, outlier-check càng âm hơn (-0,3259), split-half nhất quán âm cả 2 nửa. So với placebo (lệnh ngẫu nhiên, CÙNG thuật toán tìm TP): chuỗi ICT thật kém hơn NGẪU NHIÊN có ý nghĩa thống kê (p=0,0000).**

Lỗi 3 (Mduc chỉ ra ngay sau đó): kết luận trên chỉ test 1 khung (H1) trong khi ICT/SMC nguyên bản là phương pháp ĐA KHUNG — không được vội chốt/áp dụng khi chưa test đúng bản chất đa khung. Đã research lại tổ hợp khung "chuẩn" (KHÔNG tự suy luận — 2 nguồn độc lập cùng khớp): **Daily (bias) → H4 (vùng) → M15 (trigger) → M5 (chính xác hoá)**. Build lại bản đa khung đúng 1 phần hợp lệ của tổ hợp này (H4=liquidity pool/sweep/TP, M15=displacement/OB/entry — chưa gồm lớp M5 vì dữ liệu M5 dự án quá ngắn):

`analysis/test_ict_mtf_sequence_strategy.py`, H4(2017-2026)+M15(2022-2026), n=957 lệnh — R trung bình=+0,0225 nhưng outlier-check LẬT DẤU (-0,1078), split-half LẬT DẤU (-0,08/+0,13), so placebo p=0,244 (KHÔNG có ý nghĩa thống kê, khác hẳn bản H1-only p=0,0000).

**Kết luận (đã đủ 2 bản độc lập, cân bằng — không quá tay theo hướng nào):** cả 2 cách lắp ráp (đơn khung H1, đa khung H4/M15 đúng chuẩn nguồn) đều KHÔNG cho kết quả dương dùng được — bản H1 thua ngẫu nhiên rõ rệt (p=0,0000), bản đa khung không khác ngẫu nhiên (p=0,244) và tự nó không ổn định (outlier-check + split-half đều lật dấu). Đây là bằng chứng hội tụ từ 2 hướng độc lập, không phải 1 lần test đơn lẻ. Giới hạn còn lại: chưa test lớp M5 cuối cùng (dữ liệu không đủ dài), mẫu M15 ngắn hơn H1 nên độ mạnh thống kê thấp hơn — KHÔNG đủ căn cứ nói "chắc chắn vô giá trị dưới mọi hình thức", nhưng đủ căn cứ để không ưu tiên ICT/SMC cho hệ thống sống hiện tại. Xem `confirmed_mechanisms_catalog.md` mục "Bổ sung 2026-07-10 (lần 2, lần 4)".

**Vòng cuối 2026-07-10 — combination xuyên-domain, đóng hẳn hướng ICT/SMC:** câu hỏi tiếp theo Mduc đặt ra (đúng, không phải Constraint #6 lặp lại) — các mảnh ICT-vị-trí (sweep/OB/OTE) Reject KHI ĐỨNG MỘT MÌNH, nhưng liệu có "sống lại" khi đứng CẠNH 1 domain THẬT khác của dự án (mục 3b absorption, E3, session overlap — vai trò khác hẳn: vị trí vs cơ chế dòng lệnh)? Đã test 3 tổ hợp cụ thể (`analysis/test_combo_sweep_absorption.py`, `test_combo_ob_trigger.py`, `test_combo_ote_absorption_nolookahead.py`), đúng chuẩn rigor cũ (permutation, outlier-check, split-half, placebo domain-matched). Kết quả: cả 3 đều KHÔNG Confirm — Test 1 (sweep+3b) trông đẹp bề mặt (+0,095) nhưng placebo domain-matched gần bằng (+0,079, p=0,893, chỉ là base-rate hướng thuận lợi); Test 2 (OB+E3/session) nghiêng Reject (p=0,803, gắn trigger thật không cứu được OB); Test 3 (OTE sửa look-ahead +3b) cho câu trả lời rõ nhất — vị trí OTE không khuếch đại gì so với tín hiệu 3b ở bất kỳ đâu trong leg (p=0,671). Chi tiết đầy đủ: `confirmed_mechanisms_catalog.md` mục "Bổ sung 2026-07-10 (combination xuyên-domain)".

**Quyết định đóng hướng nghiên cứu:** tổng cộng 2 lần lắp ráp ICT-nội-bộ + 3 lần combination xuyên-domain — tất cả hội tụ về cùng 1 kết luận, không có tổ hợp nào sống sót qua placebo domain-matched đúng cách. Các mảnh ICT/SMC chưa test (Power of Three/AMD, Silver Bullet, Judas Swing, killzone đúng giờ ICT) chia sẻ cùng lỗ hổng gốc đã xác định ở mục 3c `market_first_principles.md` (bằng chứng cascade CHỈ có cho biến động, không có cho hướng) — kỳ vọng giá trị thấp, KHÔNG ưu tiên test tiếp, không đóng cửa tuyệt đối nếu sau này có lý do cụ thể khác biệt hẳn (không chỉ vì "còn sót trong danh sách"). Hướng chiến lược tiếp theo của dự án là mục 7 dưới đây — bán-discretionary, không phụ thuộc khung ICT.

---

## 5. Đối chiếu ngược: vì sao 4 lần tìm exit rule của dự án đều thất bại (Z2/Z3/Z4 + Giai đoạn 3 category-error)

`phase3_position_management_debias.md` đã ghi nhận Z2 (breakeven/trailing/chốt 1 phần), Z3 (R:R cố định 1:1/1:2/1:3), Z4 (extend-if-momentum) đều thất bại, và tự kết luận đây là "category error" khi áp cho thủ công — **first-principles ở mục 3 vừa rồi giải thích được CHÍNH XÁC LÝ DO KỸ THUẬT của category error đó**: cả 3 exit rule này được thiết kế như 1 công thức PHỔ QUÁT, tách rời khỏi bất kỳ cơ chế entry cụ thể nào — đúng loại lỗi first-principles cảnh báo ("exit phải đúng lúc CƠ CHẾ NGUỒN hết tác dụng", không phải 1 con số R:R hay % trailing chung cho mọi loại lệnh). Đây không phải minh chứng "quản lý lệnh thủ công không cần rule" (kết luận cũ của Giai đoạn 3) — mà là minh chứng "rule tách rời khỏi cơ chế nguồn luôn thất bại", đúng với MỌI thứ dự án từng test tách rời (G1, Q, Z6 — xem mục 6).

## 6. Kiểm kê edge THẬT hiện có của dự án — phân loại đúng vai trò, không gộp chung

Từ `confirmed_mechanisms_catalog.md`, đây là toàn bộ nguyên liệu THẬT (không phải giả định) để lắp phương pháp:

| Cơ chế | Loại | Vai trò hợp lệ trong 1 phương pháp |
|---|---|---|
| A1/A3 (overlap biến động cao hơn) | THỜI ĐIỂM | Bộ lọc KHI NÀO nên hoạt động (Tầng 1) — không phải entry, không phải hướng |
| E3 (volume spike dẫn trước biến động 1-3 kỳ) | THỜI ĐIỂM + ĐỘ LỚN (không phải HƯỚNG) | Trigger TẦNG 2 — báo "sắp có biến động", định nghĩa luôn CỬA SỔ THỜI GIAN dự kiến (1-3 kỳ) cho exit (xem mục 7) |
| C1/C3 (volatility clustering) | ĐỘ LỚN | Input cho SIZING (SL theo ATR hiện tại) — không phải hướng |
| E4 (mức tròn) | Xác nhận phụ, effect nhỏ | Tầng 4 — chỉ CỘNG THÊM tự tin, không tự sinh ý tưởng |
| **Mục 3b (hấp thụ → dội lại, effort-vs-result)** | **HƯỚNG — DUY NHẤT còn hiệu lực, 1 CHIỀU** | Cảnh báo thận trọng khi có trigger (Tầng 2) — KHÔNG dùng để tự sinh lệnh, chỉ hạ/nâng độ tin vào hướng đang đọc ở Tầng 3 |
| G2 (swing phá + volume thấp → đảo chiều nhiều hơn) | Đã thử làm HƯỚNG, CHẾT khi thành chiến lược (Q, Z6 Reject dưới placebo) | KHÔNG dùng làm entry — bài học: 1 mối tương quan trong-mẫu không tự động là edge khai thác được |
| Tầng 3 — đọc cấu trúc đa khung D1/H4 | HƯỚNG — discretionary, do người đọc | **Vẫn là nguồn HƯỚNG DUY NHẤT của toàn hệ thống** — không có công thức cơ học thay thế (đã xác nhận trong `market_analysis_method.md` mục 9) |

**Sự thật phải nói thẳng:** dự án KHÔNG có edge cơ học đầy đủ (không có win-rate/payoff đo được cho hướng) — nên Kelly Criterion đúng nghĩa (mục 3, [2]) không tính được. Đây không phải lỗ hổng cần lấp bằng nghiên cứu thêm — đây là giới hạn THẬT đã xác nhận nhiều lần (VR, HMM, Hurst đều không đủ mạnh). Phương pháp khả thi cho dự án này, do đó, chỉ có thể là **bán-discretionary** (semi-discretionary): hướng do người đọc trực tiếp (Tầng 3), còn lại (khi nào, thoát khi nào, size bao nhiêu) neo vào cơ chế đã Confirmed thật.

---

## 7. Lắp ráp — phương pháp cụ thể của dự án, tất cả mảnh ghép quy về 1 gốc actor/dòng lệnh

**Cơ chế nguồn duy nhất của toàn hệ thống:** câu hỏi chẩn đoán actor (`market_first_principles.md` mục 6) — dòng lệnh hiện tại nhiều khả năng persistent (thông tin thật, CTA/institutional, khung D1-H4) hay temporary (tồn kho/retail, khung M15/M1)?

1. **Entry = Tầng 3 (đọc cấu trúc D1/H4, discretionary)**, chỉ được xem xét khi **Tầng 1 mở cửa** (overlap hoặc có trigger mạnh bù đắp — E3/tin lớn) — vì đây là lúc actor mang thông tin thật thực sự hoạt động (mục 3 `market_first_principles.md`), không phải lúc nào cấu trúc D1/H4 "trông đẹp" cũng đáng vào.
2. **Chẩn đoán dòng lệnh (mục 3b) là PHANH, không phải GA:** nếu ngay lúc trigger có dấu hiệu hấp thụ (thân nhỏ/wick dài, volume cao) — hạ độ tin vào hướng đang đọc, KHÔNG tự tạo lệnh ngược. Đã tích hợp đúng ở `market_analysis_method.md` mục 6 (Decision Memo).
3. **Exit PHẢI gắn với cơ chế đã kích hoạt entry, không dùng 1 công thức chung cho mọi lệnh (bài học mục 5):**
   - Nếu Tầng 2 (lý do vào lệnh cụ thể) là **E3 volume spike** → cơ chế đã đo có cửa sổ tác dụng **1-3 kỳ** (bar hiện tại đang xét) — thesis nên được đánh giá lại (không nhất thiết đóng ngay) khi đã qua 1-3 kỳ mà chưa xác nhận, vì cơ sở ban đầu (biến động sắp tới) đã hết hiệu lực thống kê.
   - Nếu Tầng 2 là **tin vĩ mô/London Fix đã biết trước (I2/J1)** → cửa sổ biến động đã đo là quanh đúng thời điểm đó — quá 30-60 phút sau mà chưa xác nhận hướng, cơ sở gốc cũng đã hết hiệu lực.
   - Nếu KHÔNG có Tầng 2 cụ thể (chỉ thuần Tầng 3 — đọc cấu trúc D1/H4) → không có cửa sổ thời gian đã đo, exit dựa hoàn toàn vào invalidation cấu trúc (giá phá ngược cấu trúc đã dùng làm lý do vào lệnh), đúng cách hiện tại của Giai đoạn 3, mục Pre-commitment.
   - **[Exploratory — CHƯA test, không dùng ngay]** đây là hướng exit MỚI, khác về bản chất với Z2/Z3/Z4 (không phải 1 công thức phổ quát, mà là "cửa sổ thời gian ĐÚNG BẰNG cửa sổ đã đo của chính cơ chế kích hoạt entry") — trước khi dùng thật cần backtest trên dữ liệu lịch sử giống cách đã làm với mục 3b (test được, không cần chờ dùng thật).
4. **Sizing = Mức (Giai đoạn 2), SỬA để không còn "cảm tính":** thay vì chỉ dựa "Tầng 3 rõ đến đâu" (vẫn còn chủ quan), Mức nên được neo bởi **checklist cụ thể các mảnh Confirmed đang có mặt** tại thời điểm entry — càng nhiều mảnh (Tầng 1 mở cửa + Tầng 2 có trigger thật + mục 3b không cảnh báo hấp thụ + Tầng 3 đa khung đồng thuận) → Mức càng cao. Đây KHÔNG phải Kelly thật (vẫn không có win-rate đo được) nhưng thay "cảm tính" bằng "đếm bằng chứng cụ thể đang có" — gần với tinh thần Kelly (size tỷ lệ độ mạnh edge) hơn hiện trạng.

---

## 8. Việc đã làm — áp dụng có kiểm chứng (cập nhật 2026-07-10)

- **Đã sửa `phase2_conviction_risk_sizing.md` mục 4:** đổi tiêu chí "Tầng 3 rõ đến đâu" (chủ quan) thành checklist cụ thể mục 7.4 ở trên.
- **Đã backtest nhánh exit-theo-cơ-chế-kích-hoạt (mục 7.3)** trên tập tín hiệu mục 3b (`analysis/test_exit_mechanism_window_vs_structural.py`, M15 n=1.156) — **KẾT QUẢ ÂM TÍNH:** giữ tới invalidation cấu trúc (giá vượt cực trị nến spike) KHÔNG tốt hơn cách thoát cố định 4 kỳ (~1 giờ) đã dùng trước đó — thậm chí kém ổn định hơn (outlier-check lật dấu) và thua trực tiếp ở so sánh paired (chỉ tốt hơn 27,9% số lần). Đã cập nhật `phase3_position_management_debias.md` với kết luận KHÔNG dùng nhánh này. Đây là minh chứng đúng nguyên tắc dự án: lý luận hợp lý (mục 3) không tự động nghĩa là công thức cụ thể đúng — vẫn phải test.
- **Phát hiện phụ quan trọng từ cùng lần test:** ngay cả cách thoát cố định 4 kỳ (trước đây gọi là "đủ tin cậy" cho mục 3b) có split-half lệch gần 5 lần (+0,44 vs +2,17) — dấu không đổi nhưng độ lớn rất không ổn định theo thời gian. Hạ mức tin cậy xuống "vừa phải", không phải "vững chắc" — xem `phase3_position_management_debias.md`.

---

## 9. Giới hạn trung thực

- Mục 1-3, 6 dựa trên tài liệu thực hành có nguồn (Van Tharp, Kelly Criterion) — đây là NGUYÊN LÝ THIẾT KẾ hệ thống trade nói chung, không phải phát hiện riêng của dự án, và không cần "chứng minh lại" bằng dữ liệu XAUUSD (đúng như mục 1-2 của `market_first_principles.md`).
- Mục 4 dựa trực tiếp trên bằng chứng THẬT của dự án (E1/G1 Reject) — vững.
- Mục 7 (lắp ráp cụ thể) là ÁP DỤNG LOGIC, chưa backtest riêng phần exit-theo-cơ-chế (đã gắn nhãn Exploratory rõ ràng ở trên) — Mức sizing mới (7.4) là thay đổi QUY TẮC RA QUYẾT ĐỊNH (dễ áp dụng ngay, không cần backtest) khác với exit-theo-cơ-chế (cần backtest trước).
- Dự án vẫn KHÔNG có, và theo mọi bằng chứng đã thu thập (VR/HMM/Hurst), khó có khả năng CÓ, 1 tín hiệu hướng cơ học đầy đủ — phương pháp ở đây LUÔN là bán-discretionary, không phải EA hoàn chỉnh. Nói thẳng điều này để không tự lừa mình nghĩ đã "giải xong" bài toán chiến lược — đã giải xong phần CÓ THỂ giải (thời điểm/độ lớn/sizing-theo-bằng-chứng/exit-gắn-cơ-chế), phần HƯỚNG vẫn và sẽ luôn cần Mduc đọc trực tiếp.

## Sources
- [1] [Edge in Trading | Professional Guide to Trading Edges](https://www.buildalpha.com/edge-in-trading/)
- [2] [Kelly Criterion vs Fixed Fractional: Which Risk Model Maximizes Long-Term Growth?](https://medium.com/@tmapendembe_28659/kelly-criterion-vs-fixed-fractional-which-risk-model-maximizes-long-term-growth-972ecb606e6c)
- [3] [What Is a Trading System? by Van K. Tharp, PhD — Van Tharp Institute](https://vantharpinstitute.com/what-is-a-trading-system-by-van-k-tharp-phd/)
