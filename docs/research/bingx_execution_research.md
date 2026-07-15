# Nghiên cứu thực thi qua BingX (GOLD-USDT futures) — thay Exness cho phần size/đòn bẩy

**Ngày tạo:** 2026-07-11. **Bối cảnh:** sau khi đóng hướng thi quỹ (The5ers, xem hội thoại 2026-07-11 — không lưu file riêng vì quyết định bỏ ngay sau khi nghiên cứu), Mduc đề xuất hướng khác cho constraint "SL cấu trúc thật thường rộng hơn ngân sách risk% của $200 vốn ở lot tối thiểu 0,01 Exness" (xem `phase2_conviction_risk_sizing.md` mục 1, `market_analysis_method.md` mục 3f) — **tách 2 việc**: giữ nguyên MT5/Exness/XAUUSD làm hạ tầng PHÂN TÍCH (dữ liệu 9+ năm, mọi Confirmed/Rejected còn nguyên hiệu lực), chỉ chuyển phần THỰC THI lệnh sang sàn crypto cho phép chọn size mịn hơn nhiều so với bước nhảy lot cố định của Exness.

**Đã chọn: BingX, sản phẩm GOLD-USDT perpetual futures** (không phải spot — cần đòn bẩy chọn được, chỉ futures mới có).

## 1. Vì sao granularity thật sự giải quyết đúng vấn đề gốc

Exness: lot tối thiểu 0,01 = 1oz XAUUSD ⇒ SL $30 ở size tối thiểu đã = $30 lỗ, không chia nhỏ hơn được. BingX GOLD-USDT: trang marketing ghi min order 0,001 contract ≈ $4,12 notional — **audit qua public API 2026-07-12 (`Ban_hieu_chinh_nghien_cuu_quant_vang_gui_Claude.md`) cho số mịn hơn nữa: `tradeMinQuantity=0.0005`, `quantityPrecision=4`** (API symbol thật `NCCOGOLD2USD-USDT`, KHÔNG phải `GOLD-USDT` — gọi thẳng tên hiển thị sẽ lỗi `109425`). Vẫn mịn hơn Exness ~1000 lần theo đúng số API, tốt hơn ước tính ban đầu, không phải xấu đi. Xác nhận đúng giả thuyết ban đầu: đây là vấn đề granularity (bước nhảy size quá thô), không phải thiếu vốn — granularity mịn hơn thì cùng 1 SL cấu trúc thật có thể chia đúng khớp ngân sách risk% của $200, không cần né/bỏ setup chỉ vì lot tối thiểu quá thô.

## 2. Đối tượng giao dịch — KHÔNG phải XAUUSD thật

GOLD-USDT là perpetual futures track giá vàng qua index/oracle (không phải token tự do dao động như PAXG) — mô tả chính thức "tracks live gold performance real-time". Cùng nhóm sản phẩm với XAUT(GOLD)USDT (Tether Gold). Tokenized gold nói chung (PAXG/XAUT) bám sát spot rất chặt, premium/discount thường **dưới 1%**, giữ neo qua arbitrage phát hành/chuộc lại — nhưng **basis có thể giãn ra đúng lúc biến động cao**, tức đúng lúc chẩn đoán 3b (effort-vs-result) hoạt động mạnh nhất trong hệ thống hiện tại — rủi ro tương quan, không phải ngẫu nhiên, cần lưu ý khi tín hiệu tính từ XAUUSD nhưng thực thi trên GOLD-USDT.

## 3. Giờ giao dịch — sát với vàng thật, KHÔNG phải 24/7 như phần lớn crypto

Lịch GOLD futures BingX (UTC): Thứ 2 04:30–23:59; Thứ 3-6 00:00–03:29 và 04:30–23:59; Thứ 7 00:00–03:29. Có khoảng nghỉ ngắn mỗi ngày ~03:29-04:30 UTC (rollover) và đóng cuối tuần — **gần giống lịch vàng thật hơn dự đoán ban đầu** (không phải 24/7 như BTC), tương thích tốt hơn với khung Tầng 1 hiện tại (session Asia/London/NY GMT) so với giả định trước đó.

## 4. Phí — SỬA 2026-07-12 (mục 4 bản gốc SAI, xem "Sửa lỗi 2026-07-12" cuối file)

