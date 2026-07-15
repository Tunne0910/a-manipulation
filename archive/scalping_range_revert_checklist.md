# Checklist range-revert scalp (sl_type=scalp_range_revert)

## ⚠️ TẠM DỪNG 2026-07-10 — KHÔNG dùng để vào lệnh thật

Sau khi Mduc báo "chiến lược sai hoàn toàn" (2026-07-09/10), kiểm chứng ngược bằng 2 script mới (`analysis/test_range_revert_trend_filter_recheck.py` + `analysis/test_range_revert_execution_lag_recheck.py`) cho kết quả: **con số +0,0776 avg_R của backtest gốc bị thổi phồng bởi các lệnh TP chạm gần như ngay lập tức (khoảng cách entry→TP quá nhỏ để thực sự vào lệnh được)**. Khi lọc lại chỉ giữ các lệnh có đủ khoảng cách thực chiến (≥$2, giống điều kiện `MIN_TP_DISTANCE_LIVE` trong watcher), winrate rơi xuống 24-33% và avg_R **ÂM hoặc gần 0** ở hầu hết mọi mức độ trễ thực thi (0-5 phút) — không còn là 1 chiến lược có edge dương. Xem mục "Kiểm chứng ngược 2026-07-10" bên dưới để biết chi tiết số liệu.

`mcp/range_revert_watcher.py` đã đặt `LIVE_ALERTS_ENABLED=False` — script vẫn chạy/tính/ghi log để tiếp tục nghiên cứu nhưng KHÔNG bắn toast/ntfy nữa. Mọi tín hiệu đã bắn trước đó (2026-07-09) nên coi là KHÔNG đáng tin, không dùng làm căn cứ vào lệnh nếu còn vị thế mở dựa trên chúng.

**Trạng thái hypothesis:** hạ từ [Exploratory — đã qua 4 lớp kiểm] xuống **[Nghi ngờ mạnh / gần Reject cho phiên bản thực chiến được]** — cơ chế "range chưa bị phá + rejection tại biên" ở mức bar-by-bar vẫn cho số dương trong backtest thô, nhưng phiên bản ĐÒI HỎI ĐỦ KHOẢNG CÁCH ĐỂ VÀO LỆNH THẬT (điều kiện bắt buộc với bất kỳ hệ thống live nào, tự động hay thủ công) thì không còn dương. Cần thiết kế lại từ đầu (không phải vá tham số) nếu muốn tiếp tục theo hướng này — xem đề xuất ở cuối file.

## Kiểm chứng ngược 2026-07-10 — số liệu chi tiết

1. **Giả thuyết "trend giả dạng range" bị bác bỏ:** áp lại bộ lọc NET_DRIFT (loại giai đoạn dịch chuyển ròng >50% độ rộng range) vào backtest gốc — subset "trending" (612/1995 lệnh, 30,7%) cho avg_R=+0,0806, subset "ranging thật" cho avg_R=+0,0763 — GẦN NHƯ BẰNG NHAU. Edge gốc không hề đến từ giai đoạn trend giả dạng range như tôi từng suy đoán. Đã bỏ bộ lọc NET_DRIFT khỏi watcher (không có cơ sở, sẽ loại oan ~30% tín hiệu tốt như nhau).
2. **Nghi phạm thật — độ trễ + yêu cầu khoảng cách tối thiểu để vào lệnh:** mô phỏng vào lệnh trễ 0/1/2/3/5 phút so với lúc tín hiệu xuất hiện (khớp thực tế watcher quét mỗi phút + người đọc/quyết định), CHỈ giữ lại các lệnh có TP đúng phía và cách entry ≥$2 (giống hệt bộ lọc mới trong watcher):
   - LAG=0 phút (tốt nhất có thể): 23,4% lệnh qua được lọc, winrate=33,0%, avg_R=**-0,0128**
   - LAG=1 phút: 22,2% qua lọc, winrate=24,5%, avg_R=**-0,2258**
   - LAG=2 phút: 21,1% qua lọc, winrate=25,0%, avg_R=**-0,0087**
   - LAG=3 phút: 19,7% qua lọc, winrate=24,9%, avg_R=+0,0600
   - LAG=5 phút: 16,3% qua lọc, winrate=25,3%, avg_R=+0,0387
   
   Ngay cả ở LAG=0 (giả định lý tưởng, không có độ trễ nào), tỷ lệ TP sai phía đã là 22,3% — cho thấy đây không chỉ là vấn đề "trễ thông báo" mà là đặc tính cố hữu: phần lớn giá trị R dương trong backtest gốc đến từ các lệnh chạm TP gần như ngay khi tín hiệu xuất hiện (khoảng cách quá nhỏ để coi là 1 lệnh thực chiến được), còn phần "còn room để vào lệnh thật" thì tỷ lệ thắng rất thấp.

