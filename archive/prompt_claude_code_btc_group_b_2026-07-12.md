# Prompt Claude Code — Nhóm B-BTC: cấu trúc swing/fractal M15 (2026-07-12)

**Bối cảnh bắt buộc đọc:** `btc_hypotheses_to_test.md` mục Nhóm B-BTC (đặc tả gốc — thẩm quyền), `analysis/swing_utils.py` (tái dùng `find_fractals`/`broken_at`, KHÔNG viết lại logic fractal mới), `analysis/btc_cost_gate.py`, `analysis/test_bingx_cost_feasibility.py` (mirror phương pháp cho B1). Dữ liệu: `data/btc_15m.csv` (B1/B2), thêm `btc_1h.csv`/`btc_1d.csv` cho B3. Đã audit sạch.

**Thứ tự bắt buộc: B1 → B3 → B2** (B1 là gate feasibility; B3 rẻ; B2 tốn nhất). Script `analysis/test_btc_group_b.py`, chạy từng phần qua argument.

## B1 — Bản đồ SL cấu trúc + feasibility $200 (mirror test_bingx_cost_feasibility.py)

1. Fractal swings trên toàn bộ `btc_15m.csv` bằng `swing_utils.find_fractals` (giữ nguyên tham số/định nghĩa như XAUUSD — nếu hàm có hằng số nội bộ nào lệ thuộc scale giá XAUUSD, dừng lại và báo trước khi chạy).
2. Tại mỗi bar (sample đủ dày, nêu rõ cách sample): khoảng cách tới swing hợp lệ gần nhất 2 phía = SL cấu trúc giả định, quy về % giá và $ (theo giá bar đó).
3. Với từng ngân sách risk Mức1 $2 / Mức2 $4 / Mức3 $6 / $15: % setup sizing được trên BingX (min 0,0001 BTC, precision 4) trong giới hạn margin hợp lý của $200 (nêu rõ giả định leverage dùng, tham chiếu cách `test_bingx_cost_feasibility.py` đã làm).
4. Phân phối `required_gross_R` (dùng `btc_cost_gate`, conservative mode) ở hold 1/3/10 ngày — median/P75/P95 theo từng Mức.
5. Thống kê nhịp swing: median/P25/P75 khoảng cách swing-to-swing ($, %, số bar).
**Ví dụ tay bắt buộc khớp trước khi chạy diện rộng:** giá 64.000, SL cấu trúc 320 (0,5%) → ratio price/SL = 200; hold 3 ngày, conservative (1,0e-4/kỳ, 9 kỳ): fee_R = 0,0010×200 = 0,20R; funding_R = 9×1,0e-4×200 = 0,18R; required_gross_R = 1,0+0,20+0,05+0,18+0,2 = **1,63R**. Đồng thời: risk $4 với SL 320 → 0,0125 BTC = 125 bước min-quantity → sizing dư dả, notional $800, margin ở 20x = $40.

## B3 — Hằng số volatility tercile BTC (calibration)

ATR(14) Wilder trên M15/H1/D1 (khớp công thức `context_snapshot.py` — đọc để mirror, không tự chọn biến thể khác), tính ranh giới tercile toàn mẫu + riêng 2023-2026. In kèm `constants_calculated_on` + disclaimer threshold-expiry trong output. KHÔNG nhét vào `context_snapshot.py` — chỉ xuất bảng hằng số, việc tích hợp là quyết định riêng sau.

## B2 — Hành vi sau phá vỡ swing (hypothesis, placebo bắt buộc)

1. Event: bar đầu tiên `broken_at` xác nhận swing bị phá (cả 2 chiều, tách riêng phá-đỉnh/phá-đáy).
2. Đo forward: return thô + MFE/MAE tại k = 4, 16, 96 bar (1h/4h/1 ngày) sau event, theo CẢ 2 quy ước (tiếp diễn theo hướng phá / đảo ngược) — báo cáo cùng 1 bảng, không chọn chiều đẹp.
3. **Placebo cùng domain:** với mỗi event thật, chọn mức giả cùng khoảng cách % từ giá nhưng đặt tại điểm KHÔNG phải fractal, matched cùng bar-index-offset và regime volatility (nêu rõ cách match) — phân phối effect placebo là baseline. Hiệu ứng thật phải thắng phân phối này, không chỉ khác 0.
4. **Guard Z7 (bắt buộc cả 3):** (a) phân bố theo năm 2020-2026 — bao nhiêu năm cùng dấu; (b) loại outlier top 1% và 5% |return| — dấu có lật không; (c) 2 nửa mẫu 2020-2022 / 2023-2026.
5. Chi phí: đặt kết quả cạnh `required_gross_R` từ B1 — 1 hiệu ứng "có thật về thống kê" nhưng nhỏ hơn chi phí là VÔ DỤNG thực thi, nói thẳng.

**Kỷ luật chung:** effect size + p (n lớn → p nhỏ vô nghĩa nếu effect bé); báo mọi kết quả kể cả xấu — Reject có giá trị ngang Confirm (XAUUSD đã Reject chính cơ chế này ở E1/G1, BTC hoàn toàn có thể cũng vậy); KHÔNG suy ra rule trade; Cowork + Mduc quyết Confirmed/Rejected sau. Báo cáo: bảng theo từng mục, giả định đã chọn (sample cách nào, leverage nào, match placebo thế nào), mọi bất thường giữa chừng.
