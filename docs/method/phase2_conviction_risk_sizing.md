# Giai đoạn 2 — Phân tầng conviction → risk % cụ thể trên vốn thật

**Ngày tạo:** 2026-07-07. **Nguyên tắc nền tảng (đã thống nhất với Mduc):** risk% được phép LINH HOẠT theo conviction (không cố định 1 con số cho mọi lệnh) — nhưng "linh hoạt" ở đây nghĩa là chọn TRƯỚC theo 1 rubric đã định nghĩa rõ (pre-registered), không phải cảm tính tại chỗ. Đây là ranh giới đã thống nhất giữa "cố định" (if-then logic viết trước, an toàn) và "tùy hứng lúc đó" (dễ dính disposition effect).

---

## 1. Cơ sở toán học — công thức size lệnh trên vốn thật

**Quy đổi $/lot đã kiểm chứng chéo (2 nguồn độc lập trong chính dự án, không suy đoán):**

- Nguồn 1 (`test_group_q1_g2_narrow_sl.py`, dòng comment gốc): ATR(14) D1 ≈ $99,77 → SL=2×ATR D1 = $199,54 = 99,8% vốn $200 ở **0,01 lot**. → tỷ lệ $199,54 loss / $199,54 khoảng cách giá = **1:1**.
- Nguồn 2 (đã verify qua `get_symbol_info` sống, báo cáo trước): spread=240 điểm, point=$0,001 (quote 3 số thập phân) → khoảng cách giá spread = 240×$0,001=$0,24 → chi phí thật đã verify = **$0,24 ở 0,01 lot** → cùng tỷ lệ 1:1.

**Kết luận: ở lot tối thiểu 0,01 (Exness Standard, XAUUSD), mỗi $1 giá vàng di chuyển = $1 lãi/lỗ thật.** Đây là hằng số quy đổi duy nhất cần nhớ — không cần tra bảng contract size phức tạp.

**Công thức size lệnh:**
```
lots_can_dat = 0.01 x (risk_dollars / SL_distance_dollars)
lots_thuc_te = làm tròn XUỐNG lots_can_dat về bội số 0,01 gần nhất (volume_step)
```
Trong đó `SL_distance_dollars` = khoảng cách giá thật (định nghĩa bởi cấu trúc chart Mduc chọn — swing point, vùng cung cầu... — KHÔNG phải công thức ATR cố định như EA cũ, xem mục 3).

---

## 2. Ràng buộc CỨNG từ lot tối thiểu — giới hạn thật, không phải lý thuyết

Vì lot nhỏ nhất là 0,01 và tỷ lệ 1:1, **rủi ro nhỏ nhất có thể đặt cho 1 lệnh LUÔN BẰNG ĐÚNG khoảng cách SL tính bằng $** — không thể size nhỏ hơn nữa dù muốn. Nếu SL_distance_dollars lớn hơn risk_dollars mục tiêu, lệnh ở 0,01 lot đã VƯỢT mục tiêu risk% ngay cả ở lot tối thiểu — không có cách nào "size xuống" thêm.

→ Với mỗi mức conviction (mục 4), khoảng cách SL kỹ thuật tối đa CHO PHÉP (để còn nằm trong mục tiêu risk% ở ít nhất 0,01 lot):

| Mức | Risk mục tiêu (% vốn hiện tại) | Risk $ (tại $200) | SL kỹ thuật TỐI ĐA khả thi |
|---|---|---|---|
| 1 — Thăm dò | 1,0% | $2,00 | $2,00 |
| 2 — Đa khung xác nhận | 2,0% | $4,00 | $4,00 |
| 3 — Full confluence | 3,0% | $6,00 | $6,00 |

