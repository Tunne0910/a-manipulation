# Soát lại toàn bộ Reject của EA — phân biệt "sự thật thị trường" vs "giới hạn kiến trúc EA"

**Ngày tạo:** 2026-07-07. **Lý do làm lại việc này:** Mduc chỉ ra tôi đang có xu hướng phủ nhận mọi hướng cũ dựa trên kết luận Reject của EA, mà không phân biệt Reject đó đến từ ĐÂU. Một số Reject là **sự thật vĩnh viễn về hành vi giá** (áp dụng cho cả EA lẫn thủ công). Một số khác chỉ là **thất bại của 1 kiến trúc thực thi cụ thể** (bar-level backtest, bracket-order cứng, rule cơ học không cứu được tín hiệu đã yếu từ gốc) — KHÔNG tự động có nghĩa thủ công+AI cũng bế tắc ở đó.

**Quy ước phân loại:**
- **Loại A — Sự thật thị trường thật, áp dụng cho MỌI cách tiếp cận** (thủ công lẫn EA).
- **Loại B — Cơ chế nền có thật, nhưng cách khai thác cụ thể đã thử thất bại vì lý do THI CÔNG (không phải vì cơ chế sai)** — đáng thử lại theo hướng khác.
- **Loại C — Thất bại thuần túy kiến trúc EA/backtest** (bar-level bias, rule cơ học trên tín hiệu vốn đã yếu) — không nói gì về việc thủ công có làm được không.

---

## 1. Loại A — Sự thật thị trường, luôn phải nhớ dù thủ công hay EA

| Phát hiện | Ý nghĩa cho phân tích thủ công |
|---|---|
| **E1** — Mức swing cũ CHƯA phá hấp thụ/giữ giá, KHÔNG "bị quét rồi bật mạnh" (9,16% vs 13,61%) | Đừng coi "giá đang lại gần đỉnh/đáy cũ" là tự động = sắp có phản ứng mạnh kiểu ICT sweep. Cần thêm bằng chứng khác (đa khung, volume) mới nên tin. |
| **F1** — Không có bất đối xứng phản ứng tin xấu/tốt | Đừng giả định tin xấu luôn gây phản ứng mạnh hơn tin tốt cùng độ lớn. |
| **F3** — Dấu return có xu hướng ĐẢO CHIỀU NHẸ (không phải tiếp diễn) ở lag 1-3 H1 (1-3 GIỜ) | **Giới hạn phạm vi quan trọng: đây CHỈ là hiệu ứng rất ngắn hạn (1-3 giờ trên H1), KHÔNG nói gì về xu hướng đa khung H4/D1/W1** — không mâu thuẫn với việc đọc trend lớn theo cấu trúc đa khung Mduc muốn dùng. |
| **G4** — IB hẹp KHÔNG dẫn tới rest-range rộng hơn (ngược "lò xo nén" Market Profile) | Đừng dùng giờ mở đầu phiên hẹp làm cơ sở kỳ vọng breakout mạnh sau đó. |
| **G5** — Pin bar/engulfing tại S/R không thêm thông tin so với đo độ dài bóng nến đơn giản | Nhận diện pattern nến rời rạc (tên gọi) không đáng tin hơn đo liên tục — và ngay cả đo liên tục (wick_ratio) cuối cùng cũng không có giá trị (xem Loại A bên dưới). |
| **Nhóm H** — Breakout+volume cao KHÔNG tự mang thông tin tiếp diễn, toàn bộ là volatility clustering (C1/C2) đội lốt | Đừng coi "volume lớn tại breakout" là bằng chứng độc lập cho hướng — nó chỉ báo biến động SẮP TỚI cao hơn, không báo HƯỚNG. |
| **B1** — Tương quan Gold-DXY không ổn định | Đừng dùng "DXY tăng nên gold sẽ giảm" như 1 rule cố định — chỉ dùng làm 1 điểm tham khảo yếu, luôn kiểm tra tương quan GẦN ĐÂY trước khi tin. |
| **L-dow, L-month, M, N** — Không có day-of-week/seasonality tháng 1/COT contrarian/DXY lead-lag intraday | Không dùng riêng lẻ làm cơ sở — có thể vẫn dùng làm ngữ cảnh phụ RẤT yếu, không bao giờ là lý do chính. |
| **wick_ratio_down (Nhóm S→Z5/Z5b)** | Sau khi test placebo đúng cách CẢ 2 hướng (fade lẫn tiếp diễn theo wick), tín hiệu không còn giá trị đặc thù ở BẤT KỲ hướng nào — đây là 1 trong số ít trường hợp việc soát lại KHÔNG mở ra cơ hội mới, kết luận Reject đứng vững ở cả 2 chiều. |
| **RSI/Bollinger mean-reversion (Z1)** | Fading cực trị oscillator KHÔNG có edge — ngược lại, XAUUSD H1 tiếp diễn mạnh hơn trung bình đúng lúc oscillator báo cực trị. Đây là dữ liệu THẬT, áp dụng cho cả đọc thủ công: đừng tự động fade khi thấy RSI quá mua/quá bán. |