~~Ước tính trước đó (0,02%/0,05% maker/taker chuẩn perpetual) là SAI cho riêng nhóm GOLD/TradFi — GOLD futures thuộc nhóm phí riêng "TradFi base fee" chỉ 0,003%~~ — **ĐÃ SAI, xem mục "Sửa lỗi 2026-07-12" cuối file.** Fee thật theo contract metadata (`NCCOGOLD2USD-USDT`): maker 0,02%/taker 0,05% — ĐÚNG bằng con số perpetual chuẩn tôi loại bỏ nhầm trước đó. Vẫn đang có khuyến mãi phí = 0% cho TradFi futures tới 2026-07-31 (giờ UTC+8) — cần kiểm tra lại sau ngày này.

## 5. Funding rate — SỬA 2026-07-12: đã lấy được số thật qua API, KHÔNG cần CoinGlass

~~Cơ chế: settlement mỗi 8h... Đã thử tra CoinGlass... không lấy được số liệu thật~~ — **ĐÃ SAI ở 2 điểm, xem mục "Sửa lỗi 2026-07-12" cuối file.** Settlement thật mỗi **4h** (không phải 8h), và BingX có endpoint public (`premiumIndex`, `fundingRate` history) trả số liệu thật trực tiếp — tự verify lại bằng 1 lệnh gọi API sống 2026-07-12, kết quả khớp đúng: `fundingIntervalHours=4`. Không cần phụ thuộc CoinGlass (trang JS-render không lấy được) như đã than phiền trước đó — đường vòng không cần thiết, câu trả lời nằm ngay trong API BingX.

Thống kê thật từ 1.000 kỳ funding (2025-12-20 → 2026-07-11, nguồn: `Ban_hieu_chinh_nghien_cuu_quant_vang_gui_Claude.md`, [EMPIRICAL API]): trung bình +0,004058%/kỳ, median +0,0050%, P05/P95 = -0,0100%/+0,0190%, 76,4% kỳ dương. Cộng dồn: median 10 ngày +0,257% notional, P95 +0,633%. **Khớp hướng với phát hiện độc lập của chính dự án ở mục 7c** (backtest N=9.796: funding 10 ngày ở Mức1 có thể tới 124,6% ngân sách risk) — 2 phép đo độc lập (audit ngoài dùng dữ liệu funding thật, backtest dự án dùng ước tính) hội tụ cùng kết luận: funding là chi phí THẬT đáng kể ở hold dài/risk nhỏ, không phải "không đáng lo" như nhận định ban đầu (mục 5 bản gốc) đã nói.

## 6. Demo trading — có sẵn, miễn phí, nên dùng trước khi vào vốn thật

BingX có Demo Trading cho Perpetual Futures (VST — Virtual USDT), mỗi tài khoản mới nhận 100.000 VST, mô phỏng đúng điều kiện thị trường thật (kể cả funding/margin), không ảnh hưởng tài khoản thật. Truy cập: Web → Derivatives → USD-M Perp → nút "Demo Trading" trên panel giao dịch. Đây là bước nên làm TRƯỚC khi chuyển vốn thật — xác nhận cơ chế margin/funding tính đúng như tài liệu công bố, quan sát funding rate thật vài kỳ thay vì tin số quảng cáo.

## 7b. Kiểm chứng ngược trên dữ liệu thật của dự án — `no_trade_log.csv`

Áp granularity BingX (min 0,001 contract ≈ $4 notional) vào đúng các trường hợp THẬT đã bị `no_trade_log.csv` chặn vì "SL cấu trúc hợp lệ nhưng quá rộng so với lot tối thiểu Exness" (không phải Tầng 3 mâu thuẫn — đó là lý do khác, không liên quan granularity):

| Case | SL$ thật đã ghi | Target risk | Số contract cần (BingX) | Notional | Kết luận |
|---|---|---|---|---|---|
| 2 (07-07 16:20) | $36,66 | Mức2 $4 | 0,109 | ~$452 | Khả thi — giá sau đó đi $94,49 đúng hướng, đây là lệnh THẮNG bị bỏ lỡ |
| 5 (07-08 14:21) | $29,63 | Mức3 $6 | 0,203 | ~$821 | Khả thi |
| 6 (07-08 14:41) | $38,58 | Mức3 $6 | 0,156 | ~$630 | Khả thi |
| 7 (07-08 14:46) | $49,21 | Mức3 $6 | 0,122 | ~$492 | Khả thi |
| 9 (07-08 15:58) | $31,50 | Mức3 $6 | 0,190 | ~$768 | Khả thi |
| 11 (07-08 16:34) | $21,66 | Mức2 $4 | 0,185 | ~$747 | Khả thi |

