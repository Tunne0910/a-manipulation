# Phase 6 — Đặc tả chiến lược XAUUSD (tổng hợp từ cơ chế đã kiểm chứng)

**Trạng thái: Proposed toàn bộ file.** Đây là "cửa quan trọng nhất" theo roadmap.md — cần bạn duyệt kỹ trước khi chuyển sang Phase 7 (viết code). Mọi rule dưới đây chỉ dùng cơ chế đã **Confirmed** trong `confirmed_mechanisms_catalog.md` + `phase5_method_filter.md`; mọi thứ **Rejected** được liệt kê rõ ở mục "Loại trừ có chủ đích" để không vô tình lặp lại.

**Giới hạn quan trọng cần nêu trung thực:** đây là đặc tả LOGIC/CƠ CHẾ, chưa phải bộ tham số cụ thể (khoảng cách SL/TP bằng bao nhiêu pip, size bao nhiêu %...). Tham số cụ thể phải đến từ Phase 7 (code) + Phase 8 (backtest walk-forward qua nhiều regime) — tự đặt số cụ thể ở đây mà chưa backtest sẽ vi phạm đúng rule đã đặt ra (không tự bịa, và roadmap.md Phase 8 cảnh báo rõ về nguy cơ curve-fit).

---

## 1. Ý tưởng cốt lõi (thesis tổng hợp)

Ghép 3 mảnh đã kiểm chứng thành 1 luận điểm duy nhất, không phải liệt kê rời rạc:

1. **XAUUSD ngắn hạn KHÔNG có momentum thuần túy** — F3 (Rejected momentum, Confirmed hướng ngược: đảo chiều nhẹ, nhất quán 10/10 năm H1). Tức chiến lược "đu theo breakout/xu hướng vừa hình thành" không có cơ sở cơ chế ở khung giờ/ngày.
2. **Nhưng biến động lại RẤT có cấu trúc, dự báo được** — C1 (volatility clustering), C2 (biến động cao kéo dài sau sốc), E3 (volume spike dẫn trước biến động 1-3 kỳ). Tức "khi nào sắp biến động mạnh" là câu hỏi có câu trả lời một phần, dù "biến động sẽ đi hướng nào" thì không có cơ sở momentum.
3. **Điểm giao thoa 2 ý trên: G2** — swing bị phá với **volume THẤP** có xác suất đảo chiều trong 5 bar sau cao hơn hẳn (59.86% vs 50.64% khi volume cao) — đây là cơ chế DUY NHẤT trong toàn bộ nghiên cứu vừa (a) có edge thống kê thật (đã qua kiểm tra domain/pattern/constraint, không phải volatility clustering mặc áo mới — xem `rule_corrections.md` vụ G1 vs G2), vừa (b) cho biết ĐƯỢC hướng (đảo chiều, không phải chỉ "sắp biến động").

**→ Thesis:** chiến lược nên thiên về **fade false breakout có điều kiện volume**, không phải trend-following/breakout-chasing thuần túy. Volume tại thời điểm phá mức là bộ lọc phân biệt "breakout giả nên fade" (volume thấp, G2) khỏi "breakout có thể thật, không nên fade" (volume cao — chưa có bằng chứng riêng cho trường hợp này, coi là vùng chưa biết, mặc định KHÔNG vào lệnh thay vì đoán).

---

## 2. Bộ lọc thời gian/phiên (khi nào được cân nhắc vào lệnh)

- **Ưu tiên khung London-NY overlap (12:00-16:00 GMT)** — A1 (range gấp 1.762x Asia), A3 (24-25% đỉnh/đáy ngày rơi vào khung này, kỳ vọng ngẫu nhiên chỉ 16.7%). Đây là khung có "cơ hội" thật theo dữ liệu, không phải cảm tính.
- **Tránh vào lệnh MỚI trong cửa sổ ±1-2 giờ quanh NFP/CPI/FOMC** — E2 (tick_volume tăng mạnh, đặc biệt FOMC ~3.7x, nhưng KHÔNG có bằng chứng về HƯỚNG, chỉ có bằng chứng về độ lớn biến động/thanh khoản bất thường). Volume tăng không kèm theo hướng dự đoán được = rủi ro cao, chưa có edge.
- Phiên Á (00:00-07:00 GMT) không bị cấm giao dịch nhưng không phải khung ưu tiên tìm setup (range/volume thấp hơn theo A1/A2b).

