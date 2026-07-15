# Phân cấp quyết định — bản đồ KHÁI NIỆM (khác `system_architecture.md` là bản đồ HẠ TẦNG)

**Tạo:** 2026-07-09. **Vấn đề file này giải quyết:** dự án có nhiều trục đánh số/nhãn song song (Nhóm, Tầng, Giai đoạn, Mức, Mode, sl_type, Phase-cũ) nằm rải rác ở nhiều file — mỗi trục đúng trong phạm vi riêng, nhưng chưa có nơi nào vẽ chúng CẠNH NHAU để thấy cách nối. Hệ quả: mỗi thread/AI mới phải tự suy luận lại quan hệ giữa các trục (tốn công, dễ suy luận sai). File này KHÔNG tạo nội dung mới về thị trường — chỉ trỏ đúng nguồn thẩm quyền cho từng cấp + hình thức hoá 1 cấp còn thiếu (Cấp 2 — Mode).

**Nguyên tắc:** mỗi cấp dưới đây trả lời 1 CÂU HỎI KHÁC NHAU. Không cấp nào là "phiếu bầu" cộng vào cấp khác — đúng tinh thần cascade đã học được ở `market_analysis_method.md` (bài học Nhóm W), áp dụng lên chính cách tổ chức tài liệu.

---

## Sơ đồ tổng — 5 cấp, nhỏ nhất → lớn nhất

```
Cấp 0 — NGUYÊN LIỆU THÔ (Nhóm A→Z7b)
   │  "Cơ chế X có Confirmed bằng dữ liệu thật không?"
   │  Nguồn: hypotheses_to_test.md, confirmed_mechanisms_catalog.md
   ▼
Cấp 1 — NHẬN ĐỊNH THỊ TRƯỜNG (Tầng 1→2→3→4, CỐ ĐỊNH — 1 quy trình duy nhất, không rẽ nhánh)
   │  "Ngay bây giờ, thị trường đang có hướng gì, đáng tin tới đâu?"
   │  Nguồn: market_analysis_method.md mục 1-4 (Tầng 1-4)
   │  Đầu ra: hướng + trần conviction + trigger + veto (Decision Memo mục 6)
   ▼
Cấp 2 — MODE (RẼ NHÁNH — chọn cách THI CÔNG, hình thức hoá 2026-07-09)
   │  "Với nhận định vừa có, xây entry/SL/TP theo cách nào?"
   │  Nguồn: market_analysis_method.md mục 3a/3f/3g (swing) + mục 8 (scalping) + mục "Chọn Mode" dưới đây
   ▼
Cấp 3 — GIAI ĐOẠN THỰC THI (trục THỜI GIAN của 1 lệnh, độc lập Cấp 1/2)
   │  "Trước/trong/sau lệnh này, việc gì cần làm?"
   │  Nguồn: phase1_pretrade_decision_framework.md → phase5_alerting_when_to_check_in.md
   ▼
Cấp 4 — HẠ TẦNG HỆ THỐNG (ai chạy gì, file nào, khi nào)
      Nguồn: system_architecture.md
```

Cấp 1 và Cấp 3 KHÔNG chồng lên nhau dù cả 2 đều có vẻ "theo trình tự": Cấp 1 là NỘI DUNG phân tích (cascade Tầng), Cấp 3 là THỜI ĐIỂM thực thi (Giai đoạn). 1 Decision Memo (Cấp 1 đầy đủ) được TẠO RA trong lúc đang ở Giai đoạn 1-2 (Cấp 3) — 2 trục cắt nhau, không phải 1 trục nối dài trục kia.

---

## Cấp 2 — Mode: hình thức hoá (phần thật sự mới của file này)

**ĐÃ ĐÓNG 2026-07-11: toàn bộ nhánh scalping-mode (sniper_micro/scalp_bidir/scalp_range_revert) đã dừng — xem `market_analysis_method.md` mục 8.** Cấp 2 hiện chỉ còn 1 Mode sống: **swing-mode**. Bảng dưới giữ nguyên làm lịch sử tham khảo (không xoá) để hiểu vì sao khái niệm "Mode" từng cần hình thức hoá — không còn là bước RẼ NHÁNH thật trong vận hành sống, vì chỉ còn 1 lựa chọn.