**Cả 6/6 case bị chặn vì "SL quá rộng" trong log đều lẽ ra sizing được đúng target risk% trên BingX** — số contract cần luôn xa trên mức tối thiểu 0,001, margin cần (ở leverage vừa phải 10-20x) chỉ ~$20-80, rất thoải mái so với $200. Đây là bằng chứng cụ thể nhất cho thấy granularity đúng là nút thắt thật, dùng chính dữ liệu lịch sử của dự án — không phải suy luận trừu tượng.

**Ngoại lệ đáng chú ý — case 14 (SL=$5,70, bị chặn do ĐỘ TRỄ phân tích, không phải SL rộng):** ở target risk cao hơn SL nhiều lần (vd $15/$5,70 ≈ 2,6 lần), notional cần lại RẤT LỚN (~$10.697) — cần đòn bẩy cao (≥50-100x) mới giữ margin trong tầm $200. Đây là chiều ngược lại của vấn đề: SL càng CHẶT thì cần đòn bẩy càng CAO để đạt cùng target risk$ — BingX có đòn bẩy tới 500x nên không phải trở ngại thực tế, nhưng cần nhớ granularity mịn giải quyết case "SL rộng", còn case "SL chặt + muốn risk$ lớn" lại cần đòn bẩy cao, 2 cơ chế khác nhau dù cùng nằm trên 1 sàn.

## 7c. Backtest diện rộng (N=9.796, M15 2017-2026) — `analysis/test_bingx_cost_feasibility.py`

Đã chạy + tự verify độc lập (đọc code, chạy lại trên sandbox, đối chiếu số khớp báo cáo Claude Code). Logic đúng, không look-ahead (đã kiểm chứng toán học phần tối ưu break_idx). Kết quả:

**Feasibility — xác nhận mạnh giả thuyết granularity ở quy mô lớn:** Exness chặn 13,7%-75,8% mẫu tuỳ Mức (Mức càng thấp càng bị chặn nhiều, vì SL cấu trúc M15 thường rộng hơn ngân sách nhỏ). **BingX làm feasible được 100% trong SỐ ĐÓ, ở MỌI Mức** — khớp đúng 6/6 case tay đã tìm trong `no_trade_log.csv` (mục 7b), giờ xác nhận trên N lớn.

**Chi phí — tinh tế hơn dự đoán ban đầu, cần đọc đúng ngữ cảnh:** cost_pct trên BingX **không phụ thuộc target_risk** (về toán học, target_risk triệt tiêu trong công thức — chỉ phụ thuộc price/SL_distance) — nên KHÔNG thể nói "BingX rẻ hơn" hay "đắt hơn" chung chung, phải tách theo nhóm mẫu:

- Trên TOÀN mẫu (M15 swing bất kỳ, phần lớn SL hẹp, median ~$7): BingX (fee 0%, giữ 1 ngày) có cost_pct median 16,6% — thực ra ĐẮT HƠN Exness ở Mức2/3/$15 (Exness 12,5%/9,7%/6,6%) vì SL hẹp làm % chi phí BingX tăng (cần nhiều contract hơn/target-risk nhỏ → notional lớn tương đối).
- **Trong ĐÚNG nhóm Exness-chặn (nhóm sẽ thực sự dùng BingX)** — đây mới là con số quyết định: cost_pct BingX (fee 0%, giữ 1 ngày) median chỉ **12,5%/9,4%/7,5%/4,3%** cho Mức1/2/3/$15 — hợp lý, đúng như kỳ vọng ban đầu.
- **Funding tăng tuyến tính theo số ngày giữ, đáng lo ở hold dài + risk nhỏ:** giữ 10 ngày ở Mức1 ($2), median cost_pct lên tới **124,6%** — funding ĐƠN LẺ có thể vượt cả ngân sách risk! Ở Mức3/$15 đỡ hơn nhiều (75,4%/43,2% ở 10 ngày). **Sửa lại nhận định trước đó ("funding không phải vấn đề lớn")** — đây là ước tính CẬN DƯỚI (chưa gồm premium thực tế), và rõ ràng đáng ngại với hold dài ở risk nhỏ, không nên bỏ qua như đã nói trước.

