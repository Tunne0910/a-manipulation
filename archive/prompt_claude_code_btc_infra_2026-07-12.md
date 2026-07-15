# Prompt Claude Code — Hạ tầng BTC + dữ liệu lịch sử (2026-07-12)

**Bối cảnh bắt buộc đọc trước:** `system_architecture_multi_asset_plan.md` (toàn bộ, đặc biệt mục 6 ĐÃ QUYẾT), `system_architecture.md` mục 4c/4d, `bingx_execution_research.md` mục 8, `btc_hypotheses_to_test.md`. KHÔNG đọc lần lượt file khác — theo `CLAUDE.md`.

**Nguyên tắc bao trùm:** luồng XAUUSD đang chạy thật KHÔNG được đổi hành vi (job, schema, file, nhịp — trừ đúng 1 refactor dashboard ở Việc 4, có verify riêng). HOÃN bọc MT5Adapter (plan mục 5 bước 3) — không refactor `context_snapshot.py`/`get_recent_swings.py`. Mọi write atomic (temp + `os.replace`), try/except cô lập per-component, test true no-console `pythonw.exe` cho mọi script sẽ chạy qua Task Scheduler. Nếu phát hiện số liệu/đặc tả trong prompt này mâu thuẫn với ví dụ tính tay hoặc API thật — dừng lại, nêu rõ mâu thuẫn, chọn số khớp bằng chứng và ghi lý do trong docstring (đúng bài học funding-constant 2026-07-12, `system_architecture.md` mục 4d).

## Việc 1 — `mcp/btc_market_sampler.py` + Task Scheduler

Mirror `mcp/bingx_market_sampler.py` (đọc file đó trước, tái dùng tối đa — nếu hợp lý hơn thì tách phần chung thành module dùng chung, miễn sampler GOLD giữ nguyên hành vi, verify bằng 1 lần chạy tay so sánh dòng CSV mới):
- Symbol **`BTC-USDT`** — gọi trực tiếp được, KHÔNG có bẫy mapping như GOLD (đã verify Cowork 2026-07-12). Vẫn PHẢI verify lại từ máy Mduc trước khi hardcode: gọi `contracts?symbol=BTC-USDT` và đối chiếu `tradeMinQuantity=0.0001`, `takerFeeRate=0.0005`, `makerFeeRate=0.0002`.
- Output: `data/btc_market_samples.csv`, schema y hệt `data/bingx_gold_samples.csv`.
- **Cảnh báo freshness:** 1 lần gọi `premiumIndex?symbol=BTC-USDT` từ sandbox Cowork trả `updateTime` cũ ~40 ngày trong khi `fundingRate` history tươi — nghi cache phía fetch, nhưng PHẢI kiểm tra từ máy Mduc: nếu `feed_age_sec` lớn bất thường ngay lần chạy đầu, báo lại thay vì cứ ghi CSV.
- Khác GOLD: BTC 24/7 — KHÔNG có cột lịch nghỉ hàng ngày/cuối tuần trong logic (nếu sampler GOLD có nhánh xử lý giờ đóng cửa, bỏ nhánh đó cho BTC).
- Task Scheduler job MỚI, riêng: `BTC-MarketSampler`, mỗi 5 phút, cấu hình mirror `XAUUSD-BingXGoldSampler` (pythonw, Interactive). Job RIÊNG vì miền lỗi riêng — plan mục 3c. Verify: `schtasks /Run` thật 1 lần + 1 chu kỳ tự nhiên, dòng CSV xuất hiện đúng.

## Việc 2 — Funding stats thật cho BTC-USDT

Kéo 1.000 kỳ funding qua `GET /openApi/swap/v2/quote/fundingRate?symbol=BTC-USDT` (phân trang nếu cần). Tính: mean, median, P05, P95, % kỳ dương, min/max, khoảng thời gian phủ. Ghi kết quả (kèm nhãn [EMPIRICAL API] + ngày kéo) vào docstring `analysis/btc_cost_gate.py` (Việc 3) và báo cáo lại dạng bảng. Đối chiếu sanity: interval phải đúng 8h giữa các kỳ liên tiếp (nếu không — dừng, báo).

## Việc 3 — `analysis/btc_cost_gate.py`