Trước 2026-07-09, mục 8 `market_analysis_method.md` tự mô tả là "phương pháp thay thế song song" — đúng về cơ chế nhưng chưa có bước QUYẾT ĐỊNH tường minh giữa "đã có nhận định Cấp 1" và "chọn cách thi công". Bảng dưới gom các tiêu chí đang nằm rải rác trong mục 8 thành 1 bước rõ ràng.

### Danh sách Mode hiện có

| Mode | Cách xây entry/SL | Trạng thái trưởng thành | Nguồn |
|---|---|---|---|
| **swing-mode** | SL từ swing M15/H4 fractal-confirm (mục 3a/3f), hoặc tạm bằng bar hấp thụ effort-vs-result khi chưa đủ fractal (mục 3g, Exploratory, giới hạn Mức 1/$40) | **Mặc định, đã có pipeline chạy thật** — forward-log ở `no_trade_log.csv` (toàn bộ case tới nay đều no-trade vì fail risk check, nhưng quy trình đã vận hành) | mục 3a/3f/3g |
| **scalping-mode** (sniper_micro) | SL từ rejection M1/M5 tại vùng S/R đã biết trước (khoá 1 chiều theo Tầng 3a D1/H4), có lọc nhiễu đa khung nhỏ bắt buộc (mục 8, rule 3b) | **Exploratory, có forward-log tự động qua `mcp/sniper_watcher.py`** (đã qua 5 vòng vá theo audit chéo, backtest+placebo domain-vật-chất xác nhận edge không phải artifact — xem `market_analysis_method.md` mục 8) — độ trễ phân tích qua chat (case 13/14) đã giải bằng tự động hoá alert-only | mục 8 |
| **scalping-mode 2 chiều** (scalp_bidir, thêm 2026-07-09) | SL từ rejection M1 tại vùng M5 tự nhận diện — hướng đọc lại ĐỘC LẬP mỗi lần từ cấu trúc M5 sống (KHÔNG khoá theo Tầng 3a D1/H4), mini-cascade M5(context)→M1(execution) | **Exploratory, THỦ CÔNG (không tự động hoá được)** — dùng cho market condition KHÔNG khớp 2 sub-mode cụ thể bên dưới. Ra đời sau khi đối chiếu Nhóm Z5-Z7b (tín hiệu hướng cơ học 2 chiều đã Reject dứt điểm 2 lần ở H1) — `scalping_bidirectional_m1m5_research.md` + `scalping_bidirectional_m1m5_checklist.md` | `scalping_bidirectional_m1m5_checklist.md` |
| ⤷ **range-revert** (scalp_range_revert, thêm 2026-07-09, **TẠM DỪNG 2026-07-10**) | Sub-mode cụ thể hoá của scalp_bidir — fade tại biên 1 range $3-15 CHƯA bị phá, TP=25% vào range | **⚠️ Hạ xuống Nghi ngờ mạnh/gần Reject cho bản thực chiến** — kiểm chứng ngược 2026-07-10 phát hiện avg_R=+0,0776 gốc bị thổi phồng bởi các lệnh TP chạm gần như ngay lập tức (không đủ khoảng cách để vào lệnh thật); lọc lại chỉ giữ lệnh có ≥$2 khoảng cách entry→TP → avg_R ÂM hoặc gần 0 ở mọi mức độ trễ 0-5 phút. `mcp/range_revert_watcher.py` đã tắt bắn thông báo (`LIVE_ALERTS_ENABLED=False`), chỉ còn ghi log nghiên cứu — `scalping_range_revert_checklist.md` | `scalping_range_revert_checklist.md` |
| ⤷ **failed-break** (scalp_failed_break, đã test 2026-07-09) | Sub-mode gần G2 nhất (đã Reject percentile 0/200) — giá phá qua biên rồi rút lại | **KHÔNG đủ bằng chứng, KHÔNG dùng live** — n=221, permutation p=0,21 (không ý nghĩa), outlier-check lật dấu chỉ với 2 lệnh. Phát hiện phụ: M5-confirm cải thiện avg_R từ -0,1599 (M1 thô) lên +0,0111 — chưa đủ nhưng xác nhận giá trị bộ lọc M5 — `analysis/test_failed_break_scalp_backtest.py` | Chưa có checklist — parked |
| ⤷ **momentum-breakout** (chưa test) | Sub-mode chưa test — giá phá biên VÀ giữ được | **Chưa làm — trùng archetype Z7 (kết quả ảo lớn nhất lịch sử dự án), ưu tiên thấp nhất, cần spread/slippage filter chặt trước khi thử** | Chưa có |

