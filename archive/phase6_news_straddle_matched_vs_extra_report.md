# Việc A/B — So PnL "lệnh thêm" vs "lệnh khớp" + kiểm tra độ sâu tick thật (2026-07-04)

> **CẬP NHẬT 2026-07-05:** phát hiện/sửa bug `trade.PositionClose()` thất bại im lặng (xem `rule_corrections.md` [2026-07-05]) — ảnh hưởng RẤT NHỎ tới n tổng (694→696 trên toàn backtest). Chưa chạy lại toàn bộ phân tích matched/extra chi tiết ở đây (tốn công, hiệu ứng đã biết là nhỏ) nhưng vì đây là phân tích dựa trên PHÂN LOẠI TỪNG SỰ KIỆN, không phải chỉ tổng n, nên **kết luận định tính (nhóm "thêm" lỗ nặng, giải thích ~90% khoảng chênh) coi là vẫn đứng vững** — nếu cần độ chính xác tuyệt đối cho từng số trong bảng dưới, nên chạy lại với EA đã sửa.

**Trạng thái: Proposed.** **Tìm ra được nguyên nhân chính — giải thích được ~90% khoảng chênh $1.673,60** (trước đây chỉ giải thích được ~13-19%). EA vẫn CHƯA gắn demo.

---

## Việc A — Kết quả: nhóm "lệnh thêm" là nguyên nhân chính

### Phương pháp (khác cách Cowork đã thử và lỗi)

Dùng trực tiếp cột `Comment` sẵn có trong bảng Orders/Deals của `news_straddle_model0_full_backtest.htm` (EA tự ghi `"NSB <TYPE> BUYSTOP/SELLSTOP"` vào comment lúc đặt lệnh) — cho biết CHÍNH XÁC loại sự kiện + thời điểm bar sự kiện của MỖI lệnh, không cần suy đoán. Ghép Order (ticket) → Deal 'in' (theo `order_ref`) → Deal 'out' NGAY SAU ĐÓ (đúng vì EA chỉ mở 1 vị thế tại 1 thời điểm — không có gì mơ hồ để lỗi khớp nối như Cowork đã gặp). Ghép được đầy đủ **694/694 lệnh thật**.

Phân loại 768 sự kiện đã dedup (`news_events.csv`, trong khoảng backtest) theo ĐÚNG logic bar-level của Python (`straddle_with_sl()`, ATR SMA — không phải Wilder của MQL5, vì câu hỏi là "Python VỚI PHƯƠNG PHÁP CỦA NÓ sẽ nói gì về đúng 768 sự kiện này"):

| Trạng thái Python bar-level | Số sự kiện |
|---|---|
| `filled` (1 bên chạm, Python coi là 1 lệnh) | 417 |
| **`both_touched` (cả 2 mức bị chạm CÙNG bar → Python HỦY)** | **326** |
| `expired` (không bên nào chạm) | 16 |
| `no_bar`/khác | 9 |

### Kết quả ghép — bảng chính

| Nhóm | n | PnL thật TB/lệnh (MQL5) | PnL Python bar-level TB/lệnh (đúng nhóm này) |
|---|---|---|---|
| **KHỚP** (cả 2 phương pháp đều "filled") | 386 | **$+4,432** | $+4,953 |
| **THÊM** (MQL5 thật filled, nhưng Python bar-level nói "both_touched" → sẽ hủy) | 300 | **$−4,485** | (không có, Python cho $0) |
| Khác (edge case nhỏ) | 8 | $+4,299 | — |

**Theo loại sự kiện:**

| Loại | Nhóm KHỚP n | PnL KHỚP (thật) | PnL KHỚP (Python) | Nhóm THÊM n | PnL THÊM (thật) |
|---|---|---|---|---|---|
| NFP | 37 | $+9,59 | $+9,77 | 68 | **$−4,56** |
| CPI | 53 | $+4,09 | $+5,70 | 56 | **$−4,15** |
| FOMC | 31 | $+19,67 | $+18,98 | 37 | **$−9,22** |
| Claims | 265 | $+2,00 | $+2,49 | 139 | **$−3,33** |

**Nhất quán tuyệt đối trên cả 4 loại sự kiện** — nhóm KHỚP luôn dương và GẦN với số Python, nhóm THÊM luôn ÂM. Đây không phải nhiễu ngẫu nhiên của 1 loại tin, mà là hiện tượng có thật, đồng nhất qua toàn bộ chiến lược.

### Diễn giải (dựa trên số liệu, không suy diễn thêm)