**Kết luận thực tế:** hợp lý nhất là dùng BingX cho đúng nhóm case Exness chặn (SL rộng, đa số ở Mức2/3/$15 vì Mức1 quá nhỏ để chịu chi phí), VÀ ưu tiên hold ngắn (1-3 ngày) hơn là swing dài 10 ngày — nếu ý tưởng cần giữ thật lâu, chi phí funding có thể ăn hết lợi thế granularity vừa có được.

## 7. Việc còn thiếu / cần làm tiếp trước khi dùng vốn thật (cập nhật 2026-07-12)

1. ~~Xem funding rate thật~~ — **ĐÃ XONG**, xem mục 5 (1.000 kỳ funding thật qua API + verify sống).
2. Kiểm tra phí chuẩn SAU khi hết khuyến mãi 2026-07-31 — vẫn còn mở, và thêm: đối chiếu fee metadata public (maker 0,02%/taker 0,05%) với fee ledger THẬT sau khi có tài khoản/lệnh demo — public API và trang marketing từng mâu thuẫn nhau (mục 4), chỉ fee ledger thật mới chốt được.
3. Dựng model chi phí đầy đủ — vẫn còn mở, giờ có đủ input thật (fee + funding) để làm, chỉ còn thiếu spread/slippage quan sát trực tiếp trên orderbook.
4. Chạy thử Demo Trading — vẫn còn mở.
5. Xác nhận KYC/khả năng truy cập BingX từ Việt Nam — vẫn còn mở.
6. **Mới:** khi viết code gọi API, dùng đúng API symbol `NCCOGOLD2USD-USDT`, KHÔNG hardcode tên hiển thị `GOLD-USDT` (gọi thẳng tên hiển thị trả lỗi `109425: symbol not exist` — đã tự verify lỗi này KHÔNG xảy ra khi dùng đúng tên API qua `premiumIndex` sống 2026-07-12). Lấy mapping qua endpoint contract-info, không khoá cứng.
7. **Mới, ưu tiên cao (đề xuất từ tài liệu audit 2026-07-12):** 2 candidate nghiên cứu phù hợp trực tiếp với vị trí hiện tại của dự án (KHÔNG phải tín hiệu hướng mới) — (a) *funding-aware trade gate*: tính minimum gross-R cần thiết để bù fee+spread+funding+buffer theo thời gian giữ dự kiến, dùng làm điều kiện lọc thêm ở Giai đoạn 2, không phải tín hiệu hướng; (b) *execution-transfer regime map*: phân loại mỗi thời điểm tradable/degraded/blocked dựa trên basis/spread/feed-age/depth/daily-break — lớp gate giữa nhận định MT5 và lệnh BingX. Cả 2 đều KHÔNG claim tìm ra alpha mới, chỉ đo được "tín hiệu MT5 có còn thực thi được sạch trên BingX hay không" — đúng tinh thần tách bạch domain/pattern/constraint dự án đang giữ. **Đã triển khai 2026-07-12, xem mục 8 (công thức cụ thể + prompt Claude Code).**

## Sửa lỗi 2026-07-12 — audit từ tài liệu ngoài + tự verify sống

Tài liệu `Ban_hieu_chinh_nghien_cuu_quant_vang_gui_Claude.md` (Mduc upload, xem `decision_log.md`/nhật ký chat 2026-07-12 để biết nguồn gốc) audit 1 báo cáo quant khác (chưa đọc trong dự án này) và PHÁT HIỆN nhân tiện 2 lỗi thật trong chính file này (viết 2026-07-11):

1. **Fee 0,003% SAI** — dựa trên đọc nhầm trang marketing "TradFi base fee", trong khi chính trang đó (và contract metadata qua API) đồng thời ghi maker/taker 0,02%/0,05% — 2 con số mâu thuẫn nhau ngay trong nguồn, tôi đã chọn nhầm con số thấp hơn mà không đối chiếu chéo. **Bài học kỷ luật bằng chứng:** khi 1 nguồn tự mâu thuẫn, phải nêu RÕ mâu thuẫn và gắn nhãn [chưa xác nhận], không tự chọn con số có lợi hơn cho kết luận.
2. **Funding 8h SAI** — đoán theo "chuẩn Binance" thay vì tra riêng cho GOLD-USDT/BingX. Số thật là 4h, tự verify lại bằng 1 lệnh gọi `GET https://open-api.bingx.com/openApi/swap/v2/quote/premiumIndex?symbol=NCCOGOLD2USD-USDT` (2026-07-12): `"fundingIntervalHours":4,"minFundingRate":"-0.005","maxFundingRate":"0.005"` — khớp đúng tài liệu audit, xác nhận ĐỘC LẬP (không chỉ tin tài liệu upload, tự gọi API riêng).