### Tiêu chí chọn Mode (LỊCH SỬ — không còn áp dụng từ 2026-07-11, chỉ còn swing-mode)

Sau khi Cấp 1 đã cho hướng (tối thiểu Mức 1), kiểm tra THEO THỨ TỰ — bất kỳ điều kiện nào KHÔNG đạt → mặc định **swing-mode**:

1. **Giá có đang ở/gần 1 vùng S/R đã xác định trước không** (điều kiện tiên quyết cơ học của mục 8 bước 2)? Không có vùng rõ → swing-mode.
2. **Regime biến động hiện tại có phải CAO không** (đọc từ `context_snapshot_state.json`)? Regime CAO → mục 8 tự cảnh báo "không phải lúc lý tưởng để bắt đầu thử" → nghiêng về swing-mode, hoặc scalping-mode với thận trọng gấp đôi nếu đã có kinh nghiệm.
3. **Mduc có đang trực tiếp theo dõi sát (không qua trễ chat) không?** Đây là điều kiện MẤU CHỐT chưa giải quyết được — nếu quyết định qua Cowork/chat như bình thường, độ trễ phân tích (vài phút) đã chứng minh đủ để giá vượt qua vùng entry hợp lý (case thử đầu tiên, mục 8). Chỉ chọn scalping-mode khi Mduc chấp nhận tự đặt lệnh ngay khi thấy rejection (không chờ Cowork xác nhận đầy đủ), HOẶC giá đang tương đối đứng yên vài phút sau rejection.
4. **Ngân sách còn trong $40 thử nghiệm, Mức ≤ 1?** scalping-mode hiện chỉ nên chạy trong ngân sách này cho tới khi có forward-log riêng.

Nếu cả 4 đều đạt → có thể cân nhắc scalping-mode, VẪN ghi rõ `sl_type = sniper_micro` để tách bạch đánh giá sau. Mặc định an toàn khi không chắc: **swing-mode**.

### Ranh giới BẮT BUỘC — không được vi phạm khi thêm Mode mới sau này

**Sửa 2026-07-09 (khi thêm scalp_bidir):** bản viết gốc của mục này nói "Hướng LUÔN đến từ Cấp 1 (Tầng 3a) duy nhất" — câu này viết khi dự án mới có 1 Mode cần hướng (sniper_micro, tình cờ luôn khoá theo D1/H4 nên chưa cần phân biệt). Giờ có scalp_bidir đọc hướng riêng ở M5, cần nói rõ RANH GIỚI THẬT đằng sau câu đó, không phải chính câu đó theo nghĩa đen:

**Ranh giới thật (đúng bài học Constraint #6 — `master_strategy_synthesis.md` Phần II.6): hướng KHÔNG BAO GIỜ được suy ra từ 1 công thức/chỉ báo CƠ HỌC tự động (RSI, EMA cross, wick shape, hay bất kỳ combination "atomic piece Confirmed" nào ghép lại) — vì Tầng 3 không có mảnh cơ học nào để kết hợp (Z5-Z7b đã Reject dứt điểm cả 2 archetype fade/continuation). Hướng CHỈ được phép đến từ 1 trong 2 nguồn: (a) Tầng 3a D1/H4 cố định (sniper_micro, swing-mode), hoặc (b) người+AI đọc trực tiếp cấu trúc ở khung nhỏ hơn theo đúng cách Tầng 3a vẫn làm ở D1/H4 — tức PHÁN ĐOÁN, không phải CÔNG THỨC (scalp_bidir, đọc M5 mục 8b `market_analysis_method.md`).** Nếu 1 Mode mới trong tương lai để 1 oscillator/indicator TỰ NÓ quyết định hướng mà không qua phán đoán người+AI — đây là dấu hiệu lặp lại đúng sai lầm Z5-Z7b, dừng lại ngay. **Phần được phép khác nhau giữa các Mode: cách xây entry/SL/TP, khung thời gian đo cấu trúc, khung thời gian/độc lập của việc đọc hướng (cố định nhiều giờ hay đọc lại mỗi lần), và ràng buộc khả thi thực thi.**

### Liên kết sang Cấp 3 (Giai đoạn) — đã audit 2026-07-09 (đọc đầy đủ phase1-5 + đối chiếu schema thật `trade_journal.csv`/`no_trade_log.csv`)

- **Giai đoạn 2 (sizing) — ĐÃ AUDIT, KHÔNG có lỗ hổng.** Công thức `phase2_conviction_risk_sizing.md` mục 2 thuần túy là toán $ risk, mode-agnostic đúng nghĩa — không cần biết Mode đang chọn để hoạt động đúng. Liên kết chỉ chạy 1 chiều: mục 8 `market_analysis_method.md` (scalping-mode) tự ghi chú "SL ≤ $6 thì dùng công thức Mức 1-3 chuẩn" — đây là hệ quả tự nhiên của SL scalping thường hẹp hơn, không phải thiếu sót ở phase2.
- **Giai đoạn 3 (quản lý lệnh) — ĐÃ VÁ (2026-07-09).** `phase3_position_management_debias.md` mục 6 mới bổ sung: câu hỏi 4 pre-commitment (thời gian tối đa chờ đợi) cần tính bằng PHÚT cho scalping-mode thay vì GIỜ như swing-mode, và nói thẳng Check-in Memo (mục 3) nhiều khả năng không kịp dùng cho scalping-mode — quản lý lệnh loại này gần như phải là quyết định tức thời tại chỗ của Mduc, không đợi AI xác nhận giữa chừng.
- **Giai đoạn 5 (alerting) — giới hạn đã biết, chưa gây sự cố.** Trigger "+0,5R/+1R" (mục 2) khó hoạt động đúng với scalping-mode vì SL có thể nhỏ tới $0,71 (case 10) — đạt/vượt R-milestone gần như tức thời, trong khi `alert_watcher.py` poll mỗi 2 phút. Chưa có lệnh sniper_micro thật nào chạy nên chưa kiểm chứng — ghi nhận để biết trước.
- **Giai đoạn 4 (log) — KHÔNG có lỗ hổng.** `sl_type` (`fractal`/`exploratory_3b`/`sniper_micro`) map đúng 1-1 với Mode. Ngoài ra phát hiện thêm 1 trục bị bỏ sót ở bảng đối chiếu trục (mục dưới) — `loai_lenh` — đã bổ sung.

---

## Bảng đối chiếu TRỤC — tránh nhầm lẫn giữa các hệ đánh số song song

| Trục | Trả lời câu hỏi gì | Ví dụ giá trị | Nguồn thẩm quyền | Cấp tương ứng | Cảnh báo nhầm lẫn |
|---|---|---|---|---|---|
| **Nhóm** (A→Z7b) | "Cơ chế này được test ở đâu trong lịch sử dự án?" | E3, G2, Z6 | `hypotheses_to_test.md` | Cấp 0 | Chỉ tra cứu nguồn gốc, KHÔNG dùng trong vận hành sống hàng ngày |
| **Tầng** (1-4) | "Mảnh này giữ vai trò cấu trúc gì trong Nhận định?" | Tầng 3 = HƯỚNG | `market_analysis_method.md` | Cấp 1 | Cố định, giống nhau ở MỌI Mode — không đổi theo swing/scalping |
| **Mode** (swing/scalping) | "Nhận định xong rồi, xây lệnh kiểu gì?" | swing-mode | `market_analysis_method.md` mục 3/8 + file này | Cấp 2 | Mới hình thức hoá 2026-07-09 — trước đây chỉ là "phương pháp song song" không tên |
| **Giai đoạn** (1-5) | "Đang ở bước nào của quy trình 1 lệnh theo thời gian?" | Giai đoạn 2 = sizing | `phase1-5_*.md` | Cấp 3 | KHÔNG liên quan "Phase 0-10" cũ — 2 trục đánh số độc lập, trùng chữ ngẫu nhiên (đã cảnh báo ở `CLAUDE.md`) |
| **Mức** (1-3) | "Conviction cao tới đâu → risk% bao nhiêu?" | Mức 1 = thấp nhất | `phase2_conviction_risk_sizing.md` | 1 giá trị BÊN TRONG Giai đoạn 2 | Không phải trục độc lập ngang hàng Tầng/Giai đoạn — là output của Cấp 1 áp vào Cấp 3 |
| **sl_type** | "Lệnh/no-trade này dùng loại SL nào?" | `fractal`/`exploratory_3b`/`sniper_micro`/`scalp_bidir`/`scalp_range_revert` | schema `trade_journal.csv`/`no_trade_log.csv` | Nhãn LOG của Cấp 2 | Ánh xạ 1-1 với Mode/sub-mode — `scalp_failed_break` CHƯA dùng (chưa đủ bằng chứng), giữ tên sẵn trong tài liệu để không lẫn khi có forward-log sau này |
| **loai_lenh** (thêm 2026-07-09, phát hiện khi audit) | "Lệnh này dùng ngân sách nào — chuẩn hay học phí?" | `chuan`/`thu_nghiem` | schema `trade_journal.csv` (`phase2_conviction_risk_sizing.md` mục 8) | Độc lập với Mode, KHÔNG map 1-1 | ĐỘC LẬP với `sl_type`/Mode — 1 lệnh `sniper_micro` vẫn có thể là `chuan` hoặc `thu_nghiem` tuỳ ngân sách, không phải 2 trục trùng nhau |
| **Phase** (0-10, CŨ) | (lịch sử — roadmap nghiên cứu → EA cơ học) | Phase 6 = EA đầu tiên | `roadmap.md` (đã đóng) | Không còn cấp nào — chỉ lịch sử | KHÔNG dùng trong vận hành, chỉ tra khi hỏi lịch sử cũ |
| **Asset** (thêm 2026-07-12, theo plan đa-asset mục 3f) | "Mảnh Confirmed/Rejected này thuộc domain asset nào — có tự động áp sang asset khác không?" | XAUUSD (mặc định, không tiền tố) / BTC (`btc_`) | `CLAUDE.md` (quy ước đặt tên) + `system_architecture_multi_asset_plan.md` | Cắt NGANG mọi cấp — mỗi asset có bộ Nhóm/Tầng findings riêng | Câu trả lời mặc định là KHÔNG tự động áp sang — mọi Confirmed/Rejected gắn với asset nơi nó được test (domain/pattern/constraint); Tầng nào của asset mới chưa có bằng chứng riêng thì RỖNG, không mượn |

---

## Việc CHƯA làm trong file này (để ngỏ có chủ đích)

- Chưa audit `phase2_conviction_risk_sizing.md`/`phase3_position_management_debias.md` xem có lỗ hổng giả định ngầm swing-mode hay không — nêu ở mục "Liên kết sang Cấp 3" trên, để làm sau nếu cần.
- Chưa thêm Mode thứ 3 nào — chỉ hình thức hoá 2 Mode đã tồn tại thật trong tài liệu.
- Không đổi bất kỳ ngưỡng/công thức nào ở `market_analysis_method.md` — file này chỉ tổ chức lại cách các phần đã có kết nối với nhau.
