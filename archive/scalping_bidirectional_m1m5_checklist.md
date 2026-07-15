# Checklist scalping 2 chiều M1/M5 (người+AI đọc trực tiếp, sl_type=scalp_bidir)

**Tạo:** 2026-07-09, sau nghiên cứu `scalping_bidirectional_m1m5_research.md` (đọc file đó nếu cần hiểu lý do từng ranh giới bên dưới). KHÁC `scalping_mode_selfexec_checklist.md` (sniper_micro cũ) ở điểm cốt lõi: hướng KHÔNG khoá cố định theo Tầng 3a D1/H4 — đọc lại M5 độc lập mỗi lần tìm cơ hội mới, có thể LONG hoặc SHORT tuỳ cấu trúc M5 lúc đó.

**Vì sao KHÔNG có bản tự động hoá (`.py` watcher) như sniper_micro:** bước 1 dưới đây (đọc M5 để có hướng tạm) là phán đoán cấu trúc thật, không phải so 1 con số cố định — không thể đóng băng trước vào 1 file zone như `sniper_zones.csv` được (đó là lý do sniper_micro tự động hoá được: hướng cố định hàng giờ). Checklist này CHỦ ĐỘNG thủ công hơn — Mduc tự đọc bước 1 khi đang xem chart, hoặc nhắn Cowork đọc hộ (chấp nhận độ trễ chat ở bước NÀY, nhưng bước 2-4 vẫn nhanh như sniper_micro).

---

## Bước 1 — Đọc M5 để có hướng tạm thời (KHÔNG cố định, đọc lại mỗi lần)

Nhìn 20-30 nến M5 gần nhất, tự hỏi: đang tạo higher-high/higher-low (thiên hướng LONG) hay lower-high/lower-low (thiên hướng SHORT) hay đi ngang (KHÔNG giao dịch, chờ)?

Input tham khảo PHỤ (chỉ hỗ trợ phán đoán, KHÔNG tự ra quyết định):
- EMA9/EMA21 trên M5 — dốc lên/dốc xuống/đi ngang.
- `mcp/context_snapshot_state.json` — session/regime/volume hiện tại (Tầng 1 dùng chung).

**Ranh giới BẮT BUỘC:** nếu thấy mình nghĩ "EMA vừa cắt lên nên chọn LONG" MÀ KHÔNG có đọc cấu trúc M5 thật đi kèm — đây là tái phạm đúng lỗi đã Reject ở Nhóm Z5-Z7b (tín hiệu cơ học tự quyết hướng, cân bằng 2 chiều, đã chết dứt điểm 2 lần). EMA/Stochastic chỉ là 1 điểm dữ liệu, không phải trigger.

Đi ngang/không rõ → DỪNG, không ép tìm hướng.

## Bước 2 — Chờ giá M1 pullback về vùng hợp lý theo hướng tạm đã đọc

Vùng = EMA9/21 M5 đang chạy, HOẶC swing M5 gần nhất cùng phía. Giống nguyên tắc "chờ giá về vùng đối nghịch" của sniper_micro, chỉ khác: zone tự nhận diện từ M5 sống, không phải zone cố định trong file.

## Bước 3 — Quan sát M1 rejection/pullback tại vùng đó (dùng ĐÚNG rule đã backtest ở sniper_micro)

Nến (hoặc cụm 1-3 nến) test vào vùng rồi đóng lại theo đúng hướng bước 1 (không phải hướng ngược lại). Gộp M1→M5, xác nhận nến gộp KHÔNG đóng gần đỉnh/đáy nghịch hướng (lọc nhiễu, giống bước 3b sniper_micro).

**Ranh giới BẮT BUỘC (nhắc lại lần 2, đây là điểm dễ vi phạm nhất):** nến ở bước này CHỈ dùng để canh THỜI ĐIỂM vào lệnh — KHÔNG BAO GIỜ dùng để đổi lại hướng khác với bước 1. Nếu thấy nến "trông giống đảo chiều" muốn LONG dù bước 1 vừa đọc SHORT (hoặc ngược lại) — đây chính là G5/wick_ratio tái xuất hiện, đã Reject dứt điểm, dừng lại ngay, quay lại đọc M5 mới thay vì đổi theo cảm giác từ 1 nến.

Không thấy rejection rõ → dừng, chờ tiếp (không ép).

## Bước 4 — Vào lệnh

- SL = ngay ngoài đỉnh/đáy nến/cụm nến rejection (bước 3) + buffer nhỏ.
- TP = mức cấu trúc M5/M15 gần nhất theo hướng lệnh (không R:R cố định) — có thể tham khảo `watch_levels.csv`/`recent_swings_state.json` nếu có mức gần.
- Size: `lots = 0.01 x (risk_dollars / SL_distance_dollars)`, làm tròn XUỐNG. Ưu tiên ngân sách $40 thử nghiệm (trần $15/lệnh) cho tới khi có đủ N=20-50 tín hiệu forward-log riêng loại này — KHÔNG dùng chung ngân sách/đếm số với `sniper_micro` (khác `sl_type`).

## Sau khi thực thi — báo lại đúng như Phần C `scalping_mode_selfexec_checklist.md`, nhưng ghi rõ `sl_type=scalp_bidir`

Thêm 1 ý bắt buộc riêng cho loại này: hướng M5 đọc lúc đó là gì, có input EMA/Stochastic nào đi kèm không, và tự đánh giá "đọc cấu trúc thật hay bị EMA/oscillator dẫn dắt" — đây là dữ liệu quan trọng để sau này biết có đang lặp lại lỗi Z5-Z7b dưới dạng thủ công hay không.

---

## Nhắc lại 3 ranh giới không được phá (rút từ nghiên cứu + lịch sử dự án)

1. Oscillator/indicator cơ học (EMA cross, Stochastic...) = tham khảo, KHÔNG BAO GIỜ tự quyết hướng.
2. Nến pullback/rejection = timing, KHÔNG BAO GIỜ chọn lại hướng khác bước 1.
3. KHÔNG dùng lý luận "liquidity sweep/fake breakout/order block/thanh khoản bị quét" dưới bất kỳ hình thức nào — đã Reject dứt điểm trên đúng dữ liệu XAUUSD dự án (E1, G1).

Nếu vi phạm bất kỳ ranh giới nào ở trên, đây không còn là "khung mới cẩn trọng" mà là tái tạo nguyên xi thứ đã chết ở Z5-Z7b, chỉ khác vỏ bọc.
