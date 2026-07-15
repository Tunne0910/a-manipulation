# Nghiên cứu phương pháp scalping 2 chiều (M1/M5) — đối chiếu bằng chứng ngoài với lịch sử dự án, 2026-07-09

**Bối cảnh:** Mduc muốn mở rộng sniper_micro (hiện khoá 1 chiều theo Tầng 3a D1/H4) sang scalping 2 chiều thật (LONG/SHORT độc lập, không khoá 1 hướng), có nghiên cứu kỹ các phương pháp scalping nổi tiếng để "lắp ráp" thêm mảnh ghép. Trước khi nghiên cứu ngoài, đã đối chiếu với chính lịch sử dự án (Nhóm Z5/Z5b/Z6/Z7/Z7b) — phát hiện quan trọng: **dự án đã từng test đúng dạng "tín hiệu hướng cơ học 2 chiều cân bằng" 2 lần (fade và continuation) và Reject dứt điểm cả 2** sau khi qua đủ placebo-cùng-domain + kiểm outlier-dependency + split-half stability. Kết luận chính thức: "dự án hiện KHÔNG còn tín hiệu HƯỚNG nào được Confirm". Mduc quyết định: vẫn theo 2 chiều, nhưng lần trước Reject là trên nền EA (test mù theo công thức cố định) — lần này đi theo hướng người+AI đọc trực tiếp M1/M5 (như Tầng 3a vẫn làm ở D1/H4), dùng nghiên cứu ngoài làm KHUNG THAM KHẢO cho việc đọc, không phải công thức cơ học để hard-code.

## 1. Đối chiếu nội bộ trước (đã có sẵn, không cần nghiên cứu lại)

Từ `research_trading_methods_landscape.md` (khảo sát 24 phương pháp, 2026-07-07) — các mảnh "nổi tiếng" đúng chất scalping đã có nhãn:

| Mảnh ghép | Trạng thái nội bộ | Dùng được không |
|---|---|---|
| Order flow / Footprint / DOM | Không khả thi — cần Level 2, MT5 Standard không có | Không |
| VWAP làm tín hiệu retail | Actor-mismatch — thiết kế cho benchmark thực thi tổ chức, không phải tín hiệu định hướng | Không (dùng đúng mục đích gốc thì không áp dụng được ở quy mô $200) |
| ICT/SMC (liquidity sweep, FVG, order block, "fake breakout") | **Đã Reject trực tiếp trên dữ liệu XAUUSD H1 của dự án** (E1: phản ứng tại swing cũ THẤP hơn vùng trống, ngược dự đoán; G1: sweep-and-reverse chỉ là volatility clustering đội lốt) | Không — kể cả khi xuất hiện dưới tên khác |
| Session/kill-zone timing (London-NY overlap) | Đã Confirmed 1 phần (A1/A3) | Có — đã dùng trong Tầng 1 |
| Wyckoff "effort vs result" | Phần có lý đã hấp thụ dưới tên E3 (volume spike) | Có, gián tiếp |
| Multi-Timeframe/Triple Screen (Elder) | Chỉ có bằng chứng thực hành, chưa Reject | Có thể dùng làm KHUNG TỔ CHỨC (không phải tín hiệu) |
| RSI/Bollinger mean-reversion | "Hỗn hợp, dễ over-tune" — chưa Reject, chưa Confirm | Cẩn trọng, chỉ tham khảo |

Riêng Nhóm Z5/Z5b/Z6/Z7/Z7b (`hypotheses_to_test.md` dòng 1004-1057) — đây là bằng chứng MẠNH NHẤT, trực tiếp nhất, vì test ĐÚNG khái niệm "tín hiệu hướng cơ học 2 chiều cân bằng long/short":
- wick_ratio_down (fade tại swing extreme) — Confirmed ban đầu (Nhóm S), sau đó **đảo ngược** khi test placebo-cùng-domain đúng cách: percentile 5,5/200 (94,5% random long cùng cơ chế còn thắng hơn).
- G2 (fade breakout, cân bằng long/short) — Reject dứt điểm, percentile 0/200 (thua TOÀN BỘ random draws).
- G2-continuation/Z7 (đi theo breakout, cân bằng long/short) — ban đầu R=+0,0336 (lớn nhất dự án!), nhưng chết sau 3 kiểm tra: toàn bộ edge nằm trong 44 lệnh outlier cực đoan (bỏ top 1% → lật dấu âm), chỉ sống ở 2017-2021 (nửa sau gần hiện tại = ngẫu nhiên), filter tự hết hạn theo thời gian.

