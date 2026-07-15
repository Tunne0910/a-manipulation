# Điều tra chênh lệch p=0,00000 (Python) vs p=0,174 (MQL5 thật) — 2026-07-04

**Trạng thái: Proposed.** Đã làm cả 2 việc theo yêu cầu. Kết luận trung thực: **~13-17% khoảng chênh $1.721,78 giải thích được (spread + slippage entry), ~83-87% CÒN LẠI CHƯA XÁC ĐỊNH ĐƯỢC nguyên nhân.** EA vẫn CHƯA gắn demo.

---

## Việc 1 — Thử sync tick thật, so Model=3 vs Model=0

### 1a. Model=3 xác nhận KHÔNG chạy được qua `/config` CLI — không phải do thiếu dữ liệu

Thử **3 khoảng thời gian khác nhau**, cả 3 đều thất bại **giống hệt nhau** (`"math calculations test mode means no history and no symbol info for XAUUSDm"`, ATR handle fail, OnInit trả về lỗi ngay lập tức, không tốn thời gian xử lý):
- Full range 2017-2026 (báo cáo trước).
- Ngắn gần đây: 2026-05-01 → 2026-07-04 (2 tháng).
- **Mới thêm lần này:** 2026-01-01 → 2026-07-04 (6 tháng) — vẫn thất bại y hệt.

**Bằng chứng loại trừ "thiếu dữ liệu":** dùng trực tiếp `mt5.copy_ticks_range()` (Python API) cho đúng khoảng 2026-01-01→2026-07-04 — **lấy được 54.405.851 tick thật** (tick đầu 2026-01-01 lúc 21:25 UTC, tick cuối 2026-07-03 23:59:59 UTC — phủ đúng, đủ, liên tục). **Dữ liệu tick THẬT tồn tại và truy cập được ở tầng broker/server — vấn đề nằm ở cơ chế đồng bộ lịch sử NỘI BỘ của Strategy Tester khi chạy qua `/config` (headless), không phải do server thiếu dữ liệu.** Không tìm ra cách khắc phục cụ thể trong phiên này (có thể cần tương tác GUI History Center thủ công, ngoài khả năng tự động hóa hiện có).

### 1b. Phương án thay thế: mô phỏng lại bằng tick THẬT trực tiếp trong Python

Vì Model=3 không chạy được, viết `analysis/realtick_reconstruction.py` — mô phỏng LẠI CHÍNH XÁC logic entry/exit của EA (bracket buy-stop/sell-stop, K bar chờ, SL=2×ATR Wilder, N bar thoát) nhưng dùng **tick thật 100%** (không phải OHLC giả lập) cho 42 sự kiện trong khoảng 2026-01-01→2026-07-04. Quy ước khớp lệnh chuẩn: buy-stop khớp khi ASK≥range_high, sell-stop khớp khi BID≤range_low, đóng BUY tại BID, đóng SELL tại ASK.

**Kết quả (38/42 sự kiện khớp lệnh, 2 hết hạn không khớp):**

| Chỉ số | Giá trị |
|---|---|
| **Slippage entry TB (đo TRỰC TIẾP trên tick thật)** | **$+0,107** (median $+0,071, min $0,00, max $+0,42) |
| PnL TB/lệnh (trước spread/swap) | $+4,57 |
| Tổng PnL 38 lệnh | $+173,75 |
| Tỷ lệ SL/hết N bar | 7 SL / 31 hết N bar |

**Điểm quan trọng về slippage: LUÔN LUÔN bất lợi hoặc bằng 0 (min=$0,00), KHÔNG BAO GIỜ có lợi** — đúng bản chất lệnh chờ dưới Market execution (đã nêu ở `slippage_verification_report.md`), giờ có con số THẬT thay vì suy luận gián tiếp.

### 1c. So sánh Model=0 vs tick thật trên CÙNG khoảng — KHÔNG lệch nhiều như nghi ngờ ban đầu