---

## 2. Loại B — Cơ chế thật, cách khai thác cụ thể đã thử thất bại vì lý do thi công — ĐÁNG THỬ LẠI theo hướng khác

Đây là phần quan trọng nhất Mduc yêu cầu xem lại — 3 cơ hội cụ thể mở ra:

### 2.1 Tin tức/biến động mở rộng (I2, J1) — cơ chế RẤT VỮNG, chỉ pattern khai thác cũ (bracket-order) chết

I2 (biến động quanh NFP/CPI/FOMC, p<1e-100) và J1 (London Gold Fix, p=1,5e-230) là 2 cơ chế **CONFIRMED RẤT MẠNH** — chưa từng bị nghi ngờ. Cái Reject là **4 cách khai thác kiểu EA cụ thể** (bracket order đặt trước 2 phía tại đúng 1 bar), tất cả chết vì **cùng 1 lý do kiến trúc**: bar-level Python không phân giải đúng thứ tự khi cả 2 mức SL/TP cùng bị chạm trong 1 bar — EA thật resolve đúng thứ tự luôn cho kết quả âm mạnh.

**Đây là Loại B kinh điển: lý do thất bại là "đặt lệnh mù trước, không biết hướng thật" — chính xác là thứ mà CON NGƯỜI XEM TRỰC TIẾP không mắc phải.** Nếu Mduc theo dõi live qua tôi lúc tin ra (không đặt bracket 2 phía mù, mà đợi hướng xác nhận thật rồi mới cân nhắc vào), toàn bộ lỗi kiến trúc đã giết EA không còn áp dụng — đây là cơ hội thật, chưa từng thử ở dạng thủ công, không nên coi là "đã đóng".

### 2.2 G2 (low-volume swing break) — hướng FADE đã chết, hướng TIẾP DIỄN đã test và CŨNG ĐÓNG (2026-07-07)

**Cập nhật: đã test (Nhóm Z7/Z7b).** Kết quả ban đầu rất ấn tượng (R gộp +0,0336R, lớn nhất dự án) nhưng đóng dứt điểm sau 3 kiểm tra bổ sung: 4/9 năm âm + edge cạn kiệt về gần 0 ở hiện tại (filter volume-thấp so với median TOÀN MẪU tự "hết hạn" khi volume cấu trúc tăng theo thời gian), toàn bộ edge nằm trong 44/4400 lệnh outlier cực đoan (loại ra thì lật dấu âm), và nửa mẫu gần nhất (2021-2026) không vượt placebo (percentile 78/200). Xem `hypotheses_to_test.md` Nhóm Z7/Z7b. **Cả 2 hướng khai thác G2 (fade và continuation) giờ đều đã đóng dứt điểm — không còn hướng nào chưa thử cho riêng domain này.**

### 2.3 Quản lý lệnh (Z2-Z4) — test trên nền tín hiệu ĐÃ BIẾT LÀ GIẢ, kết luận không nói gì về nền tín hiệu THẬT