**Bằng chứng nền (LỊCH SỬ, không còn đại diện cho phiên bản thực chiến — giữ lại để biết đã từng đo gì):** `analysis/test_range_revert_scalp_backtest.py` — qua đủ 4 lớp kiểm (outlier-dependency KHÔNG lật dấu, split-half CẢ 2 nửa dương, permutation p=0,0000). Đã sửa 1 lỗi tautology trong công thức "range chưa bị phá" (2026-07-09, phát hiện khi build watcher) — edge sống sót sau khi sửa, nhưng phát hiện thêm rủi ro nhạy tham số kích thước cửa sổ. Vẫn [Exploratory] — dữ liệu chỉ ~103 ngày, CHƯA đủ dài để loại khả năng may mắn theo mùa/quý. KHÔNG dùng quá Mức 1/ngân sách $40 cho tới khi có đủ forward-log thật.

**Cách xác định "range chưa bị phá" đúng (sửa 2026-07-09):** nhìn 2 đoạn TÁCH BIỆT — đoạn cũ hơn (~30 phút, thiết lập biên trên/dưới) và đoạn gần đây hơn (~15 phút, PHẢI nằm trong biên đã thiết lập). Nếu đoạn gần đây đã có giá đóng ra ngoài biên cũ — range coi như đã phá, KHÔNG áp checklist này (đây là địa bàn failed-break).

**Khác `scalping_bidirectional_m1m5_checklist.md` (scalp_bidir gốc):** đây là bản CỤ THỂ HOÁ 1 trong các "market condition → mode" mà scalp_bidir đề xuất — có tham số đã backtest rõ ràng, không còn là phán đoán mở. `scalp_bidir` (đọc M5 tự do) vẫn dùng cho các tình huống KHÔNG khớp mô tả dưới đây.

**Vá lỗi 2026-07-09 (production bug — sau khi Mduc báo "setup liên tục, entry/tp/sl quá sát"):** đọc log thật xác nhận `range_revert_watcher.py` bắn 8 lần liên tiếp 11:49-12:00 UTC cho CÙNG 1 biên giá (4107.354) vì `dedup_key` gốc gồm cả timestamp nến rejection — đổi mỗi phút nên bị bắn lại liên tục trong lúc giá dập dềnh gần biên. Đã sửa: dedup_key chỉ còn boundary+direction + cooldown 30 phút. Đồng thời thêm lọc CHỈ CHO LIVE (không đổi backtest): bỏ qua tín hiệu nếu SL < $2,5. 8 tín hiệu 11:49-12:00 UTC là DUPLICATE của cùng 1 episode — không tính vào forward-log. State file đã reset.

**Vá lỗi nghiêm trọng hơn 2026-07-10 (sau khi Mduc báo "chiến lược sai hoàn toàn" + "lệnh short nhưng setup lại long"):** đối chiếu 9 tín hiệu bắn 14:00-17:34 UTC 2026-07-09 (đã qua lọc SL ở trên) — phát hiện **8/9 tín hiệu có TP nằm SAI PHÍA so với entry** (vd LONG nhưng TP thấp hơn entry, đúng ra phải cao hơn). Nguyên nhân gốc: `tp_price` tính từ biên range CỐ ĐỊNH tại lúc phát hiện, còn `entry_ref` là giá LIVE tại lúc bắn (trễ 1-2 phút) — nếu thị trường đang TREND thật (khớp với nhận định "đà lên rất mạnh" cùng ngày của Mduc) chứ không phải sideway, giá thường đã chạy vượt qua mục tiêu đảo chiều gần như ngay khi tín hiệu bắn ra, khiến TP "tụt lại sau lưng" giá hiện tại — nhìn giống như bắn sai hướng dù nhãn direction vẫn đúng. Đã thêm 2 lớp lọc mới (`mcp/range_revert_watcher.py`):
1. `MIN_TP_DISTANCE_LIVE=$2` + bắt buộc TP đúng phía với hướng — bỏ qua nếu sai.
2. `NET_DRIFT_MAX_FRAC=0.5` — nếu độ dịch chuyển NET của đoạn establish vượt quá 50% độ rộng range, coi là đang TREND chứ không phải RANGING (dù công thức "range chưa bị phá" cũ vẫn thoả về mặt toán học), bỏ qua.

Đã đối chiếu lại: nếu áp 2 lớp lọc này cho 9 tín hiệu hôm qua, chỉ còn ĐÚNG 1/9 lọt qua. Đây là dấu hiệu mode đang bắn tín hiệu kém chất lượng trong giai đoạn thị trường hiện tại (trend mạnh), không phải chỉ lỗi hiển thị. **[Exploratory — 2 lọc mới CHƯA qua backtest riêng, chỉ dựa trên quan sát thực tế 1 ngày]**, cần vài ngày forward-log tiếp theo để xác nhận đã đủ chặt hay chưa. Đồng thời rút gọn format thông báo (bỏ đoạn văn dài, chuyển sang từng dòng Entry/SL/TP/Lots/Range rõ ràng — Mduc từng báo "format khó đọc dài dòng").

