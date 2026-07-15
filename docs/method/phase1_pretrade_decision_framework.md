# Giai đoạn 1 — Khung quyết định trước khi vào lệnh (thủ công + AI, dùng MT5 MCP sống)

**Ngày tạo:** 2026-07-07. **Vai trò:** đây là đặc tả CHIẾN LƯỢC/THIẾT KẾ (việc của Cowork). Việc TÍNH TOÁN SỐNG (đọc dữ liệu MT5 thật qua `mt5-readonly` MCP) phải chạy trên máy Mduc qua Claude Code — xem mục 7 (prompt sẵn sàng gửi).

**Nguyên tắc nền tảng (không lặp lại sai lầm EA):** Mọi con số/ngưỡng dưới đây lấy ĐÚNG từ các cơ chế đã Confirmed trong dự án (không tự bịa ngưỡng mới), dùng làm NGỮ CẢNH để người quyết định (Mduc) diễn giải, KHÔNG dùng làm rule máy móc tự động vào/thoát lệnh. Đây chính là phân biệt đã thống nhất: EA cần rule đóng, biên rõ, test được bằng backtest; thủ công+AI cần bối cảnh sống, diễn giải bằng con người, kiểm chứng bằng nhật ký forward-log (Giai đoạn 4), không phải backtest.

---

## 1. Mục đích và phạm vi

Trước khi Mduc cân nhắc 1 lệnh cụ thể, hệ thống này cung cấp 2 thứ trong vài giây:

1. **Snapshot bối cảnh sống** (mục 3) — 4 chỉ số định lượng, tính trực tiếp từ dữ liệu MT5 thật tại thời điểm hỏi, mỗi chỉ số neo vào đúng 1 cơ chế đã Confirmed.
2. **Bảng tự-kiểm lý do vào lệnh** (mục 4) — nếu lý do Mduc đang nghĩ trong đầu trùng với 1 trong các pattern đã bị Reject bằng dữ liệu thật, cảnh báo ngay TRƯỚC khi vào lệnh, kèm số liệu cụ thể tại sao pattern đó không đáng tin.

Phạm vi: chỉ áp dụng cho quyết định ENTRY (vào lệnh mới). Quản lý lệnh sau khi entry là Giai đoạn 3 (chưa làm ở bước này, theo đúng yêu cầu làm từng giai đoạn một).

---

## 2. Vì sao 4 chỉ số này (không phải nhiều hơn hay ít hơn)

Chọn đúng 4 cơ chế Confirmed có thể tính TỪ DỮ LIỆU SỐNG (loại bỏ D1 — NHTW mua ròng/ETF flow — vì tần suất dữ liệu quá thấp, không phục vụ quyết định trong ngày):

| # | Cơ chế | Effect size gốc | Vì sao đưa vào đây |
|---|---|---|---|
| A1/A3 | Overlap London/NY (12:00-16:00 GMT) có range cao hơn 1,615 lần Á, đỉnh/đáy ngày tập trung 24-25% vào khung này (kỳ vọng đều 16,7%) | p<1e-25 cả 2 | Biết đang ở "khung dễ có biến động thật" hay "khung mỏng, dễ nhiễu" |
| C1/C2 | Volatility clustering — ACF(\|return\|) dương nhiều lag; sau sốc lớn (>2σ), biến động cao kéo dài nhiều kỳ | ACF rõ, xác nhận qua nhiều nhóm | Biết SL cần rộng hơn/hẹp hơn bình thường bao nhiêu — không dùng ATR cố định mà không biết đang ở regime nào |
| E3 | tick_volume > mean+2σ (toàn mẫu) dẫn trước \|return\| tăng 1-3 bar, decay mượt 0,345→0,236→0,202→0,169 | p rất nhỏ, generalize tốt | Cảnh báo SỚM biến động sắp tới — nhưng nhắc lại: KHÔNG dự báo hướng (Nhóm K đã Reject dùng làm entry hướng) |
| E4 | Phản ứng tại mức tròn ($10/$50) cao hơn ngẫu nhiên nhưng nhỏ (+0,65 đến +1,8 điểm %) | Thật nhưng yếu | Chỉ dùng làm 1 điểm confluence PHỤ, không bao giờ là lý do độc lập |

Các cơ chế Confirmed còn lại (A2b tick_volume, D1 NHTW/ETF) không đưa vào snapshot sống vì trùng lặp thông tin (A2b ⊂ A1) hoặc tần suất quá thấp để phục vụ quyết định trong ngày.

---

## 3. Snapshot bối cảnh sống — công thức chính xác