**Bài học trực tiếp cho lần này:** cả 2 archetype cơ bản của "tín hiệu 2 chiều" (fade/mean-reversion VÀ continuation/momentum) đã bị test ở mức nghiêm ngặt nhất dự án từng làm, và cả 2 đều KHÔNG sống sót. Đây là lý do quyết định đi theo người+AI đọc thay vì mã hoá cứng — nhưng cũng là lý do PHẢI cẩn trọng với bất kỳ oscillator/indicator "cơ học" nào (EMA cross, Stochastic...) xuất hiện trong nghiên cứu ngoài dưới đây: chúng chỉ nên là 1 điểm dữ liệu tham khảo cho phán đoán người+AI, KHÔNG BAO GIỜ được để tự nó ra quyết định — nếu không sẽ tái tạo đúng cấu trúc đã Reject của Z5-Z7b, chỉ khác tên indicator.

## 2. Nghiên cứu ngoài (web, 2026-07-09)

### 2.1 Gold/XAUUSD scalping — tổng quan phổ biến

Nội dung tìm được (chủ yếu từ blog broker/prop firm — cần đọc với sự cẩn trọng, đây là content quảng cáo, không phải nghiên cứu độc lập) mô tả gold scalping xoay quanh "liquidity sweep và fake breakout" — **đây chính xác là ICT/SMC đã Reject ở mục 1**, xuất hiện lại dưới tên "gold scalping strategy". Cảnh báo rõ: phần lớn nội dung phổ biến về scalping vàng đang tái chế đúng khái niệm dự án đã phủ định bằng dữ liệu thật — không lấy phần lý luận này.

Phần còn lại có giá trị hơn:
- Khung giờ tối ưu: London-New York overlap (13:00-17:00 GMT/8:00-12:00 EST), spread thu hẹp 1-3 pip — **khớp với A1/A3 đã Confirmed nội bộ**, không phải phát hiện mới nhưng xác nhận chéo tốt.
- M5 được nhiều nguồn coi là "sweet spot" — lọc bớt nhiễu M1 trong khi vẫn đủ setup, có thời gian xem nến đóng để xác nhận entry (giảm false breakout) — nhất quán với nguyên tắc 3b (lọc M5) đã dùng ở sniper_micro.

