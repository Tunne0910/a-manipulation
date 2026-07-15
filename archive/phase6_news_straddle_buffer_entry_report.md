# Buffer-entry (ATR buffer) cho NewsStraddleBreakout — KHÔNG phục hồi được ý nghĩa thống kê

> **CẬP NHẬT 2026-07-05:** phát hiện và sửa 1 bug thật trong EA (`trade.PositionClose()` thất bại im lặng lúc ~21:00 UTC, không kiểm tra trước khi chuyển state) — xem `rule_corrections.md` entry [2026-07-05]. Đã verify lại cả 2 mức buffer: buffer=0,25 p 0,150→0,160 (n=713 không đổi), buffer=0,5 p 0,131→0,141 (n=650 không đổi) — **kết luận Reject bên dưới KHÔNG đổi**, cả 2 mức vẫn không đạt ý nghĩa thống kê. Giữ nguyên nội dung gốc bên dưới để tham khảo lịch sử.

**Trạng thái: Proposed — kết luận Reject cho hướng buffer-entry.** Đúng theo ràng buộc đã đặt trước (`prompt_claude_code_test_buffer_entry.md`): buffer 0,25 VÀ 0,5 đều KHÔNG cho kết quả thật có ý nghĩa thống kê → dừng lại, không thử thêm biến thể nào trên domain tin tức nữa.

---

## 1. Đã làm

- Sửa `analysis/ea_source/NewsStraddleBreakout.mq5`: thêm `InpEntryBufferATRMult` — bracket đặt tại `rangeHigh + buffer` / `rangeLow − buffer` (buffer = mult × ATR(14) tại bar sự kiện), thay vì đúng tại range. Compile 0 lỗi/0 cảnh báo.
- Backtest **Model=0, toàn bộ 2017-2026** cho buffer=0,25 và buffer=0,5 (dùng đúng phương pháp Comment-field đã kiểm chứng trước).
- Verify bằng **tick thật 2026-01→2026-07** (giới hạn cứng lịch sử tick đã xác nhận trước đó — `analysis/realtick_reconstruction_buffer.py`).
- Permutation test (20.000 lần, sign-flip) trên kết quả THẬT (không phải bar-level) cho cả 2 mức.

## 2. Kết quả — bảng chính

| Nguồn | Buffer | n lệnh | PnL TB/lệnh | Tổng PnL | Permutation p |
|---|---|---|---|---|---|
| MQL5 thật, Model=0, 9,5 năm | 0 (gốc) | 694 | $+0,581 | $403,23 | **0,174** |
| MQL5 thật, Model=0, 9,5 năm | 0,25 | 713 | $+0,635 | $453,07 | **0,150** |
| MQL5 thật, Model=0, 9,5 năm | 0,5 | 650 | $+0,693 | $450,31 | **0,131** |
| Tick thật, 6 tháng (2026-01→07) | 0,25 | 33 | $+12,558 | $414,40 | 0,115 |
| Tick thật, 6 tháng (2026-01→07) | 0,5 | 25 | $+17,125 | $428,13 | 0,108 |

**So sánh với bảng pilot bar-level của Cowork (KHÔNG đáng tin, chỉ để đối chiếu mức độ thổi phồng):** bar-level báo buffer=0,5 cho PnL TB $+1,72, p=0,00615 (có ý nghĩa) — con số THẬT (Model=0) chỉ $+0,693, p=0,131 (KHÔNG có ý nghĩa). Đây là mức thổi phồng ~2,5 lần về PnL và mất hoàn toàn ý nghĩa thống kê — **đúng loại sai lệch bar-level-vs-thật đã xảy ra với I3 gốc, xác nhận lại 1 lần nữa rằng phương pháp bar-level KHÔNG đáng tin cho chính dạng chiến lược này** (dù đã cải thiện đáng kể so với I3 gốc: buffer=0,5 chỉ còn 8,2% "cả 2 chạm 1 bar" so với 42,5% của bản gốc).