## 3. Điều kiện vào lệnh (entry) — chỉ 1 loại setup chính, có cơ sở

**Setup chính: Fade false-break của swing level với volume thấp.**
- Xác định swing high/low bằng fractal (đã dùng nhất quán qua E1/G1/G2 — có thể tái sử dụng đúng định nghĩa fractal 5-bar, `swing_utils.py`).
- Điều kiện kích hoạt: giá phá vỡ (close vượt qua) 1 swing level còn hiệu lực, VÀ tick_volume tại bar phá THẤP hơn mức tham chiếu gần đây (G2 dùng median toàn mẫu — cần backtest lại xem median rolling theo giai đoạn có tốt hơn median cố định toàn mẫu không, đây là 1 việc Phase 7-8 cần làm, chưa quyết ở đây).
- Hướng lệnh: NGƯỢC với hướng phá vỡ (fade) — nếu phá lên (giả Upthrust) → SELL; nếu phá xuống (giả Spring) → BUY.
- **Không vào lệnh nếu volume tại bar phá CAO** (chưa có cơ chế nào ủng hộ hướng nào trong trường hợp này — tránh đoán mò).

**Bộ lọc phụ (confluence, không phải điều kiện bắt buộc):**
- Mức tròn ($10/$50) gần đó — E4 Confirmed nhưng effect nhỏ (+0.65 đến +1.46 điểm %), chỉ dùng để TĂNG độ tin cậy tương đối giữa 2 setup cùng loại, không dùng làm điều kiện lọc cứng.
- Volume spike (E3) TRƯỚC đó 1-3 kỳ — nếu vừa có volume spike dẫn trước, có thể là dấu hiệu biến động sắp tới lớn hơn bình thường → cân nhắc SL rộng hơn (xem mục 4), không phải tín hiệu vào/không vào.

## 4. Thoát lệnh & quản lý rủi ro (logic, chưa có số cụ thể)

- **SL/TP nên co giãn theo biến động gần đây (ATR-style), không cố định** — trực tiếp từ C1 (volatility clustering: biến động gần đây dự báo tốt biến động sắp tới).
- **Sau 1 cú sốc lớn (theo ngưỡng đã dùng ở C2, 2 std |return|), nên mở rộng SL hoặc giảm size** — vì C2 xác nhận biến động cao kéo dài nhiều kỳ sau sốc, không phải hiện tượng tức thời rồi hết ngay.
- **Không có cơ sở để đặt SL/TP bất đối xứng theo hướng lệnh dựa trên "thị trường phản ứng mạnh hơn với tin xấu"** — F1 (Rejected) không tìm thấy bất đối xứng loss-aversion/leverage-effect trên XAUUSD. SL/TP nên đối xứng về mặt CƠ CHẾ theo hướng lệnh (không có lý do co giãn khác nhau cho lệnh BUY vs SELL chỉ vì hướng).
- Thời điểm thoát theo cửa sổ tin lớn: nếu lệnh đang mở khi tới gần NFP/CPI/FOMC, cân nhắc thoát hoặc giảm size trước (không có edge hướng trong cửa sổ này — mục 2).

## 5. Loại trừ có chủ đích (từ các Rejected — để không vô tình code nhầm các "lore" phổ biến)

