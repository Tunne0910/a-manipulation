# BTC — hypotheses cần test (khởi tạo 2026-07-12)

Bản sao vai trò 1-1 của `hypotheses_to_test.md` cho BTC (quy ước `btc_`, plan mục 3b). Kỷ luật y hệt XAUUSD: cơ chế gốc trước, placebo cùng domain (không chỉ permutation-vs-zero — bài học Z5/Z5b/Z6), mọi Confirmed phải user duyệt. Dữ liệu: Binance USDT-M perp BTCUSDT (`data.binance.vision`, từ 2019-09) — xem quyết định `system_architecture_multi_asset_plan.md` mục 6.

## Nhóm 0-BTC — Audit chất lượng dữ liệu (BẮT BUỘC trước mọi nhóm khác)

**Kết quả (2026-07-12, `analysis/audit_btc_group0.py`, Cowork verify chéo số dòng độc lập): PASS toàn bộ.** 0.1: 0 gap/0 trùng/0 OHLC bất thường cả 3 khung (15m 227.808 / 1h 56.952 / 1d 2.373 bar — nhất quán chéo 2.373×96=227.808, ×3=7.119 kỳ funding). 0.2: 4/4 checkpoint ngoài (Yahoo BTC-USD) lệch 0,008-1,65% < 2%. 0.3: checksum 100%. Lưu ý phạm vi: dữ liệu từ **2020-01** (dump Binance bắt đầu, không phải 2019-09 tháng list perp). **Trạng thái: PASS — chờ Mduc duyệt để mở Nhóm A-BTC.**

Bài học XAUUSD: file H1 trước 2017-02-27 thực chất là D1 gắn nhãn nhầm, làm nhiễu toàn bộ Nhóm A lần 1 (xem `rule_corrections.md`). Trước khi chạy bất kỳ test nào:
- **0.1** Kiểm tra khoảng trống timestamp (BTC 24/7 → gap >1 bar là bất thường thật, khác XAUUSD có weekend hợp lệ), bar trùng lặp, OHLC không nhất quán (high < low...).
- **0.2** Đối chiếu ngoài ≥4 checkpoint giá đã biết (VD: đỉnh ~69k 11/2021, đáy ~15.5k 11/2022, halving 4/2024, đỉnh chu kỳ 2025) — cùng cách đã audit `xauusd_h1.csv`.
- **0.3** Verify checksum file tải về khớp `.CHECKSUM` của Binance.

## Nhóm A-BTC — Cấu trúc thời gian của biến động (tương đương Nhóm A XAUUSD)

Lưu ý domain: BTC 24/7, không có giờ mở/đóng sàn — "phiên" chỉ có nghĩa qua ACTOR THẬT (giờ làm việc tổ chức Mỹ/Á, lịch CME, kỳ funding). Mọi kết quả ở đây là chất liệu Tầng 1 (KHI NÀO), KHÔNG phải tín hiệu hướng.

**KẾT QUẢ (2026-07-12, `analysis/test_btc_group_a.py`, dữ liệu 2020-01→2026-07; Cowork verify độc lập: tái tính A1/A2/A4a-volume/A4b khớp đúng, tự chạy bổ sung placebo A2 mà báo cáo gốc thiếu). **Mduc đã duyệt 2026-07-12** — cột "Trạng thái đề xuất" dưới đây là trạng thái CHÍNH THỨC (A1/A2/A4a/A4b Confirmed, A3/A5 Rejected), xem `decision_log.md` [2026-07-12]:**

| Test | Effect size | Placebo | 2 nửa mẫu | Trạng thái đề xuất |
|---|---|---|---|---|
| A1 range Mỹ/Á | **1,347x** (p=3.9e-163) | Thắng cả 4 (1,04-1,26x); DST không đổi kết luận | Cùng hướng, mạnh dần 1,179→1,459x | **Đề xuất Confirmed** |
| A2 volume Mỹ/Á | **1,757x** (p≈0) | Thắng cả 4 (1,15-1,71x — Cowork tự chạy bổ sung; suy giảm đơn điệu theo khoảng cách dịch, placebo ±3h chồng lấn 4/7 giờ nên biên mỏng là tất yếu thiết kế) | Cùng hướng, mạnh dần 1,566→2,015x | **Đề xuất Confirmed** — mạnh nhất nhóm. ⚠️ Số 1,757x TRÙNG NGẪU NHIÊN với 1,762x của XAUUSD A1 (range, đại lượng khác) — KHÔNG phải bằng chứng chéo asset |
| A3 đỉnh/đáy tập trung Mỹ | 29,12% vs kỳ vọng 29,17% (≈0) | — | Nhạy ranh giới ngày: 29,12→28,56→34,50% khi dịch 0/+6h/+12h | **Rejected** — artifact của cách đo (đúng cảnh giác đã ghi sẵn trong đặc tả); p nhỏ chỉ vì n lớn |
| A4a range/volume cuối tuần | **0,642x / 0,593x** (p=1.5e-31 / 1.8e-76) | so trực tiếp weekday | Cùng hướng, mạnh dần | **Đề xuất Confirmed** (cuối tuần yên tĩnh hơn hẳn) |
| A4b tail risk cuối tuần | bar >P99 rơi cuối tuần **12,81%** vs kỳ vọng thời gian 28,57% (p=3.8e-72) | — | — | **Đề xuất Confirmed, chiều NGƯỢC lo ngại gốc** — giả thuyết "thanh khoản mỏng có thể TĂNG rủi ro đuôi" bị bác; tail risk cuối tuần THẤP hơn hẳn, cùng chiều giảm biến động trung bình |
| A5 quanh mốc funding settlement | range 1,006x (p=0,12), volume 1,059x | **THUA placebo** (range placebo 1,010x) | Volume đổi chiều 1,103→0,945x | **Rejected** — không có bằng chứng settlement gây biến động/volume đáng kể |