**Cảnh báo cụ thể, dùng đúng số liệu sống vừa verify ở Giai đoạn 1 (2026-07-07, ATR14 H1=$12,63):** nếu Mduc dùng quy ước cũ của EA (SL=2×ATR) thay vì stop theo cấu trúc chart, khoảng cách SL sẽ là 2×$12,63=$25,26 — **VƯỢT XA cả 3 mức trên ở lot tối thiểu** (risk thật ≈12,6% vốn, cao hơn mọi tầng đã định nghĩa). Đây không phải lý thuyết — đây là con số HIỆN TẠI, sống. Kết luận thực tế: **thủ công phải dùng stop theo cấu trúc chart cụ thể (dưới swing low/trên swing high/ngoài vùng order block...), KHÔNG dùng bội số ATR chung chung** — nếu không, risk% sẽ luôn vượt kế hoạch ngay từ lot nhỏ nhất.

---

## 3. Vì sao dùng % vốn HIỆN TẠI (không phải $200 cố định mãi mãi)

Đề xuất: risk% tính trên equity hiện tại (lấy từ `get_account` sống), không phải luôn neo $200 gốc — đúng nguyên tắc bảo toàn vốn (giảm size khi vốn giảm, không "gỡ gấp đôi"). Đánh đổi: khi vốn tăng, size cũng tăng theo (compounding 2 chiều) — đây là cách làm chuẩn trong quản lý vốn, không phải rủi ro thêm miễn là risk% mỗi lệnh giữ đúng mức.

---

## 4. Định nghĩa 3 mức conviction — theo cascade (`market_analysis_method.md`), KHÔNG phải cộng dồn điều kiện

**Sửa 2026-07-07 (đồng bộ với sửa lỗi "kết hợp phẳng" ở `market_analysis_method.md`):** bản đầu viết 3 tầng kiểu cộng dồn ("Tầng 1 + X = Tầng 2, Tầng 2 + Y = Tầng 3") — đúng lỗi kết hợp phẳng đã sửa. Đồng thời chữ "Tầng" ở đây (nghĩa: MỨC conviction, 1 kết quả đầu ra) trùng với chữ "Tầng" ở `market_analysis_method.md` (nghĩa: vai trò cấu trúc trong cascade — KHI NÀO/TRIGGER/HƯỚNG/XÁC NHẬN, đầu vào) — 2 nghĩa khác nhau hoàn toàn, dùng chung 1 từ gây nhầm. Đổi tên ở ĐÂY thành **"Mức"** để tránh trùng — "Tầng" từ giờ CHỈ dùng cho 4 vai trò cấu trúc trong `market_analysis_method.md`.

**Sửa 2026-07-10 (sau `trading_method_first_principles.md` mục 7.4) — thay "Tầng 3 rõ đến đâu" (cảm tính) bằng checklist bằng chứng cụ thể:** sizing phải tỷ lệ với ĐỘ MẠNH edge đo được (tinh thần Kelly — xem file trên), không phải cảm nhận. Vì dự án không có win-rate đo được để tính Kelly thật, dùng proxy gần nhất khả thi: **đếm số mảnh Confirmed đang CÓ MẶT cùng lúc** tại thời điểm entry, không phải tự đánh giá "rõ tới đâu".

**Checklist 4 mảnh (từ `market_analysis_method.md` cascade, mỗi mảnh 1 vai trò riêng, không cộng dồn phẳng):**
- [ ] **Tầng 1 mở cửa:** đang trong overlap London/NY, HOẶC ngoài overlap nhưng có Tầng 2 mạnh bù đắp
- [ ] **Tầng 2 có trigger thật:** volume spike (E3) hoặc trước giờ tin lớn/London Fix đã biết (I2/J1) — không phải "không có gì đặc biệt"
- [ ] **Mục 3b không cảnh báo hấp thụ:** tại đúng bar trigger, KHÔNG thấy thân nến nhỏ/wick dài kèm volume cao (nếu CÓ dấu hiệu này → tự động hạ 1 Mức, bất kể các mục khác)
- [ ] **Tầng 3 đa khung đồng thuận:** D1 và H4 cùng hướng, không lệch nhau

