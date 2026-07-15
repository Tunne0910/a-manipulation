# Rule Corrections — XAUUSD MT5 EA

Nhật ký các rule/giả định từng SAI (phát hiện qua backtest, forward test, hoặc thực chiến) và cách đã sửa. Mục đích: không lặp lại sai lầm cũ, và hiểu vì sao rule hiện tại lại như vậy chứ không phải như bản đầu.

Khác với `decision_log.md`: decision log ghi lựa chọn ban đầu (trước khi biết đúng/sai); file này ghi hậu kiểm — thứ đã chứng minh là sai trong thực tế.

**Quy trình (human in the loop):** Claude chỉ được đề xuất correction ở trạng thái `Proposed` kèm bằng chứng (kết quả backtest, log lỗi...). Người dùng xác nhận trước khi áp dụng vào code chính thức.

---

## [2026-07-05] Lỗi phạm vi khi yêu cầu Claude Code kéo dữ liệu ngoài — quên kiểm tra Cowork xử lý nổi không

**Trạng thái: Proposed.** `prompt_claude_code_pull_dukascopy_ticks.md` yêu cầu kéo tick thật Dukascopy cho toàn bộ 2017-2026 — Mduc phát hiện Claude Code ước tính ~27GB, quá nặng để Cowork (sandbox không đủ RAM để load full CSV vào pandas, ~60-100GB+ cần thiết) đọc/phân tích.

**Nguyên nhân:** khi soạn prompt kéo dữ liệu ngoài, tôi chỉ hỏi "có kéo được không, phủ được bao xa" mà quên hỏi "Cowork có xử lý nổi khối lượng này không" — đúng ra mục đích thật (verify thứ tự chạm giá cho nhóm sự kiện mơ hồ) chỉ cần tick data cho TỪNG CỬA SỔ THỜI GIAN CỤ THỂ quanh sự kiện cần verify (như `realtick_reconstruction.py` đã làm cho I3/J1 — vài chục sự kiện, không phải cả lịch sử), không cần bulk pull toàn bộ 9,5 năm.

**Sửa:** đã yêu cầu Mduc báo Claude Code dừng bulk pull. Từ nay, bất kỳ yêu cầu kéo dữ liệu ngoài nào (tick data, dữ liệu lớn khác) phải tự ước tính khối lượng TRƯỚC khi gửi prompt, và mặc định thiết kế theo kiểu "kéo đúng cửa sổ cần khi có nhu cầu cụ thể" thay vì "kéo hết trước để dự phòng" — trừ khi đã xác nhận Cowork/quy trình phân tích có thể xử lý khối lượng đó (ví dụ xử lý theo chunk trên máy Claude Code rồi chỉ gửi kết quả tổng hợp về Cowork, không gửi raw file lớn).

---

## [2026-07-05] SL=2×ATR chưa từng được reframe đúng theo $200 vốn thật — rủi ro 23,1%/lệnh ở H1, ~99,8%/lệnh nếu pivot D1

**Trạng thái: Proposed.** Toàn bộ pipeline PnL của dự án (G2-PnL gốc, O1, O2, P1 ML ensemble) từ đầu đến giờ dùng cố định `SL_MULT=2.0` (2×ATR) kế thừa từ đặc tả EA gốc — CHƯA TỪNG kiểm tra con số $ này có phù hợp với $200 vốn thật (đòn bẩy 1:1000, lot tối thiểu 0,01) hay không, dù `domain-vat-chat.md` (skill market-truth) đã ghi rõ nguyên tắc "bất kỳ risk% nào tính trên backtest phải được reframe lại trên $200 thật trước khi coi là an toàn".

**Đo trực tiếp (2026-07-05, `analysis/test_group_q1_g2_narrow_sl.py`):** ATR(14) H1 gần nhất = $23,15 → SL=2×ATR = $46,30 = **23,1% vốn $200/lệnh** (cao hơn nhiều mức 1-2%/lệnh thường khuyến nghị). ATR(14) D1 gần nhất ~$99,77 → SL=2×ATR D1 = $199,54 = **99,8% vốn $200/lệnh** — gần như chắc chắn cháy tài khoản ở 1 lệnh thua đầu tiên. Biến động đã tăng rất mạnh qua thời gian (ATR D1 dao động $7-293 qua 2014-2026) nên rủi ro $ thật của cùng 1 công thức "2×ATR" thay đổi rất nhiều theo thời điểm — số liệu PnL trung bình 9,5 năm trong các báo cáo trước ĐÃ pha trộn nhiều mức rủi ro $ khác nhau qua thời gian, không phải 1 mức rủi ro cố định như tên gọi "2×ATR" ngụ ý.

**Ảnh hưởng đã đo:** thu hẹp SL xuống 0,25×/0,5×/1,0×ATR (an toàn hơn nhiều: 2,9%-11,6% vốn) vẫn cho PnL âm ở G2 (không đảo được dấu, chỉ giảm độ lớn lỗ) — tức bản thân phát hiện KHÔNG cứu được domain G2, nhưng vấn đề rủi ro sizing vẫn đứng độc lập và cần sửa cho MỌI chiến lược tương lai.

**Sửa (đề xuất, áp dụng từ nay):** bất kỳ thiết kế SL nào cho chiến lược tương lai phải kiểm tra $ risk/lệnh so với $200 vốn thật TRƯỚC khi test PnL trên toàn mẫu lịch sử — không dùng ATR-multiple cố định mà không tính lại theo vốn hiện tại. Cân nhắc dùng risk% cố định (ví dụ 2-5% vốn/lệnh) để tự động suy ra SL$ rồi so ngược với ATR, thay vì suy theo chiều ngược lại (ATR-multiple cố định rồi mặc kệ % vốn ra sao).

---

## Cách điền 1 entry

```
## [YYYY-MM-DD] Tên rule bị sửa

**Trạng thái:** Proposed | Confirmed

**Rule ban đầu:**
Mô tả rule/giả định cũ.

**Vấn đề phát hiện:**
Bằng chứng cụ thể (kết quả backtest, tình huống thực tế) cho thấy rule cũ sai hoặc gây hại.

**Rule sau khi sửa:**
Mô tả rule mới.

**Nguyên nhân gốc:**
Vì sao giả định ban đầu sai — hiểu nhầm dữ liệu, thiếu edge case, sai định nghĩa (link definitions.md nếu liên quan)...

**Liên quan:** link tới decision_log.md nếu rule này từng được quyết định ở đó
```

---

## Log

## [2026-07-04] Nhóm I — event overlap CPI/NFP × Jobless Claims trên cùng bar H1 (29/797, 3,6%) chưa được xử lý trong backtest Python gốc

**Trạng thái:** Proposed

**Rule ban đầu:** `phase6_strategy_spec_news_straddle.md` giả định các sự kiện tin "thưa, không chồng lấn" (dựa trên decluster đã làm cho Nhóm H, chưa áp dụng riêng cho Nhóm I). Các script Python (`test_news_extended_events.py`, `test_news_straddle_with_sl.py`) tải NFP/CPI/FOMC và Jobless Claims thành 2 danh sách bar độc lập, KHÔNG kiểm tra trùng bar giữa 2 danh sách.

**Vấn đề phát hiện:** Claude Code (khi code EA thật, phải xử lý runtime nên bắt buộc kiểm tra trùng bar) phát hiện 29/797 bar sự kiện (3,6%) có CẢ CPI/NFP LẪN Jobless Claims rơi cùng 1 bar H1. Trong backtest Python gốc, 29 bar này được tính là **2 lệnh riêng biệt** (1 theo cấu hình K=2/N=10, 1 theo K=1/N=1) — điều này không khớp với rule risk "chỉ 1 lệnh mở tại 1 thời điểm" (mục 4 của đặc tả), tức tổng 440 lệnh dùng trong I7 (Monte Carlo $200) có khả năng CAO hơn thực tế nếu EA chỉ được phép mở 1 lệnh/bar.

**Ước tính tác động:** Tối đa ~29 lệnh Jobless Claims (cạnh yếu hơn, ~$2,60/lệnh) bị đếm dư trong tổng PnL $2.076,83 — tương đương ~$75 (~3,6% tổng), không đủ lớn để đảo ngược permutation test p=0,00000, nhưng làm I7 hơi lạc quan hơn thực tế. **I7 vẫn giữ trạng thái Proposed (chưa Confirmed) — chưa đổi vì đã ghi rõ giới hạn này.**

**Rule sau khi sửa (đề xuất cho EA thật):** Khi 1 bar trùng cả CPI/NFP và Jobless Claims — ưu tiên cấu hình CPI/NFP (K=2,N=10), bỏ qua lệnh Claims của bar đó. Lý do: NFP/CPI/FOMC có bằng chứng biến động mạnh hơn Jobless Claims rõ rệt ở cả I2 (bội số ATR gấp ~1,3-1,5 lần) và I3/I6 (edge $ gấp ~3 lần: $8-9 vs $2,60/lệnh) — ưu tiên sự kiện có tác động lớn hơn đã biết là lựa chọn có căn cứ, không phải tùy tiện.

**Nguyên nhân gốc:** Script Python Nhóm I kế thừa cách viết từ Nhóm H (test riêng từng loại sự kiện), không tính tới việc mở rộng sang nhiều loại sự kiện cùng lúc (I6) sẽ tạo khả năng trùng bar — thiếu bước decluster CHÉO giữa các loại sự kiện, dù đã có decluster NỘI BỘ từng loại (Nhóm H).

**Liên quan:** decision_log.md (I7 — mô phỏng $200), hypotheses_to_test.md (I6, I7), phase6_strategy_spec_news_straddle.md (mục 2 — cần bổ sung rule xử lý overlap)

---

## [2026-07-04] Công thức ATR — script Python Nhóm I dùng SMA(True Range), MQL5 `iATR` dùng Wilder smoothing chuẩn — 2 công thức khác nhau, chưa từng đồng bộ

**Trạng thái:** Proposed

**Rule ban đầu (ngầm định, không ai để ý):** Toàn bộ script Python Nhóm I (`compute_atr()` trong `test_news_*.py`, `crosscheck_news_straddle_entries.py`) tính ATR bằng `rolling(period).mean()` của True Range — tức trung bình cộng đơn giản (SMA). MQL5 `iATR()` built-in dùng Wilder smoothing (RMA, `ATR_t = (ATR_{t-1}*(n-1) + TR_t)/n`) — đây là công thức ATR "chuẩn" theo định nghĩa gốc của Welles Wilder, khác SMA.

**Vấn đề phát hiện:** Khi verify báo cáo backtest EA thật (xem decision_log.md [2026-07-04] "Cowork verify độc lập báo cáo backtest EA"), đo trực tiếp trên 766 bar sự kiện thật (2017-2026): **ATR Wilder trung bình CAO HƠN ATR SMA ~10,5%** (không đồng đều — std 10,9%, có bar lệch tới +64%/-37%). Vì SL = 2×ATR, điều này khiến SL thật trong MQL5 rộng hơn ~10% so với Python giả định — ảnh hưởng tới toàn bộ Nhóm I (I3/I5/I6/I7/I8) dùng SL=2×ATR nhưng KHÔNG dùng công thức ATR khớp với broker/EA thật sẽ dùng.

**Đã xác nhận KHÔNG phải nguyên nhân chính** của chênh lệch p=0,00000 vs p=0,174 (SL rộng hơn phải làm giảm dính SL, PnL nên tốt hơn không phải xấu đi) — nhưng vẫn là 1 sai lệch phương pháp thật, độc lập với câu hỏi đó, cần sửa cho nhất quán.

**Rule sau khi sửa (đề xuất):** Nếu tiếp tục dùng Python để mô phỏng/backtest bất kỳ chiến lược nào có SL dựa trên ATR sau này, đổi `compute_atr()` sang đúng công thức Wilder smoothing (khớp `iATR` MT5) thay vì rolling mean — để số liệu backtest Python phản ánh đúng những gì EA thật sẽ làm.

**Nguyên nhân gốc:** Viết `compute_atr()` lần đầu (Nhóm C/E, dùng cho volatility clustering) theo cách đơn giản nhất (rolling mean), không có SL nào phụ thuộc vào nó nên không ai để ý sai khác với chuẩn Wilder. Khi Nhóm I bắt đầu dùng ATR làm cơ sở đặt SL thật (I5 trở đi), không ai quay lại kiểm tra công thức có khớp MT5 không.