**Khuyến nghị:** trong lúc chưa có batch tín hiệu mới sau vá để kiểm chứng, coi mọi setup range-revert bắn ra là [Exploratory mức cao hơn bình thường] — nên tự nhìn lại M5 thực tế trước khi vào lệnh thay vì tin thẳng, đặc biệt khi thị trường đang có đà rõ ràng 1 hướng.

---

## Điều kiện thị trường bắt buộc (bước 0 — kiểm tra trước khi làm gì khác)

Nhìn M5/M15 khoảng 30 phút - 1 giờ gần nhất: có đang dao động trong 1 dải rõ ràng RỘNG $3-15, KHÔNG bị phá thủng lần nào trong khoảng thời gian đó không?

- Không có dải rõ ràng (đang trend mạnh, hoặc dao động quá hẹp <$3, hoặc quá rộng >$15) → DỪNG, đây không phải market condition cho mode này. Nếu đang trend rõ theo Tầng 3a → dùng `sniper_micro`. Nếu range đã bị phá gần đây → đây là địa bàn failed-break/momentum-breakout, CHƯA có bằng chứng đủ tin, KHÔNG tự thực thi mode nào cho tình huống này.
- Có dải rõ ràng, chưa bị phá → tiếp bước 1.

## Bước 1 — Xác định 2 biên (đỉnh/đáy) của dải

Biên trên = mức cao nhất trong khoảng nhìn lại. Biên dưới = mức thấp nhất. Đây là 2 điểm entry duy nhất được phép — **cấm vào lệnh ở giữa range**.

## Bước 2 — Chờ giá chạm biên (trong khoảng $1,5)

Chạm biên TRÊN → chờ tín hiệu SHORT. Chạm biên DƯỚI → chờ tín hiệu LONG.

## Bước 3 — Xác nhận rejection tại biên (M1, giống hệt luật đã dùng ở sniper_micro)

Nến (hoặc cụm 1-3 nến) test vào biên rồi đóng lại xa khỏi biên ≥ 40% range của nến đó, đúng hướng bước 2.

**Khuyến nghị thêm (chưa backtest riêng cho range-revert, nhưng đã CHỨNG MINH có tác dụng thật ở failed-break test — dùng M5-confirm nếu có thể):** gộp nến M1 vừa rejection thành 1 nến M5, kiểm tra nến M5 cũng KHÔNG đóng gần đỉnh/đáy nghịch hướng. Không bắt buộc (chưa có số liệu riêng), nhưng nên làm nếu có thời gian — cùng cơ chế đã lọc nhiễu tốt ở nơi khác.

Không thấy rejection rõ → dừng, chờ tiếp, KHÔNG ép.

## Bước 4 — Vào lệnh

- **SL** = ngay ngoài đỉnh/đáy nến/cụm rejection + buffer nhỏ (~$0,3).
- **TP = 25% đường quay lại vào giữa range** (KHÔNG dùng mid-range đầy đủ, KHÔNG dùng biên đối diện — đã test 3 mức TP, chỉ 25% cho kết quả dương, 40%/50% đều âm). Công thức: nếu SHORT tại biên trên, TP = biên_trên − 0,25×(biên_trên−biên_dưới). Nếu LONG tại biên dưới, TP = biên_dưới + 0,25×(biên_trên−biên_dưới).
- **Size:** `lots = 0.01 x (risk_dollars / SL_distance_dollars)`, làm tròn XUỐNG. Ngân sách $40 thử nghiệm, trần $15/lệnh, Mức ≤ 1 cho tới khi đủ N=20-50 tín hiệu forward-log riêng loại này.
- **Thời gian giữ lệnh tối đa:** 60 phút (khớp đúng khung đã backtest) — nếu chưa chạm SL/TP sau 60 phút, đóng thủ công, ghi outcome "neither" khi báo lại.

## Sau khi thực thi — báo lại đủ ý (giống Phần C các checklist khác)

Giờ vào lệnh, hướng, giá vào, SL, TP, size, độ rộng range lúc đó, có dùng M5-confirm không, kết quả nếu đã biết. Cowork ghi vào `trade_journal.csv` với **`sl_type=scalp_range_revert`** — KHÔNG gộp với `sniper_micro` hay `scalp_bidir` khi đánh giá sau này, đây là forward-log riêng biệt.

---

## Ranh giới KHÔNG được phá

1. Chỉ vào lệnh tại biên, không vào giữa range.
2. Chỉ trade khi range CHƯA bị phá — nếu giá vừa phá thủng 1 biên (dù đã rút lại), đây là địa bàn failed-break (CHƯA đủ bằng chứng), không áp checklist này.
3. TP luôn là 25% vào range, không tự ý đổi thành mid-range/biên đối diện dù trông "hợp lý hơn" — con số này đã test, đổi tuỳ hứng sẽ mất liên kết với bằng chứng.
4. Nến rejection chỉ dùng TIMING, hướng luôn xác định từ vị trí biên (trên=SHORT, dưới=LONG) — không tự suy hướng khác từ hình nến.