Ghi chú kỹ thuật: A5 bản chạy đầu có lỗi logic (baseline trùng event → mọi ratio =1,000x) — Claude Code tự phát hiện, sửa baseline thành 6 bar còn lại trong khung 2h quanh mốc, chạy lại. A4a range đo trên bar 1d (0,642x); Cowork đo lại trên 1h ra 0,683x — cùng hướng cùng cỡ, khác biệt do đơn vị đo, không phải lỗi.

**A1-BTC.** Range trung bình mỗi giờ trong khung giờ Mỹ (13:30–20:00 UTC, US equity cash) lớn hơn có ý nghĩa so với khung Á (00:00–07:00 UTC).
- *Cơ chế gốc:* mật độ actor tổ chức (desk Mỹ, ETF flow từ 2024, CME active) — cùng cơ chế A1 XAUUSD nhưng PHẢI chứng minh lại trên domain BTC, không mượn.
- *Kiểm định:* Welch t + Mann-Whitney (mirror `analysis/test_group_a_filtered.py`).
- *Placebo cùng domain:* lặp lại test với các cửa sổ giả cùng độ dài dịch ±3h/±6h (không có câu chuyện actor) — cửa sổ thật phải thắng phân phối cửa sổ giả, không chỉ thắng zero.

**A2-BTC.** Volume thật (Binance có volume + trade count thật, tốt hơn tick_volume proxy của MT5) theo giờ — cao hơn trong khung Mỹ.
- *Cơ chế gốc + placebo:* như A1-BTC.

**A3-BTC.** Đỉnh/đáy trong ngày tập trung vào khung Mỹ vượt mức phân bố đều (chi-square/binomial).
- *Cảnh giác riêng BTC:* "ngày" UTC là ranh giới tuỳ ý với asset 24/7 — chạy lại với ranh giới ngày dịch +6h/+12h; nếu kết luận đổi mạnh theo ranh giới → artifact của cách đo, không phải cơ chế (đúng tinh thần A4-XAUUSD chưa đóng).

**A4-BTC.** Cuối tuần (Sat/Sun UTC): range và volume thấp hơn ngày thường có ý nghĩa; NHƯNG tail risk (bar range >P99) có khác biệt không?
- *Cơ chế gốc:* actor TradFi vắng mặt → thanh khoản mỏng — mỏng có thể vừa giảm biến động trung bình vừa TĂNG biến động đuôi. 2 câu hỏi tách biệt, không gộp.

**A5-BTC.** Quanh 3 mốc funding settlement (00:00/08:00/16:00 UTC): volume/biến động ±15 phút quanh mốc cao hơn baseline cùng giờ.
- *Cơ chế gốc:* actor thật điều chỉnh vị thế né/ăn funding — cơ chế RIÊNG của perp, không có analog XAUUSD [EMPIRICAL API: interval 8h, verify 2026-07-12].
- *Placebo cùng domain:* so với các mốc giả 04:00/12:00/20:00 UTC (cùng cách đều 8h, không có settlement).

## Nhóm B-BTC — Cấu trúc swing/fractal M15 (mở 2026-07-12, sau khi Nhóm A duyệt xong)

Mục đích: phục vụ trực tiếp Tầng 3 discretionary + SL cấu trúc — thứ hệ thống thật sự dùng. Thứ tự có chủ đích: B1 trước (câu hỏi feasibility — nếu fail thì cả nhánh swing M15 BTC trên $200 phải xét lại trước khi tốn công thêm), B2 là hypothesis thật duy nhất, B3 chỉ là calibration.

**B1-BTC (descriptive + gate, KHÔNG phải hypothesis hướng).** Bản đồ SL cấu trúc M15: phân phối khoảng cách từ giá tới swing gần nhất (fractal `analysis/swing_utils.py`) theo % giá; ghép `analysis/btc_cost_gate.py` + granularity BingX (min 0,0001 BTC) → % setup qua được ngân sách risk Mức1/2/3/$15 trên vốn $200, và phân phối `required_gross_R` ở hold 1/3/10 ngày.
- *Vai trò:* mirror đúng `analysis/test_bingx_cost_feasibility.py` (XAUUSD, N=9.796) — trả lời "swing M15 BTC có THỰC THI nổi trên $200 không" bằng số, trước khi bàn tiếp bất kỳ thứ gì.
- *Kèm:* thống kê nhịp swing (median khoảng cách $/%, thời gian giữa 2 swing) — chất liệu cho người đọc Tầng 3.