**Cách quyết Mức (đúng cascade, không phải đếm điều kiện):**
- **Nền tảng chính = số mục checklist đạt (trừ mục 3b, vốn chỉ có quyền HẠ):** đạt 1-2/3 mục đầu → nền Mức 1. Đạt cả 3 mục đầu (Tầng 1 mở + Tầng 2 có trigger + Tầng 3 đồng thuận) → nền Mức 2. Đạt cả 3 mục đầu VÀ Mduc có thêm conviction cá nhân từ kinh nghiệm (phần AI không lượng hóa được) → nền Mức 3.
- **Tầng 1 (KHI NÀO) đặt TRẦN:** ngoài overlap và không có Tầng 2 (trigger) mạnh đi kèm → trần tối đa Mức 2, bất kể các mục khác đạt bao nhiêu.
- **Mục 3b + Tầng 4 (XÁC NHẬN/LỌC) chỉ có quyền HẠ hoặc phủ quyết:** dính cảnh báo hấp thụ (mục 3b) hoặc cảnh báo Loại A → hạ ít nhất 1 mức hoặc bỏ lệnh hoàn toàn tùy mức độ nghiêm trọng — KHÔNG có tầng nào được phép tự ý NÂNG mức lên.

| Mức | Risk mục tiêu | Điều kiện nền (checklist) tối thiểu |
|---|---|---|
| **1 — Thăm dò** | 1,0% ($2) | Đạt 1-2/3 mục đầu (Tầng 1/Tầng 2/Tầng 3) |
| **2 — Đa khung xác nhận** | 2,0% ($4) | Đạt cả 3 mục đầu, không dính cảnh báo mục 3b |
| **3 — Full confluence** | 3,0% ($6) | Đạt cả 3 mục đầu + conviction cá nhân cao, không dính cảnh báo mục 3b |

**Lưu ý quan trọng:** checklist này thay "cảm tính" bằng "đếm bằng chứng cụ thể đang có" — vẫn KHÔNG phải Kelly thật (không có win-rate đo được để backtest rubric này — xem Nhóm Z5/Z5b/Z6), chỉ gần với tinh thần Kelly hơn hiện trạng cũ. Giá trị của "conviction cá nhân" ở Mức 3 vẫn nằm ở kinh nghiệm của Mduc — thứ AI không thay được, checklist chỉ giữ kỷ luật (không tự nâng mức giữa chừng vì FOMO, không hạ mức vì sợ hãi sau thua lỗ).

---

## 5. Bảng rủi ro-hủy-diệt (risk-of-ruin) — để Mduc tự quyết trần risk%, không phải tôi áp đặt

Tính theo % vốn HIỆN TẠI mỗi lệnh (không compounding ngoài công thức lũy thừa chuẩn), giả định thua liên tiếp N lệnh:

| Risk%/lệnh | 5 lệnh thua liên tiếp | 10 lệnh | 15 lệnh | 20 lệnh | 30 lệnh |
|---|---|---|---|---|---|
| 1% | $190,2 (−4,9%) | $180,9 (−9,6%) | $172,0 (−14,0%) | $163,6 (−18,2%) | $147,9 (−26,0%) |
| 2% | $180,8 (−9,6%) | $163,4 (−18,3%) | $147,7 (−26,1%) | $133,5 (−33,2%) | $109,1 (−45,5%) |
| 3% | $171,7 (−14,1%) | $147,5 (−26,3%) | $126,7 (−36,7%) | $108,8 (−45,6%) | $80,2 (−59,9%) |
| 5% (tham khảo, KHÔNG phải mức đề xuất) | $154,8 (−22,6%) | $119,7 (−40,1%) | $92,7 (−53,7%) | $71,7 (−64,2%) | $42,9 (−78,5%) |