Z2 (breakeven/trailing/chốt 1 phần), Z3 (R:R cố định), Z4 (extend-if-momentum) đều test TRÊN ĐÚNG entry của wick_ratio_down — tín hiệu này giờ đã biết là artifact (Z5/Z5b). Kết luận "không cải thiện gì" chỉ có nghĩa: **không thể cứu 1 tín hiệu vốn đã giả bằng cách thêm kỹ thuật thoát lệnh tinh vi hơn** — đây là 1 kết luận hẹp hơn nhiều so với "trailing stop/breakeven không bao giờ có ích." Nếu Mduc có 1 setup thủ công THẬT SỰ tốt (không phải wick_ratio_down giả), breakeven/trailing hoàn toàn có thể có giá trị thật — Z2-Z4 không hề bác bỏ điều đó, chỉ bác bỏ "kỹ thuật thoát lệnh không cứu được 1 tín hiệu không có edge từ gốc" (điều này đúng theo logic, không cần test thêm).

---

## 3. Loại C — Thuần túy giới hạn kiến trúc EA, không liên quan trực tiếp thủ công

- **Nhóm Q (11 biến thể G2-as-strategy: TP cố định, ML, SL hẹp)** — chủ yếu là bài học phương pháp (không phải phát hiện đa yếu tố ML thật, chỉ lặp lại C1/C2) — không phải phát hiện về THỊ TRƯỜNG cấm thủ công làm gì.
- **Vấn đề risk-sizing của Nhóm Q (SL=2×ATR=23,1%-99,8% vốn)** — đây là bug về THIẾT KẾ EA (chưa từng đối chiếu vốn thật), KHÔNG phải giới hạn thị trường — đã giải quyết đúng ở Giai đoạn 2 (stop theo cấu trúc chart, không phải ATR-multiple).
- **Nhóm W (cascade)/Nhóm X (regime complementarity)** — xây trên đúng 2 tín hiệu giờ đã biết giả (G2, wick_ratio_down) nên SỐ LIỆU không còn giá trị, nhưng **PHƯƠNG PHÁP kết hợp đúng vai trò (thời gian → trigger → hướng)** vẫn là 1 khung hữu ích để tái sử dụng NẾU/KHI tìm được 1 mảnh "hướng" thật (VD: từ mục 2.2 hoặc 2.1 ở trên) — không nên vứt bỏ khung kết hợp này, chỉ cần thay đúng mảnh hướng.

---

## 4. Tổng kết — 2 hướng còn thật sự mở (mục 1 đã đóng 2026-07-07, xem mục 2.2 cập nhật)

1. ~~G2 continuation-direction test~~ — **ĐÃ TEST VÀ ĐÓNG (Nhóm Z7/Z7b, 2026-07-07)** — xem mục 2.2. Không còn hướng nào chưa thử cho domain G2.
2. **Theo dõi live sự kiện tin tức/London Fix (mục 2.1)** — cơ chế I2/J1 đã Confirmed rất mạnh, giờ có thể khai thác bằng phản ứng thủ công (xem hướng đi thật rồi mới vào) thay vì bracket mù — đúng use case của việc theo dõi trực tiếp Mduc vừa đề xuất. **Hướng duy nhất còn lại có cơ chế nền Confirmed mạnh.**
3. **Trade management (breakeven/trailing) cho setup thủ công thật** (mục 2.3) — không bị Z2-Z4 cấm, chỉ chưa test trên nền hợp lệ — dùng cùng nguyên tắc pre-commitment Giai đoạn 3, không cần rule mới.

---

## 5. Việc chưa làm ở đây (bước tiếp theo)

Soạn tài liệu "phương pháp/chiến lược/nhận định market" đầy đủ (theo yêu cầu thứ 2 của Mduc) SẼ dùng trực tiếp bảng phân loại này làm nền — chưa soạn ở tài liệu này để giữ tài liệu này gọn, tập trung đúng 1 việc: phân loại lại Reject. Làm tiếp ngay sau đây.