Toàn bộ công thức dưới đây TÁI SỬ DỤNG nguyên văn định nghĩa đã pre-registered trong các script gốc của dự án (`test_group_a1...`, `test_group_e3.py`, `test_group_x1_regime_complementarity.py`, `test_group_o1_multifactor_g2_e4.py`) — không tạo ngưỡng mới.

### 3.1 Session context (A1/A3)
```
gio_gmt = giờ hiện tại theo GMT (lấy time_utc từ get_symbol_info hoặc get_rates)
la_overlap = 12 <= gio_gmt < 16          # London/NY overlap, định nghĩa gốc A1
la_chau_a  = 0 <= gio_gmt < 7            # phiên Á, định nghĩa gốc A1 (baseline yếu hơn)
```
Output: `"overlap London/NY (biến động thật cao hơn ~1.6x Á, đỉnh/đáy ngày tập trung ở đây)"` / `"phiên Á (biến động thấp, ít đỉnh/đáy ngày thật)"` / `"ngoài overlap và ngoài Á (chưa có bằng chứng riêng, coi như trung tính)"`.

### 3.2 Volatility regime (C1/C2, dùng lại tercile Nhóm X1)

**Sửa 2026-07-07 (sau báo cáo Claude Code — lỗi ở đặc tả gốc, không phải lỗi code hóa):** "bar gần nhất" PHẢI là bar H1 ĐÃ ĐÓNG, không phải bar đang hình thành. `copy_rates_from_pos(..., 0, n)` trả bar cuối cùng là bar chưa đóng (range/volume chưa đầy đủ) — dùng bar này làm "hiện tại" thiên lệch xuống một cách hệ thống so với cách ATR14/ngưỡng 0.878/1.121 được hiệu chỉnh (toàn bộ từ Nhóm X1 dùng dữ liệu lịch sử, tức toàn bar đã đóng). **Luôn bỏ bar cuối cùng (chưa đóng) ra khỏi mọi phép tính — coi bar[-2] (bar đóng gần nhất) là "bar hiện tại" cho mọi công thức dưới đây, kể cả mục 3.3.**

```
atr14_hien_tai = ATR(14) tại bar ĐÃ ĐÓNG gần nhất (bỏ bar đang hình thành)
median_atr200  = median(ATR(14) rolling 200 bar TRƯỚC bar đã đóng đó, KHÔNG bao gồm bar đang xét — tránh look-ahead)
regime_ratio   = atr14_hien_tai / median_atr200

Ngưỡng (lấy nguyên từ Nhóm X1, q33/q66 rolling toàn mẫu H1 2017-2026):
  regime_ratio < 0.878        → tercile THẤP
  0.878 <= regime_ratio < 1.121 → tercile TRUNG BÌNH
  regime_ratio >= 1.121        → tercile CAO
```
Output: tercile hiện tại + `SL gợi ý = k × atr14_hien_tai` (Mduc tự chọn k theo conviction, xem Giai đoạn 2 — không cố định ở đây), kèm nhắc: "sau cú sốc >2σ gần đây, biến động cao có xu hướng KÉO DÀI nhiều kỳ (C2) — đừng giả định nó hạ nhiệt ngay."

### 3.3 Volume spike gần đây (E3)

**Sửa 2026-07-07 (2 lỗi ở đặc tả gốc):**
1. **Cửa sổ lag đúng là 4 bar (lag 0,1,2,3), không phải 3.** E3 gốc test cross-correlation ở lag 0,1,2,3 (decay 0,345→0,236→0,202→0,169 — 4 số cho 4 lag). "Bar hiện tại" trong pseudo-code gốc đã đúng là 4 chỉ số `[hiện tại, -1, -2, -3]` — bản tóm tắt gửi Claude Code ("lag 0,1,2 — tổng 3 bar") bị rút gọn sai. Dùng lại đúng 4 bar (đã đóng, theo sửa mục 3.2).
2. **mean_vol/std_vol phải tính từ TOÀN BỘ lịch sử đã dùng khi Confirm E3 (56.000+ bar 2017-2026), không phải từ 250 bar live kéo về mỗi lần chạy.** Định nghĩa gốc E3 là "toàn mẫu" — dùng cửa sổ ngắn (250 bar ≈ 10 ngày) làm ngưỡng tự thích nghi theo biến động gần đây, phá vỡ đúng ý nghĩa "bất thường so với CHUẨN LỊCH SỬ" mà E3 đo. Tính `mean_vol`/`std_vol` MỘT LẦN từ `data/xauusd_h1.csv` (post-CUTOFF 2017-02-27, đúng file/cutoff toàn dự án đã dùng), lưu thành 2 hằng số cố định trong script (cập nhật lại định kỳ, ví dụ mỗi tháng, không phải mỗi lần chạy).