## 3. Diễn giải (lăng kính thị trường + vật chất — market-truth)

- **Xu hướng đúng hướng, nhất quán:** buffer càng lớn → PnL/lệnh càng cao, p-value càng nhỏ dần (0,174 → 0,150 → 0,131) — xác nhận cơ chế "giảm tỷ lệ đảo chiều nhanh" có tác dụng THẬT, không phải ngẫu nhiên. Đây là tín hiệu domain-2 (thị trường) đúng hướng.
- **Nhưng chưa đủ mạnh để vượt ngưỡng ý nghĩa** — ngay cả ở mẫu lớn nhất, đáng tin nhất (Model=0, 9,5 năm, n=650-713), p vẫn ở mức 0,13-0,15, còn xa ngưỡng 0,05 thông thường.
- **Mẫu tick thật 6 tháng (n=25-33) cho PnL/lệnh cao hơn hẳn** ($12,56-$17,13 so với $0,58-$0,69 của mẫu 9,5 năm) — theo đúng kỷ luật bằng chứng (market-truth phần A: không được để mẫu nhỏ hơn, đẹp hơn ghi đè lên mẫu lớn hơn, đáng tin hơn), **KHÔNG dùng con số 6 tháng này làm căn cứ kết luận** — chỉ là 1 cửa sổ thời gian có thể trùng regime thuận lợi (đã quan sát hiện tượng tương tự ở báo cáo trước: cùng 6 tháng này, bản gốc buffer=0 cũng cho PnL/lệnh ~$7 thay vì $0,58 của toàn bộ 9,5 năm). Mẫu 9,5 năm (Model=0) vẫn là căn cứ chính.

## 4. Kết luận — Reject hướng buffer-entry, đóng domain tin tức (Nhóm I) theo đúng ràng buộc đã đặt trước

**Cả buffer=0,25 VÀ buffer=0,5 đều KHÔNG cho kết quả thật có ý nghĩa thống kê** (p=0,150 và p=0,131 trên mẫu lớn nhất/đáng tin nhất). Đúng theo ràng buộc đã tự đặt trước khi làm việc này ("đây là LẦN THỬ CUỐI... nếu buffer 0,25 VÀ 0,5 đều KHÔNG cho kết quả thật có ý nghĩa thống kê, dừng lại, không thử thêm biến thể nào nữa trên domain này") — **dừng lại, không thử thêm giá trị buffer khác, không thử thêm biến thể entry khác trên domain tin tức vĩ mô (Nhóm I).**

Domain tin tức (I2 — biến động mở rộng quanh tin) vẫn Confirmed rất mạnh về mặt CƠ CHẾ (p<1e-100) — chỉ riêng CÁCH KHAI THÁC bằng bracket order (dù đặt sát range hay có buffer) chưa tìm được thiết kế nào vượt qua kiểm định thật. Đây là ranh giới domain/pattern/constraint kinh điển (market-truth domain-2): cơ chế hệ thống có thật, nhưng constraint cụ thể (entry design) chưa tìm ra cách khai thác đủ tốt.

## Ràng buộc

**Vẫn CHƯA gắn demo/live.** EA hiện tại (`NewsStraddleBreakout.mq5` với `InpEntryBufferATRMult` mặc định 0, tương đương hành vi gốc) không thay đổi khuyến nghị deploy — vẫn KHÔNG nên demo/live cho tới khi có domain khác vượt qua kiểm định.

## File liên quan

- `analysis/ea_source/NewsStraddleBreakout.mq5` (đã thêm `InpEntryBufferATRMult`)
- `analysis/news_straddle_buffer_0p25.htm`, `analysis/news_straddle_buffer_0p5.htm`
- `analysis/realtick_reconstruction_buffer.py`, `analysis/realtick_reconstruction_buffer_0p25_results.csv`, `..._0p5_results.csv`
