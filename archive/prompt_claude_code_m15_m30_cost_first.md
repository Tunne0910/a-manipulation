# Prompt cho Claude Code — Kéo M15/M30 + tính tỷ lệ chi phí/R TRƯỚC khi test tín hiệu

**Bối cảnh:** Dự án đã đóng dứt điểm H1 (14+ nhóm domain, 11 biến thể G2, ML, chi phí) và D1 (vì SL=2×ATR = 99,8% vốn $200/lệnh). M15/M30 chưa từng được test. Cowork vừa tự test 2 hướng dùng dữ liệu có sẵn (time series momentum ở D1, volume-bar thay clock-bar dùng M1) — cả 2 đều ra kết quả Unknown/chưa đủ mạnh (chi tiết: `hypotheses_to_test.md` Nhóm T). Không còn "thắng dễ" trong dữ liệu đã có — cần dữ liệu mới.

Đã hiểu rõ nguyên tắc (xem `concept_timeframe_explained.md`): **phải tính tỷ lệ chi phí cố định/R đạt được TRƯỚC khi test bất kỳ tín hiệu nào ở timeframe mới** — đây là bài học đắt nhất của dự án (SL=2×ATR chưa từng reframe theo $200 cho tới rất muộn). Không lặp lại sai lầm đó ở M15/M30.

## Việc cần làm, ĐÚNG THỨ TỰ (không đảo, không bỏ qua bước nào)

### Bước 1 — Kéo dữ liệu M15 và M30, XAUUSDm, toàn bộ lịch sử có sẵn qua MT5 (giống cách đã làm với H1/D1/M1/M5)

Lưu vào `data/xauusd_m15.csv` và `data/xauusd_m30.csv`, cùng format các file OHLCV hiện có (time, open, high, low, close, tick_volume, spread, real_volume).

### Bước 2 — TRƯỚC KHI TEST BẤT KỲ TÍN HIỆU NÀO: tính ATR(14) hiện tại ở cả 2 khung, quy đổi ra $ tại SL=2×ATR, so với vốn $200

Giống hệt cách đã làm ở `analysis/test_group_q1_g2_narrow_sl.py` cho H1 (kết quả khi đó: ATR H1=$23,15 → SL=2×ATR=23,1% vốn). Báo cáo:
- ATR(14) M15 hiện tại, SL=2×ATR bằng bao nhiêu $, chiếm % vốn $200.
- ATR(14) M30 hiện tại, tương tự.
- So sánh trực tiếp với H1 ($23,15, 23,1% vốn) và D1 ($99,77, 99,8% vốn) đã có.

### Bước 3 — Tính số bar độc lập khả dụng (statistical power) ở mỗi khung

Với độ dài lịch sử MT5 cho phép kéo (broker Exness thường giới hạn vài năm cho M15/M30), ước tính số quan sát sẽ có — so sánh với H1 (~56.000 bar, 9,5 năm) để biết power có đủ hay không trước khi đầu tư công sức test tín hiệu.

### Bước 4 — CHỈ nếu tỷ lệ chi phí/R ở bước 2 KHÔNG tệ hơn rõ rệt so với H1 (tức không rơi vào tình trạng như M1 — nơi dự án đã ghi nhận chi phí Standard chiếm tỷ lệ rất lớn so với ATR): test lại 1 tín hiệu đã biết cách làm (ví dụ G2-style: swing bị phá + volume thấp, hoặc wick_ratio Don Norman của Nhóm S) ở M15/M30, dùng ĐÚNG methodology đã thiết lập (permutation test, decluster nếu cần, báo cáo R gộp TÁCH RIÊNG khỏi R ròng — xem `research_summary.md` mục 5 về nguyên tắc Track A/B).

### Nếu tỷ lệ chi phí/R ở bước 2 RÕ RÀNG TỆ HƠN H1 (giống tình trạng M1)

**Dừng lại, không cần test tín hiệu** — báo cáo lại cho Cowork với số liệu cụ thể để cùng quyết định có đáng tiếp tục không, tránh lặp lại công sức test tín hiệu ở 1 khung đã biết trước sẽ bất lợi về mặt toán học.

## Không cần làm

Không cần test toàn bộ 14+ nhóm domain lại từ đầu ở M15/M30 — chỉ cần 1 tín hiệu đã biết cách làm (bước 4), sau khi đã xác nhận toán học không bất lợi (bước 2-3). Ghi kết quả vào file report mới, giữ trạng thái Proposed.
