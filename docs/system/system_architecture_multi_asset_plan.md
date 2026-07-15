# Kiến trúc đa-asset — kế hoạch TRƯỚC KHI thêm BTC (2026-07-11, chưa thực thi)

Tài liệu này trả lời câu hỏi Mduc đặt ra: "kiến trúc nào để thêm BTC mà không chỉ chạy được bây giờ, mà về sau thêm asset khác cũng không lỗi." Đây là PLAN — chưa đụng code/file thật nào, chỉ phân tích và ra quyết định kiến trúc trước khi giao Claude Code.

---

## 1. Vấn đề thật nếu chỉ "copy-paste cho BTC"

Nếu tạo `alert_watcher_btc.py`/`live_state_writer_btc.py` bằng cách copy file XAUUSD rồi sửa symbol — 4 vấn đề sẽ nảy sinh ngay khi thêm asset thứ 3:

1. **Nhân bản logic:** mọi bug fix (VD atomic write, per-row isolation đã học đau ở XAUUSD) phải áp lại thủ công N lần cho N asset — chắc chắn có lúc quên, đúng kiểu lỗi "đã sửa 1 chỗ, quên chỗ khác" dự án từng gặp.
2. **Trộn tài liệu PHƯƠNG PHÁP với PHÁT HIỆN:** `market_analysis_method.md` hiện gộp chung 2 thứ khác bản chất — (a) HÌNH DẠNG cascade Tầng 1-4 + kỷ luật bằng chứng (KHÔNG phụ thuộc asset nào) và (b) mảnh nào Confirmed/Rejected CHO XAUUSD (phụ thuộc asset). Nếu copy nguyên file cho BTC, phần (a) bị nhân bản (sửa 1 câu nguyên tắc phải sửa N file), còn phần (b) — thứ THẬT SỰ cần tách — lại dễ bị đọc nhầm là dùng chung được (đúng lỗi domain/pattern dự án đã tự cảnh báo nhiều lần).
3. **Nguồn dữ liệu khác hẳn bản chất:** XAUUSD qua MT5 (terminal Windows local, gọi đồng bộ, cần máy Mduc bật + đăng nhập). BTC sẽ qua REST API sàn (Binance/BingX, gọi mạng, không cần terminal). Đây không phải "đổi tên biến" — là 2 CƠ CHẾ LẤY DỮ LIỆU khác hẳn nhau, cần 1 lớp trừu tượng đứng giữa, không phải if/else rải rác trong logic chính.
4. **Cô lập lỗi phải mở rộng đúng nguyên tắc đã có, không phát minh lại:** dự án đã có kỷ luật per-row/per-timeframe/per-file isolation (rủi ro #4 đã sửa mục 3 `system_architecture.md`). Thêm asset phải kế thừa ĐÚNG nguyên tắc này ở 1 tầng mới (per-asset) — không phải nghĩ lại từ đầu.

---

## 2. Nguyên tắc thiết kế áp dụng

Kế thừa `system_design_review_2026-07-11.md` (idempotency, atomic write, per-item isolation, KHÔNG cần database) + thêm 3 nguyên tắc kỹ thuật phổ biến cho hệ thống nhiều nguồn dữ liệu cùng dạng:

- **Adapter pattern:** 1 interface chung (`get_current_price()`, `get_ohlc(timeframe, n_bars)`), nhiều implementation (MT5Adapter, ExchangeAPIAdapter). Phần còn lại của hệ thống (alert logic, dashboard) gọi qua interface, không biết/không cần biết đang nói chuyện với MT5 hay REST API.
- **Config/registry thay vì hardcode:** 1 file khai báo danh sách asset đang theo dõi (symbol, adapter type, đường dẫn state/watch-level file, nhịp poll) — thêm asset mới = thêm 1 entry, không sửa logic.
- **Tách QUY TRÌNH (shared) khỏi PHÁT HIỆN (per-asset)** trong tài liệu — extract phần cascade/kỷ luật bằng chứng ra 1 file gốc dùng chung, mỗi asset chỉ giữ file "phát hiện riêng."
- **Tiến trình riêng cho mỗi LOẠI nguồn dữ liệu (không phải mỗi asset)** — lý do ở mục 3c.

---

## 3. Kiến trúc cụ thể

### 3a. Lớp Adapter dữ liệu

```
market_data_adapter.py (MỚI, dùng chung)
  class MarketDataAdapter (interface tối giản):
      get_current_price() -> float
      get_ohlc(timeframe, n_bars) -> DataFrame chuẩn hoá (O,H,L,C,volume,time)

  class MT5Adapter(MarketDataAdapter):     # bọc lại y hệt logic context_snapshot.py/get_recent_swings.py hiện có
  class ExchangeAPIAdapter(MarketDataAdapter):  # Binance/BingX REST, không cần terminal
```

`compute_snapshot()`, `compute_all_swings()`, `find_fractals()`/`broken_at()` (đã có sẵn trong `swing_utils.py`) đều đã nhận numpy array/DataFrame làm input — **không cần sửa gì bên trong các hàm này**, chỉ cần Adapter trả về đúng shape dữ liệu chuẩn hoá. Đây là tin tốt: phần lõi tính toán (fractal, ATR, volatility tercile) đã VIẾT ĐÚNG kiểu tách input/logic ngay từ đầu (refactor 2026-07-09 tách `compute_snapshot()`/`compute_all_swings()` thành hàm thuần tuý) — kiến trúc đa-asset tận dụng lại được, không phải viết lại.

### 3b. Quy ước đặt tên file — RULE, không liệt kê thủ công từng file

Thay vì liệt kê "file nào của BTC" (sẽ phải cập nhật mỗi lần thêm asset), đặt 1 QUY TẮC 1 LẦN trong `CLAUDE.md`:

> Mọi file mang tiền tố `btc_` (hoặc `<asset>_` cho asset sau này) là bản sao vai trò 1-1 với file XAUUSD cùng tên gốc, KHÔNG cần liệt kê riêng trong bản đồ thư mục — trỏ về đúng mục mô tả file XAUUSD gốc để hiểu vai trò/schema.

Asset mặc định (không tiền tố) = XAUUSD, giữ nguyên tương thích ngược — không đổi tên bất kỳ file XAUUSD nào đang chạy thật.

### 3c. Topology tiến trình — tách theo LOẠI nguồn dữ liệu, không phải theo asset

**Quyết định:** BTC chạy Task Scheduler job RIÊNG (`XAUUSD-LiveStateWriter` giữ nguyên cho MT5-based; thêm `BTC-LiveStateWriter` mới cho REST-API-based), KHÔNG gộp chung 1 job loop qua nhiều asset.

**Lý do:** MT5 (đồng bộ, phụ thuộc terminal) và REST API (mạng, có thể timeout độc lập) là 2 miền lỗi khác nhau — nếu gộp chung 1 script/job, 1 cuộc gọi mạng BTC bị treo (timeout) có thể trễ luôn cả chu kỳ đọc MT5 của XAUUSD, hoặc ngược lại MT5 treo làm delay luôn BTC dù API sàn vẫn sống bình thường. Tách job = 2 miền lỗi thật sự độc lập, đúng tinh thần per-file/per-component isolation đã có, không phải thêm phức tạp vô ích.

**Đánh đổi đã cân nhắc:** thêm 1 job nghĩa là thêm 1 điểm cần theo dõi "có sống không" — đúng đúng vấn đề "ai theo dõi người theo dõi" đã bàn ở `system_design_review_2026-07-11.md`. Vì BTC dùng REST API (không phụ thuộc máy Mduc bật MT5), về lý thuyết CÓ THỂ host job này ở nơi khác ngoài máy Mduc sau này (ưu điểm thật của việc tách domain dữ liệu) — nhưng đó là việc CỦA TƯƠNG LAI, hiện tại vẫn chạy Task Scheduler cùng máy cho đơn giản, ghi nhận khả năng này để không phải thiết kế lại nếu muốn làm sau.

### 3d. Dashboard — 1 file tổng hợp, không phải 1 file/asset

`system_status.html` vẫn 1 file duy nhất, thêm 1 khối "BTC" riêng biệt bên cạnh khối "XAUUSD" hiện có (không trộn số liệu 2 asset vào cùng bảng). `build_dashboard_html()` đọc N state file (mỗi asset 1 bộ, theo đúng naming convention mục 3b) và tự động render N khối — vòng lặp qua registry (mục 2), không hard-code "XAUUSD" + "BTC" thành 2 nhánh code riêng (để asset thứ 3 không cần sửa hàm này nữa, chỉ cần thêm entry registry).

### 3e. Tài liệu — tách CORE (dùng chung) khỏi FINDINGS (riêng asset)

Đề xuất tách `market_analysis_method.md` thành 2 lớp — **làm NGAY bây giờ** (rẻ, chỉ là tổ chức lại chữ đã viết, không phải nghiên cứu mới) vì đây đúng lúc có use-case thứ 2 (BTC) để biết tách đúng chỗ:

- **`market_analysis_method_core.md` (MỚI)** — giữ mục 1-2 (nguyên tắc nhãn epistemic, cấu trúc 4 tầng LÀ GÌ), mục 9 (giới hạn trung thực), và checklist "cách thêm 1 asset mới" (tạo file findings riêng, bắt đầu Tầng 1/2/4 rỗng, Tầng 3 luôn discretionary). KHÔNG chứa bất kỳ ngưỡng/mảnh Confirmed cụ thể nào.
- **`market_analysis_method.md` (giữ nguyên tên, chỉ còn phần riêng XAUUSD)** — mục 3a-3g, 7, 8/8b/8c (lịch sử) — mọi Confirmed/Rejected cụ thể, tham chiếu ngược lại core cho phần khung sườn.
- **`market_analysis_method_btc.md` (MỚI, khi bắt đầu research BTC)** — khung rỗng, tham chiếu core, Tầng 1/2/4 để trống chờ bằng chứng riêng.

### 3f. `decision_hierarchy.md` — thêm 1 trục mới: Asset

Bảng "đối chiếu TRỤC" hiện có (Nhóm/Tầng/Giai đoạn/Mức/Mode/sl_type/Phase-cũ) cần thêm 1 hàng **Asset (XAUUSD/BTC/...)** — trả lời "mảnh Confirmed/Rejected này thuộc domain nào, có tự động áp dụng sang asset khác không." Đây chính là câu hỏi dự án đã tự nhắc đi nhắc lại (domain/pattern/constraint) — giờ hình thức hoá thành 1 trục tường minh thay vì phải nhớ ngầm.

---

## 4. Ảnh hưởng lên hệ thống XAUUSD hiện tại

**Có chủ đích: gần như KHÔNG đổi gì ở luồng XAUUSD đang chạy thật.** `MT5Adapter` chỉ là lớp bọc mỏng quanh code hiện có (`context_snapshot.py`/`get_recent_swings.py` đã sẵn dạng hàm thuần tuý từ 2026-07-09) — hành vi CLI/output phải byte-identical, verify lại đúng kiểu đã làm khi tách `compute_snapshot()` trước đây. 3 Task Scheduler job XAUUSD hiện có KHÔNG đổi tên/nhịp/đường dẫn.

---

## 5. Trình tự đề xuất — làm dần, không làm hết 1 lần

1. Tách `market_analysis_method_core.md` (mục 3e) — rẻ, làm trước, không phụ thuộc gì khác.
2. Thêm trục Asset vào `decision_hierarchy.md` (mục 3f) — rẻ, làm cùng lúc bước 1.
3. Viết `market_data_adapter.py` + bọc `MT5Adapter` quanh code hiện có — verify byte-identical trước khi đụng gì khác (giao Claude Code, có bước test bắt buộc).
4. Viết `ExchangeAPIAdapter` (Binance/BingX REST) — độc lập bước 3, có thể làm song song vì không đụng code XAUUSD.
5. Registry config + generalize `build_dashboard_html()` đọc theo registry.
6. Job Task Scheduler mới cho BTC (mục 3c) — CHỈ làm sau khi có ít nhất khung `market_analysis_method_btc.md` rỗng (bước 1 kiểu) để dashboard không hiện dữ liệu vô chủ.
7. Bắt đầu research evidence-first cho BTC (việc tốn thời gian nhất, KHÔNG nằm trong phạm vi "kiến trúc" — là nội dung, làm sau khi hạ tầng xong).

---

## 6. ĐÃ QUYẾT 2026-07-12 (Cowork research + verify sống qua public API, Mduc có quyền veto trong chat)

**Quyết định: TÁCH nguồn dữ liệu nghiên cứu khỏi sàn thực thi — đúng pattern XAUUSD đã chấp nhận (phân tích MT5/Exness ≠ thực thi BingX):**

1. **Thực thi + sampling sống: BingX BTC-USDT perpetual.** Bằng chứng [EMPIRICAL API, tự gọi 2026-07-12]:
   - Symbol `BTC-USDT` gọi trực tiếp được (KHÔNG có bẫy mapping kiểu `NCCOGOLD2USD-USDT` của GOLD).
   - Contract metadata: `tradeMinQuantity=0.0001` BTC (~$6-7 notional), `tradeMinUSDT=2`, `quantityPrecision=4` — granularity thoải mái cho vốn $200.
   - Fee maker 0,02%/taker 0,05% — giống GOLD. **Lưu ý: khuyến mãi 0% là của nhóm TradFi, BTC gần như chắc KHÔNG được hưởng [CHƯA XÁC NHẬN] — cost gate BTC phải tính fee đầy đủ ngay từ đầu.**
   - **Funding interval 8h (KHÔNG phải 4h như GOLD)** — `fundingIntervalHours=8`, min/max ±0,3%/kỳ. Hằng số cost gate BTC KHÁC GOLD: periods_held = hold_days × 3, không phải × 6.
   - Endpoint `fundingRate` history hoạt động, dữ liệu tươi (kỳ gần nhất 2026-07-11).
   - Tái dùng toàn bộ precedent: pattern `bingx_market_sampler.py`, cost gate, Task Scheduler, kỷ luật verify endpoint. Việc còn mở kế thừa nguyên từ GOLD: KYC/truy cập từ VN, đối chiếu fee ledger thật.
2. **Dữ liệu lịch sử cho research: Binance USDT-M perp `BTCUSDT` qua `data.binance.vision`** (bulk dump công khai, không cần API key). Bằng chứng [EMPIRICAL API, 2026-07-12]: file monthly klines 15m và fundingRate tồn tại từ 2020-01 (perp list 2019-09) — verify qua file `.CHECKSUM` thật. **BingX KHÔNG dùng được cho việc này:** klines 1d rỗng ở 2020, chỉ có từ ~2023; 15m rỗng ngay cả tháng 1/2023 — lịch sử intraday quá nông.
3. **Nhịp poll BTC: 5 phút**, mirror `XAUUSD-BingXGoldSampler`. Lý do: chưa có phương pháp BTC nào Confirmed để biện minh poll nhanh hơn; giữ cùng pattern lỗi/quota; xét lại SAU khi research định hình phương pháp.

**Rủi ro cross-venue phải theo dõi tường minh:** tín hiệu sẽ tính từ dữ liệu Binance (lịch sử) nhưng thực thi trên BingX — cả 2 perp cùng neo index nên basis dự kiến rất hẹp, nhưng đây là [CHƯA XÁC NHẬN] cho tới khi sampler BTC chạy và so trực tiếp mark/index BingX vs Binance. Cùng bản chất rủi ro basis XAUUSD↔GOLD-USDT đã ghi ở `bingx_execution_research.md` mục 2, mức độ dự kiến nhỏ hơn nhiều.

**Caveat đo đạc:** 1 lần gọi `premiumIndex?symbol=BTC-USDT` từ sandbox Cowork trả `updateTime` cũ ~40 ngày (nghi CDN cache phía fetch, vì `fundingRate` history cùng lúc lại tươi) — Claude Code khi triển khai PHẢI re-verify freshness từ máy Mduc (sampler đã có sẵn `feed_age_sec`, đúng cơ chế bắt case này).

**Trade-off đã quyết thêm:** HOÃN bước 3 mục 5 (bọc `MT5Adapter` quanh code XAUUSD đang chạy thật) — refactor thuần, không tạo giá trị BTC nào ngay, đụng vào luồng sống = rủi ro không cần thiết lúc này. Interface adapter xác lập qua `ExchangeAPIAdapter` trước; bọc MT5 khi có lý do thật (VD asset thứ 3 qua MT5).