| Nguồn | Số lệnh | Tổng PnL | PnL TB/lệnh |
|---|---|---|---|
| Model=0 (tick giả lập từ OHLC) | 37 | $258,76 | ~$6,99 |
| **Tick thật (Python reconstruction)** | 38 | $173,75 | **$4,57** |

Chênh lệch có thật ($6,99 vs $4,57, ~35%) nhưng **CÙNG dấu, CÙNG bậc độ lớn, KHÔNG đảo chiều kết luận** — cả 2 đều dương, khiêm tốn. **Đây là bằng chứng làm YẾU ĐI (không loại trừ hoàn toàn) giả thuyết hàng đầu trước đó ("Model=0 suy diễn sai thứ tự chạm high/low nên là nguyên nhân chính")** — nếu Model=0 thực sự sai lệch nghiêm trọng, kỳ vọng sẽ thấy sụt giảm mạnh tương tự pattern p=0,00000→p=0,174 ngay ở mẫu 6 tháng này, nhưng không quan sát được điều đó. **Lưu ý quan trọng: mẫu chỉ 37-38 lệnh, một cửa sổ 6 tháng — không đủ để kết luận chắc chắn cho toàn bộ 9,5 năm, chỉ là 1 điểm dữ liệu bổ sung.**

## Việc 2 — Chi phí giao dịch thật thay vì $0,24 cố định

### 2a. Ưu tiên 1 (spread thật từng bar sự kiện) — LOẠI, có bằng chứng cụ thể

Kiểm tra trực tiếp trường `spread` trong `data/xauusd_h1.csv` tại 759 bar sự kiện thật (2017-2026) so với 5.000 bar ngẫu nhiên:

| | Spread TB | Median | Mode |
|---|---|---|---|
| Tại bar sự kiện | 212,6 điểm | 200 | 200 |
| Ngẫu nhiên (control) | 214,5 điểm | 200 | 200 |

**Gần như GIỐNG HỆT nhau — không có dấu hiệu giãn nở thật lúc tin ra trong dữ liệu lịch sử này.** Khớp với phát hiện cũ ở `spread_verification_report.md` (trường `spread` trong CSV lịch sử là giá trị mặc định broker ghi lại, không phải spread thật đo được lúc đó). **Kết luận: không dùng được Ưu tiên 1, chuyển hẳn sang Ưu tiên 2.**

### 2b. Ưu tiên 2 — sensitivity 2,5x và 3x, chạy lại ĐÚNG cấu hình tạo ra 440 lệnh/$2.076,83

`analysis/spread_sensitivity_rerun.py` — copy nguyên hàm `straddle_with_sl()` (không đổi logic) từ 2 file gốc, chỉ đổi `LIVE_SPREAD_DOLLAR`. Xác nhận đúng cấu hình gốc trước khi đổi: NFP/CPI/FOMC (K=2,N=10,SL=2,0×ATR) n=137 + Claims (K=1,N=1,SL=2,0×ATR) n=303 = **440 lệnh, $2.076,83** — khớp chính xác 100% số liệu gốc.

| Mức spread | Tổng PnL (440 lệnh) | Ăn mòn so với $0,24 | % của $2.076,83 |
|---|---|---|---|
| $0,24 (gốc) | $2.076,83 | — | — |
| $0,60 (2,5x) | $1.918,43 | **$158,40** | 7,6% |
| $0,72 (3x) | $1.865,63 | **$211,20** | 10,2% |

**Khớp gần như chính xác với ước tính sơ bộ của Cowork ($150-200) trong `decision_log.md`.**

**Permutation test vẫn giữ nguyên p=0,00000 kể cả ở mức 3x spread** (20.000 lần hoán vị) — xác nhận: chi phí spread giãn nở lúc tin ra **KHÔNG đủ giải thích việc mất ý nghĩa thống kê** (p=0,00000 → p=0,174), dù có đóng góp thật vào phần PnL $ mất đi.