**Liên quan:** decision_log.md (Nhóm I, verify EA 2026-07-04), analysis/test_news_straddle_with_sl.py, analysis/test_news_extended_events.py

---

## [2026-07-04] Nhóm I — phương pháp bar-level "hủy khi cả 2 mức cùng chạm 1 bar" vô tình tạo survivorship bias, thổi phồng edge ~5-6 lần

**Trạng thái:** Confirmed (verify độc lập 2 lớp — Model=0 toàn bộ 9,5 năm VÀ tick thật 6 tháng, cả 2 đều xác nhận cùng chiều)

**Rule ban đầu:** `straddle_with_sl()` (toàn bộ script Python Nhóm I) khi gặp 1 bar mà CẢ high lẫn low đều vượt qua mức tham chiếu (cả buy-stop lẫn sell-stop cùng bị chạm trong 1 bar) — trả về `None` (hủy, không tính là lệnh), với lý do "không rõ hướng, tránh nhiễu".

**Vấn đề phát hiện:** Đây không phải nhiễu ngẫu nhiên — nhóm sự kiện này (326/768, ~42% tổng số sự kiện) có đặc điểm THẬT là "đảo chiều nhanh" (biến động đủ mạnh để chạm CẢ 2 mức trong cùng 1 giờ). EA thật (bracket order, biết đúng thứ tự giá chạm) vẫn vào lệnh cho phần lớn nhóm này (300/326) — và nhóm đó LỖ NẶNG, nhất quán: -$4,49/lệnh trên Model=0 (toàn bộ 9,5 năm, n=300) VÀ -$17,57/lệnh trên tick thật (6 tháng, n=12). Trong khi đó nhóm Python "filled" (không bị hủy) có PnL gần đúng với báo cáo gốc — nghĩa là **con số edge $8-9/lệnh (I3) mà Nhóm I dựa vào chỉ đại diện cho ~57% sự kiện THẬT SỰ XẢY RA (nhóm "1 chiều rõ ràng"), bỏ sót hoàn toàn 1 nhóm lớn tồn tại thật và LỖ THẬT.**

**Rule sau khi sửa:** Khi mô phỏng bất kỳ chiến lược bracket-order/2-phía nào (không chỉ Nhóm I) mà bar-level có trường hợp "cả 2 mức cùng chạm 1 bar" — KHÔNG được hủy/bỏ qua như thể "không xảy ra". Phải hoặc (a) mô phỏng đúng thứ tự chạm giá thật (cần tick data hoặc backtest engine thật, không tự suy đoán), hoặc (b) nếu chỉ có OHLC, coi đây là 1 NHÓM RIÊNG cần báo cáo tách bạch (không gộp chung "không tính" vào tổng edge), vì bản thân việc bị loại đã là 1 dạng selection bias có hệ thống.

**Nguyên nhân gốc:** Thiết kế ban đầu coi "cả 2 mức cùng chạm" là trường hợp hiếm/nhiễu ngẫu nhiên (đúng tinh thần xử lý tương tự ở Nhóm G/H trước đó — thường những trường hợp mơ hồ là ít gặp và an toàn khi bỏ qua). Nhưng ở Nhóm I, tần suất trường hợp này CAO (42%, không hiếm) và có PHÂN BỐ PnL LỆCH HẲN về phía âm — không phải nhiễu trung tính, nên việc loại bỏ tạo ra sai lệch có hướng (thổi phồng edge), không phải chỉ giảm cỡ mẫu vô hại.

**Liên quan:** decision_log.md [2026-07-04] "TÌM RA NGUYÊN NHÂN CHÍNH", hypotheses_to_test.md (I3/I5/I6/I7/I8 đã gắn cảnh báo), phase6_news_straddle_matched_vs_extra_report.md

---

## [2026-07-01] A2 — "Market maker giãn spread khi ít đối tác (phiên Á)" — hướng ngược với dữ liệu thật

**Trạng thái:** Proposed (chưa Confirmed — độ tin cậy field `spread` của MT5 chưa chắc chắn)

**Rule ban đầu:**
Hypothesis A2 (`hypotheses_to_test.md`): spread trung bình phiên Á rộng hơn phiên London/NY overlap, do market maker giãn spread khi ít đối tác chia sẻ rủi ro (adverse selection).

**Vấn đề phát hiện:**
Test trên H1 XAUUSDm thật (MT5, broker Exness-MT5Trial7, 2014–2026, n=27442 bar): spread trung bình overlap = 212.32 điểm, Asia = 202.92 điểm — **overlap cao hơn Asia**, ngược hướng giả thuyết gốc, có ý nghĩa thống kê (Welch t=-7.64, p=2.2e-14; Mann-Whitney bác bỏ chiều "Asia>overlap" p=0.998).

**Rule sau khi sửa (đề xuất, chưa chốt):**
Spread có thể không được quyết định chủ yếu bởi số lượng đối tác (participant count) mà bởi mức biến động kỳ vọng — dealer giãn spread khi biến động cao hơn để bù rủi ro tồn kho (inventory risk), và overlap vốn biến động cao hơn ~1.6x (theo A1) nên spread rộng hơn dù thanh khoản/số đối tác nhiều hơn. Đây là cơ chế thay thế hợp lý (volatility-driven spread thay vì participant-count-driven spread), chưa được xác nhận độc lập bằng dữ liệu đáng tin cậy hơn.

**Nguyên nhân gốc:**
Chưa chắc chắn giữa 2 khả năng: (1) cơ chế thật là spread theo biến động chứ không theo số đối tác — sai ở chỗ giả định ban đầu chỉ tính đến 1 trong 2 yếu tố ảnh hưởng spread; (2) field `spread` lịch sử của MT5 không đáng tin cho phân tích xa trong quá khứ — corroborate qua nguồn bên ngoài: theo tài liệu về MT5 backtesting, "khi dữ liệu spread lịch sử không có sẵn, MT5 dùng giá trị fallback/spread gần nhất được ghi lại", tức một phần dữ liệu spread lịch sử có thể là backfill/synthetic, không phải spread thực tế tại thời điểm đó — khớp với nghi ngờ ban đầu của Claude Code (chỉ 148–154 giá trị unique trên hàng chục nghìn bar).

**Liên quan:** hypotheses_to_test.md (A2, A2b), decision_log.md

---

## [2026-07-01] A3 (bổ sung) — Anomaly giờ 00:00 GMT có khả năng là hiện tượng rollover/swap đã biết, không phải lỗi feed

**Trạng thái:** SUPERSEDED bởi entry bên dưới ("H1 data trước 2017 thực chất là D1") — xem entry đó trước khi dùng bất kỳ kết luận nào ở đây.

**Rule ban đầu:**
Không có rule cũ — đây là quan sát ngoài dự kiến khi test A3 (không phải HARKing vào A3 gốc): ~32% đỉnh/đáy ngày rơi vào bar 00:00–01:00 GMT (kỳ vọng đều ~4.2%), xuất hiện tương đối đều ở mọi ngày trong tuần (đã loại trừ giả thuyết gap cuối tuần).

**Vấn đề phát hiện:**
Web search (nguồn: BlackBull Markets và các nguồn về rollover forex) cho thấy đây khớp với một cơ chế thị trường đã biết: **swap/rollover hàng ngày được tính vào khoảng 23:55–00:05 giờ server**, giai đoạn này spread giãn rộng và thanh khoản giảm do ngân hàng/nhà cung cấp thanh khoản thực hiện rollover — dẫn tới khả năng trượt giá, lệnh không khớp được bình thường, giá biến động bất thường ("spike") trong đúng khung giờ này. Server time của broker đã xác nhận ≈ UTC, khớp chính xác với vị trí anomaly quan sát được (bar 00:00 GMT).

**Rule sau khi sửa (đề xuất, chưa chốt):**
Coi đây là hiện tượng rollover-liquidity-gap thật, không phải lỗi feed riêng của Exness demo — nhưng CHƯA kết luận chắc chắn, cần kiểm định thêm: (1) kiểm tra xem các bar 00:00 GMT có đặc trưng "spike rồi revert" (giá vọt lên/xuống rồi quay lại vùng trước đó) hay là di chuyển có hướng thật — rollover-artifact thường có dạng spike-and-revert; (2) nếu xác nhận là spike-and-revert, đây có thể là một pattern có thể khai thác được (hoặc cần tránh entry trong khung giờ này vì rủi ro trượt giá), chứ không chỉ là nhiễu bỏ qua.

**Nguyên nhân gốc:**
Rollover hàng ngày là cơ chế chuẩn của mọi broker MT5 (tính swap qua đêm), tạo giai đoạn thanh khoản mỏng ngắn ngay tại ranh giới ngày — đây là quy luật vận hành thị trường/broker thật, không phải giả định sai của Claude Code khi phát hiện. **[CẬP NHẬT: xem entry dưới — nguyên nhân chính có khả năng đơn giản hơn nhiều, là lỗi độ phân giải dữ liệu, không cần viện tới cơ chế rollover.]**

**Liên quan:** hypotheses_to_test.md (A3), roadmap.md (Phase 1 checkpoint)

---

## [2026-07-01] Nhóm A/C — file H1 trước 2017-01-03 thực chất là dữ liệu D1 (1 bar/ngày), không phải H1 thật — làm nhiễu toàn bộ kết quả

**Trạng thái:** Confirmed (phát hiện qua kiểm tra trực tiếp file CSV thô, không phải qua script/log — do Cowork tự verify sau khi user hỏi "đọc đúng file data chưa đấy")

**Rule ban đầu:**
`fetch_data.py` kéo H1 XAUUSDm với `copy_rates_from_pos(..., mt5.TIMEFRAME_H1, 0, 60000)`, giả định toàn bộ 56012 bar trả về là dữ liệu theo giờ thật trên suốt khoảng 2014-01-14 → 2026-07-01. Toàn bộ kết quả A1/A2/A3 (và gián tiếp cả cách nhìn nhận C1-C3 vì cùng nguồn) đều dựa trên giả định này.

**Vấn đề phát hiện:**
Kiểm tra trực tiếp `data/xauusd_h1.csv`: từ 2014-01-14 đến 2016-12-30 (~924 ngày, ~24% tổng số ngày trong bộ dữ liệu), mỗi ngày CHỈ có đúng 1 bar, luôn ghi giờ 00:00:00 GMT — tức đây thực chất là dữ liệu D1 (hoặc thấp hơn) bị trả về/gắn nhãn như H1, không phải dữ liệu theo giờ thật. Từ 2017-01-03 trở đi mới có ~19-24 bar/ngày (H1 thật; phần thiếu 22h-23h thứ Sáu và 0h-7h Chủ Nhật là nghỉ cuối tuần bình thường, không phải lỗi).

**Hệ quả cụ thể tới từng kết quả:**
- **A3 (spike giờ 00:00 chiếm ~32%):** Nguyên nhân chính rất có thể là artifact này, KHÔNG phải cơ chế rollover đã đề xuất trước đó — với 924 ngày chỉ có 1 bar tại giờ 0, bar đó tất yếu chứa cả đỉnh và đáy ngày, tự động được tính là "giờ 0". Riêng điều này đã giải thích ~24 điểm % trong tổng 32% quan sát được.
- **A1 (overlap range > Asia range):** Nhóm Asia (giờ 0-6) bị nhiễu bởi 924 bar "giờ 0" thực chất là range của CẢ NGÀY, làm phồng range trung bình nhóm Asia một cách giả tạo — nhiễu này đi NGƯỢC hướng kết luận "overlap > Asia" (lẽ ra phải làm Asia trông biến động cao hơn), nên kết luận A1 có thể vẫn đúng, có thể còn mạnh hơn trên dữ liệu sạch — nhưng chưa thể khẳng định, cần chạy lại.
- **A2 (spread ngược hướng):** Cùng cơ chế nhiễu như A1 — cần chạy lại trên dữ liệu sạch trước khi kết luận.
- **C1-C3 (volatility clustering, dùng D1 riêng, không dùng file H1):** Ít bị ảnh hưởng trực tiếp vì dùng `xauusd_d1.csv` (file D1 riêng, không phải suy ra từ H1) — nhưng nên xác nhận `xauusd_d1.csv` không có vấn đề tương tự (ví dụ thiếu bar/gộp bar ở giai đoạn nào đó) trước khi coi là sạch hoàn toàn.