Clone `analysis/bingx_cost_gate.py` với hằng số BTC (đọc file gốc + `bingx_execution_research.md` mục 8a cho công thức):
- Fee: taker 0,05%/chiều → 0,10% round-trip. **KHÔNG có khuyến mãi 0%** (đó là nhóm TradFi/GOLD) — chỉ 1 kịch bản fee, không cần 2 như GOLD.
- Funding: **interval 8h → `periods_held = hold_days × 3`** (KHÁC GOLD ×6 — đây là chỗ dễ copy nhầm nhất, kiểm tra kỹ). 2 mode: expected = median thật từ Việc 2; conservative (mặc định) = P95 thật từ Việc 2.
- `spread_slippage_R`: placeholder 0,05R [CHƯA XÁC NHẬN] — thay bằng percentile thật sau khi `btc_market_samples.csv` đủ 3-5 ngày (cùng cơ chế GOLD, `bingx_execution_research.md` mục 8c).
- `buffer_R = 0,2R`, `target_net_R = 1,0R` — giữ nguyên như GOLD.

**Ví dụ tính tay bắt buộc khớp (dùng số giả định để kiểm cấu trúc công thức — funding thật từ Việc 2 sẽ khác):** price=67.000, SL_distance=670 (ratio notional/risk = price/SL = 100), hold 3 ngày → 9 kỳ; NẾU funding conservative = 0,0001/kỳ thì: fee_R = 0,0010×100 = 0,10R; funding_R = 9×0,0001×100 = 0,09R; required_gross_R = 1,0 + 0,10 + 0,05 + 0,09 + 0,2 = **1,44R**. Code phải trả đúng 1,44R với các input này trước khi thay funding bằng số thật.

## Việc 4 — Registry + dashboard N khối (plan mục 3d)

- `mcp/asset_registry.json` MỚI: mỗi entry = {asset, display_name, danh sách file state/sample cần theo dõi + cadence kỳ vọng của từng file}. Entry XAUUSD liệt kê đúng các file dashboard đang theo dõi hiện tại; entry BTC: `data/btc_market_samples.csv` (5 phút).
- Refactor `build_dashboard_html()` trong `mcp/live_state_writer.py`: vòng lặp qua registry render N khối, KHÔNG hardcode 2 nhánh. Lỗi đọc file của 1 asset không được làm hỏng khối asset khác.
- **Verify bắt buộc:** (a) khối XAUUSD sau refactor chứa đầy đủ mọi trường/banner staleness như bản hiện tại (so sánh trực quan + grep các trường chính); (b) test staleness giả cho riêng BTC → chỉ khối BTC báo WARNING; (c) 3 file output của `XAUUSD-LiveStateWriter` vẫn ghi đúng 1 chu kỳ thật; (d) registry thiếu/hỏng → dashboard vẫn render với thông báo lỗi, không crash 2 file JSON chính.

## Việc 5 — Tải dữ liệu lịch sử Binance + audit Nhóm 0-BTC

- Script `analysis/fetch_btc_binance_data.py`: tải monthly zip từ `data.binance.vision` — klines BTCUSDT (USDT-M perp, path `data/futures/um/monthly/klines/BTCUSDT/`) interval **15m, 1h, 1d** + **fundingRate**, từ 2019-09 (tháng list perp) tới tháng gần nhất; verify từng file khớp `.CHECKSUM`; ghép thành `data/btc_15m.csv`, `data/btc_1h.csv`, `data/btc_1d.csv`, `data/btc_funding_binance.csv` (UTC, schema cột ghi rõ ở đầu script).
- Chạy audit **Nhóm 0-BTC** theo đúng `btc_hypotheses_to_test.md` mục Nhóm 0: gap timestamp (BTC 24/7 — gap >1 bar là bất thường), bar trùng, OHLC sanity, đối chiếu ≥4 checkpoint giá ngoài (tự search giá đóng phiên các mốc đã nêu, ghi nguồn), checksum. Báo cáo audit TRƯỚC — **KHÔNG chạy bất kỳ test Nhóm A-BTC nào trong prompt này** (đó là prompt sau, chờ Mduc duyệt audit).

## Báo cáo lại

Từng Việc: đã verify gì bằng chạy thật (kèm output mẫu), bảng funding stats [EMPIRICAL API], kết quả audit Nhóm 0-BTC, mọi mâu thuẫn đặc tả đã phát hiện + cách xử lý. Nếu 1 Việc fail, các Việc độc lập khác vẫn làm tiếp và báo riêng phần fail.