| Ý tưởng phổ biến | Vì sao KHÔNG đưa vào | Nguồn |
|---|---|---|
| "Chạm lại đỉnh/đáy cũ bất kỳ = xác suất đảo chiều cao" (liquidity sweep tổng quát) | Phần lớn là volatility clustering, không đặc thù; chỉ giữ lại phần có điều kiện volume thấp (G2) | E1, G1 |
| "Equal highs/lows đặc biệt hơn 1 swing đơn lẻ" (ICT) | Không có khác biệt thống kê | G1 |
| "Breakout theo xu hướng vừa hình thành, giữ lệnh theo momentum" | Dấu return có xu hướng đảo chiều nhẹ, không tiếp diễn, nhất quán 10/10 năm | F3 |
| "IB hẹp đầu phiên = lò xo nén, chờ breakout mạnh" (Market Profile) | Ngược hướng — IB rộng mới đi kèm biến động phần còn lại ngày rộng hơn | G4 |
| "Pin bar/engulfing tại vùng S/R = tín hiệu đảo chiều" | Không thêm giá trị so với baseline chung | G5 |
| "DXY tăng → gold luôn giảm" (tương quan cố định) | Tương quan không ổn định theo thời gian, có lúc đổi dấu | B1 |
| "Real yield là driver sạch nhất, ưu tiên hơn DXY" | DXY mạnh bằng hoặc hơn real yield ngay cả khi lọc risk-off | B3 |
| "Tin NHTW mua vàng → tín hiệu giao dịch ngắn hạn" | NHTW hoàn toàn không nhạy giá (r=0.023) | D1 |
| "Thị trường phản ứng mạnh hơn với tin xấu (loss aversion)" | Không tìm thấy bất đối xứng | F1 |
| "Volume tăng sau streak = herding, nên đu theo" | Chưa đủ căn cứ (thiếu artifact + nghi ngờ domain/pattern, xem mục Việc còn thiếu) | F2 |

## 5b. Kiểm chứng thêm cho setup chính (G2) sau phản hồi "tôi không đủ kiến thức để tự đánh giá"

Vì bạn không có nền tảng để tự đọc/đánh giá kỹ file này, tôi tự làm thêm 2 việc để tăng độ tin cậy của setup chính (G2) thay vì chỉ đưa bạn duyệt suông:

**(a) Double-check theo từng năm (tự chạy, độc lập, giống cách đã làm với F1/F3):** tách riêng hiệu ứng G2 (volume thấp lúc phá → đảo chiều nhiều hơn) theo từng năm 2017-2026. Kết quả: **nhất quán 8/8 năm có đủ mẫu** (2017-2024), chênh lệch tỷ lệ đảo chiều 9.4-16.7 điểm % mỗi năm, TẤT CẢ đều p<0.005 — qua đủ loại giai đoạn thị trường khác nhau (2018 tăng lãi suất, 2020 COVID, 2022 thắt chặt mạnh, 2024 rally). Đây là mức nhất quán cao nhất trong toàn bộ các hypothesis đã test ở dự án này.

**Phát hiện quan trọng đi kèm:** 2025 và 2026 gần như KHÔNG có sự kiện "volume thấp" nào (15 và 0 sự kiện) — vì ngưỡng "thấp" trong G2 dùng **median CỐ ĐỊNH tính trên toàn bộ mẫu 2017-2026**, trong khi tick_volume nhìn chung đã tăng lên trong giai đoạn rally gần đây, nên hầu như không còn bar nào "thấp hơn median cũ". **Kết luận: ngưỡng volume phải dùng rolling/thích nghi theo giai đoạn gần đây, không phải median tĩnh cố định** — nếu không, setup chính của chiến lược sẽ gần như KHÔNG kích hoạt được trong điều kiện thị trường hiện tại (2025-2026). Đây là 1 việc BẮT BUỘC phải sửa trước khi code (Phase 7), không phải chi tiết nhỏ.

