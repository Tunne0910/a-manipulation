# Xác minh chi phí giao dịch thật (spread/commission) — 2026-07-03

**Trạng thái: Proposed.** Đo trực tiếp trên tài khoản DEMO (chưa có quyền truy cập tài khoản REAL $200/1:1000) — nhưng bạn đã xác nhận real dùng CÙNG broker (Exness) + CÙNG account type (Standard) + CÙNG symbol (XAUUSDm) như demo đang đo, và số đo được (240 điểm) khớp với khoảng Exness công bố công khai cho Standard XAUUSD (200-350 điểm) — xem mục 6-7. Đủ tin cậy để Cowork dùng ngay, không cần chờ đăng nhập real, trừ khi muốn xác nhận tuyệt đối 100%.

---

## 1. Tài khoản hiện đang kết nối trên máy này

| | |
|---|---|
| Login | 433831910 |
| Server | Exness-MT5Trial7 |
| Loại | **DEMO** (`trade_mode=0`, tên hiển thị "demo") |
| Đòn bẩy | **1:2000** — **KHÁC** với tài khoản real bạn mô tả (1:1000) |
| Company | Exness Technologies Ltd |
| Symbol | XAUUSDm — nhóm `Standard\Forex\XAUUSDm` |

**Đây KHÔNG phải tài khoản real $200/1:1000.** Đòn bẩy lệch (2000 vs 1000) là bằng chứng trực tiếp — không suy luận, đọc thẳng từ `account_info()`. Tôi không có thông tin đăng nhập tài khoản real và không tự đoán/thử — cần bạn cung cấp hoặc tự đăng nhập.

## 2. Account type (đọc được từ symbol grouping, không suy luận)

`XAUUSDm` thuộc nhóm **`Standard\Forex`** — đây là account type "Standard" của Exness: **không có commission riêng, chi phí giao dịch nằm hoàn toàn trong spread** (khác với "Raw Spread"/"Zero" của Exness — 2 loại đó có spread rất hẹp nhưng cộng thêm commission $3.5-7/lot round-turn tùy loại). Đây là loại tài khoản của DEMO đang kết nối — **chưa biết tài khoản real của bạn có cùng loại Standard hay là Raw Spread/Zero** (2 loại này chi phí thực tế rất khác nhau, cần bạn xác nhận).

## 3. Spread đo trực tiếp (live) trên DEMO — 2026-07-03

**Live spot-check (5 lần, cách nhau 3 giây):** 240 điểm ($0.24) ở CẢ 5 lần — không đổi.

**Phân tích session dùng tick data đầy đủ 1 ngày (2026-07-02, 320.144 tick, đã có sẵn từ việc kiểm tra tick data trước đó — dùng lại thay vì đợi 1-2 ngày thật):**

| Phiên (GMT) | Spread TB (điểm) | Median | Min | Max | Số tick |
|---|---|---|---|---|---|
| Á (00-07h) | 240.05 | 240 | 240 | 260 | 97.063 |
| London (07-12h) | 240.00 | 240 | 240 | 260 | 53.942 |
| London-NY overlap (12-16h) | 244.62 | 240 | 160 | **700** | 135.706 |
| NY muộn (16-24h) | 240.12 | 240 | 240 | 260 | 33.433 |

**Đọc kết quả:** spread trên DEMO này gần như **CỐ ĐỊNH ở 240 điểm** bất kể phiên — median = 240 ở MỌI phiên, không có sự giãn nở theo giờ như lý thuyết cổ điển (phiên Á thanh khoản mỏng → spread rộng hơn) dự đoán. Chỉ có vài đột biến hiếm ở khung overlap (max=700, kéo mean lên nhẹ 244.62) — khả năng là spike quanh tin tức/biến động mạnh, không phải mẫu hình theo giờ ổn định. Phù hợp với account type "Standard" (thường có chính sách spread gần-cố-định do broker, không hoàn toàn thả nổi theo thanh khoản thị trường thật).

## 4. Commission / Swap

- **Commission: KHÔNG có** (account type Standard — xác nhận qua symbol path, không phải suy đoán).
- **Swap:** `swap_long = -500.7`, `swap_short = 0.0` (đơn vị: điểm/lot/đêm theo quy ước MT5 — cần quy đổi ra $ nếu muốn dùng, nhưng **không liên quan tới chi phí Nhóm H** vì Nhóm H là chiến lược trong-phiên/momentum ngắn hạn, không giữ lệnh qua đêm theo mô tả — chỉ nêu ra đây để đầy đủ thông tin, không phải chi phí chính cần so sánh).

## 5. PHÁT HIỆN QUAN TRỌNG — field `spread` trong 3 file CSV lịch sử KHÔNG khớp nhau, và KHÔNG khớp với spread live đo được hôm nay

Đối chiếu trực tiếp field `spread` trong chính 3 file dữ liệu Cowork đã dùng:

| File | n bar | Mean | Median (mode) | Min | Max | Số giá trị unique |
|---|---|---|---|---|---|---|
| `xauusd_m1.csv` | 100.003 | **278.74** | 280 | 160 | 770 | 25 |
| `xauusd_m5.csv` | 100.000 | **193.40** | 160 | 159 | 3352 | 50 |
| `xauusd_h1.csv` | 56.012 | **211.34** | 200 | 0 | 2400 | 236 |
| **Live đo hôm nay (tick, demo)** | 320.144 tick | **242.0** | **240** | 160 | 700 | — |