**Hằng số đã tính (2026-07-07, Claude Code, từ `data/xauusd_h1.csv`, CUTOFF=2017-02-27, n=55.041 bar, pandas `.std()` ddof=1 — khớp quy ước `test_group_e3.py` gốc):**
```
MEAN_VOL_HIST = 5864.5367
STD_VOL_HIST  = 7203.4645
Ngưỡng spike  = MEAN_VOL_HIST + 2*STD_VOL_HIST = 20271.47 tick_volume  (≈3,46x mean)
```
**Cross-check độc lập (tăng độ tin cậy con số này không phải lỗi tính toán):** ngưỡng ~3,46x mean gần với biên độ tick_volume surge quanh FOMC đã Confirmed ở E2 (~3,7x trung bình) — cùng bậc độ lớn, dù 2 phép đo hoàn toàn độc lập (E2 đo quanh sự kiện tin tức cụ thể, E3/ngưỡng này đo phân phối toàn mẫu). Ghi chú: std lớn hơn cả mean (7203 > 5864) vì mẫu 2017-2026 chứa giai đoạn cực đoan thật (ATH rồi crash 01-03/2026, đã audit ở `project_xauusd_data_quality_audit.md`) — ngưỡng vì vậy khá cao (chỉ bar thật sự bất thường mới kích hoạt), đúng bản chất "so với chuẩn lịch sử" mà E3 đo, không phải lỗi.

**Cách cập nhật lại khi cần (không tự động hóa):** tính lại `MEAN_VOL_HIST`/`STD_VOL_HIST` thủ công từ `data/xauusd_h1.csv` (cùng CUTOFF, cùng `.std()` ddof=1) khi file H1 được refresh đáng kể — không cần làm định kỳ.

```
mean_vol, std_vol = MEAN_VOL_HIST, STD_VOL_HIST (hằng số cố định ở trên, không tính lại mỗi lần chạy)
spike[i] = tick_volume[i] > mean_vol + 2*std_vol      # định nghĩa gốc E3, y hệt script test_group_e3.py

Kiểm tra 4 bar ĐÃ ĐÓNG gần nhất (lag 0,1,2,3, đúng cửa sổ E3 đã Confirmed):
  co_spike_gan_day = any(spike[i] for i in [bar đóng gần nhất, -1, -2, -3])
```
Output: LUÔN in dòng volume spike (giữ cấu trúc 4 chỉ số cố định của memo). Nếu có: `"Volume spike trong 4 bar gần đây (lag 0-3) — E3 cho thấy |return| kỳ tới có xu hướng cao hơn baseline (decay 0,345→0,236→0,202→0,169). KHÔNG dự báo hướng — chỉ là cảnh báo độ lớn, không phải tín hiệu vào lệnh."` Nếu không: chỉ in `"KHÔNG"` trần, không kèm giải thích (đúng lựa chọn Claude Code đã chọn — giữ để memo luôn có 4 dòng cố định, dễ đọc nhanh).

### 3.4 Khoảng cách tới mức tròn (E4, phụ)

Xác nhận: dùng giá `bid` (như Claude Code đã chọn) là đủ tốt — chênh lệch bid/ask/mid ($0,24 spread) không đáng kể so với ngưỡng $1/$5 dùng để xét "gần mức tròn". Không cần đổi.

```
gia_hien_tai = bid hiện tại
muc_10_gan_nhat = round(gia_hien_tai / 10) * 10
muc_50_gan_nhat = round(gia_hien_tai / 50) * 50
khoang_cach_10 = abs(gia_hien_tai - muc_10_gan_nhat)
khoang_cach_50 = abs(gia_hien_tai - muc_50_gan_nhat)
```
Output: chỉ hiện nếu `khoang_cach_10 <= 1` hoặc `khoang_cach_50 <= 5` (ngưỡng tỉ lệ theo cách Nhóm O1 định nghĩa "$1 quanh mức $10"): `"Giá đang gần mức tròn $X — effect thật nhưng NHỎ (+0,65 đến +1,8 điểm %, Nhóm E4). Không bao giờ dùng làm lý do độc lập, chỉ là 1 điểm confluence phụ."`

---

## 4. Bảng tự-kiểm lý do vào lệnh — đối chiếu với Reject catalog