**(b) Đối chiếu với nghiên cứu/tài liệu bên ngoài (web search, có nguồn):** khái niệm "breakout với volume thấp dễ thất bại/đảo chiều hơn" là ý tưởng đã được ghi nhận rộng rãi trong tài liệu phân tích kỹ thuật, không phải phát hiện chỉ có ở dữ liệu XAUUSD của dự án này. Nguồn thường được trích dẫn nhất (Thomas Bulkowski, tác giả "Encyclopedia of Chart Patterns" — thống kê mẫu lớn nhưng KHÔNG phải peer-reviewed academic, chỉ nên coi là nguồn "trung bình" theo đúng phân loại độ tin cậy đã dùng xuyên suốt dự án) cho biết: breakout với volume ≥50% trên trung bình thành công 65% trường hợp, trong khi breakout volume dưới trung bình chỉ thành công 39% — cùng hướng với G2 (dù đây là số liệu cổ phiếu nói chung, không phải riêng gold). **Đây là bằng chứng bên ngoài củng cố thêm, không thay thế được kiểm định trên chính dữ liệu XAUUSD** — nhưng giảm đáng kể rủi ro "G2 chỉ là trùng hợp/overfit riêng cho mẫu này".

## 6. Việc còn thiếu trước khi chốt hẳn Phase 6

- **F2 chưa xử lý xong** (herding-volume, đang chờ Claude Code bổ sung artifact + placebo test theo nguyên tắc domain/pattern/constraint mới) — nếu Confirm sau này, có thể thêm như 1 bộ lọc phụ nhỏ (không phải setup chính), không ảnh hưởng cấu trúc thesis ở mục 1.
- **G3 (momentum khung tuần) vẫn trung tính** — nếu muốn thêm 1 lớp "swing trading" khung dài hơn EA chính (khung H1), cần thêm dữ liệu/test riêng, chưa đủ cơ sở đưa vào đặc tả này.
- **Đã xác định rõ hơn (mục 5b):** ngưỡng volume "thấp" BẮT BUỘC phải rolling/thích nghi (ví dụ median của N phiên gần nhất, N cần backtest để chọn), KHÔNG được dùng median tĩnh toàn mẫu như bản gốc G2 — nếu không setup sẽ gần như không kích hoạt được trong giai đoạn 2025-2026. Khoảng cách SL/TP cụ thể, kích thước lệnh cụ thể vẫn là việc của Phase 7 (code hóa logic) + Phase 8.
- **Đề xuất phương pháp test cho Phase 7-8 (để tránh curve-fit, đúng cảnh báo đã có trong roadmap.md):**
  1. Code setup G2 với ngưỡng volume ROLLING (không phải median tĩnh) trong MQL5/Python trước.
  2. **Walk-forward, không phải in-sample optimize:** chia dữ liệu 2017-2026 thành ít nhất 3 đoạn liên tiếp không chồng lấn (ví dụ 2017-2020 / 2021-2023 / 2024-2026) — tối ưu tham số (N rolling, ngưỡng SL/TP) CHỈ trên đoạn đầu, kiểm tra trên đoạn sau, lặp lại trượt tới (rolling walk-forward) — không tối ưu 1 lần trên toàn bộ rồi tự tin số đẹp.
  3. So sánh hiệu suất qua từng đoạn — nếu 1 đoạn nào có hiệu suất khác biệt lớn bất thường so với các đoạn khác, ưu tiên nghi ngờ overfit/regime-specific hơn là tin ngay.
  4. Test riêng biến thể "không rolling" (median tĩnh, đúng bản gốc G2) vs "có rolling" để định lượng rõ mức cải thiện, tránh thêm độ phức tạp (rolling window) mà không chứng minh được nó thực sự cần thiết.
- **Chưa có cơ chế thoát lệnh khi KHÔNG có setup mới** (trailing stop, time-based exit) — cần bổ sung trước khi code, có thể suy ra từ C1/C2 (volatility-based trailing) nhưng chưa cụ thể hóa ở đây.

---

## Sources (mục 5b)

- [How Volume Confirms Breakouts in Trading - LuxAlgo](https://www.luxalgo.com/blog/how-volume-confirms-breakouts-in-trading/)
- [Volume Analysis for Breakout Trading: Basics - LuxAlgo](https://www.luxalgo.com/blog/volume-analysis-for-breakout-trading-basics/)
- [5 False Breakout Strategies for Traders - LuxAlgo](https://www.luxalgo.com/blog/5-false-breakout-strategies-for-traders/)
- [When to Trade Gold (XAUUSD): Top Strategies - QuantVPS](https://www.quantvps.com/blog/when-to-trade-gold)