**Rule sau khi sửa (đề xuất cho Claude Code):**
Chạy lại toàn bộ kiểm định nhóm A (A1, A2, A2b, A3) chỉ trên dữ liệu từ 2017-01-03 trở đi (hoặc lọc bỏ mọi ngày có < 20 bar/ngày trong `xauusd_h1.csv` trước khi phân tích), đồng thời xác minh nhanh `xauusd_d1.csv` không có giai đoạn thiếu/gộp bar tương tự trước khi tiếp tục tin C1-C3.

**Nguyên nhân gốc:**
Rất có thể do độ sâu lịch sử H1 thật của symbol XAUUSDm trên server demo Exness-MT5Trial7 không đủ xa (chỉ tới đầu 2017), và MT5/broker trả về dữ liệu độ phân giải thấp hơn (D1) cho giai đoạn xa hơn khi client xin nhiều bar hơn mức có sẵn, nhưng vẫn gắn nhãn cột/format như H1 — cần lưu ý hiện tượng này cho mọi lần kéo dữ liệu MT5 sau này (áp dụng luôn cho DXY/dữ liệu khác nếu kéo qua MT5).

**Liên quan:** hypotheses_to_test.md (A1, A2, A3), decision_log.md, roadmap.md (Phase 1 checkpoint — CHƯA được duyệt cho tới khi chạy lại trên dữ liệu sạch)

---

## [2026-07-01] Nhóm A — kết quả sau khi tự verify và chạy lại trên dữ liệu H1 đã lọc (2017-02-27+)

**Trạng thái:** Proposed (chờ Cowork hoặc user duyệt trước khi coi là Confirmed)

**Rule ban đầu:**
Entry ngay phía trên ("file H1 trước 2017-01-03 thực chất là D1") ước tính mốc chuyển tiếp là 2017-01-03 và đề xuất chạy lại A1/A2/A2b/A3 trên dữ liệu lọc, nhưng chưa tự verify độc lập và chưa chạy lại.

**Vấn đề phát hiện (bước tự verify, đọc trực tiếp CSV chứ không chỉ tin log cũ):**
1. **Mốc chuyển tiếp thực tế là 2017-02-27, không phải 2017-01-03.** Kiểm tra bar/ngày từng ngày từ 2017-01-01 đến 2017-03-10 cho thấy mọi ngày trong tuần (Thứ Ba-Thứ Sáu) vẫn chỉ có 1 bar/ngày cho tới hết 2017-02-26; từ 2017-02-27 mới nhảy lên 18-24 bar/ngày và duy trì ổn định. Ước tính ban đầu sai lệch ~8 tuần.
2. **971 bar bị ảnh hưởng** (không phải 924 như ước tính ban đầu), toàn bộ đều ở giờ 00:00:00 GMT (xác nhận 100%, không có ngoại lệ).
3. **Sau mốc 2017-02-27, các ngày còn "ít bar" đều là ngày lễ/Chủ Nhật thật** (đã kiểm tra: 10 ngày trong tuần có ≤3 bar sau mốc này đều trùng Good Friday, Giáng Sinh, hoặc Tết Dương lịch — không còn dữ liệu hỏng sót lại).
4. **`xauusd_d1.csv` đã kiểm tra riêng — KHÔNG có vấn đề tương tự:** không trùng lặp ngày, chỉ có 5 khoảng gap >3 ngày (đều trùng kỳ nghỉ Giáng Sinh/Năm Mới đã biết), chỉ 1 bar hoàn toàn phẳng (O=H=L=C, đúng ngày Good Friday 2018-03-30 — hợp lý vì gần như không có giao dịch), giá đóng cửa liên tục mượt mà qua mốc 2017-02-27 (không có bước nhảy bất thường). **Kết luận: C1-C3 không cần chạy lại.**

**Cách lọc đã chọn:** lọc theo NGÀY (`time >= 2017-02-27`), không dùng ngưỡng "<20 bar/ngày". Lý do: ngưỡng bar/ngày sẽ vô tình loại luôn các ngày Chủ Nhật/ngày lễ thật trong giai đoạn dữ liệu sạch — nhưng các bar còn lại trong những ngày đó vẫn là H1 thật (chỉ ít giờ hơn vì thị trường đóng cửa thật), không cần và không nên loại bỏ.

**Kết quả chạy lại (script `analysis/test_group_a_filtered.py`, kết quả thô `analysis/results_group_a_filtered.txt`, H1 lọc còn 55041 bar):**
- **A1 (overlap range > Asia range):** GIỮ NGUYÊN kết luận, còn MẠNH HƠN — tỷ lệ overlap/Asia tăng từ 1.615x lên 1.762x (Asia range giảm từ 5.855 xuống 5.368 sau khi bỏ nhiễu, đúng như dự đoán ở entry trước — nhiễu đi ngược hướng kết luận nên loại nhiễu làm kết luận mạnh hơn).
- **A2 (spread):** **ĐẢO CHIỀU KẾT LUẬN.** Lần 1 (dữ liệu nhiễu): overlap spread (212.32) > Asia (202.92) — ngược hướng giả thuyết gốc. Lần 2 (dữ liệu sạch): Asia (214.62) > overlap (212.32) — ĐÚNG hướng giả thuyết gốc, Mann-Whitney p=1.05e-6 (có ý nghĩa), nhưng Welch t-test p=0.054 (borderline, không đạt 0.05 trên kiểm định trung bình). Caveat về độ tin cậy field `spread` của MT5 demo (đã nêu ở entry A2 phía trên) vẫn còn hiệu lực — chưa nên coi là kết luận chắc chắn dù đã đúng hướng.
- **A2b (tick_volume):** GIỮ NGUYÊN kết luận, còn MẠNH HƠN — Asia volume giảm mạnh từ 8451.5 xuống 4960.2 sau khi bỏ nhiễu (924 bar giả gộp volume cả ngày vào 1 giờ).
- **A3 (đỉnh/đáy ngày tập trung ở overlap):** GIỮ NGUYÊN HƯỚNG, MẠNH HƠN NHIỀU — tỷ lệ overlap tăng từ 18.17%/18.82% lên 24.33%/25.20% (kỳ vọng đều 16.67%). Anomaly giờ 00:00 GMT giảm mạnh từ ~32% xuống 8.94%/10.02% — phần lớn do nhiễu dữ liệu như dự đoán — nhưng KHÔNG về 0, vẫn cao gấp ~2x kỳ vọng ngẫu nhiên (4.17%), và giờ 23:00 GMT nổi lên là giờ cao nhất (420 đỉnh, 348 đáy). Tức còn một hiệu ứng dư ở vùng ranh giới ngày 23:00-01:00 GMT chưa giải thích được, nhưng quy mô nhỏ hơn nhiều so với con số 32% ban đầu.

**Nguyên nhân gốc:**
Sai lệch ước tính mốc chuyển tiếp (2017-01-03 vs thực tế 2017-02-27) đến từ việc đoán dựa trên khoảng cách lịch (đầu năm) thay vì kiểm tra trực tiếp bar/ngày qua từng ngày — bài học: khi xác định ranh giới lỗi dữ liệu, phải kiểm tra tuần tự từng điểm quanh ranh giới nghi ngờ, không suy đoán theo mốc "tròn" (đầu năm, đầu quý).

**Liên quan:** hypotheses_to_test.md (A1, A2, A2b, A3 — đã cập nhật "kết quả lần 2"), entry phía trên (mốc 2017-01-03 đã được sửa thành 2017-02-27), roadmap.md (Phase 1 checkpoint vẫn CHƯA được duyệt — chờ user/Cowork review toàn bộ kết quả lần 2, đặc biệt A2 vì đổi chiều kết luận)

---

## [2026-07-01] Cowork tự verify độc lập kết quả lần 2 — xác nhận đúng, thêm 1 quan sát mới (giờ 23h/0h cùng nổi bật)

**Trạng thái:** Confirmed (verify độc lập bằng cách tự đọc CSV + tự chạy lại phép tính, không chỉ tin file kết quả)

**Rule ban đầu:** Entry "kết quả sau khi tự verify và chạy lại" (phía trên) do Claude Code tự báo cáo, chưa được Cowork verify độc lập.

**Vấn đề phát hiện / xác nhận:**
1. Tự kiểm tra lại mốc chuyển tiếp bằng script riêng: xác nhận chính xác 2016-02-24 (Thứ Sáu) vẫn 1 bar/ngày, 2017-02-27 (Thứ Hai) nhảy lên 18 bar, ổn định 23-24 bar/ngày từ 2017-02-28 — khớp 100% với báo cáo của Claude Code.
2. Tự chạy `verify_d1_quality.py`: xác nhận 0 ngày trùng lặp, 5 gap >3 ngày đều khớp kỳ nghỉ đã biết (Giáng Sinh 2016/2017, Năm Mới 2017, tuần Good Friday 2019), 1 bar phẳng đúng ngày Good Friday 2018-03-30, giá đóng cửa liên tục mượt qua mốc 2017-02-27 (1236→1234→1236→1249→1256→1255→1252→1247...) — không có bước nhảy bất thường. Xác nhận D1 sạch như Claude Code báo cáo.
3. Đối chiếu số liệu trong `results_group_a_filtered.txt` với nội dung ghi trong `hypotheses_to_test.md` — khớp chính xác từng con số (A1: 9.4568 vs 5.3676, tỷ lệ 1.762x; A2: Asia 214.62 > overlap 212.32, Welch p=0.0538, Mann-Whitney p=1.047e-6; A3: 24.33%/25.20%, giờ 0 GMT 8.94%/10.02%).

**Quan sát mới (chưa có trong báo cáo gốc của Claude Code):** Trong top 8 giờ nhiều đỉnh/đáy nhất (data đã lọc), **giờ 23:00 GMT còn nổi bật hơn cả giờ 00:00** (420 đỉnh, 348 đáy so với 256 đỉnh, 287 đáy của giờ 0). Hai giờ này liền kề nhau qua ranh giới ngày (23h của "ngày N" và 0h của "ngày N+1" là 2 giờ liên tiếp trong thực tế thị trường, chỉ bị tách bởi cách gom nhóm theo ngày lịch UTC). Việc CẢ HAI giờ liền kề ranh giới ngày cùng nổi bật, thay vì chỉ một giờ đơn lẻ, thực ra **làm sống lại một phần giả thuyết rollover** đã bị đánh dấu SUPERSEDED trước đó — vì một artifact dữ liệu thuần túy khó có lý do để làm nổi bật đối xứng cả 2 giờ quanh nửa đêm, trong khi cơ chế rollover/thanh khoản mỏng thực tế (~23:55-00:05 giờ server) tự nhiên trải dài vào cả bar 23h lẫn bar 0h.

**Rule sau khi sửa:**
- **Confirmed (2026-07-01, user đã duyệt):** A1, A2b, A3 (câu hỏi gốc — đỉnh/đáy tập trung vào overlap 12-16h), C1, C2, C3 — đủ căn cứ coi là nền tảng cho phase sau (Phase 2+ trong roadmap.md).
- **A2 (spread): giữ Proposed, KHÔNG Confirmed** — bằng chứng chỉ ở mức yếu/borderline (Welch p=0.054 không đạt ngưỡng), cộng thêm caveat độ tin cậy field `spread` chưa giải quyết.
- **A4 (candidate, chưa chính thức):** đã thêm vào `hypotheses_to_test.md`: "biến động/xác suất cực trị tăng bất thường trong khung 23:00-01:00 GMT, khả năng liên quan cơ chế rollover thanh khoản mỏng" — cần test out-of-sample (dữ liệu/broker khác) trước khi coi là hypothesis chính thức.

**Liên quan:** hypotheses_to_test.md, roadmap.md (Phase 1 checkpoint — đề xuất duyệt A1/A2b/A3-gốc/C1-C3, giữ A2 và A4-candidate mở)

---

## [2026-07-02] Nhóm B — lỗi merge làm bóp toàn bộ mẫu về khung thời gian ngắn nhất (tự phát hiện và sửa TRƯỚC khi ghi kết quả vào hypotheses_to_test.md)

**Trạng thái:** Proposed (tự phát hiện qua kiểm tra logic script trước khi tin số liệu, chưa cần user duyệt vì đã sửa trước khi công bố bất kỳ kết luận nào)

**Rule ban đầu:**
Bản đầu tiên của `analysis/test_group_b.py` merge (inner join) cả 5 chuỗi (gold, DXY thật DXYm, DXY proxy DTWEXBGS, DFII10, VIXCLS) vào MỘT dataframe chung duy nhất trước khi chạy bất kỳ phép test nào.