Trước khi bấm lệnh, nếu lý do chính trong đầu Mduc khớp với cột trái, đọc ngay cột phải:

| Nếu lý do vào lệnh là... | Dự án đã kiểm bằng dữ liệu thật — kết quả |
|---|---|
| "Giá vừa quét qua đỉnh/đáy cũ (liquidity sweep/stop hunt kiểu ICT/SMC) nên sẽ đảo chiều mạnh" | ❌ **E1, Reject rõ ràng, NGƯỢC HƯỚNG:** mức cũ CHƯA phá phản ứng mạnh THẤP HƠN vùng trống (9,16% vs 13,61%) — dữ liệu cho thấy mức cũ có xu hướng HẤP THỤ/GIỮ giá, không phải bị "quét" rồi bật mạnh. |
| "Vừa breakout khỏi vùng tích lũy, volume cao, nên sẽ tiếp diễn mạnh" | ❌ **Nhóm H, Reject sau khi sửa lỗi decluster:** hiệu ứng ban đầu tưởng thật hóa ra là volatility clustering (C1/C2) đội lốt, không đặc thù cho breakout. |
| "Giá vừa giảm mạnh nên sắp có phản ứng mạnh hơn nếu tăng mạnh cùng độ lớn" (loss aversion bất đối xứng) | ❌ **F1, Reject:** không có bất đối xứng phản ứng giảm/tăng trên XAUUSD, đã double-check 4 ngưỡng. |
| "Giá vừa đi 1 hướng vài bar liên tiếp (momentum/tiếp diễn ngắn hạn) nên sẽ đi tiếp" | ❌ **F3, Reject + NGƯỢC HƯỚNG:** dấu return có xu hướng ĐẢO CHIỀU NHẸ (mean-reversion), không phải tiếp diễn — nhất quán 10/10 năm H1. |
| "Initial Balance (giờ đầu phiên) hẹp hôm nay nên phần còn lại ngày sẽ biến động mạnh (lò xo nén)" | ❌ **G4, Reject, NGƯỢC HƯỚNG hoàn toàn:** IB rộng mới đi kèm rest-range rộng hơn. |
| "Xuất hiện pin bar/engulfing tại vùng S/R nên sẽ đảo chiều" | ❌ **G5, Reject:** không có edge thêm so với baseline "fade bóng nến dài" đơn giản. |
| "Wick dài (bóng nến) ở 1 hướng nên giá sẽ đảo chiều/tiếp diễn theo hướng đó" | ❌ **Nhóm S, ĐẢO NGƯỢC 2026-07-07:** tưởng Confirmed nhưng dưới placebo cùng domain, tín hiệu thật chỉ nằm percentile 5,5/200 — chỉ là artifact hấp thụ drift tăng dài hạn của gold, không phải edge đặc thù. |
| "Swing bị phá với volume thấp (false breakout kiểu Wyckoff Spring/Upthrust) nên sẽ đảo chiều — fade lại" | ❌ **Nhóm Z6, Reject dứt điểm hơn cả trên:** percentile 0/200 dưới placebo — filter volume-thấp thực ra đang CHỌN ĐÚNG những cú phá vỡ có xu hướng ĐI TIẾP mạnh hơn trung bình, ngược hướng chiến lược fade. |
| "DXY đang tăng/giảm nên gold chắc chắn đi ngược lại" | ❌ **B1, Reject giả định ổn định:** tương quan Gold-DXY KHÔNG ổn định theo thời gian, có lúc đổi dấu — không dùng làm rule 1 chiều cố định. |
| "Hôm nay thứ Hai/thứ Sáu nên xu hướng thường âm/dương" | ❌ **L-dow, Reject:** 12,5 năm D1, không ngày nào p<0,05. |
| "Đang tháng 1 nên gold thường tăng mạnh (seasonality)" | ⚠️ **L-month, Reject sau 3 lớp bằng chứng (Bonferroni, split-half, cross-asset DXY)** — có tín hiệu thô (p=0,0069) nhưng không vượt Bonferroni, suy yếu nửa mẫu gần đây, DXY cùng cửa sổ hoàn toàn phẳng. Không đủ để hành động. |
| "Vị thế COT (large speculators) đang cực trị nên sắp đảo chiều" | ❌ **M, Reject:** không tổ hợp nào (extreme long/short × 2/3 năm) đạt ý nghĩa, tương quan thô ≈0. |
| "DXY dẫn trước gold vài giờ (lead-lag intraday)" | ❌ **N, Reject:** dấu đổi chiều liên tục qua 7 lag M5 (nhiễu, không phải cơ chế thật), không lag H1 nào có ý nghĩa. |