**B2-BTC (hypothesis thật, có placebo).** Sau khi swing M15 bị phá (`broken_at`), hành vi giá k bar tiếp theo (forward return, MFE/MAE) có khác biệt hệ thống so với baseline không — đo CẢ 2 chiều (tiếp diễn vs đảo), KHÔNG giả định trước chiều nào.
- *Cơ chế gốc:* cụm stop/phản ứng actor quanh mức cấu trúc — chính là cơ chế mà XAUUSD đã test và REJECT lõi liquidity-sweep (E1/G1). Nguyên tắc số 0: kết quả XAUUSD không tự động áp sang, phải test độc lập, và Reject cũng là kết quả có giá trị ngang Confirm.
- *Placebo cùng domain:* mức giả đặt ở cùng khoảng cách % nhưng KHÔNG phải điểm fractal, matched theo thời điểm/volatility — hiệu ứng thật phải thắng phân phối placebo.
- *Guard Z7:* trim outlier top 1%/5%, 2 nửa mẫu, phân bố theo năm — cả 3 phải cùng sạch mới đáng đề xuất.

**B3-BTC (calibration, không phải test).** Hằng số volatility tercile cho BTC M15/H4/D1 (analog `MEAN_VOL_HIST`/`STD_VOL_HIST` của `context_snapshot.py`) — chuẩn bị cho việc mở rộng context snapshot sang BTC. Bắt buộc ghi `constants_calculated_on` + disclaimer threshold-expiry (bài học filter drift).

**KẾT QUẢ NHÓM B (2026-07-12, `analysis/test_btc_group_b.py`; Cowork verify: đọc code xác nhận không look-ahead — B1 tái dùng helper `nearest_unbroken` i≤t-2 đã verify của XAUUSD, B2 break sớm nhất chỉ có thể xảy ra tại i+3 do chính định nghĩa fractal; tái tính độc lập B1 median SL 0,483%/P95/nhịp swing khớp; tự chạy lại toàn bộ b2 lấy bảng gốc):**

**Mduc đã duyệt 2026-07-12** (xem `decision_log.md`): B1 **Confirmed**; B2 **Confirmed như hiện tượng / Rejected như edge khai thác**; B3 calibration. Chi tiết:

- **B1 — PASS, Confirmed (bản đồ ràng buộc):** SL cấu trúc M15 median 0,48% giá (P95 ~2,3%); granularity BingX KHÔNG bao giờ là nút thắt (100% sizing được mọi Mức — khác hẳn Exness/XAUUSD); ràng buộc thật là MARGIN ở leverage 20x: Mức1 96,6% / Mức2 91,4% / Mức3 85,9% / $15 chỉ 60,0% feasible. Sàn chi phí: `required_gross_R` median ~1,4-2,0R (hold 1-10 ngày). Nhịp swing: swing mới mỗi ~6 bar (1,5h), ~0,28-0,30% giữa 2 swing cùng loại.
- **B2 — hiệu ứng THẬT nhưng chiều là BOUNCE, và không khai thác nổi standalone.** ⚠️ **Sửa diễn giải so với prose báo cáo Claude Code** (prose ghi "downside-momentum" — SAI so với chính bảng số của script): phá-ĐÁY M15 → giá bật NGƯỢC LÊN có hệ thống, mạnh hơn placebo (continuation return thật -0,00052/-0,00078/-0,00193 ở 1h/4h/1d vs placebo -0,00002/-0,00024/-0,00084; p=0,0000/0,042/0,061; 71% năm cùng dấu, sống qua trim 1%/5% + 2 nửa mẫu). Quy ra R: ~0,40R ở 1d — DƯỚI XA sàn chi phí 1,4-2R của B1 → **đề xuất: Confirmed như HIỆN TƯỢNG (bounce sau phá đáy, chất liệu đọc Tầng 3), Rejected như edge khai thác standalone.** Phá-ĐỈNH: không có hiệu ứng gì (p=0,19-0,47). Ghi chú domain: cùng HỌ hiện tượng sweep-bounce mà XAUUSD đã Reject khai thác (E1/G1) — 2 kết luận độc lập trên 2 asset, không phải copy.
- **B3 — hằng số tercile đã tính** (toàn mẫu + 2023-2026, kèm `constants_calculated_on`) — calibration, không Confirm/Reject; số nằm trong output `python test_btc_group_b.py b3`, chỉ tích hợp vào context snapshot khi có quyết định riêng.

## Chưa mở — chỉ sau khi Nhóm B-BTC xong

Tương quan macro (DXY/lợi suất/ETF flow), funding rate như tín hiệu. Không mở song song — tránh lặp lỗi "test rộng, xác nhận mỏng".