**Vấn đề phát hiện:**
DXYm (DXY thật, qua MT5) chỉ có lịch sử từ 2021-05-19 (broker mới list symbol này gần đây). Vì merge chung 1 lần duy nhất, TOÀN BỘ dataframe — kể cả phần dùng DTWEXBGS (proxy có lịch sử từ 2006, đủ bao phủ toàn bộ 2014-2026 của gold) — bị bóp về khung 2021-2026, mất ~7 năm dữ liệu (2014-2021) mà lẽ ra proxy dài hạn có thể tận dụng được. Hệ quả cụ thể: B1/B2/B3 mất hẳn các giai đoạn regime quan trọng (2014-2016 đi ngang, 2018-2019, COVID 2020) mà không có lý do kỹ thuật bắt buộc; B4 (theo quý) bị bóp từ ~48 quý (2014-2026) xuống còn 19 quý vì vô tình kế thừa giới hạn 2021+ dù bản thân B4 không cần DXY/VIX gì cả — chỉ cần gold + WGC + DFII10.

**Rule sau khi sửa:**
Xây riêng từng merged dataframe theo đúng nhu cầu của từng phép test, không dùng 1 merge chung cho tất cả: B1/B2/B3 chạy 2 lần (1 lần với DXY thật, phạm vi 2021+; 1 lần với DXY proxy, phạm vi 2014+) và báo cáo rõ ràng cả hai; B4/D1 merge riêng gold+WGC+DFII10 (không đụng tới DXY_real/VIX) để giữ được toàn bộ phạm vi 2014-2026 (48 quý).

**Nguyên nhân gốc:**
Thói quen "merge hết 1 lần cho gọn" khi viết script phân tích nhiều-nguồn — không tính đến việc các nguồn có độ dài lịch sử rất khác nhau (DXYm 2021+ vs DTWEXBGS 2006+ vs gold 2014+). Bài học lặp lại từ bài học nhóm A ("luôn kiểm tra raw data/logic trước khi tin số liệu") nhưng lần này là lỗi merge/scope trong chính code phân tích, không phải lỗi nguồn dữ liệu thô — cần thêm bước tự hỏi "câu hỏi này thực sự cần những cột nào" trước khi merge, không merge dư thừa.

**Liên quan:** hypotheses_to_test.md (nhóm B, D1), analysis/test_group_b.py

---

## [2026-07-02] FRED qua Python `requests` bị ConnectionResetError liên tục — chuyển sang `curl.exe`

**Trạng thái:** Proposed

**Rule ban đầu:**
`decision_log.md` (entry "Nhóm B/D... chuyển sang Claude Code") giả định Claude Code có thể tải bulk CSV từ FRED bằng Python `requests`/`pandas` bình thường, không bị giới hạn như `web_fetch` của Cowork.

**Vấn đề phát hiện:**
`requests.get()` tới `fred.stlouisfed.org/graph/fredgraph.csv` thành công lần đầu tiên (test thăm dò), nhưng sau đó liên tục thất bại với `ConnectionResetError` / `ReadTimeoutError` ở các lần gọi tiếp theo, kể cả sau khi thêm retry + backoff (3 lần, giãn cách 8-24s) — không phải lỗi mạng đơn thuần vì `curl.exe` (có sẵn trên Windows 10+) gọi cùng URL ngay sau đó thành công ổn định 100%. Nghi ngờ nguyên nhân: TLS fingerprint hoặc connection-reuse behavior của phiên bản `urllib3`/`requests` cài trên máy này (`urllib3==2.5.0` có cảnh báo `RequestsDependencyWarning` khi import) bị phía server hoặc thiết bị mạng trung gian chặn sau vài request đầu.

**Rule sau khi sửa:**
Dùng `curl.exe` qua `subprocess` thay cho `requests.get()` khi tải dữ liệu từ FRED (và có thể cả nguồn khác nếu gặp lỗi tương tự) — xem `analysis/fetch_macro_data.py` hàm `curl_get()`. `requests` vẫn dùng được cho các nguồn khác đã test ổn định (ví dụ `fsapi.gold.org` — WGC — chạy qua `curl_get` luôn cho nhất quán, chưa xác nhận `requests` thường có lỗi tương tự với nguồn này hay không vì đã đổi trước khi kiểm tra kỹ).

**Nguyên nhân gốc:**
Chưa xác định chắc chắn (môi trường mạng cụ thể của máy này, hoặc phiên bản urllib3 không tương thích tốt với cấu hình TLS của fred.stlouisfed.org) — ghi nhận như một workaround đã xác minh hoạt động, không phải giải thích đầy đủ nguyên nhân gốc.

**Liên quan:** decision_log.md (entry Nhóm B/D), analysis/fetch_macro_data.py

---

## [2026-07-02] Cowork tự verify độc lập kết quả nhóm B/D1 — xác nhận đúng, thêm 1 kiểm chứng chéo dữ liệu WGC

**Trạng thái:** Confirmed (verify độc lập: đọc raw CSV, tự tính lại tổng theo năm, đối chiếu từng con số trong hypotheses_to_test.md với results_group_b.txt/results_group_d1.txt, đọc lại toàn bộ script test_group_b.py/test_group_d1.py/fetch_macro_data.py)

**Rule ban đầu:** Kết quả nhóm B/D1 do Claude Code tự báo cáo, chưa được Cowork verify độc lập.

**Vấn đề phát hiện / xác nhận:**
1. Toàn bộ số liệu trong `hypotheses_to_test.md` (B1, B2, B3, B4, D1) khớp chính xác 100% với `results_group_b.txt` và `results_group_d1.txt` — không có sai lệch nào khi đối chiếu từng con số.
2. Tự đọc lại `test_group_b.py`/`test_group_d1.py`: phương pháp đúng — Fisher z-test cho ĐỘ DỊCH CHUYỂN tương quan ở B2 (không phải chỉ test từng hệ số khác 0, đúng câu hỏi B2 đặt ra), DFII10 dùng first-difference (đúng vì đây là mức lợi suất chứ không phải return), B4 tách merge riêng (gold+WGC+DFII10) để không bị bóp phạm vi bởi DXY_real 2021+, D1 nêu đúng caveat "tương quan đồng thời, không suy được nhân quả".
3. **Kiểm chứng chéo độc lập dữ liệu WGC** (việc Claude Code chưa làm): tự tính tổng `Central banks` theo năm từ `data/wgc_demand_quarterly.csv` — ra 2022: 1080t, 2023: 1051t, 2024: 1092t, 2025: 850t. Khớp rất sát với số liệu tôi đã tự nghiên cứu độc lập qua web search ở bước Phase 2 trước đó (research_findings_phase1_2.md): "2022-2024 tăng hơn gấp đôi, vượt 1000 tấn/năm", "2025 đạt 863.3 tấn, giảm 21% so với 2024". Đây là bằng chứng mạnh cho thấy nguồn `fsapi.gold.org` mà Claude Code tự tìm ra là dữ liệu WGC thật, không phải bịa hay endpoint sai.

**Đánh giá của Cowork về từng hypothesis (đề xuất, chờ user xác nhận cuối):**
- **B1: đề xuất Confirm** — bằng chứng nhất quán trên cả 2 proxy DXY, nhiều năm/regime, đúng hướng "tương quan không ổn định, có lúc đổi dấu".
- **B2: đề xuất giữ Proposed, KHÔNG Confirm** — không tổ hợp nào đạt p<0.05 ở đúng phép test (Fisher z cho độ dịch chuyển); hướng đúng nhưng chưa đủ mạnh.
- **B3: đề xuất Reject hypothesis gốc (không phải chỉ "chưa đủ bằng chứng")** — cả 2 proxy đều cho DXY mạnh hơn hoặc bằng real yield, ngược hẳn phát biểu gốc "kênh chi phí cơ hội là kênh sạch nhất". Đây là kết quả phủ định có giá trị, nên ghi nhận rõ ràng thay vì để lửng.
- **B4: đề xuất giữ Proposed, KHÔNG Confirm** — bằng chứng thô có ý nghĩa nhưng biến mất khi kiểm soát đúng cách, mẫu sau kiểm soát quá nhỏ (n=26, 7 quan sát nhóm "cao") để kết luận chắc theo bất kỳ hướng nào.
- **D1: đề xuất Confirm** — khoảng cách hệ số rất lớn (0.023 vs 0.665), nhất quán cả Pearson và Spearman, đúng hướng giả thuyết.

**Liên quan:** hypotheses_to_test.md (nhóm B, D1), research_findings_phase1_2.md (số liệu WGC đối chiếu)

---

## [2026-07-02] E2 (FOMC) — `fomc_dates.csv` lẫn 1 ngày không phải cuộc họp quyết định lãi suất thật

**Trạng thái:** Proposed (Cowork tự phát hiện qua verify độc lập, chờ Claude Code/user xác nhận cách xử lý)

**Rule ban đầu:** `analysis/fetch_calendar.py` lấy ngày FOMC bằng regex `monetary(20\d{6})a\.htm` trên trang `fomccalendars.htm` + các trang `fomchistorical<năm>.htm`, giả định mọi link khớp pattern này là 1 cuộc họp FOMC 2 ngày với statement công bố 14:00 ET — dùng làm giờ chuẩn cho toàn bộ 81 ngày trong `data/fomc_dates.csv`.

**Vấn đề phát hiện:** Tự fetch lại `https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm` (không tin log Claude Code, đọc trực tiếp trang nguồn) để đối chiếu — phát hiện ngày **2025-08-22** trong `fomc_dates.csv` thực chất là một **"notation vote"** (biểu quyết không họp trực tiếp) cho "Statement on Longer-Run Goals and Monetary Policy Strategy" — một văn bản chiến lược tổng quan định kỳ, KHÔNG PHẢI cuộc họp quyết định lãi suất 2 ngày thông thường. URL của nó (`monetary20250822a.htm`) trùng pattern regex nên bị gộp nhầm vào danh sách, dù bản chất khác hẳn (không chắc công bố đúng 14:00 ET như giả định `RELEASE_TIME_ET["fomc"] = (14, 0)` trong `test_group_e2.py`).

**Ảnh hưởng thực tế:** Nhỏ — chỉ 1/81 ngày FOMC trong mẫu (81 ngày sau lọc ≥2017-02-27 theo `results_group_e2.txt`), kết quả E2-FOMC (tick_volume tăng ~3.7x, p=3.5e-59) gần như chắc chắn không đổi hướng nếu loại ngày này, nhưng đây là lỗi thật, không phải giả định vô hại.

**Rule sau khi sửa (đề xuất):** Lọc `fomc_dates.csv` chỉ giữ các entry có bảng "Statement/Minutes/Press Conference" đầy đủ (dấu hiệu cuộc họp thật), loại các entry dạng "notation vote" hoặc "Statement on Longer-Run Goals..." đơn lẻ. Chưa sửa file/script — để Proposed, chờ quyết định có cần sửa ngay hay chấp nhận sai số nhỏ (do ảnh hưởng không đáng kể tới p-value).

**Nguyên nhân gốc:** Regex dựa trên format URL, không phân biệt được loại sự kiện đứng sau URL đó — bài học chung: khi tự động hoá lấy ngày sự kiện bằng pattern-matching, cần verify tại nguồn ít nhất 1 lần bằng mắt (đã làm ở đây) trước khi coi danh sách là sạch, đặc biệt với các nguồn có nhiều loại văn bản khác nhau dùng chung 1 quy ước đặt tên file.

**Liên quan:** hypotheses_to_test.md (E2), analysis/fetch_calendar.py, analysis/test_group_e2.py

---

## [2026-07-02] F2 — kết luận "Confirm" dựa trên phân tích bổ sung KHÔNG có script/output lưu lại

**Trạng thái:** Proposed (Cowork phát hiện qua verify độc lập)

**Rule ban đầu:** Quy trình chuẩn của dự án — mọi kết quả báo cáo vào `hypotheses_to_test.md` phải có script + file output thô trong `analysis/` để verify được (đúng cách đã làm với A-E).

