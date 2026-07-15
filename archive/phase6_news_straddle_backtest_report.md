# EA "NewsStraddleBreakout" — code hóa + backtest Strategy Tester (2026-07-04)

> **CẬP NHẬT 2026-07-05:** phát hiện và sửa 1 bug thật (`trade.PositionClose()` có thể thất bại im lặng lúc ~21:00 UTC hàng ngày, EA cũ không kiểm tra trước khi chuyển state) — xem `rule_corrections.md` entry [2026-07-05]. Đã verify lại: n 694→696, permutation p 0,174→0,181 — **kết luận của báo cáo này (KHÔNG khớp Python, chưa demo) KHÔNG đổi**, chỉ số liệu lệch nhẹ. Giữ nguyên nội dung gốc bên dưới để tham khảo lịch sử.

**Trạng thái: Proposed.** EA đã compile sạch (0 lỗi/0 cảnh báo) và backtest thật trong Strategy Tester, nhưng kết quả permutation test **KHÔNG khớp** với con số Python đã báo (p=0,00000) — xem mục 4, đây là phát hiện quan trọng nhất của báo cáo này, cần Cowork xem xét trước bất kỳ bước tiếp theo nào. **EA CHƯA được gắn vào chart demo, CHƯA bật AutoTrading** (đúng yêu cầu mục 4 của đặc tả) — chờ Cowork review code.

---

## 1. Xác nhận hiểu đặc tả (trước khi code)

- **Trigger:** thời điểm lên lịch trước (giờ công bố NFP/CPI/FOMC/Jobless Claims), không phải price-action.
- **Entry:** tại bar sự kiện, đặt đồng thời buy-stop tại high + sell-stop tại low của bar NGAY TRƯỚC bar sự kiện, lot cố định 0,01. Cửa sổ chờ K bar (K=2 macro, K=1 Claims). Bên nào khớp trước → hủy bên kia ngay. Hết K bar không bên nào khớp → hủy cả 2. Cả 2 cùng khớp → hủy cả 2, không tính là lệnh.
- **Exit:** SL = giá vào ∓ 2,0×ATR(14) tại bar sự kiện (không nhìn trước), không có TP cố định — giữ tới khi chạm SL hoặc hết N bar kể từ bar VÀO LỆNH (N=10 macro, N=1 Claims) thì đóng tại giá thị trường.
- **Risk:** lot cố định 0,01 (không risk-based sizing, khác GoldFadeBreakout). Không mở lệnh mới khi đang có lệnh/đang chờ — đảm bảo bằng state machine tuần tự (IDLE→PENDING→INTRADE→IDLE), không cần input riêng.
- **Safety net mới:** spread tại bar sự kiện > 1000 điểm → hủy, không giao dịch sự kiện đó.

## 2. Code

- File chính: [`analysis/ea_source/NewsStraddleBreakout.mq5`](analysis/ea_source/NewsStraddleBreakout.mq5) (423 dòng, cũng đã copy vào `MQL5/Experts/NewsStraddleBreakout/NewsStraddleBreakout.mq5` trong data folder terminal để compile/backtest).
- File sự kiện: `analysis/gen_news_events.py` sinh `data/news_events.csv` (2354 dòng, dùng lại đúng logic ET→UTC DST-aware của `gen_news_blackout.py`), copy vào `Common/Files/NewsStraddleBreakout/` cho Strategy Tester đọc (đúng bài học FILE_COMMON từ GoldFadeBreakout).
- Compile: **0 lỗi, 0 cảnh báo** (MetaEditor64 CLI).

### 2 bug phát hiện và sửa trong lúc code (đã ghi `rule_corrections.md`)