**Cách dùng bảng này:** đây KHÔNG phải danh sách cấm tuyệt đối (thị trường không tĩnh — dữ liệu lịch sử không chứng minh 1 pattern sẽ KHÔNG BAO GIỜ đúng lần này). Đây là **gánh nặng bằng chứng ngược** — nếu lý do vào lệnh trùng khớp 1 dòng trên, Mduc cần có lý do CỤ THỂ tại sao lần này khác với 56.000+ bar lịch sử đã test, không chỉ đơn thuần theo lore phổ biến.

---

## 5. Định dạng đầu ra — "Decision Memo"

Mỗi lần hỏi trước khi vào lệnh, output nên có dạng:

```
[Snapshot bối cảnh — 2026-07-07 14:32 GMT]
- Phiên: OVERLAP London/NY (biến động thật cao hơn ~1.6x Á)
- Volatility regime: CAO (ATR14/median200 = 1.34) — SL nên rộng hơn bình thường, và theo C2 biến động cao có xu hướng KÉO DÀI, đừng kỳ vọng hạ nhiệt ngay
- Volume spike (3 bar gần nhất): CÓ — cảnh báo biến động sắp tới cao hơn baseline, KHÔNG cho biết hướng
- Mức tròn: giá 4180 cách mức $50 gần nhất ($4200) 20$ — KHÔNG đủ gần, bỏ qua yếu tố này

[Tự-kiểm lý do vào lệnh]
→ Mduc mô tả lý do bằng lời → đối chiếu bảng mục 4 → nếu khớp, hiện cảnh báo cụ thể kèm % / p-value liên quan

[Không đưa ra khuyến nghị BUY/SELL] — công cụ này KHÔNG thay quyết định hướng của Mduc, chỉ cung cấp bối cảnh + gánh nặng bằng chứng ngược cho lý do đã có sẵn.
```

Quan trọng: **hệ thống KHÔNG tự đề xuất entry/SL/TP ở Giai đoạn 1** — vì dự án chưa còn tín hiệu hướng nào Confirmed để đề xuất (xem Nhóm Z5/Z5b/Z6). Việc CÓ vào lệnh hay không, hướng nào, hoàn toàn do Mduc — công cụ chỉ trả lời "bối cảnh hiện tại nói gì" và "lý do của Mduc có từng bị dữ liệu thật bác bỏ chưa".

---

## 6. Ví dụ tính toán minh họa (số giả định, để kiểm tra logic trước khi chạy sống)

Giả sử tại thời điểm hỏi: giờ GMT=14:00, ATR14=32.5, median_atr200=24.3, 3 bar gần nhất có tick_volume=[8500, 12400, 9100] với mean_vol=6200, std_vol=2100, giá=4180.

- Overlap: 12≤14<16 → **CÓ**, đang overlap.
- regime_ratio = 32.5/24.3 = 1.337 → **>= 1.121 → tercile CAO**.
- Ngưỡng spike = 6200 + 2×2100 = 10400. Bar giữa (12400) > 10400 → **CÓ spike trong 3 bar gần nhất**.
- Mức $10 gần nhất = 4180 (khoảng cách 0) → **CÓ, ngay tại mức tròn $10** → hiện cảnh báo E4.

Output khớp đúng với ví dụ ở mục 5.

---

## 7. Trạng thái: HOÀN TẤT (2026-07-07)

`mcp/context_snapshot.py` đã chạy sống thành công qua 2 vòng (vòng 1 phát hiện lỗi bar-chưa-đóng + 2 lỗi ở đặc tả gốc do Cowork viết sai — mục 3.2/3.3 đã sửa; vòng 2 xác nhận đúng). Đã verify: (a) logic khớp ví dụ tính tay mục 6, (b) cả 2 nhánh E4 (gần/không gần mức tròn) đã thấy chạy thật qua các lần gọi khác nhau, (c) hằng số E3 cross-check độc lập với E2 (~3,46x vs ~3,7x FOMC, cùng bậc độ lớn), (d) ràng buộc chỉ-đọc xác nhận lại (không có order_send/order_check). Script dùng đúng 4 chỉ số, không đề xuất BUY/SELL, không cần sửa gì thêm.

**Chưa làm (đúng thứ tự từng giai đoạn theo yêu cầu):** Giai đoạn 2 (phân tầng conviction → risk%), Giai đoạn 3 (quản lý lệnh/debias), Giai đoạn 4 (nhật ký forward-log).