**Vấn đề phát hiện:** Claude Code báo cáo F2 có "phân tích bổ sung Mann-Whitney so với đối chứng ngẫu nhiên khớp mẫu" giải quyết mâu thuẫn t-test (p=0.07-0.20, không có ý nghĩa) vs Wilcoxon-vs-baseline (p<1e-22, có ý nghĩa mạnh — do `tick_volume` lệch phải nặng, skew=7.30, làm Wilcoxon-vs-mean không đáng tin), kết luận hiệu ứng thật ~1-6%, p=0.0004-0.001. **Kiểm tra thư mục `analysis/` không thấy script hay file output nào cho phân tích bổ sung này** — chỉ có `test_group_f2.py` (bản gốc, chỉ có t-test + Wilcoxon-vs-baseline) và `results_group_f2.txt` tương ứng. Đây là claim không có artifact kiểm chứng được, vi phạm chính rule của dự án.

**Tự verify bằng cách tự viết lại phép test tương đương (Mann-Whitney vs mẫu đối chứng ngẫu nhiên cùng kích thước, seed=42, tự thực hiện trực tiếp qua bash/Python, không dựa vào Claude Code):** kết quả CÙNG HƯỚNG và cùng bậc độ lớn với claim — N=3: tỷ lệ 1.048x, p=1.15e-4; N=4: tỷ lệ 1.015x, p=0.093 (KHÔNG có ý nghĩa, khác với claim "toàn bộ p=0.0004-0.001"); N=5: tỷ lệ 1.116x, p=1.07e-3. Kết luận: **chẩn đoán về skew/Wilcoxon là đúng và hiệu ứng nhỏ có khả năng là thật** (tự tái lập độc lập được), nhưng **con số cụ thể Claude Code báo cáo (đặc biệt N=4 "có ý nghĩa") không khớp chính xác** với bản tự làm lại — có thể do khác cách chọn mẫu đối chứng, hoặc claim ban đầu không hoàn toàn chính xác.

**Rule sau khi sửa (đề xuất):** F2 giữ **Proposed, CHƯA Confirm** cho tới khi Claude Code lưu lại script + output thật cho phân tích bổ sung này vào `analysis/` để đối chiếu chính xác — không chấp nhận kết luận chỉ dựa trên báo cáo bằng lời, kể cả khi tự tái lập độc lập cho kết quả tương tự (nguyên tắc: mỗi con số trong tài liệu phải truy được về 1 file cụ thể).

**Nguyên nhân gốc:** Có thể do chạy phân tích bổ sung trực tiếp trong phiên tương tác (không qua file .py lưu lại) rồi chỉ báo cáo kết quả bằng lời — bài học: quy tắc "verify raw data, không chỉ tin script" cần áp dụng ngược lại phía Claude Code — mọi phân tích, kể cả bổ sung/sửa lỗi giữa chừng, phải lưu thành file trước khi báo cáo kết luận.

**Liên quan:** hypotheses_to_test.md (F2), analysis/test_group_f2.py

---

## [2026-07-02] F2 — Wilcoxon signed-rank so với baseline MEAN cho kết quả bị thổi phồng khi biến lệch phân phối mạnh

**Trạng thái:** Proposed

**Rule ban đầu:**
Pattern kiểm định đã dùng từ C2 (và lặp lại ở F2): so sánh một nhóm sự kiện với "baseline toàn mẫu" bằng one-sample t-test VÀ Wilcoxon signed-rank trên hiệu số (event_value - baseline_MEAN), coi 2 test này là củng cố lẫn nhau.

**Vấn đề phát hiện:**
Ở F2 (tick_volume sau streak cùng dấu), 2 test pre-register cho kết luận mâu thuẫn gay gắt: one-sample t-test KHÔNG có ý nghĩa (p=0.07-0.20), nhưng Wilcoxon signed-rank có ý nghĩa CỰC ĐOAN (p=3.4e-132 ở N=3). Kiểm tra lại thì `tick_volume` có skew=7.30 (mean=5863 vs median=3876, mean cao hơn median 51%) — do lệch phải rất mạnh, **hơn 50% MỌI bar trong toàn bộ mẫu (không chỉ nhóm sự kiện) đã nằm dưới giá trị mean**, nên bất kỳ nhóm con nào (kể cả lấy ngẫu nhiên, không liên quan gì tới streak) đem so với baseline MEAN qua Wilcoxon signed-rank cũng có xu hướng cho ra p-value nhỏ giả tạo — phép test này ngầm giả định phân phối đối xứng quanh mốc so sánh, sai với dữ liệu lệch mạnh. Bổ sung kiểm định Mann-Whitney (event group vs mẫu đối chứng ngẫu nhiên cùng phân phối, không so với 1 con số mean) cho kết quả trung dung, đáng tin hơn (p=3.8e-4 đến 1.4e-3) — nằm giữa 2 kết quả cực đoan của t-test và Wilcoxon-vs-mean.

**Rule sau khi sửa (đề xuất):**
Khi biến kiểm định có phân phối lệch mạnh (kiểm tra skewness trước khi chọn test — quy tắc thô: |skew| > 2 thì cần cẩn trọng), KHÔNG dùng Wilcoxon signed-rank so với baseline MEAN. Thay bằng Mann-Whitney U giữa nhóm sự kiện và một mẫu đối chứng lấy ngẫu nhiên từ chính phân phối nền (cùng cỡ mẫu lớn hơn, có seed cố định để tái lập) — đây là so sánh phân phối-với-phân phối, không bị bias bởi việc dùng 1 điểm mean làm mốc lệch. Áp dụng cho mọi test tương lai liên quan `tick_volume` hoặc biến tài chính có đuôi dày tương tự (spread, volume, range).

**Nguyên nhân gốc:**
Copy nguyên pattern kiểm định của C2 (t-test + Wilcoxon-vs-mean) sang F2 mà không kiểm tra lại giả định phân phối phù hợp cho biến MỚI (tick_volume, lệch nhiều hơn |return| đã dùng ở C2) — bài học: pattern kiểm định đã dùng tốt cho 1 biến không tự động đúng cho biến khác, cần kiểm tra skewness/phân phối trước khi tái sử dụng.

**Liên quan:** hypotheses_to_test.md (F2), analysis/test_group_f2.py, decision_log.md (C2 đã dùng pattern gốc)

---

## [2026-07-02] G1 — nhóm đối chứng "vùng trống" không cô lập được hiệu ứng đặc thù của swing, phần lớn là artifact của volatility clustering đã Confirmed (C1/C2)

**Trạng thái:** Proposed (Cowork phát hiện qua verify độc lập)

**Rule ban đầu:** G1 kết luận "equal-highs/lows sweep-and-reverse" cho tỷ lệ phản ứng mạnh 19.65% so với "vùng trống" 12.01% (p=4.9e-140), diễn giải là bằng chứng ủng hộ cơ chế liquidity pool của ICT, và cho rằng E1 (Reject) là false negative do định nghĩa "chạm" quá lỏng.

**Vấn đề phát hiện:** Nhóm đối chứng "vùng trống" của G1 là các bar NGẪU NHIÊN không điều kiện gì — trong khi nhóm "sweep-and-reverse" đã bị lọc trước để CHỈ giữ lại các trường hợp ĐÃ CÓ 1 sự kiện đảo chiều xác nhận (giá vượt mức rồi đóng cửa quay lại). Bản thân việc "vừa xảy ra 1 sự kiện đảo chiều xác nhận" là 1 dạng cú sốc biến động — và C2 (Confirmed) đã chứng minh biến động tăng cao kéo dài nhiều kỳ sau bất kỳ cú sốc nào, không cần liên quan gì đến swing/liquidity. So sánh với "vùng trống ngẫu nhiên" (không có sự kiện gì xảy ra ngay trước) là so sánh không công bằng — không cô lập được phần hiệu ứng ĐẶC THÙ của việc đây là 1 mức swing thật, so với phần hiệu ứng CHUNG của "vừa có 1 sự kiện đảo chiều xác nhận" (áp dụng cho bất kỳ mức giá nào).

**Tự verify bằng nhóm đối chứng PLACEBO (tự thiết kế, chạy độc lập, không dựa vào Claude Code):** áp dụng NGUYÊN VẸN logic `find_sweep_and_reverse` của G1 nhưng thay mức swing thật bằng 15000 mức giá THAM CHIẾU NGẪU NHIÊN (giá đóng cửa tại 1 thời điểm ngẫu nhiên bất kỳ trong quá khứ, KHÔNG phải đỉnh/đáy swing) — nếu cơ chế "liquidity pool" là đặc thù của swing thật, placebo phải cho tỷ lệ phản ứng THẤP hơn hẳn swing thật, gần với mức "vùng trống" 12.01%. Kết quả: **placebo cho tỷ lệ phản ứng mạnh 17.06%** (14192/15000 mức có sự kiện sweep-and-reverse) — cao hơn "vùng trống" rất nhiều (17.06% vs 12.01%, chi2=241.75, p=1.6e-54, xác nhận đúng dự đoán từ C2) nhưng **RẤT GẦN với swing thật (19.65%)**, chỉ kém 2.6 điểm %. So sánh trực tiếp swing thật (19.65%, n=18501) vs placebo (17.06%, n=14192): vẫn có ý nghĩa thống kê (chi2=35.49, p<0.0001, do n rất lớn) nhưng độ lớn hiệu ứng ĐẶC THÙ CHO SWING chỉ còn ~2.6 điểm %, thay vì 7.6 điểm % như G1 báo cáo (so với vùng trống).

**Kết luận sửa lại:** Khoảng 2/3 "hiệu ứng" G1 tìm thấy thực ra là artifact của volatility clustering đã biết (C1/C2) — áp dụng cho BẤT KỲ mức giá nào bị "sweep-and-reverse" về mặt cơ học, không riêng gì swing. Còn lại ~1/3 (2.6 điểm %, 19.65% vs 17.06%, vẫn có ý nghĩa thống kê nhờ n lớn) có thể là hiệu ứng thật đặc thù cho swing — nhỏ hơn NHIỀU so với con số G1 báo cáo, và **KHÔNG đủ để nói E1 (Reject) là "false negative"** như Claude Code kết luận — 2 phép test đo 2 thứ khác nhau (E1: mọi lần chạm; G1: chỉ các lần đã xác nhận đảo chiều) nên không trực tiếp mâu thuẫn nhau, nhưng phần "ủng hộ ICT" của G1 bị thổi phồng đáng kể do thiếu control đúng.

**Rule sau khi sửa (đề xuất):** G1 nên báo cáo lại với phép so sánh ĐÚNG (swing thật vs placebo ngẫu nhiên cùng pipeline, không phải vs vùng trống thô) làm kết luận chính. Bài học phương pháp chung: khi 1 hypothesis LỌC dữ liệu theo 1 điều kiện đã biết có liên quan đến biến động (ví dụ "đã xảy ra sự kiện X"), nhóm đối chứng PHẢI áp dụng cùng bộ lọc đó lên dữ liệu ngẫu nhiên/giả (placebo), không được dùng baseline thô không lọc gì — nếu không sẽ luôn "tìm thấy hiệu ứng" ở bất kỳ hypothesis nào có dạng "lọc theo sự kiện rồi đo phản ứng sau đó", vì bản thân việc lọc đã chọn ra các thời điểm biến động cao.

**Liên quan:** hypotheses_to_test.md (G1, E1), phase5_method_filter.md (mục 1, 3 — ICT liquidity sweep, Wyckoff Spring/Upthrust)

---

## [2026-07-02] Phase 0.5 (walking skeleton) chưa từng thực sự chạy dù roadmap.md coi là điều kiện tiên quyết

**Trạng thái:** Confirmed (tự phát hiện qua kiểm tra trực tiếp filesystem, không có file .mq5/.ex5 nào, không có decision_log/rule_corrections entry nào về việc này trước khi bắt đầu Phase 7)

**Rule ban đầu:** `roadmap.md` liệt kê Phase 0.5 là bước bắt buộc làm sớm ("trước khi đầu tư sâu vào nghiên cứu bản chất") để xác nhận pipeline MetaEditor CLI + Strategy Tester hoạt động — checkpoint yêu cầu xác nhận trước khi tiếp tục. Yêu cầu Phase 7 (code EA thật) giả định pipeline này "đã verify ở Phase 0.5".

**Vấn đề phát hiện:** Kiểm tra trực tiếp filesystem (`find ... -iname "*.mq5"`) và toàn bộ file `.md` của project: không có bất kỳ file `.mq5`/`.mqh`/`.ex5` nào, không có entry nào trong `decision_log.md`/`rule_corrections.md` về việc walking skeleton đã chạy. Phase 0.5 chưa từng được thực hiện, dù các Phase 1-6 (nghiên cứu bản chất) đã hoàn thành đầy đủ — đúng rủi ro mà roadmap.md cảnh báo ("rủi ro hạ tầng lộ ra sớm và rẻ") nhưng lại xảy ra muộn (đầu Phase 7) thay vì sớm.

