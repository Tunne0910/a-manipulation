# Kiến trúc hệ thống — bản đồ đầu vào/đầu ra/cơ chế của TỪNG thành phần

Tài liệu này là "nền Lego" — mọi mảnh trong hệ thống thủ công+AI đang chạy thật, liệt kê đúng vai trò từng mảnh (đầu vào, đầu ra, cơ chế, ràng buộc), để thêm/sửa sau này không phá vỡ mảnh khác mà không biết. Không lặp lại nội dung phân tích thị trường (xem `market_analysis_method.md`) hay đặc tả từng Giai đoạn (xem `phase1-5_*.md`) — chỉ mô tả HỆ THỐNG chạy các tài liệu đó.

**⚠ Môi trường Python — luôn dùng đường dẫn đầy đủ, KHÔNG gõ `python`/`pythonw` trần (chẩn đoán 2026-07-11):** PATH của user (HKCU) có `hermes-agent\venv\Scripts` đứng TRƯỚC Python313 — venv đó không có pip/numpy/pandas, nên `python`/`pythonw` trần trong PowerShell/Bash mới (kể cả shell Claude Code mở) sẽ luôn resolve sai, không phải lỗi ngẫu nhiên giữa các phiên. Interpreter ĐÚNG, đã verify đủ `numpy`+`pandas`+`MetaTrader5`: **`C:\Users\Admin\AppData\Local\Programs\Python\Python313\python.exe`** (và `pythonw.exe` cùng thư mục). Luôn gọi bằng đường dẫn đầy đủ này khi chạy tay bất kỳ script nào trong `analysis/` hoặc `mcp/`. Riêng 3 Task Scheduler job ở bảng dưới (`XAUUSD-StructuralLevelWatch`/`XAUUSD-LiveStateWriter`/`XAUUSD-SniperWatcher`) đã tự gọi đúng đường dẫn đầy đủ này từ trước — KHÔNG bị ảnh hưởng, không cần sửa gì. Đã không sửa PATH hệ thống (thuộc nhóm hành động không tự ý thực hiện) — nếu muốn `python` trần luôn đúng, Mduc tự sửa qua Environment Variables (đưa `C:\Users\Admin\AppData\Local\Programs\Python\Python313\` lên trước dòng `hermes-agent\venv\Scripts`).

Cơ sở lý thuyết dùng để rà soát (2026-07-08, search nguồn ngoài trước khi áp dụng — không tự bịa nguyên tắc):
- **Idempotency** (an toàn khi chạy lặp lại nhiều lần với cùng input) — nguyên tắc nền cho mọi background job đáng tin cậy ([DEV/Leapcell — Understanding Idempotency](https://dev.to/leapcell/understanding-idempotency-a-guide-to-reliable-system-design-18e3), [Azure Architecture Center — Background Jobs](https://learn.microsoft.com/en-us/azure/architecture/best-practices/background-jobs)).
- **Interface/contract rõ ràng giữa module** — input/output schema tường minh, 1 module 1 trách nhiệm ([Single-responsibility principle — Wikipedia](https://en.wikipedia.org/wiki/Single-responsibility_principle), [Capicua — Intro to Modularity](https://www.capicua.com/blog/modularity-in-software-design)).

---

## 1. Bảng thành phần — đầu vào / đầu ra / cơ chế / nhịp chạy / ràng buộc

| Thành phần | Đầu vào | Đầu ra | Cơ chế | Nhịp chạy | Ràng buộc an toàn |
|---|---|---|---|---|---|
| `mcp/mt5_readonly_server.py` | Terminal MT5 đang mở (Exness demo) | 5 tool MCP: get_account/get_rates/get_symbol_info/get_positions/get_history | FastMCP server, stdio protocol | Theo yêu cầu (on-demand qua MCP client) | CHỈ ĐỌC tuyệt đối — không import bất kỳ hàm order_send/order_check nào |
| `mcp/context_snapshot.py` | Terminal MT5 + `data/xauusd_h1.csv` (hằng số MEAN/STD_VOL_HIST tính 1 lần, không rolling live) | CLI: in console 4 chỉ số Tầng 1 (không đổi, byte-identical trước/sau refactor 2026-07-09). Đã tách logic thành `compute_snapshot() -> dict` dùng chung với `live_state_writer.py` | Tính trực tiếp từ H1 bar ĐÃ ĐÓNG gần nhất, không dùng bar đang hình thành | Chạy tay khi cần (Claude Code, theo yêu cầu Cowork) — CHỈ còn cần cho khung/chi tiết ngoài phạm vi snapshot 5 phút (vd M1/M5) | CHỈ ĐỌC. Không tự đề xuất BUY/SELL/entry/SL/TP |
| `mcp/get_recent_swings.py` | Terminal MT5, dùng `analysis/swing_utils.py` (fractal 5-bar, nguồn DUY NHẤT cho định nghĩa swing toàn dự án) | CLI: in console 5 swing gần nhất mỗi khung D1/H4/M15 (không đổi). Đã tách logic thành `compute_all_swings() -> dict` dùng chung với `live_state_writer.py` | `copy_rates_from_pos` + `find_fractals()`, bỏ bar đang hình thành; mỗi khung xử lý độc lập (1 khung lỗi không hỏng 2 khung kia) | Chạy tay khi cần — CHỈ còn cần cho khung ngoài D1/H4/M15 | CHỈ ĐỌC |
| `mcp/live_state_writer.py` **(mới 2026-07-09, mở rộng 2026-07-11)** | Terminal MT5 (dùng chung, KHÔNG đụng logic `alert_watcher.py`) + đọc-only `watch_levels_state.json`/`sniper_watcher_state.json` (chỉ lấy timestamp hiển thị) | Ghi đè atomic `mcp/context_snapshot_state.json` + `mcp/recent_swings_state.json` — Cowork `Read` trực tiếp, không cần Claude Code relay. **Mới 2026-07-11:** ghi thêm atomic `system_status.html` (dashboard local tĩnh, gốc dự án) | Gọi `compute_snapshot()` và `compute_all_swings()` trong try/except riêng (per-file isolation, per-timeframe isolation bên trong swings) — 1 phần lỗi không chặn phần còn lại. `build_dashboard_html()` bọc try/except RIÊNG cuối `main()`, hoàn toàn tách khỏi 2 write phía trên — lỗi dashboard không ảnh hưởng 2 file JSON chính (verify bằng test cô lập ép lỗi giả) | Task Scheduler `XAUUSD-LiveStateWriter`, mỗi 5 phút, qua `pythonw.exe` — job riêng, KHÔNG chung task với `alert_watcher.py` | CHỈ ĐỌC. Lỗi ghi `mcp/live_state_writer_errors.log` (không crash, mirror `alert_watcher.py`) |
| `system_status.html` **(mới 2026-07-11)** | Ghi bởi `live_state_writer.py` (hàm `build_dashboard_html()`) mỗi 5 phút, đọc timestamp từ 4 state file (context_snapshot/recent_swings/watch_levels `_last_poll`/sniper_watcher qua mtime) + tail 5 dòng mỗi `*_errors.log` | Mduc mở trực tiếp qua `file://` (double-click, không cần server) — banner OK/WARNING theo độ tươi (ngưỡng 2x nhịp kỳ vọng từng file), bảng 4 thành phần, log lỗi gần nhất. `<meta refresh=60>` tự tải lại nếu để tab mở | Self-contained HTML (inline CSS, không load asset ngoài) — atomic write `.tmp`+`os.replace` giống 2 file JSON kia | Mỗi 5 phút (cùng chu kỳ `XAUUSD-LiveStateWriter`, không thêm schedule mới) | CHỈ ĐỌC dữ liệu hiển thị — không ghi lại `watch_levels_state.json`/`sniper_watcher_state.json`. Giải quyết nhu cầu "xem nhanh trạng thái không cần mở chat" — KHÔNG giải quyết trường hợp máy tắt hẳn (dashboard cũng chết theo, xem rủi ro #5 mục 3) |
| `mcp/context_snapshot_state.json` **(mới)** | Ghi bởi `live_state_writer.py` mỗi 5 phút | Đọc bởi Cowork trực tiếp — session/regime/volume spike/mức tròn hiện tại, field `generated_utc` để tự kiểm freshness | Overwrite mỗi chu kỳ (không append, không tăng dung lượng) | Mỗi 5 phút | CHỈ `live_state_writer.py` được ghi |
| `mcp/recent_swings_state.json` **(mới)** | Ghi bởi `live_state_writer.py` mỗi 5 phút | Đọc bởi Cowork trực tiếp — 5 swing gần nhất mỗi khung D1/H4/M15, field `generated_utc` | Overwrite mỗi chu kỳ | Mỗi 5 phút | CHỈ `live_state_writer.py` được ghi |
| `mcp/alert_watcher.py` | `watch_levels.csv` (Cowork/Mduc tự tay thêm dòng qua chat) + tick MT5 hiện tại + `watch_levels_state.json` (đọc để biết đã notified chưa + bid lần poll trước) | Ghi đè `watch_levels_state.json`; side-effect: Windows toast (win11toast) + push ntfy.sh, ĐỒNG THỜI | Single-shot mỗi lần chạy (không tự lặp vòng trong) — so bid với từng dòng active theo 2 điều kiện: tolerance $1 HOẶC cắt ngang giữa 2 lần poll (sign-change) | Task Scheduler `XAUUSD-StructuralLevelWatch`, mỗi 2 phút, qua `pythonw.exe` | CHỈ ĐỌC giá — không đặt/sửa/đóng lệnh. Mỗi `level_price\|created_utc` chỉ bắn 1 lần trong toàn bộ vòng đời (idempotent theo thiết kế, không "tái vũ trang") |
| Task Scheduler `XAUUSD-LiveStateWriter` **(mới 2026-07-09)** | Cấu hình Windows, mirror `XAUUSD-StructuralLevelWatch` (Start In/Logon Mode/user/Power Management/72h runtime limit) | Gọi `pythonw.exe live_state_writer.py` | OS-level scheduler, độc lập Cowork/Claude Code có mở hay không | Mỗi 5 phút, 24/7 khi máy Mduc bật | Đã test concurrent MT5 access với `XAUUSD-StructuralLevelWatch` 4 vòng liên tiếp, không xung đột. Cùng giới hạn rủi ro #5 (mục 3) — chỉ chạy khi máy bật |
| `watch_levels.csv` (gốc dự án) | Ghi tay qua chat (Cowork Edit/Write trực tiếp, hoặc Claude Code theo prompt) | Đọc bởi `alert_watcher.py` mỗi 2 phút | Kho dữ liệu tĩnh, KHÔNG tự sinh, 5 cột cố định: `level_price, direction_note, reason, created_utc, expires_utc` | Cập nhật không định kỳ — mỗi khi có mức cấu trúc mới cần theo dõi | KHÔNG được đổi schema (alert_watcher.py phụ thuộc đúng 5 cột này). Tách khỏi state file có chủ đích — tránh xung đột ghi giữa người (sửa watch_levels.csv) và script (ghi watch_levels_state.json) |
| `mcp/watch_levels_state.json` | Ghi bởi `alert_watcher.py` duy nhất | Đọc bởi `alert_watcher.py` (vòng sau) VÀ Cowork (đọc trực tiếp để tự kiểm tra "còn mức nào sống" — không cần qua Claude Code) | Key `level_price\|created_utc` → `{notified, notified_utc, bid_at_notify}`; key đặc biệt `_last_poll` → `{bid, utc}` của lần chạy gần nhất | Cập nhật mỗi 2 phút (theo nhịp alert_watcher.py) | KHÔNG ai khác được ghi vào file này ngoài alert_watcher.py (tránh race) |
| `mcp/decision_memos_log.json` **(mới 2026-07-11)** | Ghi tay bởi Cowork ngay sau mỗi Decision Memo đầy đủ (mục 6 `market_analysis_method.md`) — bắt buộc, xem quy tắc mới thêm ở đó | Đọc bởi `live_state_writer.py` (`build_dashboard_html()`) — hiển thị mục "Nhận định thị trường gần nhất" trên `system_status.html`, luôn lấy entry có `timestamp_utc` mới nhất | JSON array, append-only. Mỗi entry: `timestamp_utc, tang1_ceiling, tang2_trigger, hypothesis_a{direction,evidence_for,evidence_against}, hypothesis_b{direction,evidence_for,evidence_against}, leaning, confidence_label, invalidation}` + **5 field mở rộng 2026-07-12 (Nhóm CAL):** `asset` (mặc định "XAUUSD"), `stated_probability` (int bucket 50/55/60/65/70), `vol_tercile`, `management_plan`, `resolution{status: pending/win/loss/void, resolved_utc, note}` — quy tắc chấm định trước ở Nhóm CAL `hypotheses_to_test.md`; entry cũ trước 2026-07-12 thiếu field mới là hợp lệ (dashboard phải chịu được cả 2 dạng). Dashboard PHẢI xử lý rỗng/chưa tồn tại bằng empty-state rõ ràng ("Chưa có nhận định nào được lưu"), không được crash | Không định kỳ — mỗi lần có Decision Memo đầy đủ | CHỈ Cowork ghi (đọc-only với `live_state_writer.py`) — cùng nhóm "ghi tay" như `no_trade_log.csv`/`trade_journal.csv`, KHÔNG phải state file tự động |
| `no_trade_log.csv` | Ghi tay bởi Cowork sau mỗi quyết định KHÔNG vào lệnh | Đọc thủ công khi review pattern (VD: "SL quá rộng có lặp lại thường xuyên không") | Log tĩnh, append-only | Mỗi lần có quyết định no-trade | Không tự động — phụ thuộc Cowork nhớ ghi (xem mục 3, rủi ro còn mở) |
| `mcp/bingx_market_sampler.py` **(mới 2026-07-12)** | BingX public API (`bookTicker`, `depth?limit=5`, `premiumIndex`) cho symbol `NCCOGOLD2USD-USDT` — hoàn toàn độc lập MT5/Exness | Append 1 dòng `data/bingx_gold_samples.csv` mỗi lần chạy: `timestamp_utc, bid, ask, mid, spread_pct, mark_price, index_price, basis_pct, depth_bid_top5_qty, depth_ask_top5_qty, feed_age_sec, source_ok` | One-shot mỗi lần gọi (không loop trong); mỗi API bọc try/except riêng, API lỗi vẫn ghi dòng với `source_ok=False` + cột trống thay vì bỏ cả dòng; `feed_age_sec` tính từ `bookTicker.time`, fallback `depth.T` (KHÔNG dùng `premiumIndex.updateTime` — đó là mốc kỳ funding, không phải mốc feed) | Task Scheduler `XAUUSD-BingXGoldSampler`, mỗi 5 phút, qua `pythonw.exe` (cấu hình mirror `XAUUSD-LiveStateWriter`) | CHỈ ĐỌC API công khai — không cần API key/auth, không đặt lệnh. Lỗi ghi `mcp/bingx_market_sampler_errors.log` cùng format các log lỗi khác |
| `analysis/bingx_cost_gate.py` **(mới 2026-07-12)** | Số tham số truyền tay (`price, sl_distance, hold_days, target_net_R, funding_mode, promo_active`) — KHÔNG tự gọi API, thuần hàm | `required_gross_R(...)` trả breakdown đầy đủ (fee_R/funding_R/spread_slippage_R/buffer_R/required_gross_R); `gate_check(gross_R_offered, ...)` trả (bool, breakdown) | fee_R/funding_R dùng số THẬT đã verify (mục 4/5 `bingx_execution_research.md`); `spread_slippage_R` còn là placeholder cố định 0,05R gắn nhãn [CHƯA XÁC NHẬN] — cần thay bằng số đo thật từ `data/bingx_gold_samples.csv` sau khi đủ dữ liệu | Gọi tay khi đánh giá 1 setup cụ thể ở Giai đoạn 2 (KHÔNG tự động, KHÔNG chạy theo lịch) | Filter CỘNG THÊM sau Tầng 3+Giai đoạn 2 — không phải tín hiệu hướng, không thay thế nhận định |
| `trade_journal.csv` | Ghi tay lúc vào lệnh (Mduc) + tự động lúc đóng lệnh (Claude Code gọi `get_history`) | Đọc thủ công khi review Giai đoạn 4 | Log tĩnh, append-only, PnL/giá/thời gian LUÔN lấy từ MT5 (không tự gõ) | Mỗi lệnh thật | Trường định lượng phải khớp MT5 gốc, không tự ước lượng |
| Task Scheduler `XAUUSD-StructuralLevelWatch` | Cấu hình Windows (đã set 1 lần) | Gọi `pythonw.exe alert_watcher.py` | OS-level scheduler, độc lập hoàn toàn Cowork/Claude Code có mở hay không | Mỗi 2 phút, 24/7 khi máy Mduc bật | Chỉ chạy khi máy bật — KHÔNG phải cloud service, giới hạn đã chấp nhận (`phase5...md` mục 4) |
| ~~`mcp/sniper_watcher.py`, `sniper_zones.csv`, `mcp/sniper_watcher_state.json`, `sniper_watcher_signals_log.csv`, Task Scheduler `XAUUSD-SniperWatcher`~~ | | | | | **ĐÃ ĐÓNG 2026-07-11 — chuyển `archive/`, Task Scheduler đã tắt.** Xem mục 6 |
| ~~`mcp/range_revert_watcher.py`, `mcp/range_revert_watcher_state.json`, `range_revert_watcher_signals_log.csv`, Task Scheduler `XAUUSD-RangeRevertWatcher`~~ | | | | | **ĐÃ ĐÓNG 2026-07-11 — chuyển `archive/`, Task Scheduler đã Disable.** Component này trước đó CHƯA từng được ghi vào bảng này (lỗ hổng tài liệu phát hiện 2026-07-11 khi rà soát) — xem mục 6 |
| Cowork (tôi) | Thông báo từ Mduc, hoặc dữ liệu Claude Code trả về (chỉ còn cần cho khung/chi tiết ngoài phạm vi 3 file `_state.json`), hoặc đọc trực tiếp `watch_levels.csv`/`watch_levels_state.json`/`context_snapshot_state.json`/`recent_swings_state.json` | Decision Memo / Cập nhật cấu trúc (mục 6 `market_analysis_method.md`) + đề xuất mức watch mới | Cascade Tầng 1-4, đọc đa khung, áp market-truth lenses | Theo yêu cầu (Mduc chủ động mở chat khi có thông báo) | KHÔNG đặt lệnh (không có tool nào làm được, kể cả nếu muốn) |
| Claude Code | Prompt tự chứa (self-contained) từ Cowork, dán qua Mduc | Dữ liệu thô (không tự kết luận Confirm/Reject/nên-vào-lệnh) | Chạy script trên máy Mduc có MT5 | Theo yêu cầu | Không tự quyết định chiến lược — trả dữ liệu để Cowork đọc |

---

## 1b. NGOẠI LỆ DUY NHẤT của nguyên tắc "CHỈ ĐỌC" — pipeline đo slippage CPI 14/7 (phát hiện qua audit chéo 2026-07-09)

**Cảnh báo đọc trước:** mọi mô tả "CHỈ ĐỌC"/"read-only" ở tài liệu này (và ở `CLAUDE.md`) đúng cho `mcp/` — KHÔNG đúng tuyệt đối cho `analysis/`. `analysis/cpi_20260714_place_orders.py` + `analysis/cpi_20260714_check_results.py` gọi `mt5.order_send` THẬT (bracket buy-stop/sell-stop lot tối thiểu quanh giờ công bố CPI 2026-07-14 12:30 UTC, để đo slippage entry thật thay vì suy luận gián tiếp từ tick lịch sử — đúng khuyến nghị "cách kiểm chứng ĐÚNG duy nhất" ở Phần IV `master_strategy_synthesis.md`).

| Thành phần | Đầu vào | Đầu ra | Cơ chế an toàn | Nhịp chạy |
|---|---|---|---|---|
| `analysis/cpi_20260714_place_orders.py` | Terminal MT5 (BẮT BUỘC đang login tài khoản DEMO 433831910, Exness-MT5Trial7) | Đặt bracket buy-stop+sell-stop lot tối thiểu quanh range M1 vừa đóng trước giờ CPI; ghi `data/cpi_20260714_slippage_test_orders.json` | **3 lớp guard bắt buộc, sai bất kỳ lớp nào → dừng, KHÔNG đặt gì:** (1) `acc.login == 433831910` chính xác, (2) `"Exness" in acc.server`, (3) `acc.trade_mode == ACCOUNT_TRADE_MODE_DEMO`. Đã tự verify bằng cách đọc trực tiếp code 2026-07-09 | 1 lần, ~12:20 UTC 2026-07-14 (10 phút trước công bố), qua lịch đã đặt (Claude Code, cơ chế "CronCreate" — CHƯA tự verify trực tiếp qua Task Scheduler, xem rủi ro #11 mục 3) |
| `analysis/cpi_20260714_check_results.py` | `data/cpi_20260714_slippage_test_orders.json` + MT5 `history_deals_get`/`history_orders_get` | Tính slippage $ thật, huỷ lệnh chờ chưa khớp, ĐÓNG vị thế ngay sau khi đo (không giữ lệnh) — ghi `cpi_20260714_slippage_result.md` | Idempotent (gọi lại nhiều lần an toàn), tự giới hạn chờ tối đa 8 phút/lần gọi (khớp giới hạn Bash tool 10 phút) | 1 lần, ~12:45 UTC 2026-07-14, qua lịch đã đặt |

**Vì sao vẫn chấp nhận được dù phá nguyên tắc "chỉ đọc":** (1) chỉ hoạt động trên DEMO, guard 3 lớp không thể pass nhầm sang tài khoản $200 thật (login demo là ID duy nhất broker cấp, không trùng account thật); (2) mục đích đo lường (spread/slippage thật), không phải giao dịch tìm lời — đúng nhu cầu đã xác định ở Phần IV; (3) tự đóng vị thế ngay sau đo, không để hở rủi ro thị trường. **Giới hạn cần biết:** demo execution đôi khi khác real execution (thanh khoản mô phỏng có thể mượt hơn) — kết quả đo được nên coi là ước tính CẬN DƯỚI cho slippage thật, không phải con số chính xác tuyệt đối cho tài khoản real.

---

## 2. Luồng dữ liệu tổng quát (workflow end-to-end)

```
[MT5 live] → alert_watcher.py (Task Scheduler, mỗi 2 phút, độc lập)
           → live_state_writer.py (Task Scheduler, mỗi 5 phút, độc lập — mới 2026-07-09)
                │                           │
                │                           └─ ghi context_snapshot_state.json +
                │                              recent_swings_state.json (overwrite, atomic)
                │
                ├─ so bid với watch_levels.csv (tolerance $1 HOẶC cắt ngang)
                │
                ├─ CHƯA trigger → chỉ cập nhật _last_poll trong state, kết thúc
                │
                └─ CÓ trigger → ghi state (notified=true) + bắn toast + ntfy
                                        │
                                        ▼
                              Mduc nhận thông báo trên máy/điện thoại
                                        │
                                        ▼ (chủ động mở chat — không tự động)
                              Cowork: tự đọc watch_levels_state.json + context_snapshot_state.json
                              + recent_swings_state.json + giờ thật (freshness check TỪNG file,
                              mục 6 market_analysis_method.md) — ĐỦ cho đa số trường hợp, KHÔNG
                              cần soạn prompt/qua Mduc nữa
                                        │
                                        ▼ (chỉ khi cần khung/chi tiết ngoài 3 file trên, vd M1/M5)
                              Claude Code chạy trên máy Mduc (context_snapshot.py/
                              get_recent_swings.py/mt5_readonly_server.py) → trả dữ liệu thô
                                        │
                                        ▼
                              Cowork đọc dữ liệu → cascade Tầng 1-4 → Decision Memo/Cập nhật
                              cấu trúc → ĐỀ XUẤT mức watch mới nếu cần (đóng vòng khép kín,
                              mục 6 phase5_alerting_when_to_check_in.md) → ghi watch_levels.csv
                                        │
                                        ▼
                              Mduc đọc đề xuất → TỰ quyết định vào lệnh/không → nếu vào lệnh,
                              tự bấm trong MT5 → ghi trade_journal.csv (Giai đoạn 4); nếu không,
                              ghi no_trade_log.csv (mục 1b phase4)
```

**Vòng khép kín bắt buộc** (đã hỏng 1 lần thật, đã sửa 2026-07-08): mỗi vòng phải kết thúc bằng việc kiểm tra còn mức watch nào "sống" đúng hướng hay không, không được để trống mà không ai biết.

---

## 3. Rủi ro/lỗ hổng đã rà soát — trạng thái từng cái

| # | Rủi ro | Mức độ | Trạng thái |
|---|---|---|---|
| 1 | Vòng khép kín watch-level không bắt buộc → có lúc giá di chuyển mạnh mà không mức nào theo dõi | Đã xảy ra thật (2026-07-08) | **Đã sửa** — quy tắc bắt buộc mục 6 `phase5_alerting_when_to_check_in.md` |
| 2 | Cowork khẳng định "hiện tại"/"ổn, không cần làm gì" mà không tự check state file + giờ thật trước | Đã xảy ra thật, 2 lần cùng phiên | **Đã sửa** — quy tắc mục 6 `market_analysis_method.md` |
| 3 | `alert_watcher.py`: `_save_state()` ghi file JSON KHÔNG atomic (không write-temp-rồi-rename) — nếu tiến trình bị ngắt đúng lúc ghi (máy tắt đột ngột), file state có thể hỏng, mọi lần chạy sau đều crash vì `json.loads()` lỗi | Chưa xảy ra, xác suất thấp nhưng hệ quả nặng (mất toàn bộ theo dõi, không tự phục hồi) | **Đã sửa (2026-07-08)** — `_save_state()` ghi ra `.json.tmp` rồi `os.replace()` atomic. Test thật + test cô lập lỗi đều pass, không file `.tmp` sót lại |
| 4 | `alert_watcher.py`: vòng lặp qua từng dòng `watch_levels.csv` KHÔNG có try/except riêng — 1 dòng lỗi định dạng (Cowork gõ sai ngày/giá khi thêm tay) làm HỎNG toàn bộ lần chạy đó, không dòng nào khác được kiểm tra | Chưa xảy ra, xác suất trung bình (vì sửa tay qua chat, có thể gõ sai) | **Đã sửa (2026-07-08)** — try/except riêng từng dòng, lỗi ghi `alert_watcher_errors.log` kèm nguyên `row` + traceback, vòng lặp tiếp tục. Test cô lập (dòng `level_price="BADVALUE"`) xác nhận: lỗi được ghi đúng, 8 dòng còn lại vẫn xử lý bình thường, `_last_poll` vẫn cập nhật |
| 5 | Không có "ai theo dõi người theo dõi" — nếu `alert_watcher.py` lỗi liên tục nhiều giờ (VD mất kết nối MT5 kéo dài), không có cảnh báo chủ động nào, chỉ có `alert_watcher_errors.log` không ai chủ động xem | Chấp nhận được ở quy mô hiện tại | **Giảm nhẹ ĐÁNG KỂ + residual CÓ Ý THỨC (cập nhật 2026-07-13, đã materialize rồi vá)** — MATERIALIZE 2026-07-13: máy sleep → writer chết lặng ~1.5h, dashboard đứng, không cảnh báo. Vá 2 lớp: **(1) Lớp 1 CHẶN — ĐÃ XONG + verified:** `powercfg /change standby-timeout-ac 0` + `hibernate-timeout-ac 0` (verify AC+DC index=0x0), máy không tự sleep → xoá ĐÚNG nguyên nhân sự cố. **(2) Watcher LOCAL — đã BUILT + verify (a)–(g)+(c) 2026-07-14 (Claude Code build + Cowork kiểm chéo source):** `mcp/writer_health_watcher.py` + Task Scheduler `XAUUSD-WriterHealthWatch`, bắt writer-chết-lúc-máy-THỨC (VD MT5 auth fail), cảnh báo LOCAL hard-to-miss, không gì ra internet (read-only/atomic/idempotent/fail-safe; prompt `prompt_claude_code_writer_health_watcher_2026-07-13.md`). **Phát hiện máy-chết-TỪ-NGOÀI: CÓ Ý THỨC KHÔNG làm** — drill 2026-07-13 chứng minh scheduled-cloud run KHÔNG có `mcp__remote-devices__*` (không bridge → pull bất khả thi); push-out heartbeat vi phạm nguyên tắc "không gì rời máy" → Mduc chọn KHÔNG (nhất quán 7/11). **Residual:** máy chết hẳn (điện/crash/reboot/tắt tay) không có cảnh báo chủ động — lưới đỡ = re-sync đầu phiên. Xem decision_log 2026-07-13 + `system_design_review_2026-07-11.md` |
| 6 | `no_trade_log.csv` phụ thuộc hoàn toàn Cowork nhớ ghi — không có cơ chế bắt buộc | Thấp, đã có disclaimer | **Giới hạn đã biết** — cùng bản chất "human in the loop" của toàn dự án, không tự động hóa quá mức |
| 7 | Race điều kiện lý thuyết: Cowork ghi `watch_levels.csv` đúng lúc `alert_watcher.py` đang đọc | Xác suất cực thấp (ghi hiếm, đọc mỗi 2 phút, cả 2 đều nhanh) | **Chấp nhận, không fix** — chi phí xử lý (file lock) không đáng so với rủi ro |
| 8 | `MEAN_VOL_HIST`/`STD_VOL_HIST` trong `context_snapshot.py` là hằng số tính 1 lần, có thể lỗi thời | Đã biết trước, có disclaimer trong code | **Đã có kỷ luật xử lý** — `feedback_filter_threshold_can_expire` (memory). Từ 2026-07-09, `context_snapshot_state.json` cũng in kèm `constants_calculated_on` để disclaimer hiện diện mỗi lần đọc, không chỉ khi đọc source code |
| 9 | `live_state_writer.py`: khi chạy qua `pythonw.exe` (không console, `sys.stdout is None`), `context_snapshot.py`/`get_recent_swings.py` gốc thiếu guard `sys.stdout is not None` trước khi check `.encoding` → crash ở import time, TRƯỚC cả try/except trong `live_state_writer.py` | **Đã xảy ra thật khi test (2026-07-09), phát hiện qua checklist bắt buộc test true no-console run** | **Đã sửa** — thêm guard y hệt `alert_watcher.py` vào cả 2 file, verify lại: CLI console vẫn byte-identical, chạy qua `pythonw.exe` detached thật (không kế thừa console cha) thành công |
| 10 | 2 Task Scheduler job (`XAUUSD-StructuralLevelWatch` 2 phút + `XAUUSD-LiveStateWriter` 5 phút) cùng gọi MT5 API vào 1 terminal — nguy cơ contention/lock | Đã test 4 vòng chạy gần-đồng-thời, không xung đột | **Chấp nhận sau test thật** — không có bằng chứng lỗi lặp lại; nếu sau này thấy lỗi gián đoạn, đây là nghi phạm đầu tiên cần xem lại |
| 11 | Lịch chạy tự động của `analysis/cpi_20260714_place_orders.py`/`check_results.py` (~12:20/12:45 UTC 2026-07-14) — mô tả "qua CronCreate đã lập lịch" trong docstring nhưng CHƯA từng tự verify trực tiếp có thật sự đã đăng ký trong Windows Task Scheduler hay không | **Đã XÁC NHẬN LÀ SỰ CỐ THẬT (2026-07-12)** — "CronCreate" trong docstring hoá ra là nhầm với cơ chế nhắc lịch RIÊNG của Cowork (`xauusd-cpi-jul14-reminder`, chỉ gửi tin nhắn nhắc mở chat lúc 12:15 UTC, không chạy script nào) — 2 job Windows Task Scheduler thật CHƯA từng tồn tại | **Đã sửa (2026-07-12), còn 1 giới hạn cần biết** — đã tạo lại `XAUUSD-CPI-PlaceOrders` (19:20 giờ VN = 12:20 UTC) + `XAUUSD-CPI-CheckResults` (19:45 giờ VN = 12:45 UTC) 14/7/2026, verify Ready/Enabled đúng path/argument, guard code 3 lớp còn nguyên vẹn. **Logon Mode: Interactive only** — máy khoá màn hình vẫn chạy được, nhưng nếu Mduc ĐĂNG XUẤT hoàn toàn hoặc TẮT MÁY đúng lúc 19:20-19:45 tối 14/7 thì 2 job này sẽ KHÔNG chạy (không thử `/rl highest` được vì phiên không có quyền elevated — không ảnh hưởng chức năng vì script không cần quyền admin). Bài học đã ghi vào `market_analysis_method.md`-style: KHÔNG lẫn lộn "đã lập lịch qua Cowork scheduled-tasks" với "đã lập lịch qua Windows Task Scheduler trên máy" — 2 cơ chế khác hẳn nhau, cái đầu không chạy được script cần MT5 |
| 12 | **Poll-gap của `alert_watcher.py` (điểm mù cấu trúc):** watcher đọc giá theo TICK RỜI RẠC mỗi ~2 phút — cú chạm mức tồn tại NGẮN HƠN khoảng cách 2 tick (spike/poke rồi rút ngay) có thể rơi lọt GIỮA 2 lần poll và alert KHÔNG BAO GIỜ fire, dù mức đã bị chạm thật | **Đã xảy ra thật (2026-07-15):** giá poke 4045 ~02:13Z rồi tụt lại 4037 trong ~2 phút — nằm gọn giữa 2 tick poll (02:12:22Z = 4037.5, 02:14:22Z = 4037.3), alert 4044 không fire; Cowork chỉ thấy poke nhờ đọc swing state sau đó (xem memo #7 `decision_memos_log.json`) | **Known-limitation, CHƯA fix (ghi 2026-07-15)** — hệ quả cần nhớ khi vận hành: "không có alert" ≠ "mức chưa bị chạm" với các cú chạm <2'; mức càng quan trọng càng nên đối chiếu swing/high-low của bar M1/M5 khi đọc lại, không chỉ dựa log alert. Các hướng fix (poll dày hơn / đọc high-low bar M1 giữa 2 tick thay vì chỉ giá hiện tại) CHƯA quyết — cần cân nhắc tải MT5 + đúng kỷ luật hỏi-trước-khi-thêm-hạ-tầng |

---

## 4. Hardening đã hoàn tất (2026-07-08)

Rủi ro #3 và #4 ở mục 3 (lỗi kỹ thuật thuần túy, lớp cross-cutting B của skill market-truth — không liên quan hypothesis thị trường) đã được Claude Code sửa và tự verify bằng test cô lập (không đụng file thật):

1. **Ghi state atomic** — `_save_state()` ghi ra `.json.tmp` rồi `os.replace()` — atomic ở cấp OS, không còn trạng thái file hỏng nửa chừng nếu tiến trình bị kill giữa lúc ghi.
2. **Cách ly lỗi từng dòng** — vòng lặp qua `watch_levels.csv` giờ có try/except riêng từng dòng, lỗi ghi `alert_watcher_errors.log` kèm `row` gốc + traceback, các dòng khác vẫn xử lý bình thường.

Task Scheduler không đổi gì, vẫn `pythonw.exe` mỗi 2 phút.

## 4b. Live-state writer cho context/swing (hoàn tất 2026-07-09)

**Mục đích:** trước đây mỗi lần Cowork cần dữ liệu M15/H4/D1 sống phải soạn prompt tự chứa nhờ Mduc relay qua Claude Code — tốn token + thời gian, lặp lại nhiều lần/ngày. Nâng `context_snapshot.py`/`get_recent_swings.py` lên cùng pattern rẻ của `alert_watcher.py` (tự ghi state file, Cowork đọc trực tiếp).

Thực hiện bởi Claude Code theo `prompt_claude_code_live_state_writer_2026-07-09.md`:
1. Tách `compute_snapshot()` và `compute_all_swings()` thành hàm thuần túy trong 2 file gốc — CLI cũ giữ nguyên hành vi 100% (verify byte-identical), không tính lại công thức/ngưỡng nào.
2. File mới `mcp/live_state_writer.py` — orchestrator gọi cả 2 hàm trong try/except riêng, ghi atomic 2 file JSON, chạy qua Task Scheduler `XAUUSD-LiveStateWriter` mỗi 5 phút, độc lập `alert_watcher.py`.
3. Test đầy đủ: CLI trước/sau giống hệt, per-timeframe error isolation, per-file error isolation, concurrent MT5 access với `alert_watcher.py` (4 vòng sạch), true no-console `pythonw.exe` run (bắt được + sửa 1 bug thật — xem rủi ro #9 mục 3), 2+ chu kỳ tự nhiên qua Task Scheduler thật đã verify (04:11:44 → 04:26:44 UTC, đúng bội số 5 phút).

Kết quả: Cowork giờ `Read` trực tiếp `mcp/context_snapshot_state.json` + `mcp/recent_swings_state.json` cho routine check — chỉ còn cần relay qua Claude Code khi cần khung/độ chi tiết ngoài phạm vi này (M1/M5, hoặc timeframe khác D1/H4/M15). Xem `market_analysis_method.md` mục 6 (freshness-check habit đã mở rộng cho 2 file mới).

## 4c. Dashboard local `system_status.html` (hoàn tất 2026-07-11)

**Bối cảnh:** sau khi rà soát system design chuẩn (`system_design_review_2026-07-11.md`) xác định KHÔNG cần database nhưng CÓ lỗ hổng thật ("không ai theo dõi người theo dõi", rủi ro #5) — đã đề xuất dead man's switch bên ngoài (healthchecks.io free tier). Mduc chọn KHÔNG dùng bên thứ ba, muốn tự làm dashboard local để chắc chắn không có dữ liệu nào ra ngoài máy, chấp nhận đánh đổi: dashboard local giải quyết được "xem nhanh trạng thái" nhưng KHÔNG giải quyết được case máy tắt hẳn (đã nói rõ trước khi làm).

**Thực hiện:** mở rộng `mcp/live_state_writer.py` (Claude Code) — thêm `build_dashboard_html()` + helper đọc-only (`_read_json_safe`, `_tail_lines`, `_parse_iso_ts`, `_file_mtime_utc`, `_atomic_write_text`), ghi `system_status.html` ở gốc dự án bằng atomic write giống 2 file JSON, bọc try/except riêng cuối `main()` — tách biệt hoàn toàn khỏi 2 write chính. Tận dụng đúng chu kỳ Task Scheduler `XAUUSD-LiveStateWriter` có sẵn (5 phút), KHÔNG thêm process/schedule/dependency nào.

**Test đã verify (Claude Code, 2026-07-11):**
1. Render offline qua `file://` — nội dung/bảng/banner hiển thị đúng, 0 dependency ngoài.
2. Test cô lập lỗi: ép `build_dashboard_html` raise Exception giả → 2 file JSON vẫn ghi đúng với `generated_utc` mới, dashboard bị skip sạch, lỗi ghi `live_state_writer_errors.log`, `system_status.html` giữ nguyên bản tốt gần nhất (không hỏng file).
3. Test staleness: lùi tay `generated_utc` của `context_snapshot_state.json` 20 phút → banner đúng chuyển `WARNING — dang TRE: context_snapshot_state.json`, chỉ gọi tên đúng thành phần trễ, 3 thành phần còn lại vẫn `OK`.
4. Chu kỳ Task Scheduler thật: chạy `XAUUSD-LiveStateWriter` thật (`pythonw.exe`, không console) → `Last Result: 0`, cả 3 file output (`context_snapshot_state.json`, `recent_swings_state.json`, `system_status.html`) cùng timestamp — xác nhận dashboard đi đúng nhịp 5 phút có sẵn.

## 4d. BingX funding-aware gate + market sampler (hoàn tất 2026-07-12)

**Bối cảnh:** `bingx_execution_research.md` mục 7 điểm 7 đề xuất 2 candidate nghiên cứu (funding-aware trade gate, execution-transfer regime map) — KHÔNG phải tín hiệu hướng mới, chỉ đo "tín hiệu MT5 có còn thực thi sạch trên BingX hay không". Mduc xác nhận triển khai 2026-07-12 (xem `bingx_execution_research.md` mục 8 cho công thức đầy đủ).

**Thực hiện (Claude Code, 2026-07-12):**
1. Tự tra + verify sống 2 endpoint BingX chưa từng dùng trước đó (`bookTicker`, `depth`) qua nguồn công khai (ccxt/bingx-py docs) rồi gọi thật với đúng symbol `NCCOGOLD2USD-USDT` — không đoán path từ trí nhớ.
2. `mcp/bingx_market_sampler.py` — script mới, đã chạy thật 3 lần (2 tay + 1 qua Task Scheduler), verify cả nhánh tạo-file-mới lẫn nhánh append, dòng mẫu thật đã ghi vào `data/bingx_gold_samples.csv`.
3. `analysis/bingx_cost_gate.py` — công thức đối chiếu nhất quán với chính `analysis/test_bingx_cost_feasibility.py` (cùng quan hệ `cost_pct = f(price/SL_distance)`, độc lập target_risk). Test tay bằng ví dụ cụ thể (price=3400, sl=20, hold_days=3) khớp đúng cả 4 số kỳ vọng.
4. Task Scheduler `XAUUSD-BingXGoldSampler` đã đăng ký (Ready, mỗi 5 phút, cấu hình mirror `XAUUSD-LiveStateWriter`), đã `schtasks /Run` thử 1 lần thật — dòng CSV thứ 3 xuất hiện đúng.

**Lỗi tự phát hiện trong chính prompt Cowork đưa ra, đã tự sửa đúng:** hằng số funding trong đặc tả gốc (`0.0000050`/`0.0000190`) lệch 10 lần so với mục 5 (+0,0050%/+0,0190% = đúng phải là `5.0e-5`/`1.9e-4`) — Claude Code phát hiện mâu thuẫn với chính ví dụ test tay kèm theo (chỉ khớp nếu dùng `1.9e-4`), chọn đúng số khớp mục 5 + ví dụ, ghi rõ lý do trong docstring thay vì âm thầm dùng số sai. Bài học: luôn kèm ví dụ tính tay cụ thể trong prompt Claude Code — không chỉ để verify code, mà còn tự lộ lỗi số liệu ngay trong chính đặc tả.

**Còn thiếu, biết trước:** `spread_slippage_R` trong gate vẫn là placeholder 0,05R — cần chạy sampler đủ 3-5 ngày rồi tính percentile thật từ `data/bingx_gold_samples.csv` để thay số thật (mục 8b `bingx_execution_research.md` cũng cần ngưỡng percentile thật cho regime map, cùng phụ thuộc dữ liệu này).

## 4e. Hạ tầng BTC — sampler + cost gate + registry/dashboard đa-asset + dữ liệu lịch sử (hoàn tất 2026-07-12)

**Bối cảnh:** thực thi `prompt_claude_code_btc_infra_2026-07-12.md` (archive) theo quyết định `system_architecture_multi_asset_plan.md` mục 6. Cowork đã verify độc lập từ file gốc (chạy lại ví dụ cost gate trên sandbox, đếm chéo số dòng, đọc registry/CSV thật) — không chỉ tin báo cáo.

1. **`mcp/btc_market_sampler.py`** — mirror sampler GOLD, symbol `BTC-USDT` (verify sống từ máy Mduc: min 0,0001 BTC, taker 0,05%/maker 0,02% khớp; freshness bình thường `feed_age_sec` ~15-17s — anomaly "cũ ~40 ngày" khi Cowork gọi từ sandbox chỉ là cache phía fetch). Ghi `data/btc_market_samples.csv` (schema y hệt GOLD). Task Scheduler **`BTC-MarketSampler`** mỗi 5 phút — job riêng theo LOẠI nguồn dữ liệu (plan mục 3c), đã verify 1 chu kỳ tự nhiên thật. BTC 24/7 — không nhánh lịch nghỉ.
2. **`analysis/btc_cost_gate.py`** — funding **8h/kỳ → ×3/ngày (KHÁC GOLD ×6)**, không nhánh promo (khuyến mãi 0% là nhóm TradFi, BTC không hưởng). Funding stats thật n=1.000 kỳ [EMPIRICAL API, 2026-07-12]: mean +0,004462%, median +0,006150%, P05 -0,0083%, P95 +0,0100% (= max — nhiều kỳ chạm trần), 80,6% dương. Conservative mode (mặc định) = P95 = 1,0e-4/kỳ. Ví dụ tay price=67000/SL=670/hold=3 ngày → 1,44R — Cowork chạy lại độc lập trên sandbox, khớp đúng. `spread_slippage_R` placeholder 0,05R [CHƯA XÁC NHẬN] chờ sampler BTC đủ 3-5 ngày (~2026-07-15/17, cùng đợt với GOLD ở 4d).
3. **`mcp/asset_registry.json`** (MỚI) + khối "Theo dõi đa-asset" trong `system_status.html` — `build_dashboard_html()` loop qua registry render N khối; thêm asset = thêm entry, không sửa code. Khối XAUUSD gốc không đổi dòng code nào. Test cô lập: stale riêng BTC → chỉ badge BTC WARNING; xoá registry → dashboard vẫn render kèm báo lỗi, 2 file JSON chính nguyên vẹn.
4. **Dữ liệu lịch sử Binance** (`analysis/fetch_btc_binance_data.py`): `data/btc_15m.csv` (227.808 bar), `btc_1h.csv` (56.952), `btc_1d.csv` (2.373), `btc_funding_binance.csv` (7.119 kỳ) — 2020-01→2026-07, checksum khớp 100%. **2 sai lệch tự phát hiện, đã sửa trước khi dùng:** (a) dump chỉ có từ 2020-01, không phải 2019-09 như prompt ghi (tháng list perp ≠ tháng bắt đầu có dump); (b) Binance thêm header row vào zip từ 2022 — 54/78 tháng fail lần chạy đầu, sửa parser, 78/78 OK.
5. **Audit Nhóm 0-BTC** (`analysis/audit_btc_group0.py`): 0 gap/0 trùng/0 OHLC bất thường cả 3 khung (nhất quán chéo: 2.373 ngày × 96 = đúng 227.808 bar 15m; × 3 = đúng 7.119 kỳ funding); 4/4 checkpoint ngoài (Yahoo BTC-USD, độc lập Binance) lệch 0,008-1,65% < ngưỡng 2%. **Nhóm 0-BTC audit PASS; Nhóm A-BTC + B-BTC ĐÃ CHẠY và được duyệt 2026-07-12** — A-BTC Confirmed: A1 (range Mỹ/Á 1,35×), A2 (volume 1,76×), A4a (cuối tuần yên tĩnh), A4b (tail cuối tuần thấp); Rejected: A3 (artifact ranh giới ngày), A5 (funding settlement thua placebo). B-BTC (swing/fractal M15, duyệt 12/7): B1 Confirmed (thực thi được trên $200, sàn chi phí 1,4-2R), B2 Confirmed-hiện-tượng/Rejected-khai-thác (0,4R < sàn, cùng họ E1/G1 XAUUSD), B3 hằng số tercile đã tính. Chi tiết: `logs/btc_hypotheses_to_test.md`. [Cập nhật status 2026-07-15 — bản cũ 'A-BTC chưa chạy' đã stale từ 12/7.]

**Quan sát đầu tiên từ sampler thật:** basis BingX BTC (mark vs index) ổn định ~-0,043% trong các mẫu đầu — nhỏ, chưa kết luận gì, chỉ ghi nhận làm baseline cho câu hỏi cross-venue Binance↔BingX [CHƯA XÁC NHẬN] ở plan mục 6.

## 4f. Setup enumerator — menu setup khả thi cho memo (thêm 2026-07-12, Cowork tự build)

**`analysis/setup_enumerator.py`** — liệt kê mọi tổ hợp (LONG/SHORT × SL cấu trúc theo TỪNG khung × TP cấu trúc mọi khung) từ `recent_swings_state.json` + `context_snapshot_state.json`, lọc/xếp hạng CHỈ theo ràng buộc đã đo được: sizing Exness (SL ≤ budget Mức ở 0,01 lot) vs BingX (margin@20x), sàn chi phí `bingx_cost_gate` (PASS = gross_R ≥ required_gross_R), trần Tầng 1. **KHÔNG chứa thông tin hướng — hướng+xác suất từ Decision Memo (Nhóm CAL); xếp hạng theo biên chi phí, KHÔNG theo kỳ vọng lợi nhuận (không có P(thắng) đã kiểm chứng).**

- **Ngoại lệ có kỷ luật của quy ước "chỉ Claude Code sửa .py" (mục 5):** viết + test bởi Cowork trong sandbox 2026-07-12 trên state file thật — hợp lệ vì thuần đọc (không MT5, không scheduler, không ghi file), chạy on-demand lúc viết memo, Cowork tự chạy trong sandbox. Claude Code re-verify khi tiện, không bắt buộc.
- **Đã test thật (2026-07-12, dữ liệu Friday close):** 60 tổ hợp, 24 PASS sàn chi phí; Exness fail toàn bộ (SL cấu trúc ≥$14 > $6 Mức 3) đúng pattern `no_trade_log.csv`; tự bắt + sửa 2 lỗi thiết kế khi review output (mất khung M15 do bắt TP cùng khung SL — sai, rule 3f chỉ ràng SL; nhãn freshness gây hiểu nhầm vì writer chạy cả lúc thị trường đóng — giờ in "BAR CUỐI" để tự đối chiếu).
- **2 anomaly mount sandbox ghi nhận cùng ngày (chưa rõ có tồn tại trên máy Mduc):** (a) `context_snapshot_state.json` qua mount có 10 byte NUL cuối file → script đọc phòng thủ (strip NUL); (b) mount phục vụ bản .py cũ/cắt cụt >2 phút sau khi Edit — bài học vận hành: verify nội dung mount trước khi bash-chạy code vừa sửa. **Việc cho Claude Code khi tiện:** chạy `python -c "import json; json.load(open('mcp/context_snapshot_state.json'))"` trên máy thật — nếu fail, writer có bug NUL-padding thật và `_read_json_safe` của dashboard cần kiểm tra.

---

## 5. Quy ước thay đổi — ai được sửa file nào

- `watch_levels.csv`: Cowork (qua Edit/Write trực tiếp) hoặc Claude Code (theo prompt) — KHÔNG BAO GIỜ đổi schema 5 cột.
- `mcp/watch_levels_state.json`, `mcp/context_snapshot_state.json`, `mcp/recent_swings_state.json`, `system_status.html`: CHỈ script tương ứng (`alert_watcher.py` / `live_state_writer.py`) được ghi — Cowork chỉ đọc.
- `no_trade_log.csv`, `trade_journal.csv`: append-only, Cowork/Mduc ghi tay theo schema đã định (`phase4_forward_log_review.md`).
- `mcp/decision_memos_log.json`: append-only, CHỈ Cowork ghi (ngay sau mỗi Decision Memo đầy đủ, bắt buộc — xem `market_analysis_method.md` mục 6), `live_state_writer.py` chỉ đọc.
- `mcp/upcoming_events.json` **(mới 2026-07-14)**: JSON array sự kiện tin ({event, datetime_utc, impact, note}), CHỈ Cowork ghi (thêm/bớt sự kiện), `live_state_writer.py` chỉ đọc để render khối "Lịch tin" trên dashboard (mục 4h).
- `data/bingx_gold_samples.csv`: append-only, CHỈ `mcp/bingx_market_sampler.py` ghi (mỗi 5 phút qua Task Scheduler) — Cowork/`analysis/bingx_cost_gate.py` chỉ đọc khi cần tính percentile thật cho spread/regime map.
- `data/btc_market_samples.csv`: cùng quy ước — CHỈ `mcp/btc_market_sampler.py` ghi (job `BTC-MarketSampler`).
- `mcp/asset_registry.json`: sửa khi thêm/bớt asset hoặc component theo dõi — Cowork hoặc Claude Code đều được, nhưng PHẢI verify dashboard render lại đúng sau khi sửa (registry hỏng không crash JSON chính, nhưng khối theo dõi sẽ báo lỗi).
- `data/btc_15m.csv`/`btc_1h.csv`/`btc_1d.csv`/`btc_funding_binance.csv`: dữ liệu lịch sử tĩnh, chỉ `analysis/fetch_btc_binance_data.py` tái tạo khi cần cập nhật tháng mới — không sửa tay.
- File `.py` trong `mcp/`, `analysis/`: chỉ Claude Code sửa (cần máy có MT5 để test), Cowork review logic qua đọc trực tiếp (có quyền Read, không tự sửa code chạy trên máy Mduc mà không qua Claude Code xác nhận chạy được).
- **Cảnh báo riêng (thêm 2026-07-09, sau audit chéo phát hiện thiếu sót):** `analysis/` KHÔNG đồng nghĩa "chỉ đọc" — đa số là backtest thống kê trên CSV lịch sử (đúng read-only), NHƯNG `cpi_20260714_place_orders.py`/`cpi_20260714_check_results.py` là ngoại lệ có gọi `order_send` thật (xem mục 1b). Trước khi khẳng định "không có script nào đặt lệnh", PHẢI grep `order_send`/`order_check` toàn bộ project, không chỉ riêng `mcp/` — đây chính là lỗi Cowork đã mắc khi viết bảng ở mục 1 lần đầu.

---

## 6. ĐÃ ĐÓNG 2026-07-11 — dừng toàn bộ hạ tầng scalping (sniper + range-revert)

**Quyết định:** Mduc chọn dừng hẳn nhánh scalping-mode (`market_analysis_method.md` mục 8/8b/8c) — dự án quay lại DUY NHẤT swing-mode. Lý do: `scalp_range_revert` đã tự hạ cấp "Nghi ngờ mạnh/gần Reject" từ 2026-07-10 (kiểm chứng ngược lộ ra edge backtest gốc bị thổi phồng bởi lệnh TP chạm gần như ngay lập tức); `sniper_micro` chưa bị Reject bằng bằng chứng nhưng cùng rủi ro cấu trúc "độ trễ phân tích qua chat", và mục 5a (AI luôn phân tích đầy đủ trước khi đề xuất, từ 2026-07-11) làm giảm phần lớn lý do ban đầu cần 1 kênh tự động riêng cho tốc độ. Mduc chọn đơn giản hoá thay vì duy trì hạ tầng cho 2/3 sl_type chưa đủ bằng chứng.

**Phát hiện phụ khi rà soát (2026-07-11):** `mcp/range_revert_watcher.py` + file liên quan (`mcp/range_revert_watcher_state.json`, `mcp/range_revert_watcher_errors.log`, `range_revert_watcher_signals_log.csv`, `scalping_range_revert_checklist.md`) đang chạy thật (state file cập nhật cùng ngày) nhưng CHƯA TỪNG được ghi vào bảng thành phần mục 1 của tài liệu này — lỗ hổng tài liệu thuần túy, không phải lỗ hổng vận hành (script tự nó vẫn chạy đúng, chỉ là không ai ghi lại nó tồn tại). Bài học: khi thêm 1 script/Task Scheduler job mới, PHẢI cập nhật bảng mục 1 CÙNG LÚC, không để việc đó trôi qua dù script chạy đúng.

**Đã thực hiện trên máy (Claude Code, 2026-07-11, đã verify đủ 5 bước):**
1. Tên job thật của `range_revert_watcher.py` (docstring gốc chỉ nói "giống XAUUSD-SniperWatcher", không ghi tên — đã xác nhận trực tiếp qua `schtasks /query /fo LIST /v`, không đoán): **`XAUUSD-RangeRevertWatcher`** (Task To Run = `pythonw.exe "mcp\range_revert_watcher.py"`, máy `TUNX`). Không có job trùng lặp nào khác.
2. Đã **Disable** (không xoá) 2 job: `XAUUSD-SniperWatcher` và `XAUUSD-RangeRevertWatcher` — xác nhận `Scheduled Task State: Disabled` cho cả 2.
3. Đã **di chuyển** (move, không copy) 13 file vào `archive/` (flat, khớp layout archive hiện có), verify không còn file nào ở đường dẫn gốc: `mcp/sniper_watcher.py`, `mcp/sniper_watcher_state.json`, `mcp/sniper_watcher_errors.log`, `sniper_watcher_signals_log.csv`, `sniper_zones.csv`, `scalping_mode_selfexec_checklist.md`, `mcp/range_revert_watcher.py`, `mcp/range_revert_watcher_state.json`, `mcp/range_revert_watcher_errors.log`, `range_revert_watcher_signals_log.csv`, `scalping_range_revert_checklist.md`, `scalping_bidirectional_m1m5_checklist.md`, `scalping_bidirectional_m1m5_research.md`.
4. Đã sửa `mcp/live_state_wri

## 4g. Writer-health watcher — dead-man alert LOCAL (hoàn tất 2026-07-14)

**Bối cảnh:** rủi ro #5 materialize 2026-07-13 (máy sleep → writer chết lặng ~1.5h). Sau khi Lớp 1 (chống-sleep, `powercfg` AC+DC=0) xong + quyết định "không gì rời máy" (drill 13/7 chứng minh scheduled-cloud KHÔNG có bridge nên không pull-đọc máy được → healthchecks/heartbeat-out bị loại), phần CÒN LÀM ĐƯỢC = watcher LOCAL bắt case writer-chết-lúc-máy-THỨC.

**Thực hiện (Claude Code):** `mcp/writer_health_watcher.py` + Task Scheduler `XAUUSD-WriterHealthWatch` (Ready/Enabled, `pythonw.exe` no-console, Interactive only, Start In=`mcp/`, mỗi 5 phút, mirror `XAUUSD-LiveStateWriter`). DRY: import `_freshness_components()`/`_read_json_safe()` từ `live_state_writer.py` (1 nguồn ngưỡng — context/swings 5', watch_levels 2', fresh = trễ ≤ 2× nhịp). KHÔNG gọi MT5, KHÔNG mạng. Cảnh báo `MessageBoxW` (SYSTEMMODAL|TOPMOST|SETFOREGROUND) + `winsound.MessageBeep`. Chống spam qua `mcp/writer_health_watcher_state.json` (outage + cooldown 60'). Cờ `--selftest` = nút thử-chuông (ép 1 popup, không đọc/ghi state).

**Verify (a)–(g)+(c):** (a) tươi→im, outages {}; (b) lùi 1 file 30'→đúng 1 thành phần flag; (c) Mduc XÁC NHẬN thấy popup [SELFTEST]+beep thật trên desktop qua `schtasks /Run` (Interactive-only→chạy trong session user, KHÔNG dính bẫy session-0); (d) cooldown im lần 2; (e) recovery xoá outage +[PHUC HOI]; (f) hash 3 state file khớp bit (read-only thật); (g) pythonw exit 0.

**Cowork kiểm chéo ở SOURCE (không tin report):** `import live_state_writer` KHÔNG mở MT5 (`mt5.initialize()` nằm trong `_ensure_initialized()`←`main()`←`__main__`, import chỉ nạp module + hằng số); fail-safe file-thiếu → `last_update=None` → `fresh=False` → alert đúng; DRY thật (watcher & dashboard dùng chung `_freshness_components`).

**Trạng thái rủi ro #5:** phần "writer chết lúc máy thức" ĐÓNG. Phần "máy chết hẳn" (điện/crash/reboot) vẫn residual CÓ Ý THỨC (không gì rời máy) — lưới = re-sync đầu phiên.

## 4h. Dashboard redesign — shell v4 + token crypto + 3 khối mới (hoàn tất 2026-07-14)

**Bối cảnh:** Mduc nêu 3 vấn đề dashboard 2026-07-11 (mục 4c): nhận-định-cũ trưng như hiện tại, chữ không dấu, khó đọc nhanh. Tham khảo style crypto (Binance/Bybit), validator dataviz green/red, pattern real-time dashboard.

**Thực hiện (Claude Code build theo `prompt_claude_code_dashboard_redesign_2026-07-14.md` + prototype `docs/dashboard_prototype_v4.html`; Cowork verify source):** viết lại `build_dashboard_html()` trong `live_state_writer.py` — **bố cục shell** (sidebar điều hướng + topbar KPI + split + grid-3) thay layout phẳng cũ; **token crypto** near-black light+dark (nút ◐ đổi theme), green/red CVD/contrast-safe + ▲/▼, accent vàng (XAU), điểm swing mới nhất viền vàng; **Δ giá + flash** (đọc `prev_bid` từ context_snapshot cũ); **badge tuổi memo** (>2h = CŨ + callout); **CÓ DẤU** UTF-8; self-contained tuyệt đối (0 fetch ngoài, `-apple-system`).

**3 khối MỚI (so với 4c):** (1) **đồng hồ phiên** — tính từ now UTC, Á/London/NY + đếm ngược + giờ VN; (2) **lịch tin** — đọc `mcp/upcoming_events.json` (file MỚI, **Cowork-owned**, đang chứa CPI 14/7); (3) **CAL calibration** — từ `decision_memos_log.json`, lọc resolution win/loss/void + note honest + anti-double-count. Bỏ ô "Vùng playbook" → "Mức tròn gần nhất". KHÔNG có ô hướng/trend tự động (giữ nguyên tắc hướng-do-người-đọc, Tầng 3).

**Bất biến giữ từ 4c:** isolation `build_dashboard_html()` (try/except riêng, 2 JSON ghi độc lập phía trên — isolation test ép-raise vẫn pass), atomic `.tmp`+`os.replace`, đúng nhịp `XAUUSD-LiveStateWriter` 5' (KHÔNG thêm schedule). Mô tả trực quan ở 4c + dòng `system_status.html` bảng thành phần (mục 1) nay ĐƯỢC THAY bằng mục này.

**File mới Cowork-owned:** `mcp/upcoming_events.json` — JSON array ({event, datetime_utc, impact, note}); Cowork sửa (thêm/bớt sự kiện), dashboard đọc-only render — cùng nhóm "Cowork ghi" như `decision_memos_log.json` (xem mục 5).

**Verify treo:** screenshot fail cả 2 phía (renderer đặc thù máy) → Mduc mở `system_status.html` + bấm ◐ xác nhận light/dark bằng mắt. Xem decision_log 2026-07-14 "Dashboard redesign".