**Vì sao 2 lỗi này quan trọng:** cả 2 đều làm chi phí THỰC TẾ trông rẻ hơn thật (fee thấp hơn ~17 lần, funding tưởng ít vấn đề hơn) — đúng hướng lỗi nguy hiểm nhất (lạc quan giả về chi phí), không phải lỗi ngẫu nhiên vô hại. Đã sửa trực tiếp mục 4/5 ở trên, không chỉ ghi chú riêng — để ai đọc lướt cũng thấy số đúng ngay, không phải đọc tới cuối file mới biết bản đầu sai.

## 8. Thiết kế 2 candidate ưu tiên — bắt đầu triển khai (2026-07-12)

Mduc xác nhận triển khai theo đề xuất mục 7 điểm 7. Cả 2 KHÔNG phải tín hiệu hướng — chỉ đo "tín hiệu MT5 (Tầng 3) có còn thực thi sạch trên BingX hay không", đặt SAU nhận định hướng, KHÔNG thay thế nó.

### 8a. Funding-aware trade gate — công thức cụ thể

```
required_gross_R = target_net_R + fee_R + spread_slippage_R + funding_R + buffer_R
```

Tất cả tính theo đơn vị R = SL_distance của chính lệnh đó (khớp quy ước Track A/R-multiple đã dùng toàn dự án), so với gross_R lệnh thực tế đang có (TP_distance / SL_distance, đọc từ Tầng 3).

- `target_net_R`: mức R ròng tối thiểu chấp nhận được sau chi phí — mặc định 1,0R, lấy theo target đã dùng ở `phase2_conviction_risk_sizing.md`, KHÔNG tự đặt số mới.
- `fee_R = (2 × taker_fee_pct) × notional / risk_dollar`, quy đổi qua R bằng chia cho SL_distance. Dùng taker 0,05%/chiều = 0,10% round-trip (giả định lệnh market, bảo thủ hơn maker) — [PROJECT], đã verify qua contract metadata mục 4. Ghi chú riêng: đang có khuyến mãi phí 0% tới 2026-07-31, gate nên tính CẢ 2 kịch bản (có/không khuyến mãi) để không lạc quan giả khi khuyến mãi hết hạn.
- `funding_R = periods_held × funding_rate_estimate × notional / risk_dollar`. `periods_held` = hold_days × 6 (mỗi 4h 1 kỳ). `funding_rate_estimate`: 2 mode — *expected-value mode* dùng median thật +0,0050%/kỳ [EMPIRICAL API, mục 5]; *conservative mode* dùng P95 +0,0190%/kỳ cho trường hợp muốn chặn chắc tay hơn. Mặc định dùng conservative mode vì gate này ưu tiên KHÔNG lạc quan giả (bài học mục "Sửa lỗi 2026-07-12").
- `spread_slippage_R`: **CHƯA có số thật — đặt placeholder tạm 0,05R (giả định thận trọng ước lượng thô), gắn nhãn [CHƯA XÁC NHẬN], PHẢI thay bằng số đo thật ngay khi có dữ liệu sampler (mục 8c).** Không được để trống/=0 vì sẽ lặp lại đúng lỗi lạc quan giả đã sửa ở fee/funding.
- `buffer_R`: cố định 0,2R — biên an toàn cho sai số ước lượng, không cần tinh chỉnh ở bản đầu.

**Cách dùng:** ở Giai đoạn 2, sau khi đã có conviction + risk% theo quy trình hiện tại, tính thêm `required_gross_R` cho hold_days dự kiến của setup đó. Nếu `gross_R` thực tế của lệnh < `required_gross_R` → lệnh đó KHÔNG nên thực thi qua BingX ở hold_days đó (có thể vẫn hợp lệ trên Exness nếu granularity cho phép, hoặc cần rút ngắn hold_days/mở rộng target để qua gate). Đây là filter CỘNG THÊM sau Tầng 3+Giai đoạn 2, không thay thế.

### 8b. Execution-transfer regime map — tiêu chí phân loại