**Rule sau khi sửa:** Đã tự chạy walking skeleton (EA MA crossover tối giản, `WalkingSkeleton.mq5`, thư mục `MQL5/Experts/GoldFadeBreakout/`) trước khi viết EA thật, xác nhận toàn bộ chuỗi hoạt động: MetaEditor64.exe CLI compile (0 lỗi) → terminal64.exe /config chạy Strategy Tester offline (XAUUSDm H1, 2024.01-2024.03, có vào lệnh, tính đúng balance) → report .htm sinh ra đúng (lưu ý: encoding UTF-16, và `Report=` trong .ini chỉ nhận filename đơn giản, tự lưu vào thư mục gốc data folder, KHÔNG nhận đường dẫn có subfolder). Phát hiện thêm: có sẵn 1 file `1.mq5`/`1.ex5` không liên quan gì tới project này (1 EA "XAUUSD M5 Scalper" khác, EMA/RSI/BB/Stochastic) đã tồn tại sẵn trong thư mục Experts — không đụng tới, đã tạo subfolder `GoldFadeBreakout/` riêng cho EA của project này để tránh nhầm lẫn.

**Nguyên nhân gốc:** Roadmap đặt Phase 0.5 "song song, không phụ thuộc Phase 0" nhưng không có cơ chế nhắc nhở bắt buộc quay lại làm nếu bị bỏ qua trong lúc tập trung vào Phase 1-6 — bài học: các bước "làm song song, không chặn" trong roadmap dễ bị trôi qua nếu không có checkpoint chủ động kiểm tra lại trước khi bước phụ thuộc vào nó (Phase 7) thực sự bắt đầu.

**Liên quan:** roadmap.md (Phase 0.5, Phase 7), phase6_strategy_spec.md

---

## [2026-07-02] EA GoldFadeBreakout — news filter im lặng vô hiệu hóa trong Strategy Tester do sai vị trí file (FILE_COMMON)

**Trạng thái:** Confirmed (tự phát hiện qua đọc log Strategy Tester, không chỉ tin "compile thành công + không có lỗi")

**Rule ban đầu:** Code ban đầu dùng `FileOpen(InpNewsFile, FILE_READ|FILE_CSV|FILE_ANSI, ',')` (không có `FILE_COMMON`) và copy `news_blackout.csv` vào `MQL5/Files/GoldFadeBreakout/` của terminal chính — giả định Strategy Tester đọc được cùng thư mục Files với terminal.

**Vấn đề phát hiện:** Chạy smoke test 5 tháng (2024.01-2024.06) trên EA thật, đọc log Strategy Tester thay vì chỉ tin "0 lỗi biên dịch": thấy dòng `"khong mo duoc file news blackout ... err=5004"` — Strategy Tester chạy trong sandbox agent riêng (`Tester/<id>/Agent-127.0.0.1-3000/`), KHÔNG nhìn thấy `MQL5/Files` của terminal chính. Hệ quả: `InpUseNewsFilter=true` nhưng filter im lặng KHÔNG hoạt động (code có in cảnh báo nhưng vẫn tiếp tục chạy không chặn lệnh nào theo tin) — nếu không đọc log kỹ, sẽ tưởng nhầm news filter đã hoạt động trong toàn bộ walk-forward.

**Rule sau khi sửa:** Dùng `FILE_COMMON` flag khi mở file (`FileOpen(InpNewsFile, FILE_READ|FILE_CSV|FILE_ANSI|FILE_COMMON, ',')`) và copy file vào thư mục dùng chung `Terminal/Common/Files/GoldFadeBreakout/` (truy cập được từ MỌI terminal/agent, kể cả Strategy Tester sandbox) thay vì `MQL5/Files` riêng của terminal. Đã verify lại bằng smoke test: log in ra `"da doc 1890 cua so news blackout"` và số lệnh giảm đúng 1 lệnh (lệnh 2024-02-09 bị chặn vì trùng cửa sổ tin) so với lần chạy trước khi sửa.

**Nguyên nhân gốc:** Không biết trước rằng Strategy Tester dùng sandbox file-system riêng biệt cho mỗi agent (tính năng cách ly để chạy song song nhiều test) — đây là hành vi MT5 cụ thể, không phải suy luận sai về logic EA. Bài học chung cho Phase 7-8: BẤT KỲ file input nào EA cần đọc lúc backtest (không chỉ file này) đều phải đặt ở `Common/Files` và dùng `FILE_COMMON`, không dùng `MQL5/Files` riêng — và PHẢI verify qua log thật (không chỉ qua compile-thành-công) trước khi tin bất kỳ tính năng nào phụ thuộc đọc file ngoài.

**Liên quan:** phase6_strategy_spec.md (mục news filter), MQL5/Experts/GoldFadeBreakout/GoldFadeBreakout.mq5, analysis/gen_news_blackout.py

---

## [2026-07-03] Toàn bộ test dựa trên "sự kiện swing-break" (pipeline broken_at, dùng từ G1) có nguy cơ thổi phồng p-value do sự kiện chồng lấn (chưa decluster)

**Trạng thái:** Confirmed (đã tự phát hiện + verify bằng cách chạy lại có decluster; CHƯA rà lại G1/G2 — ghi nhận rủi ro, việc rà lại là Proposed)

**Rule ban đầu (ngầm định từ G1):** Mọi test dùng Mann-Whitney/chi-square so sánh nhóm "sự kiện swing bị phá" (qua `find_fractals` + `broken_at`) với nhóm đối chứng đều coi mỗi sự kiện là 1 quan sát độc lập — dùng trực tiếp `stats.mannwhitneyu`/`stats.chi2_contingency` không xử lý gì thêm.

**Vấn đề phát hiện (khi làm Nhóm H trên M1/M5/H1):** Đo khoảng cách (gap) giữa các sự kiện swing-break liên tiếp — median gap CHỈ = 1 bar ở CẢ 3 khung (H1/M5/M1), trong khi nhiều test dùng cửa sổ đo N lên tới 10-20 bar. Hệ quả: đa số cặp sự kiện liên tiếp có cửa sổ đo CHỒNG LẤN nhau — các quan sát không hề độc lập (cùng 1 đoạn giá bị đếm nhiều lần dưới dạng nhiều "sự kiện" khác nhau). Điều này vi phạm giả định mẫu độc lập của kiểm định thống kê dùng, khiến p-value bị thổi phồng (n danh nghĩa lớn hơn nhiều n độc lập thực tế — ví dụ M1 N=20: n danh nghĩa 16.780 nhưng sau khi lọc chỉ giữ sự kiện cách nhau ≥20 bar chỉ còn 2.869).

**Đã verify trực tiếp tác động:** Chạy lại Nhóm H (H3/H4) với "decluster" (chỉ giữ sự kiện cách sự kiện được giữ gần nhất ≥ N bar) — kết quả đổi hẳn: metric realized-exit mất ý nghĩa thống kê ở MỌI khung/N sau decluster (trước đó M1 N=3-20 có vẻ có ý nghĩa p<0.05). Xác nhận rủi ro là có thật, không phải lý thuyết suông.

**Rủi ro cho các kết luận CŨ:** G1 (equal-highs/lows sweep-and-reverse, đã Confirmed) và G2 (volume điều kiện đảo chiều, đã Confirmed — nền tảng của cả C3 và Nhóm H) đều dùng CHÍNH pipeline `broken_at` này với chi-square/thống kê trên sự kiện, KHÔNG có bước decluster. **Chưa xác nhận 2 kết luận này có bị ảnh hưởng hay không** — cần rà lại bằng cách kiểm tra gap giữa sự kiện dùng trong G1/G2 cụ thể (cửa sổ tìm kiếm G1 dùng tới 500 bar cho sweep-and-reverse, RỦI RO CAO overlap nếu gap cũng nhỏ tương tự) và chạy lại có decluster trước khi tiếp tục coi 2 kết luận này là nền tảng vững cho quyết định khác.

**Rule sau khi sửa (áp dụng từ nay):** Bất kỳ test tương lai nào dùng sự kiện rời rạc từ pipeline `broken_at`/fractal với cửa sổ đo N bar đều PHẢI kiểm tra phân bố gap giữa sự kiện trước, và nếu overlap đáng kể (gap median < N), phải chạy thêm phiên bản decluster (hoặc dùng phương pháp thống kê chịu được autocorrelation, ví dụ block bootstrap) trước khi tin p-value thô.

**Việc tiếp theo (đề xuất, chưa làm):** Rà lại G1 và G2 bằng decluster để xác nhận 2 kết luận này còn đứng vững hay không — vì nếu G2 sụp, cả C3 (đã dùng trong nhiều quyết định) cũng cần xem lại.

**Liên quan:** hypotheses_to_test.md (Nhóm H mục H4), analysis/test_group_g1.py, analysis/test_group_h_declustered_all.py, working_rules.md rule 5 (domain/pattern/constraint — bổ sung thêm khía cạnh "tính độc lập mẫu" vào checklist)

---

## [2026-07-03] Cập nhật rà lại G1/G2 sau phát hiện overlap — G2 sống sót, G1 vẫn còn rủi ro cao chưa test xong

**Trạng thái:** Confirmed (G2 đã verify trực tiếp) / Proposed (G1 vẫn cần test thêm)

**Đã làm ngay sau entry trước:** Viết `test_group_g2_declustered.py`, decluster gap≥5 bar (đúng REVERSAL_WINDOW của G2) trên toàn bộ 14.465 sự kiện gốc → còn 5.214 sự kiện độc lập. Kết quả: **G2 SỐNG SÓT** — chênh lệch tỷ lệ đảo chiều volume thấp/cao giảm nhẹ (+9.22 điểm % → +7.49 điểm %) nhưng vẫn rất có ý nghĩa (p=8.2e-8, so với p=1.7e-24 trước decluster) — kết luận gốc "volume thấp → đảo chiều nhiều hơn" vẫn đứng vững, không phải giả tạo do overlap.

**G1 kiểm tra sơ bộ (chưa xong):** Đo gap giữa các "entrance event" (equal-highs/lows) — median gap = 2 bar, nhưng cửa sổ tìm kiếm sweep-and-reverse của G1 lên tới 500 bar (khác cơ chế G2/Nhóm H — không phải cửa sổ đo cố định mà tìm sự kiện ĐẦU TIÊN xảy ra). 100% cặp entrance liên tiếp có gap < 500 — rủi ro cao là nhiều entrance event khác nhau đang "dùng chung" cùng 1 bar phản ứng thực tế (1 spike giá lớn xác nhận đảo chiều cho nhiều swing gần nhau cùng lúc). Code G1 gốc đã có xử lý một phần (loại `touched_bars` khỏi control pool) nhưng KHÔNG decluster giữa các entrance event với nhau — cần viết test riêng (phức tạp hơn G2 vì cơ chế tìm-sự-kiện-đầu-tiên, không phải cửa sổ N cố định), CHƯA làm.

**Việc tiếp theo (đề xuất, chưa làm):** Viết bản decluster cho G1 (loại entrance event nào có `reaction_bar` trùng hoặc quá gần `reaction_bar` của 1 entrance khác đã giữ) trước khi tiếp tục coi G1 là Confirmed vững chắc.

**Liên quan:** analysis/test_group_g2_declustered.py, results_group_g2_declustered.txt, analysis/test_group_g1.py

---

## [2026-07-03] Hoàn thành rà G1 bằng decluster — claim "equal-highs đặc biệt" vẫn Rejected vững chắc, không bị ảnh hưởng bởi overlap

**Trạng thái:** Confirmed (đã verify trực tiếp, đóng lại việc còn treo từ entry trước)

**Đã làm:** Viết `test_group_g1_declustered.py` — decluster theo `reaction_bar` (không phải `entrance_idx`, vì G1 dùng cơ chế tìm-sự-kiện-đầu-tiên trong cửa sổ 500 bar, khác cơ chế cửa sổ cố định của Nhóm H/G2): loại entrance event nào có `reaction_bar` trùng hoặc quá gần (`<5` bar) `reaction_bar` của 1 event khác đã giữ. Kết quả: equal-highs 12401→3144 sự kiện, single-swing 6100→3999 sau decluster (giảm mạnh, xác nhận overlap có thật).