Nguồn: [XS gold scalping guide](https://www.xs.com/en/blog/gold-scalping-trading-strategy/), [FXNX gold scalping 2026](https://fxnx.com/en/blog/master-xauusd-scalping-for-quick-gold-gains), [FXNX timeframes](https://fxnx.com/en/blog/gold-scalping-timeframes-tested-2026-edge), [Trendo gold scalping](https://fxtrendo.com/gold-scalping-forex-strategies/).

### 2.2 Cấu trúc M5 (context) → M1 (execution) — mảnh ghép có giá trị nhất

Nguồn mô tả rõ ràng nhất mảnh ghép TỔ CHỨC (không phải tín hiệu): dùng M5 xác định hướng thiên vị ngắn hạn, M1 chỉ dùng để tìm điểm vào — "M5 chart tells you which way to trade, M1 chart tells you exactly when". Cơ chế cụ thể phổ biến: EMA9/EMA21 trên M5 xác định thiên hướng, chờ giá M1 pullback về 1 trong 2 EMA, xác nhận bằng nến pin bar/engulfing + Stochastic(5,3,3) cắt lên khỏi 20.

**Đối chiếu ranh giới dự án:** đây LÀ đúng "Triple Screen/Elder" (đã có nhãn "chỉ bằng chứng thực hành, chưa Reject") thu nhỏ xuống M5/M1 — về mặt CẤU TRÚC (tách context/execution) là hợp lý và khớp với cascade D1→H4→M15 project đã dùng. Nhưng 2 thành phần bên trong cần cẩn trọng riêng: (a) EMA cross là 1 dạng moving-average signal — nhóm phương pháp này đã có nhãn nội bộ "hỗn hợp/suy giảm, âm sau chi phí ở FX" khi test rộng hơn, và về bản chất cùng họ với momentum/continuation mà Z7 đã chết; (b) pin bar/engulfing tại pullback dùng để CHỌN ĐIỂM VÀO là ổn (giống hệt cơ chế rejection candle của sniper_micro), nhưng nếu dùng để TỰ CHỌN HƯỚNG thì trùng thẳng G5 (đã Reject).

Nguồn: [myfundedcapital scalping guide](https://myfundedcapital.com/scalping-strategy-forex/), [FXNX 1-minute scalping](https://fxnx.com/en/blog/1-minute-scalping-strategy-math-high-frequency-forex), [FXGlory M5 rules](https://fxglory.com/learn/forex-strategies/5-min-scalping-strategy-forex/).

### 2.3 Quản trị rủi ro phổ biến

SL chặt (3-5 pip), TP 5-10 pip, TP phải > chi phí giao dịch (spread+commission), dừng lỗ ngày cố định (số lệnh thua hoặc % vốn), one-click trading để giảm độ trễ tay. Không có gì mâu thuẫn với nguyên tắc project hiện có (Mức 1-3, ngân sách $40/$15 mỗi lệnh) — chỉ là xác nhận chéo, không phải phát hiện mới.

### 2.4 Bằng chứng độc lập về tỷ lệ thành công scalping — kiểm tra thực tế trước khi lạc quan

Tìm bằng chứng độc lập (không phải content quảng cáo broker) về tỷ lệ thắng thật của scalping:
- 70-89% trader forex bán lẻ thua lỗ theo 2 cơ quan quản lý tài chính độc lập; 1 số nghiên cứu học thuật đưa tỷ lệ thua thực tế (sau spread/commission/swap) lên gần 90%.
- 1 nghiên cứu peer-review về day trader hợp đồng tương lai: 97% thua lỗ, kể cả sau 300+ ngày kiên trì.
- Uỷ ban Chứng khoán Brazil theo dõi 1.551 day trader trong 2 năm: chỉ 1,1% kiếm được hơn lương tối thiểu từ trading.
- Scalper chuyên nghiệp báo cáo winrate 55-75%, NHƯNG 82% trader vẫn thua lỗ tổng thể dù winrate >50% — nguyên nhân chính: chốt lời quá sớm, giữ lệnh thua quá lâu (quản lý thua/thắng kém), không phải thiếu tín hiệu.

**Ý nghĩa cho quyết định:** kể cả nếu tìm được 1 khung đọc M1/M5 hợp lý, phần quyết định thành-bại nhiều khả năng nằm ở KỶ LUẬT QUẢN LÝ LỆNH (đúng disposition-effect debias đã có ở `phase3_position_management_debias.md`) hơn là ở việc tìm đúng "công thức tín hiệu" — khớp với toàn bộ lịch sử Z5-Z7b của dự án (2 tín hiệu hướng "tốt nhất" từng tìm được đều là ảo).

Nguồn: [9to5Markets retail scalper fail rate](https://9to5markets.com/posts/2024-09-27-retail-scalpers-fail-rate-research/), [10pm Trader data](https://10pmtrader.com/why-retail-traders-lose-money/), [Medium forex success rate](https://medium.com/@trading-psychology/forex-trader-success-rate-2496c14d6379).

## 3. Kết luận — khung đề xuất cho scalping 2 chiều người+AI đọc

Xem file đồng hành `scalping_bidirectional_m1m5_checklist.md` cho khung thực thi cụ thể. Tóm tắt nguyên tắc thiết kế rút ra từ nghiên cứu này:

1. **Cấu trúc mini-cascade M5(context)→M1(execution)** — mảnh ghép TỔ CHỨC duy nhất đủ tin cậy để dùng, vì khớp với cascade D1→H4→M15 đã có, không phải 1 "tín hiệu" claim edge riêng.
2. **EMA/Stochastic/bất kỳ oscillator nào = input tham khảo cho phán đoán người+AI, KHÔNG BAO GIỜ là trigger tự động** — bài học trực tiếp từ Z5-Z7b.
3. **Nến pullback/rejection chỉ dùng TIMING, không chọn HƯỚNG** — đúng ranh giới đã có ở sniper_micro (mục 8 `market_analysis_method.md`), G5 vẫn Reject.
4. **Loại bỏ hoàn toàn ngôn ngữ "liquidity sweep/fake breakout/order block"** khỏi mọi lý luận — đã Reject dứt điểm trên đúng dữ liệu XAUUSD này.
5. **Kỳ vọng thực tế:** bằng chứng độc lập cho thấy phần lớn thất bại scalping đến từ quản lý lệnh kém, không phải thiếu tín hiệu — ưu tiên kỷ luật risk/exit hơn là tìm thêm "mảnh ghép tín hiệu".
6. **sl_type mới tách bạch** (`scalp_bidir`) trong `trade_journal.csv`/`no_trade_log.csv` — không trộn với `sniper_micro` (vẫn khoá 1 chiều theo Tầng 3a) khi đánh giá forward-log.