1. **Trùng bar giữa CPI/NFP và Jobless Claims** — đặc tả giả định "không chồng lấn" nhưng thực tế 29/797 sự kiện (3,6%) trùng bar H1 (CPI hay rơi Thứ Năm = ngày Claims). **Đã hỏi bạn trực tiếp trước khi code** — quyết định: ưu tiên NFP/CPI, bỏ Claims tuần đó.
2. **Backlog sự kiện quá cũ** — file sự kiện có NFP từ 1955, CPI từ 1949 (xa hơn nhiều so với FromDate backtest 2017-02-27). Lần chạy đầu, EA "kích hoạt" toàn bộ backlog lịch sử này ngay ở bar đầu backtest (funnel counter `events_total=2354` = gần như toàn bộ file, thay vì ~763 sự kiện thật trong khoảng test) — dùng sai giá bar đầu cho hàng trăm sự kiện quá khứ. Phát hiện qua đối chiếu funnel counter, không phải qua "thấy kết quả đẹp nên tin". Đã sửa bằng cơ chế fast-forward (`InpStaleEventHours`, mặc định 48h) bỏ qua âm thầm các sự kiện quá cũ so với bar hiện tại.

## 3. Backtest Strategy Tester

**Vấn đề với Model=3 ("Every tick based on real ticks") — không dùng được trong môi trường này:**

Đặc tả yêu cầu Model=3, nhưng thử cả 2 lần đều thất bại giống hệt nhau (`"math calculations test mode means no history and no symbol info for XAUUSDm"`, ATR handle không tạo được, EA dừng ngay ở OnInit):
- Lần 1: full range 2017-2026.
- Lần 2 (kiểm tra riêng để loại trừ nguyên nhân "dữ liệu cũ không có"): range ngắn gần đây 2026-05-01→2026-07-04 — **VẪN THẤT BẠI Y HỆT.**

Vì thất bại cả với range ngắn gần đây, nguyên nhân nhiều khả năng là lịch sử tick THẬT chưa từng được đồng bộ cho XAUUSDm trên terminal này (khác với H1/M1/M5 OHLC vốn tự động sync theo yêu cầu) — và chế độ CLI `/config` không tự kích hoạt việc tải này. Đặc tả cho phép "nếu có" — đã thử **Model=0 ("Every tick", tick giả lập từ OHLC, KHÔNG dùng open-prices-only bị cấm)** làm phương án thay thế tốt nhất có thể — verify hoạt động đúng (có slippage giả lập thật, ví dụ lệnh đặt 4072,379 khớp tại 4072,398).

**Kết quả full range 2017-02-27 → 2026-07-04, Model=0, H1 XAUUSDm:**

| Chỉ số | Giá trị |
|---|---|
| Total Trades | 694 |
| Total Net Profit | $355,05 |
| Profit Factor | 1,14 |
| Sharpe Ratio | 1,72 |
| Expected Payoff | $0,51/lệnh |
| Balance Drawdown Max | $294,62 (2,94%) |
| Short/Long (thắng %) | 343 (40,52%) / 351 (41,60%) |
| Funnel | events_total=763, skipped_stale=1591, skipped_spread=2, pending_expired=15, both_filled_voided=1, actual_entries=693 |

**Permutation test (module `analysis/permutation_test.py`, 20.000 lần hoán vị, seed=42):**

```
real_total=403,23 (chênh nhẹ so với Net Profit $355,05 - có thể do commission/swap không nằm trong cột "profit" của deal, chưa điều tra sâu)
p_value = 0,17395
p5 = -686,11, p95 = 687,61
```

## 4. PHÁT HIỆN QUAN TRỌNG NHẤT — permutation test KHÔNG khớp với Python

**Python (Cowork, `hypotheses_to_test.md` I7) báo: permutation test p=0,00000, PnL ròng $2.076,83, 440 lệnh.**
**MQL5 Strategy Tester (report này): permutation test p=0,174 — KHÔNG có ý nghĩa thống kê, PnL ròng $355,05, 694 lệnh.**

Đây không phải chênh lệch nhỏ do làm tròn — là khác biệt về KẾT LUẬN (có edge thật vs không phân biệt được với nhiễu ngẫu nhiên). Tôi **KHÔNG** tự kết luận nguyên nhân (chưa đủ căn cứ để khẳng định), chỉ nêu các giả thuyết khả dĩ để Cowork/Mduc xem xét cùng:

- **Số lệnh khác nhau đáng kể (694 vs 440, +58%)** — đã điều tra riêng, có lời giải hợp lý: viết `analysis/crosscheck_news_straddle_entries.py` (bar-level approximation độc lập trên cùng dữ liệu H1 CSV, KHÔNG mô phỏng fill lệnh chờ thật mà chỉ kiểm tra high/low bar có chạm mức hay không) cho ra **417 lệnh** — gần với 440 của Python hơn nhiều so với 694 của MQL5 thật. Phân rã theo loại: NFP 39, CPI 57, FOMC 34, Claims 287 (bar-level). Điểm khác biệt cốt lõi: kiểm tra bar-level không biết THỨ TỰ giá chạm 2 mức trong 1 bar → phải hủy bảo thủ mọi trường hợp "cả 2 mức đều bị chạm trong bar" (326/797 sự kiện bị hủy kiểu này ở bar-level!), trong khi Strategy Tester thật mô phỏng đúng ĐƯỜNG ĐI GIÁ trong bar nên phân biệt được bên nào khớp trước → ít bị hủy hơn nhiều (chỉ 1/763 bị hủy kiểu "cả 2 cùng khớp"). **Đây có thể là lý do chính đáng khiến 694 > 440 — MQL5 thật có lẽ CHÍNH XÁC HƠN, không phải bug.**
- Nhưng số lệnh nhiều hơn không giải thích được tại sao PnL/p-value lại XẤU ĐI nhiều đến vậy (p=0,00000 → p=0,174). Các khả năng khác CHƯA kiểm tra: (a) công thức ATR MQL5 built-in (Wilder smoothing chuẩn) có thể khác cách Python tính ATR dùng cho SL, dẫn tới SL đặt sai chỗ trên diện rộng; (b) cơ chế mô phỏng fill lệnh chờ thật (kể cả ở Model=0 giả lập) có slippage tại điểm khớp mà Python có thể chưa mô phỏng đúng mức; (c) 254 lệnh "thêm" (694-440) có thể chủ yếu là các lệnh Claims tần suất cao, biên độ nhỏ, kéo trung bình PnL/lệnh xuống.
- **Chưa đủ thời gian trong phiên này để điều tra sâu hơn** — báo cáo trung thực, không tự chọn 1 giả thuyết rồi coi là đã xác nhận.

## 5. Việc CHƯA làm — đúng yêu cầu mục 4 của đặc tả

- **EA CHƯA được gắn vào bất kỳ chart demo/live nào.** Chưa bật AutoTrading. Không chạm tài khoản $200 thật ở bất kỳ bước nào.
- Chờ Cowork đọc code (`analysis/ea_source/NewsStraddleBreakout.mq5`) và đặc biệt xem xét mục 4 (chênh lệch permutation test) trước khi quyết định bước tiếp theo — có thể là: (a) điều tra thêm nguyên nhân chênh lệch trước khi deploy demo, hoặc (b) nếu Cowork xác nhận 694 lệnh/p=0,174 vẫn đáng tin và muốn tiếp tục checkpoint CPI 2026-07-14 dù p không còn <0,05, hoặc (c) dừng lại xem xét lại toàn bộ Nhóm I.

## File liên quan

- `analysis/ea_source/NewsStraddleBreakout.mq5` — mã nguồn EA
- `analysis/gen_news_events.py`, `data/news_events.csv` — sinh lịch sự kiện
- `analysis/crosscheck_news_straddle_entries.py` — đối chiếu độc lập bar-level
- `rule_corrections.md` entry [2026-07-04] — 2 bug đã sửa
- Report gốc Strategy Tester: `news_straddle_model0_full_backtest.htm` (trong data folder terminal, chưa copy vào project - có thể copy nếu Cowork cần xem trực tiếp)