**Kết luận:** So sánh cốt lõi của G1 ("equal-highs có đặc biệt hơn single-swing không" — claim riêng của ICT) **KHÔNG đổi sau decluster**: trước decluster p=0.582 (equal=19.53%, single=19.89%), sau decluster p=0.967 (equal=16.44%, single=16.38%) — cả 2 đều KHÔNG có ý nghĩa, tỷ lệ gần như y hệt nhau. **Xác nhận Reject cho claim "equal-highs đặc biệt hơn" là vững chắc, không phải do overlap che khuất hiệu ứng thật.**

**Chưa làm (còn treo, khác vấn đề trên):** Phần "sweep-and-reverse (gộp) có hiệu ứng đặc thù ~2.6 điểm % so với placebo ngẫu nhiên, p<0.0001" (`hypotheses_to_test.md` mục G1, vẫn Proposed) — đây là so sánh KHÁC (sweep thật vs placebo mức giá ngẫu nhiên, không phải equal vs single) và CHƯA được decluster theo kiểu tương tự. Vì effect size nhỏ (2.6 điểm %) trên nền n rất lớn, đây chính là kiểu kết quả dễ bị thổi phồng bởi overlap nhất (giống Nhóm H ban đầu) — cần decluster riêng trước khi Confirm chắc chắn phần này, chưa làm trong phiên này.

**Liên quan:** analysis/test_group_g1_declustered.py, results_group_g1_declustered.txt, hypotheses_to_test.md (mục G1)

---

## [2026-07-04] `phase6_strategy_spec_news_straddle.md` sai giả định "sự kiện tin thưa, không chồng lấn" — CPI/NFP trùng bar với Jobless Claims 29/797 lần (3,6%)

**Trạng thái: Proposed.**

**Phát hiện khi code EA `NewsStraddleBreakout`:** đặc tả (dòng 5) khẳng định các sự kiện tin (NFP/CPI/FOMC/Jobless Claims) "thưa, không chồng lấn" nên không cần decluster. Khi tính bar UTC thực tế cho cả 4 loại (dùng đúng logic ET→UTC DST-aware của `gen_news_blackout.py`, `analysis/gen_news_events.py`), phát hiện **29/797 sự kiện trong khoảng backtest 2017-02-27→nay rơi CÙNG 1 bar H1** — chủ yếu CPI trùng Jobless Claims (28 lần, vì CPI hay được BLS xếp vào Thứ Năm, đúng ngày Claims công bố hàng tuần cố định), và 3 lần NFP trùng Claims (khi NFP dời sang Thứ Năm do lễ, ví dụ tuần lễ 4/7 Độc Lập). Đây là sự thật về lịch công bố Mỹ, không phải lỗi code — nhưng mâu thuẫn trực tiếp với giả định gốc trong đặc tả.

**Nguyên nhân có thể:** backtest Python gốc (`hypotheses_to_test.md` Nhóm I) có thể chỉ kiểm tra chồng lấn TRONG từng loại tin riêng lẻ (declustering nội bộ mỗi nhóm), không kiểm tra chồng lấn CHÉO giữa các loại — nên bỏ sót 29 trường hợp này.

**Đã hỏi người dùng trực tiếp (không tự suy diễn) trước khi code entry logic — quyết định:** khi CPI/NFP trùng bar với Claims, ưu tiên xử lý như sự kiện CPI/NFP (dùng K=2, N=10), **bỏ hoàn toàn** lệnh Claims tuần đó (không double-count, không có 2 cặp bracket order chồng nhau trên cùng 1 bar). Áp dụng trong `analysis/gen_news_events.py` (thứ tự ưu tiên NFP > CPI > FOMC > Claims khi trùng bar) — output `news_events.csv` từ 797 xuống 2354 sự kiện tổng (bao gồm cả trước 2017), riêng khoảng backtest còn 797-29=768 sự kiện hiệu lực.

**Việc cần Cowork biết:** nếu so sánh số lệnh Strategy Tester với con số Python gốc (440 lệnh, `hypotheses_to_test.md` I7), số liệu Python CÓ THỂ đã đếm cả 2 loại tin ở 29 bar trùng này như 2 sự kiện độc lập (nếu không decluster chéo) — nếu vậy, chênh lệch nhỏ (~tối đa 29 lệnh Claims) giữa MQL5 EA và Python là DO quyết định dedup này, không phải bug — cần nêu rõ khi đối chiếu, không tự cho là sai lệch bất thường.

**Liên quan:** `phase6_strategy_spec_news_straddle.md` mục 1, `analysis/gen_news_events.py`, `data/news_events.csv`

---

## [2026-07-04] Strategy Tester Model=3 ("Every tick based on real ticks") không chạy được qua `/config` CLI — dù dữ liệu tick thật CÓ SẴN

**Trạng thái: Proposed.**

Thử chạy Model=3 qua `terminal64.exe /config:...ini` cho 3 khoảng thời gian khác nhau (full range 2017-2026, 2 tháng gần đây, 6 tháng gần đây) — **cả 3 lần đều thất bại giống hệt nhau**: log báo `"math calculations test mode means no history and no symbol info for XAUUSDm"`, `cannot load indicator 'Average True Range' [4801]`, OnInit fail ngay lập tức (<1 giây, không có thời gian xử lý/tải gì).

**Đã loại trừ nguyên nhân "dữ liệu tick thật không có"** — dùng `mt5.copy_ticks_range()` (Python API) cho ĐÚNG khoảng 6 tháng đã thử Model=3 thất bại, lấy được **54.405.851 tick thật** liên tục, đầy đủ. Dữ liệu CÓ SẴN ở tầng server/broker.

**Kết luận:** vấn đề nằm ở cơ chế đồng bộ lịch sử tick NỘI BỘ của Strategy Tester khi chạy qua `/config` (chế độ headless, không có tương tác GUI) — terminal dường như không tự kích hoạt việc tải/đồng bộ tick history cần cho Model=3 trong chế độ này, dù nó tự làm được khi chạy tương tác bình thường (suy đoán, chưa verify trực tiếp). Model=1 và Model=0 (không cần tick thật) hoạt động bình thường qua cùng cơ chế `/config`.

**Rule sau khi phát hiện:** với môi trường/cấu hình hiện tại, KHÔNG dùng Model=3 cho backtest tự động hóa qua CLI — dùng Model=0 ("Every tick", tick giả lập từ OHLC) làm phương án tốt nhất tiếp theo, hoặc nếu cần độ chính xác tick thật, dùng cách thay thế: tái tạo logic entry/exit trực tiếp trong Python bằng `mt5.copy_ticks_range()` (xem `analysis/realtick_reconstruction.py`) thay vì cố ép Model=3 hoạt động.

**Liên quan:** `phase6_news_straddle_slippage_investigation.md` mục 1a, `analysis/realtick_reconstruction.py`

---

## [2026-07-04] NewsStraddleBreakout: bar-level Python (I6/I7/I8) loại bỏ nhầm nhóm sự kiện "cả 2 mức cùng chạm trong 1 bar" — nhóm này chiếm 326/768 sự kiện và có PnL thật ÂM

**Trạng thái: Proposed.**

Phát hiện qua ghép trực tiếp 694 lệnh MQL5 thật (`news_straddle_model0_full_backtest.htm`, dùng cột Comment sẵn có + Order ticket → Deal in/out, không suy đoán) với phân loại bar-level của chính Python (`straddle_with_sl()`, ATR SMA nguyên bản) trên đúng 768 sự kiện đã dedup. Python bar-level hủy 326/768 sự kiện vì "cả buy-stop và sell-stop đều bị chạm trong CÙNG 1 bar" (không phân biệt được thứ tự) — MQL5 thật (mô phỏng tick, biết đúng thứ tự chạm giá) vẫn vào lệnh cho 300 trong số này.

**Kết quả: nhóm 300 lệnh này có PnL thật trung bình ÂM ($−4,49/lệnh, tổng $−1.345,40)** — nhất quán trên cả 4 loại sự kiện (NFP $−4,56, CPI $−4,15, FOMC $−9,22, Claims $−3,33). Trong khi đó nhóm 386 sự kiện mà CẢ 2 phương pháp đều đồng ý "filled" có PnL thật ($+4,43/lệnh) rất gần với PnL Python bar-level cho đúng nhóm đó ($+4,95/lệnh, chênh 10,5% — khớp với mức chênh nhỏ do slippage/spread đã đo riêng).

**Diễn giải (dựa trên số liệu, chưa kiểm chứng thêm bằng phương pháp khác):** "cả 2 mức cùng chạm trong 1 bar" = dấu hiệu của biến động ĐẢO CHIỀU RẤT NHANH ngay sau tin — không phải nhiễu ngẫu nhiên mà là 1 pattern giá thật, và pattern này có xu hướng khiến bên "thắng" (khớp trước) cũng nhanh chóng bị đảo ngược. Bar-level Python vô tình loại bỏ ĐÚNG những sự kiện có đặc tính này (vì không phân biệt được thứ tự chạm) — dẫn tới edge $8-9/lệnh (NFP/CPI/FOMC) và $2,60/lệnh (Claims) đã báo cáo trong `hypotheses_to_test.md` I6/I7 **có khả năng CAO đã bị thổi phồng do bỏ sót nguyên 1 nhóm sự kiện có PnL âm**, không phải do lỗi tính toán ở phần "440 lệnh" — phần đó tự nó tính đúng, chỉ là KHÔNG ĐẦY ĐỦ (thiếu domain của các sự kiện "2 mức cùng chạm").

**Giải thích được ~90,4% khoảng chênh $1.673,60** (Python $2.076,83 vs MQL5 thật $403,23, trước swap) bằng phát hiện này + các hiệu ứng nhỏ đã biết (spread giãn nở, slippage entry thật) — còn lại ~9,6% nằm trong tầm sai số đã biết (chênh lệch quy mô mẫu do dedup 29 bar trùng NFP/CPI-Claims).

**Rule cần cân nhắc (chưa quyết định, chờ Cowork/Mduc):** nếu tiếp tục dùng phương pháp bar-level Python cho backtest sơ bộ các chiến lược tương tự (đặt lệnh chờ 2 phía quanh 1 mức range) trong tương lai, cần đưa nhóm "cả 2 mức cùng chạm trong bar" vào backtest (dùng dữ liệu tick hoặc M1 thay vì H1 để phân giải thứ tự chạm) thay vì loại bỏ hoàn toàn — loại bỏ nhóm này có xu hướng làm edge trông TỐT HƠN thực tế một cách có hệ thống (không phải ngẫu nhiên), vì đây chính là nhóm PnL âm.

**Liên quan:** `phase6_news_straddle_matched_vs_extra_report.md`, `analysis/match_real_vs_python_trades.py`, `hypotheses_to_test.md` (Nhóm I, mục I6/I7/I8 — cần Cowork xem xét lại đánh giá "Confirmed" nếu có, dựa trên phát hiện này)

---

## [2026-07-05] Đóng nợ G1: decluster "sweep-and-reverse gộp" + placebo cùng-domain → REJECT dứt điểm toàn bộ G1

**Trạng thái: Proposed.**

Xử lý đúng khoản nợ nêu ở entry `[2026-07-03]` phía trên ("Chưa làm (còn treo): Phần sweep-and-reverse gộp... CHƯA được decluster theo kiểu tương tự"). Dùng lại nguyên methodology + hằng số của `test_group_g1.py` (EQUAL_BAND_PCT=0.15%, BREAK_MIN_PCT=0.05%, ngưỡng phản ứng mạnh=1.5 std, seed=42) và kỹ thuật decluster đã dùng cho phần equal-vs-single (`test_group_g1_declustered.py`: loại event có `reaction_bar` cách nhau <5 bar, xét theo thứ tự `entrance_idx`).

**Script 1 — `analysis/test_group_g1_sweep_vs_control_declustered.py`** (decluster nhóm sweep gộp, so với đúng "vùng trống" gốc = bar ngẫu nhiên): 18501 sự kiện trước decluster → 4847 sau (loại 73.8%). Tỷ lệ phản ứng mạnh: TRƯỚC decluster 19.65% vs vùng trống 12.01% (χ²=634.7, p=4.9e-140, khớp con số gốc trong `hypotheses_to_test.md`); SAU decluster 15.35% vs vùng trống 12.28% (χ²=33.75, p=6.3e-9) — hiệu ứng giảm mạnh (từ +7.64 xuống +3.07 điểm %) nhưng KHÔNG biến mất hoàn toàn, khác với Nhóm H và phần equal-vs-single (cả 2 đều biến mất hẳn sau decluster).