**3 file lịch sử cho 3 giá trị mode HOÀN TOÀN KHÁC NHAU (280 / 160 / 200), và KHÔNG file nào khớp với spread live đo được hôm nay (240)** — dù M1/M5 đều bao phủ giai đoạn gần đây (M1: 3,4 tháng gần nhất; M5: 16,9 tháng gần nhất, tức đều overlap với "hôm nay"). Đây không phải do khác session/thời điểm (đã kiểm tra ở mục 3, spread live gần như cố định 240 ở mọi giờ) — đây là bằng chứng **field `spread` lưu trong OHLC bar lịch sử KHÔNG đáng tin cậy làm proxy chi phí thật**, khớp với caveat đã ghi nhận trước đó trong dự án (`rule_corrections.md`, vụ A2: "MT5 dùng giá trị fallback/spread gần nhất được ghi lại khi dữ liệu spread lịch sử không có sẵn" — tức 1 phần dữ liệu có thể là backfill/synthetic, không phải spread thực tế tại thời điểm đó).

**Hệ quả trực tiếp cho kết luận Nhóm H của Cowork:** con số M1 spread trung bình 278,7 điểm mà Cowork dùng để so sánh với hiệu ứng **có khả năng KHÔNG phản ánh đúng chi phí thật** — có thể cao hơn HOẶC thấp hơn thực tế, không biết chắc theo hướng nào chỉ từ đối chiếu này. Cần đo trực tiếp trên tài khoản sẽ dùng để trade thật (xem mục 6) thay vì dựa vào field này.

## 6. Xác nhận từ bạn (2026-07-03) — tài khoản real dùng cùng broker/loại/symbol với demo đang đo

Bạn xác nhận tài khoản real: **broker Exness, account type Standard, symbol XAUUSDm** (server cụ thể chưa chọn — "set ngẫu nhiên"). Đây là **3/4 tiêu chí trùng khớp hoàn toàn với demo đang đo** (chỉ khác server cụ thể, và dĩ nhiên khác demo/real + đòn bẩy 1:2000 vs 1:1000) — vì spread ở MT5 là chính sách theo NHÓM SYMBOL của loại tài khoản (Standard), không phải theo từng server lẻ, nên nhiều khả năng spread thực tế trên tài khoản real sẽ RẤT gần với số đã đo trên demo.

**Đối chiếu bổ sung (web search, nguồn công khai của Exness, không phải suy đoán):** Exness công bố spread XAUUSD trên account Standard dao động **20-35 pip** (thị trường bình thường ~20-25 pip). Quy đổi: gold ký hiệu 3 chữ số thập phân (`digits=3`, `point=0.001` — đã xác nhận ở mục 1), quy ước phổ biến 1 pip vàng = $0.01 = 10 điểm (point) ở độ chính xác này → 20-35 pip ≈ **200-350 điểm**. **Spread live đo được (240 điểm ≈ 24 pip) nằm gọn trong khoảng công bố công khai này** — tăng độ tin cậy rằng 240 điểm là con số đại diện thật cho Exness Standard XAUUSDm, không phải đặc thù riêng của server demo Trial7.

Nguồn: [Exness XAU/USD Spread — TradersUnion](https://tradersunion.com/brokers/forex/view/exness/xauusd-spread/), [Standard trading account — Exness](https://www.exness.com/standard-accounts/)

**Vẫn còn khác biệt CHƯA đo được trực tiếp (nêu trung thực):** server thật của tài khoản real chưa xác định (có thể route giá qua liquidity provider khác server Trial7 dùng, dù cùng account type — về lý thuyết Exness thường đồng bộ spread policy theo account type toàn hệ thống, nhưng chưa có bằng chứng trực tiếp 100% giống nhau giữa các server Standard khác nhau). Nếu muốn số chính xác tuyệt đối, vẫn cần đăng nhập account real thật để đo — nhưng với mức trùng khớp 3/4 tiêu chí + xác nhận chéo nguồn công khai, **240 điểm (khoảng 200-350 điểm theo Exness công bố) là ước tính đáng tin cậy để Cowork dùng ngay**, thay vì chờ đăng nhập real.

## 7. Khuyến nghị cho Cowork (Nhóm H)

- **Dùng khoảng 200-350 điểm (trọng tâm ~240) làm chi phí spread thực tế cho Standard XAUUSDm**, KHÔNG dùng field `spread` trong `xauusd_m1.csv`/`m5.csv`/`h1.csv` (đã xác nhận không đáng tin — mục 5).
- Với M1: nếu ATR(14) quy đổi trung bình ~273.75 điểm như Cowork đã tính, chi phí spread thực tế (~240, có thể tới 350 lúc biến động) vẫn chiếm tỷ lệ RẤT LỚN so với ATR — kết luận gốc "M1 tệ, hiệu ứng thua hoặc ngang chi phí" **NHIỀU KHẢ NĂNG VẪN ĐÚNG**, thậm chí có thể tệ hơn nếu spread thật lúc biến động chạm mốc 350.
- Không có commission (Standard) — không cần cộng thêm chi phí ngoài spread cho kịch bản này, trừ khi bạn cân nhắc đổi sang Raw Spread/Zero (cần quyết định riêng, đánh đổi spread hẹp hơn lấy commission cố định — có thể LỢI hơn cho M1/M5 tần suất cao nếu tổng chi phí thấp hơn, đáng tính thử nếu Nhóm H vẫn còn tiềm năng sau khi áp spread thật).