**Đọc bảng này thế nào:** dự án không có đủ căn cứ (không có win rate đã kiểm chứng, vì không còn tín hiệu hướng Confirmed) để tính risk-of-ruin chuẩn kiểu Kelly — bảng trên chỉ là "nếu chuỗi thua dài X lệnh xảy ra, vốn còn lại bao nhiêu", để Mduc tự đối chiếu với khả năng chịu đựng tâm lý + số vốn có thể bổ sung thêm nếu cần, không phải con số dự án "chứng minh" là an toàn.

**Đề xuất mặc định của tôi (Mduc có thể điều chỉnh):** trần Mức 3 ở 3% — 15-20 lệnh thua liên tiếp mới về vùng -37% đến -46%, đủ dư địa cho giai đoạn thăm dò ban đầu trong khi vẫn tôn trọng ý Mduc rằng risk không nên cứng nhắc quá nhỏ.

---

## 6. Chi phí cố định ăn vào risk% — vì sao Mức 1 chỉ nên dùng để thăm dò, không phải mức chính

| Mức | Risk $ | Chi phí cố định $0,24 chiếm | 
|---|---|---|
| 1 | $2,00 | 12,0% risk bị ăn bởi chi phí mỗi lệnh |
| 2 | $4,00 | 6,0% |
| 3 | $6,00 | 4,0% |

Đây là hệ quả trực tiếp của phát hiện xuyên suốt dự án (Track A/B, mục 5 `research_summary.md`) — chi phí cố định ăn tỷ trọng lớn hơn trên risk nhỏ hơn. Mức 1 (thăm dò) vẫn dùng được nhưng nên hiểu đây là "học phí" cao hơn tương đối, không phải mức để giao dịch chính.

---

## 7. Ví dụ tính đầy đủ (dùng số liệu sống thật từ Giai đoạn 1)

Giả sử Mduc thấy 1 setup: đa khung H4/D1 đồng thuận hướng long, bối cảnh Phase 1 lúc đó là overlap London/NY, không dính lý do nào trong bảng Reject → đạt **Mức 2** (risk mục tiêu $4). Stop kỹ thuật đặt dưới swing low gần nhất, cách giá vào $2,50.

```
lots_can_dat = 0.01 x (4.00 / 2.50) = 0.016
lots_thuc_te = làm tròn xuống bội số 0,01 → 0,01 lot (bước 0,01, 0,016 làm tròn xuống = 0,01)
risk_thuc_te = 0,01 x $2,50 / 0,01 = $2,50 (thấp hơn mục tiêu $4 một chút do làm tròn xuống — chấp nhận được, KHÔNG bao giờ làm tròn LÊN vì sẽ vượt mục tiêu risk)
```

Nếu stop rộng hơn, ví dụ $5 (vượt mức tối đa $4 của Mức 2 — xem mục 2): lot tối thiểu 0,01 đã cho risk=$5, cao hơn mục tiêu → Mduc phải chọn: (a) chấp nhận risk $5 thay vì $4 (~2,5% thay vì 2%, lệch nhẹ không nghiêm trọng), hoặc (b) tìm điểm stop chặt hơn nếu cấu trúc chart cho phép, hoặc (c) bỏ qua lệnh này.

---

## 8. Ngân sách "học phí" thử nghiệm — $40 (20% vốn), thêm 2026-07-08

**Vì sao cần, khác hẳn Mức 1-3:** tính đến 2026-07-08, 3/3 Decision Memo đều KHÔNG vào lệnh — phần lớn vì SL cấu trúc thật (H4/D1) luôn rộng hơn trần Mức 1-3 (mục 2) ở lot tối thiểu 0,01. Hệ quả: vòng lặp "thử → sai → học" (Giai đoạn 4) chưa từng thực sự bắt đầu, vì chưa có lệnh thật nào. Mduc xác nhận (2026-07-08): ưu tiên thử nghiệm thật có kỷ luật hơn là tiếp tục chờ 1 setup vừa đủ chặt SL vừa đúng Mức — vì bản thân sự thiếu hụt dữ liệu thật mới là rào cản lớn nhất lúc này, không phải thiếu lý thuyết.