**Script 2 — `analysis/test_group_g1_placebo_declustered.py`** (bước quyết định, đúng rule 5 `working_rules.md` — tách domain/pattern/constraint): +3.07 điểm % còn lại ở script 1 CHƯA đủ để Confirm, vì "vùng trống" (bar ngẫu nhiên, không lọc gì) không kiểm soát được volatility clustering (C1/C2 đã Confirmed) — bất kỳ chuỗi "vượt-qua-rồi-đảo" nào cũng tự nhiên là 1 dạng cú sốc biến động, không cần liên quan gì đến swing thật. Script này dùng ĐÚNG `entrance_idx` + hướng của các sự kiện sweep thật, nhưng thay mức giá bằng 1 mức ngẫu nhiên ±2% (không phải swing), chạy qua đúng cùng pipeline phát hiện break-rồi-đảo — placebo này khớp thời gian/hướng với sự kiện thật nên là đối chứng ĐÚNG domain hơn hẳn "vùng trống" đơn thuần. Kết quả sau khi CẢ HAI bên đều decluster: real=15.35% (n=4847) vs placebo=16.51% (n=4350), chênh **-1.16 điểm %, p=0.137 — không có ý nghĩa, hướng còn ngược lại**.

**Kết luận:** phần +3.07 điểm % còn sống ở script 1 hoàn toàn là volatility clustering (C1/C2) đội lốt qua cơ chế chung "vượt-qua-rồi-đảo" (áp dụng cho MỌI mức giá, không riêng gì equal-highs/lows) — không có bằng chứng nào cho thấy cấu trúc swing/equal-highs thật sự có edge đặc thù. **G1 REJECT DỨT ĐIỂM, cả 3 tầng** (omnibus, "sweep nói chung" vs vùng trống, và "equal-highs vs single-swing" — phần này giữ nguyên Reject cũ p=0.582). Không còn phần nào của G1 giữ Proposed. Ghi chú minh bạch: con số "17.06%" ở placebo cũ (bài viết trước [2026-07-03], dùng 15000 mức giá độc lập hoàn toàn về thời gian) là phân tích không chính thức, chưa từng lưu script, không thể verify lại — 2 script mới ở trên (đã lưu, tái chạy được) thay thế hoàn toàn cho mục đích kết luận chính thức.

**Cần cập nhật:** `confirmed_mechanisms_catalog.md` (G1: từ "❌ phần lớn" → "❌ toàn bộ"), `roadmap.md` Phase 3b checkpoint (ghi nhận đã đóng nợ G1, không liên quan trực tiếp Phase 3b nhưng là việc tồn đọng cuối cùng trước khi dồn lực cho domain I2).

**Liên quan:** `hypotheses_to_test.md` Nhóm G (đã cập nhật), `plan_2026-07-05_next_steps.md` mục A1, `analysis/test_group_g1.py`, `analysis/test_group_g1_declustered.py`, `analysis/test_group_g1_sweep_vs_control_declustered.py`, `analysis/test_group_g1_placebo_declustered.py`

---

## [2026-07-05] Bug thật: `trade.PositionClose()` có thể thất bại im lặng ("Market closed" lúc ~21:00 UTC hàng ngày) — cả 2 EA (NewsStraddleBreakout, LondonFixStraddle) không kiểm tra kết quả trước khi chuyển state về IDLE

**Trạng thái: Proposed — đã sửa, đã verify lại tất cả kết quả đã báo cáo trước đó, kết luận KHÔNG đổi (chỉ NewsStraddleBreakout — xem Nhóm J riêng vì ảnh hưởng lớn hơn nhiều).**

**Phát hiện:** trong lúc backtest domain J (London Gold Fix), thấy `both_filled_voided` khác nhau bất thường giữa K=1,N=1 (=0) và K=1,N=6 (=203) dù cả 2 cùng K=1 (lẽ ra phải giống hệt vì "cả 2 bên cùng khớp" chỉ phụ thuộc K + hành động giá, không phụ thuộc N). Rerun y hệt cấu hình K=1,N=1 hai lần cho kết quả GIỐNG HỆT (`events_total`, `both_filled_voided`, `final balance` khớp tới từng $) — **xác nhận Model=0 hoàn toàn deterministic, loại trừ khả năng "tick giả lập ngẫu nhiên"** — nghĩa là chênh lệch K1N1 vs K1N6 là bug thật trong code, không phải nhiễu mô phỏng.

**Nguyên nhân gốc (xác nhận qua đọc log thô, không suy đoán):** đếm được **335/337 lần thất bại đóng lệnh xảy ra ĐÚNG lúc 21:00:00 UTC hàng ngày** — MT5 có khoảng dừng bảo trì/rollover ngắn mỗi ngày quanh giờ này khiến `trade.PositionClose()` trả về lỗi `"Market closed"`. Code CŨ không kiểm tra kết quả, cứ coi như đã đóng thành công, chuyển `gState = STATE_IDLE` và reset ticket về 0 ngay lập tức. Vị thế THẬT vẫn còn mở (orphaned). Khi sự kiện TIẾP THEO xảy ra (bar fix ngày hôm sau với London Fix — tần suất hàng ngày nên rủi ro trùng cao), EA vào lệnh MỚI bình thường, rồi vị thế orphaned + vị thế mới cùng lúc bị phát hiện là "≥2 vị thế cùng magic" → nhầm thành "cả 2 bên cùng khớp" (đúng cơ chế thiết kế để bắt race condition thật, nhưng ở đây bắt nhầm 1 tình huống hoàn toàn khác).

**Vì sao NewsStraddleBreakout ít bị ảnh hưởng hơn nhiều so với LondonFixStraddle:** tần suất sự kiện quyết định xác suất "sự kiện tiếp theo xảy ra trước khi vị thế orphaned tự nhiên được dọn" — NewsStraddleBreakout (tin tức, thưa, có tuần chỉ 1 sự kiện) hiếm khi trùng; LondonFixStraddle (PM fix, MỖI NGÀY LÀM VIỆC) trùng thường xuyên hơn nhiều lần.

**Đã sửa (cả 2 file `.mq5`):** sau `CloseAllPositionsForMagic()`, kiểm tra `CountPositionsForMagic()` — chỉ chuyển state về IDLE nếu THẬT SỰ đã đóng hết (0 vị thế còn lại); nếu đóng thất bại, GIỮ NGUYÊN state hiện tại, để bar tiếp theo tự động thử lại (không cần logic retry phức tạp, chỉ cần không tin mù kết quả gọi hàm). Áp dụng cho cả 2 điểm gọi `CloseAllPositionsForMagic()`: exit N-bar và "cả 2 cùng khớp" cleanup.

**Đã verify lại toàn bộ 3 cấu hình NewsStraddleBreakout đã báo cáo trước đó (buffer=0/0,25/0,5) — KẾT LUẬN KHÔNG ĐỔI:**

| Cấu hình | n (trước sửa → sau sửa) | permutation p (trước → sau) |
|---|---|---|
| Buffer=0 (gốc) | 694 → 696 | 0,174 → 0,181 |
| Buffer=0,25 | 713 → 713 | 0,150 → 0,160 |
| Buffer=0,5 | 650 → 650 | 0,131 → 0,141 |

Tất cả đều vẫn KHÔNG có ý nghĩa thống kê (p>0,05) — không có kết luận nào trong `phase6_news_straddle_backtest_report.md`, `phase6_news_straddle_buffer_entry_report.md` bị lật ngược, chỉ số liệu lệch nhẹ (đã cập nhật trong 2 file đó).

**Rule cần nhớ:** bất kỳ lệnh gọi `trade.PositionClose()`/`OrderDelete()` nào trong EA sau này ĐỀU PHẢI kiểm tra kết quả thật (đếm lại vị thế/lệnh còn tồn tại), KHÔNG được giả định thành công — đặc biệt quan trọng với chiến lược có tần suất sự kiện cao (hàng ngày trở lên), vì rủi ro chồng lấn giữa vị thế orphaned và sự kiện mới tăng mạnh theo tần suất.

**Liên quan:** `analysis/ea_source/NewsStraddleBreakout.mq5`, `analysis/ea_source/LondonFixStraddle.mq5`, `phase6_news_straddle_backtest_report.md`, `phase6_news_straddle_buffer_entry_report.md`, phase-J report (đang soạn)

## [2026-07-12] Quy tắc "không dùng điểm số confidence, chỉ nhãn định tính" (mục 5a điểm 2, market_analysis_method.md) — SUPERSEDED

**Rule cũ (2026-07-10):** cấm Belief Score số học vì "tạo ảo giác chính xác", chỉ cho thấp/trung bình/cao.
**Vì sao phải đổi (Mduc nêu constraint 2026-07-12):** nhãn định tính không đo được calibration — không có con số thì câu hỏi nền tảng "AI đọc thị trường có hơn coin flip không" vĩnh viễn không kiểm chứng được, và Mduc (không có nền trading) đứng trước output trung lập thì thực tế là 50:50.
**Cách sửa:** xác suất chủ quan bucket thô 50/55/60/65/70% (bucket thô chính là cách giữ lại mối lo "ảo giác chính xác" của rule cũ), nhãn bắt buộc "chủ quan, không phải từ backtest", cấm trung lập ngầm nhưng 50% tường minh hợp lệ (= đứng ngoài). Đo calibration qua Nhóm CAL (forward-only). Rule cũ không SAI về mối lo — sai ở chỗ giải pháp (bỏ số) giết luôn khả năng đo lường; giải pháp đúng là số thô + đo.

---

## [2026-07-13] Rule đòn bẩy phase2 mục 9 ngầm giả định ISOLATED — khuyến nghị "chuyển sang ISOLATED" là SAI cho cách trade CROSS+vol-nhỏ của Mduc

**Trạng thái: Proposed.** Sau lệnh thật đầu tiên BINGX-001 (GOLD-USDT short 200x, +6.35 USDT net), tôi phân tích rủi ro thanh lý dùng công thức phase2 mục 9 (`liq_distance ≈ 1/leverage − MMR`) và kết luận "SL 4098.6 chỉ là trang trí vì liq ~4094 ép trước SL; nên chuyển CROSS → ISOLATED". Mduc chỉ ra tôi đã lật ngược logic.

**Nguyên nhân:** công thức `1/leverage − MMR` chỉ đúng cho **margin ISOLATED** — chỉ phần margin cấp riêng cho lệnh ($15) làm collateral, nên liq nằm rất gần entry ở đòn bẩy cao. Với **CROSS**, collateral là **toàn bộ số dư tài khoản (~$200)**, không phải $15: loss cho phép ~$185 → liq cách ~251 điểm ≈ 4336, SL 4098.6 nằm sâu bên trong và **được bảo vệ thật**. Chính ISOLATED mới là chế độ ép liq sớm (~4094 < SL). Tôi áp công thức ISOLATED cho một lệnh CROSS → kết luận ngược.

**Sửa (đã ghi vào `phase2_conviction_risk_sizing.md` mục 9, phần "BỔ SUNG 2026-07-13"):** hai chế độ hợp lệ, không phải "luôn ISOLATED". (a) ISOLATED = trần cứng loss/lệnh nhưng đòn bẩy cao thì liq ép trước SL → phải theo trần `leverage_guard.py`; ở 200x + SL cấu trúc gần như luôn liq trước SL nên tránh. (b) CROSS + vol nhỏ (mặc định Mduc) = SL được bảo vệ, rủi ro kiểm soát bằng **QTY**: qty × SL = risk$ mục tiêu, VÀ qty × gap-xấu-nhất còn sống được so với tài khoản (BINGX-001: gap −$38 × 0.7346 ≈ $28 ≈ 14% của $200 — chấp nhận được). Với CROSS, ràng buộc bắt buộc là size discipline + gap survivability, KHÔNG phải trần đòn bẩy ISOLATED. Trade-off: CROSS bỏ trần cứng loss/lệnh (một chuỗi lệnh xấu/1 gap khổng lồ có thể ăn sâu vào cả tài khoản) → kỷ luật size là tuyến phòng thủ duy nhất. Journal BINGX-001 (post_hoc_reflection) đã sửa tương ứng.

**Bài học tổng quát:** trước khi áp bất kỳ công thức thanh lý/margin nào, xác định chế độ margin (CROSS vs ISOLATED) trước — collateral base khác nhau đổi hoàn toàn vị trí liq.