## Tổng hợp — còn lại bao nhiêu chưa giải thích được

```
Khoảng chênh cần giải thích: $2.076,83 (Python) − $355,05 (MQL5 thật) = $1.721,78

Đã giải thích:
- Swap + commission (báo cáo Cowork trước):        $48,18   (2,8%)
- Spread giãn nở lúc tin (3x, mức trần):           $211,20  (12,3%)
- Slippage entry thật (ước lượng ngoại suy tho:
  $0,107/lệnh × 694 lệnh, CHƯA đo trực tiếp cho
  toàn bộ 9,5 năm, chỉ đo được 38 lệnh/6 tháng):    ~$74,26  (4,3%)
                                                     --------
Tổng đã giải thích (tối đa, cộng dồn thô):          ~$333,64 (19,4%)

CÒN LẠI CHƯA XÁC ĐỊNH ĐƯỢC:                         ~$1.388  (80,6%)
```

**Không tự chọn 1 giả thuyết rồi coi là đã xác nhận.** Giả thuyết hàng đầu trước đó ("Model=0 mô phỏng sai") **bị làm yếu đi** bởi phát hiện mục 1c (Model=0 và tick thật cho kết quả cùng bậc trên mẫu 6 tháng) — không bị loại hoàn toàn (mẫu quá nhỏ để loại hẳn) nhưng không còn là ứng viên hàng đầu rõ ràng.

**Hướng điều tra tiếp theo đề xuất (chưa làm, cần Cowork/Mduc quyết định ưu tiên):**
1. **Giả thuyết mới nổi lên từ dữ liệu:** 254 lệnh "thêm" của MQL5 thật (694−440) đến từ việc phân giải đúng thứ tự chạm giá trong bar (thay vì huỷ bảo thủ như bar-level Python) — nhưng đúng theo logic, những sự kiện có CẢ 2 mức đều bị chạm gần nhau trong thời gian ngắn (mà bar-level phải huỷ vì "ambiguous") lại chính là những sự kiện có xu hướng ĐẢO CHIỀU NHANH — nên bên "thắng" (khớp trước) trong các trường hợp này nhiều khả năng cũng dễ bị dính SL/hoà vốn hơn trung bình. Đây là khác biệt CƠ CHẾ THẬT (không phải bug), nhưng CHƯA kiểm chứng trực tiếp — cần so sánh PnL của riêng nhóm "254 lệnh thêm" (không có trong tập 440 gốc) với nhóm "lệnh trùng cả 2 phương pháp" để xác nhận hay bác bỏ.
2. Mở rộng `realtick_reconstruction.py` sang toàn bộ 9,5 năm (không chỉ 6 tháng) nếu tick thật vẫn còn đủ xa (cần kiểm tra độ sâu lịch sử tick thật của broker cho XAUUSDm — nghi ngờ không phủ hết 2017, cần verify trước khi đầu tư công sức).
3. Đối chiếu ATR MQL5 built-in `iATR` thực tế dùng trong lúc backtest (không phải tính lại bằng Python) với công thức Wilder thủ công, để loại trừ hoàn toàn khả năng có sai khác cách tính dù đã ước lượng bằng tay là không phải nguyên nhân chính.

## Ràng buộc — vẫn giữ nguyên

**EA vẫn CHƯA gắn vào chart demo/live, AutoTrading vẫn CHƯA bật.** Không chạm tài khoản $200 thật. Chờ Cowork xem xét báo cáo này trước khi quyết định bước tiếp theo.

## File liên quan

- `analysis/realtick_reconstruction.py`, `analysis/realtick_reconstruction_results.csv` — mô phỏng tick thật
- `analysis/spread_sensitivity_rerun.py` — sensitivity spread 2,5x/3x
- `data/xauusd_h1.csv` (trường `spread`) — kiểm tra Ưu tiên 1