**Ngân sách đã xác nhận: tổng $40 (20% vốn $200), tách hoàn toàn khỏi công thức risk% Mức 1-3.**

**Quy tắc:**
- Trần mỗi lệnh thử nghiệm: **$15** (để còn ít nhất ~2-3 lệnh trong ngân sách, không đốt hết ngân sách chỉ trong 1 lệnh).
- **Tầng 3 vẫn phải đạt tối thiểu nền Mức 2** (D1+H4 đồng thuận rõ, mục 4) — ngân sách này nới lỏng đúng 1 thứ (trần SL$ ở mục 2), KHÔNG nới lỏng chất lượng đọc hướng. Không phải "cứ vào bừa để có dữ liệu".
- **Dừng cứng khi tổng lỗ thực tế từ các lệnh thử nghiệm chạm $40** — không tự động tiếp tục, phải dừng lại và cùng Mduc xem lại (đã học được gì, ngân sách có nên gia hạn không) trước khi mở thêm.
- Mọi lệnh thử nghiệm PHẢI ghi rõ `loai_lenh = thu_nghiem` trong `trade_journal.csv` (xem `phase4_forward_log_review.md` mục 1) — tách bạch khỏi lệnh Mức 1-3 thường khi review sau này, tránh nhầm "chiến lược tệ" với "đây vốn là học phí đã biết trước có rủi ro cao hơn".
- Mục đích DUY NHẤT của ngân sách này là tạo dữ liệu forward-log thật — không phải kỳ vọng lợi nhuận. Thắng/thua từng lệnh không quan trọng bằng việc tích lũy đủ số lệnh để đánh giá Tầng 3 có đáng tin không.

---

## 9. Chưa làm ở bước này

Giai đoạn 3 (quản lý lệnh sau entry — debias, không phải rule mới) và Giai đoạn 4 (nhật ký forward-log) — làm sau khi Giai đoạn 2 được xác nhận ổn.

**Đã xác nhận 2026-07-07 — field gốc từ `mt5.symbol_info('XAUUSDm')`:**
```
digits = 3, point = 0.001, trade_tick_value = 0.1, trade_tick_size = 0.001,
trade_contract_size = 100.0, volume_min = 0.01, volume_step = 0.01
```
Khớp đúng suy luận mục 1: 1,0 lot, $1 giá di chuyển = 1000 tick × $0,1 = $100 (nhất quán với contract_size=100oz × $1/oz = $100) → ở 0,01 lot = $1. Cross-check cả 3 nguồn (D1 ATR, spread $0,24, field gốc) đều cho đúng 1 tỷ lệ 1:1 — công thức size lệnh mục 1 chính thức đã verify bằng số liệu gốc, không chỉ suy luận ngược. **Giai đoạn 2 — trạng thái: HOÀN TẤT.**

---

## 9. Quy tắc đòn bẩy khi thực thi qua BingX futures (thêm 2026-07-12, Mduc nêu tiêu chuẩn 200-500x — đã điều chỉnh thành rule)

**Nguyên tắc gốc:** trên futures, risk mỗi lệnh = qty × SL_distance — KHÔNG phụ thuộc đòn bẩy. Đòn bẩy chỉ quyết định (a) margin khoá = notional/leverage và (b) **khoảng cách thanh lý ≈ 1/leverage − MMR**. Vì vậy đòn bẩy là OUTPUT tính từ setup, không phải con số chọn trước theo sở thích.

**Ràng buộc sống còn — thanh lý phải nằm NGOÀI SL:** nếu khoảng cách thanh lý < SL distance, sàn đóng lệnh TRƯỚC khi SL chạy — mất toàn bộ margin + phí thanh lý, ở giá tệ hơn SL, và toàn bộ risk-check Giai đoạn 2 thành vô nghĩa. Công thức trần: `lev_max_safe = 1/(sl_pct × 1,3 + MMR)`. Công cụ: `analysis/leverage_guard.py` (chạy cho từng setup đã chọn từ menu enumerator, TRƯỚC khi đặt lệnh).