Phân loại mỗi thời điểm `tradable` / `degraded` / `blocked` dựa trên 5 input, lấy từ dữ liệu sampler (mục 8c):

| Input | Nguồn | Ngưỡng ban đầu (SẼ hiệu chỉnh lại bằng percentile thật sau khi có ≥3-5 ngày dữ liệu) |
|---|---|---|
| `basis_pct` = (mark-index)/index | `premiumIndex` API | tradable <P75 lịch sử mẫu; degraded P75-P95; blocked >P95 hoặc dấu đổi chiều bất thường |
| `spread_pct` = (ask-bid)/mid | `depth`/orderbook API | tradable <P75; degraded P75-P95; blocked >P95 |
| `feed_age_sec` | timestamp API vs giờ hệ thống | tradable <30s; degraded 30-120s; blocked >120s (cố định, không cần hiệu chỉnh percentile) |
| `depth_top5_qty` | orderbook API | tradable > median mẫu; degraded 25-50%ile; blocked <25%ile |
| lịch đóng cửa | tĩnh, mục 3 (giờ GOLD futures BingX) | blocked cứng trong khung nghỉ hàng ngày (~03:29-04:30 UTC) + cuối tuần, KHÔNG cần dữ liệu |

**Ngưỡng percentile (basis/spread/depth) là placeholder — chỉ đáng tin sau khi sampler (8c) chạy đủ vài ngày.** Trước đó, chỉ dùng được cột "lịch đóng cửa" (tĩnh, đã biết chắc) và `feed_age_sec` (ngưỡng tuyệt đối, không cần hiệu chỉnh).

### 8c. Thu thập dữ liệu thật — ĐÃ TRIỂN KHAI 2026-07-12

`mcp/bingx_market_sampler.py` đã chạy thật (Task Scheduler `XAUUSD-BingXGoldSampler`, mỗi 5 phút), ghi `data/bingx_gold_samples.csv` (schema: `timestamp_utc, bid, ask, mid, spread_pct, mark_price, index_price, basis_pct, depth_bid_top5_qty, depth_ask_top5_qty, feed_age_sec, source_ok`). `analysis/bingx_cost_gate.py` đã có `required_gross_R()`/`gate_check()` dùng số fee/funding THẬT (mục 4/5) — verify tay khớp đúng, đối chiếu nhất quán với `analysis/test_bingx_cost_feasibility.py`. Chi tiết đầy đủ + 1 lỗi tự sửa (hằng số funding lệch 10 lần trong chính đặc tả, Claude Code tự phát hiện qua ví dụ test tay) xem `system_architecture.md` mục 4d.

**Còn mở:** `spread_slippage_R` vẫn placeholder 0,05R [CHƯA XÁC NHẬN] — cần đợi sampler chạy đủ 3-5 ngày rồi tính percentile thật (basis/spread/depth) mới điền được số thật vào 8a và ngưỡng bảng 8b. Chưa cần làm gì thêm cho tới lúc đó — chỉ để sampler chạy nền.

## Nguồn đã dùng

**2026-07-11 (bản gốc):**
- https://bingx.com/en/perpetual/GOLD-USDT , https://bingx.com/en/gold-futures-trading — thông số hợp đồng, giờ giao dịch
- https://bingx.com/en/support/articles/360027240173-fee-schedule , tìm kiếm "BingX futures fee schedule maker taker VIP tier GOLD TradFi 2026" — phí TradFi base 0,003% (SAI, xem "Sửa lỗi 2026-07-12")
- https://bingx.com/en/support/articles/15510995361817 — Demo Trading VST
- https://www.coinglass.com/FundingRate/XAUT — cơ chế funding rate (KHÔNG lấy được số liệu thật, trang JS-render — hoá ra không cần, xem mục 5)
- Perfolio, WEEX wiki (XAUT vs PAXG 2026) — basis/premium tokenized gold thường dưới 1%, giãn lúc biến động

**2026-07-12 (sửa lỗi):**
- `Ban_hieu_chinh_nghien_cuu_quant_vang_gui_Claude.md` (Mduc upload) — audit fee/funding/contract size qua public API thật, dẫn tới sửa mục 4/5
- `GET open-api.bingx.com/openApi/swap/v2/quote/premiumIndex?symbol=NCCOGOLD2USD-USDT` — tự gọi trực tiếp 2026-07-12, verify độc lập fundingIntervalHours=4