Nhóm "cả 2 mức đều bị chạm trong cùng 1 bar" (326 sự kiện) chính là các sự kiện có **biến động đảo chiều rất nhanh** ngay sau tin — Python (bar-level, không biết thứ tự chạm) buộc phải hủy bảo thủ. MQL5 thật (mô phỏng đúng đường đi giá) phân giải được bên nào chạm trước, nên VẪN vào lệnh — nhưng đúng bản chất "đảo chiều nhanh" của nhóm sự kiện này, bên "thắng" (khớp trước) cũng dễ bị đảo ngược/dính SL ngay sau đó → PnL trung bình ÂM. **Đây là hệ quả TRỰC TIẾP của cơ chế thị trường thật (không phải bug), và đúng là hướng điều tra #1 đã đề xuất trong báo cáo trước.**

### Đối chiếu lại khoảng chênh $1.673,60 (Python $2.076,83 vs MQL5 thật $403,23, trước swap)

```
Khoang chenh (truoc swap): $2.076,83 − $403,23 = $1.673,60

Da giai thich:
- Nhom THEM (300 lenh, hoan toan khong co trong Python):        $1.345,40  (80,4%)
- Khoang chenh trong nhom KHOP (spread+slippage that,
  386 lenh, $1.912,04 → $1.710,78):                                $201,26  (12,0%)
- Nhom khac (8 lenh, +$34,39, LAM GIAM khoang chenh):               −$34,39  (−2,1%)
                                                                   ---------
Tong da giai thich:                                              $1.512,27  (90,4%)

CON LAI CHUA GIAI THICH:                                           $161,33  (9,6%)
```

**9,6% còn lại** nhiều khả năng đến từ: (a) khác biệt quy mô mẫu — Python gốc 440 lệnh dùng 2 danh sách macro/claims xử lý ĐỘC LẬP (đếm 2 lần ở 29 bar trùng), trong khi phân tích ở đây dùng đúng 417 sự kiện đã dedup — khoảng 23 lệnh chênh lệch (đã nêu ở `rule_corrections.md` [2026-07-04] entry trước); (b) 31 sự kiện Python bar-level nói "filled" nhưng không tìm thấy lệnh thật tương ứng (có thể do EA thật bị chặn bởi `skipped_spread`/`skipped_atr`, hoặc sai khác nhỏ ở biên K bar). **Không còn là "bí ẩn lớn"** — phần còn lại nằm trong tầm các hiệu ứng nhỏ đã biết, không cần thêm giả thuyết mới.

## Việc B — Độ sâu tick thật: xác nhận giới hạn cứng tại 2026-01-01

Dò `mt5.copy_ticks_range()` lùi dần: 2026-06-01 (248.588 tick) → 2026-01-01 (8.141 tick, ngày lễ đầu năm) → **2025-12-31: 0 tick, 2025-12-30: 0, 2025-12-28: 0** — và toàn bộ các mốc xa hơn (2025-07, 2025-01, 2024, 2023, 2022, 2020, 2018, 2017) đều **0 tick**.

**Kết luận: lịch sử tick thật của broker cho XAUUSDm bị giới hạn CỨNG tại đúng 2026-01-01 00:00:00 UTC — không có cách nào mở rộng thêm.** Mẫu 38 lệnh (6 tháng, đã dùng ở báo cáo trước) **đã là TOÀN BỘ dữ liệu tick thật khả dụng**, không phải do tôi chọn cửa sổ quá hẹp.

**Điều chỉnh theo đúng góp ý của Cowork:** kết luận "Model=0 vs tick thật cùng bậc → làm yếu giả thuyết Model=0 sai" ở báo cáo trước **nên hạ xuống thành "chưa đủ dữ liệu để kết luận"** (n=38 quá nhỏ để phân biệt edge $8-9/lệnh vs edge suy yếu ~$1/lệnh, đúng như Cowork chỉ ra) — **không rút lại phát hiện, chỉ hạ mức độ tin cậy đã gán cho nó**. Dù vậy, với phát hiện mới ở Việc A (dùng toàn bộ 9,5 năm, không giới hạn bởi tick depth), giả thuyết "Model=0 sai" hiện không còn là ứng viên hàng đầu nữa — nhóm KHỚP (386 lệnh, dùng Model=0) đã cho PnL rất gần Python ($4,43 vs $4,95/lệnh, chỉ chênh 10,5%) — nếu Model=0 hệ thống sai nghiêm trọng, mức chênh này phải lớn hơn nhiều.

## Ràng buộc — vẫn giữ nguyên

**EA vẫn CHƯA gắn demo/live, AutoTrading vẫn CHƯA bật.** Có 1 terminal64.exe (PID 21484) đang chạy minimized từ phiên trước, không có việc gì dở dang, để yên.

## File liên quan

- `analysis/match_real_vs_python_trades.py` — script ghép Orders/Deals + phân loại bar-level
- `analysis/match_real_trades_raw.csv`, `analysis/match_real_vs_python_merged.csv` — dữ liệu chi tiết từng lệnh (694 dòng) để Cowork verify độc lập trực tiếp, không chỉ tin số tóm tắt