**Số cụ thể với SL cấu trúc swing-mode GOLD (giá ~4120, MMR giả định 0,5% [CHƯA XÁC NHẬN]):** SL $14 (0,34%) → trần ~106x; SL $28 (0,68%) → trần ~72x. **Tức 200-500x KHÔNG tương thích với SL cấu trúc swing thông thường** — dải đó chỉ hợp lệ cho SL rất chặt (<~0,1-0,2%) VÀ sau khi MMR thật đã verify thấp hơn giả định. Đòn bẩy cao hơn mức cần cũng KHÔNG tăng lợi nhuận (risk đã cố định bởi qty×SL) — chỉ kéo thanh lý lại gần.

**Việc BẮT BUỘC trước khi vào vốn thật trên BingX:** verify MMR thật bằng Demo Trading — đặt 1 lệnh demo, so giá thanh lý sàn hiển thị với công thức của `leverage_guard.py`; nếu khớp, thay `MMR_DEFAULT` bằng số thật; nếu lệch, sửa công thức theo sàn (số của sàn là thẩm quyền). Đây cũng chính là bước demo còn mở ở `bingx_execution_research.md` mục 7.

**BỔ SUNG 2026-07-13 (sửa sau lệnh thật BINGX-001 — CROSS vs ISOLATED, Mduc chỉ ra):** Công thức "khoảng cách thanh lý ≈ 1/leverage − MMR" và trần của `leverage_guard.py` **chỉ đúng cho margin ISOLATED** (chỉ phần margin cấp cho lệnh làm collateral). Với **CROSS**, collateral là **toàn bộ số dư tài khoản** → khoảng cách thanh lý phụ thuộc equity_tổng ÷ notional, thường **xa hơn nhiều**, và SL cấu trúc chạy bình thường. Ví dụ BINGX-001: margin $15, notional $3000, nhưng CROSS trên tài khoản ~$200 → loss cho phép ~$185 → liq ~4336; SL 4098.6 an toàn nằm sâu bên trong. Nếu để ISOLATED, liq ~4094 sẽ ép TRƯỚC SL 4098.6.

⇒ Có **hai chế độ hợp lệ, KHÔNG phải "luôn ISOLATED"** (rule cũ ngầm giả định ISOLATED là sai):
- **ISOLATED** — trần cứng loss/lệnh = margin, nhưng đòn bẩy cao thì liq có thể ép trước SL → BẮT BUỘC theo trần `leverage_guard.py`. Chọn khi muốn giới hạn tuyệt đối thiệt hại 1 lệnh VÀ SL đủ rộng so với liq. Ở 200x + SL cấu trúc, ISOLATED gần như luôn liq trước SL → tránh.
- **CROSS + vol nhỏ (mặc định của Mduc)** — SL được bảo vệ (liq xa), KHÔNG có trần cứng/lệnh → rủi ro kiểm soát bằng **QTY**: chọn qty sao cho (a) qty × SL_distance = risk $ mục tiêu, VÀ (b) qty × gap-xấu-nhất-hợp-lý vẫn sống được so với tài khoản (VD gap −$38 × 0.7346 = ~$28 ≈ 14% của $200 — chấp nhận được). Đòn bẩy cao chỉ khoá ít margin, không đổi risk.

**Sửa quy trình:** với CROSS, ràng buộc bắt buộc KHÔNG phải trần đòn bẩy ISOLATED mà là **size discipline + gap survivability** (qty là biến kiểm soát). Vẫn chạy `leverage_guard.py` để BIẾT liq-ISOLATED (đề phòng đổi chế độ), nhưng trong CROSS đừng coi trần đó là chặn cứng. Verify MMR thật (bước Demo) vẫn cần cho cả hai chế độ vì nó vào công thức liq.
