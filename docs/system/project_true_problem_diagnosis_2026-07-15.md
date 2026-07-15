# Chẩn đoán vấn đề thật của project — 2026-07-15

Phạm vi: rà soát tổng thể project hiện tại trong folder `D:\A manipulation`, tập trung vào hệ thống đang sống. `archive/` được scan inventory và đối chiếu vai trò lịch sử, không đọc line-by-line vì chính project đã đánh dấu là lịch sử/đã absorb. Tài liệu này KHÔNG phân tích thị trường, KHÔNG đưa hướng lệnh, KHÔNG đề xuất mua/bán.

## Kết luận một câu

Vấn đề thật của project hiện không phải là thiếu research, thiếu dashboard, thiếu database, hay thiếu ML/NLP. Vấn đề thật là **source-of-truth và vòng kiểm soát quyết định đang bị trôi**: hệ thống đã phát triển thành một live trading/research operation, nhưng vẫn vận hành như một bộ sổ tay thay đổi rất nhanh, nơi trạng thái hiện tại, rule hiện tại, component sống/chết, và kỷ luật thực thi nằm rải rác giữa nhiều file, memory ngoài folder, dashboard, JSON state, CSV log và quyết định trong chat.

Hậu quả: hệ thống vẫn thu thập dữ liệu tốt, nhưng người/AI có thể đọc nhầm bản đồ, không biết component nào thật sự sống, không chứng minh được watcher đã cảnh báo, và nhiều deviation chỉ được phát hiện sau khi lệnh đã xong.

## Điều KHÔNG phải vấn đề chính

- Không phải thiếu thêm một mô hình dự báo giá.
- Không phải thiếu thêm nguồn research ngoài.
- Không phải thiếu database ở quy mô hiện tại.
- Không phải data freshness XAUUSD đang chết tại thời điểm audit: `context_snapshot_state.json`, `recent_swings_state.json`, `watch_levels_state.json` đều đang tươi khi đọc.
- Không phải schema CSV chính bị vỡ: `trade_journal.csv` có 34 cột, `no_trade_log.csv` có 15 cột, đúng schema hiện tại.

## Bằng chứng chính

### 1. Entrypoint cho agent bị lệch nhau

`CLAUDE.md` đã cập nhật theo cấu trúc mới `docs/` + `logs/`, nhưng `AGENTS.md` vẫn là bản trước reorg, trỏ tới các file ở root như:

- `master_strategy_synthesis.md`
- `system_architecture.md`
- `decision_log.md`
- `hypotheses_to_test.md`

Các file root này không còn tồn tại. File đúng hiện là:

- `docs/foundations/master_strategy_synthesis.md`
- `docs/system/system_architecture.md`
- `logs/decision_log.md`
- `logs/hypotheses_to_test.md`

Tác động: Codex/agent có thể bắt đầu bằng bản đồ sai ngay từ bước 1. Đây là lỗi tầng điều phối, không phải lỗi nội dung trading.

### 2. `CLAUDE.md` cũng bị rách format và trỏ tới state ngoài folder

`CLAUDE.md` dòng 64 đang bị cắt giữa chừng:

```text
- `docs/met
```

Sau đó nhảy thẳng sang section mới. Ngoài ra `CLAUDE.md` và `thread_handoff.md` đều nói việc đầu tiên mỗi thread là đọc `operating_state.md` trong project memory, nhưng file này không tồn tại trong folder, kể cả khi scan hidden files.

Tác động: folder project không còn self-contained. Người/agent chỉ có folder sẽ thiếu trạng thái sống quan trọng, trong khi chính docs lại yêu cầu đọc một nguồn ngoài folder.

### 3. `system_architecture.md` có trạng thái BTC cũ

`system_architecture.md` mục BTC vẫn ghi: Nhóm A-BTC chưa chạy, chờ duyệt audit.

Nhưng các nguồn mới hơn nói ngược lại:

- `logs/btc_hypotheses_to_test.md`: A-BTC đã chạy, Mduc duyệt 2026-07-12.
- `docs/method/market_analysis_method_btc.md`: Tầng 1 BTC đã có Confirmed từ Nhóm A-BTC.
- `logs/decision_log.md`: có entry A-BTC và B-BTC đã duyệt.
- `CLAUDE.md`: cũng đã cập nhật A/B-BTC.

Tác động: bản đồ kiến trúc đang lẫn trạng thái cũ với trạng thái mới. Người đọc `system_architecture.md` để hiểu hệ thống có thể nghĩ BTC research vẫn ở gate cũ.

### 4. Dead-man watcher có lỗ hổng audit trail

`logs/decision_log.md` entry 2026-07-15 “Task 3 — Audit dead-man 14/7” đã ghi rõ sự kiện máy ngủ 2026-07-14 10:04:20Z → 11:28:55Z, khoảng 1h24. Khi máy ngủ, writer và watcher cùng suspend, nên popup không thể nổ.

Quan trọng hơn: sau wake cũng không có cách chứng minh watcher từng nổ hay không, vì trong `mcp/writer_health_watcher.py`:

- `_show_alert()` chỉ beep + MessageBox.
- Không ghi dòng “alert fired” vào log.
- `writer_health_watcher_state.json` chỉ giữ outage hiện tại rồi xóa khi recovery.
- `writer_health_watcher_errors.log` chỉ ghi exception, không ghi alert bình thường.

Tác động: hệ thống có watcher, nhưng không có bằng chứng lịch sử rằng watcher đã làm việc. Về vận hành, đây là “không ai audit người theo dõi”.

### 5. Component sống/chết chưa có trạng thái canonical

Ví dụ BTC:

- `data/btc_market_samples.csv` đang tươi, được asset registry/dashboard theo dõi.
- Nhưng `mcp/btc_context_snapshot_state.json` và `mcp/btc_recent_swings_state.json` dừng ở `2026-07-14T08:32Z`.
- `mcp/asset_registry.json` chỉ theo dõi BTC sampler, không theo dõi 2 BTC state file này.

Có thể 2 file BTC state là on-demand hoặc đã ngừng có chủ đích, nhưng project-on-disk không có nhãn rõ “live / paused / experimental / dead”.

Tác động: file tồn tại nhưng không biết có phải nguồn sống không. Đây là cùng family với lỗi cũ `range_revert_watcher.py` từng chạy thật nhưng chưa được ghi vào bảng kiến trúc.

### 6. Vòng thực thi đang lệch khỏi kế hoạch trước khi hệ thống kịp chặn

`trade_journal.csv` hiện có 3 lệnh thật. Cả 3 đều có `deviated_from_plan=yes`:

- BINGX-001: leverage/mode override, exit trước TP1.
- BINGX-002: entry on-touch trước reject-confirm, exit khác plan, leverage override.
- BINGX-003: vào ngược phân tích “stand aside”, oversize ~7%, BE zero-buffer.

Rollup cũng ghi pattern:

- `leverage-override(200x-CROSS)` lặp.
- `disposition-exit` / chốt non trước target xuất hiện 2/2 lệnh đầu.
- Chưa có lệnh process-grade A.

Tác động: hệ thống đang giỏi ghi nhận hậu kiểm, nhưng chưa biến pre-commitment/risk guard thành “cửa kiểm” trước hành động. Lỗ hổng chính không phải “đọc hướng chưa đủ thông minh”, mà là “kế hoạch đã viết ra chưa đủ sức ràng buộc hành động thật”.

### 7. CAL / decision memo còn vòng treo

`mcp/decision_memos_log.json` có 7 memo. Memo `2026-07-13T03:33Z` vẫn `pending`, trong khi memo `2026-07-13T08:40Z` ghi rõ là thực thi kế hoạch của memo 03:33Z và đã `win`.

Có thể memo 03:33Z được giữ pending vì không tính double-count, nhưng trạng thái đó chưa được mã hóa rõ kiểu `linked_to` / `void_duplicate` / `superseded_by`.

Tác động: hệ thống đo calibration có nguy cơ tích lũy “pending mơ hồ”, làm dashboard/CAL khó đọc về sau.

### 8. Cost gate vẫn còn placeholder dù sampler đã có dữ liệu

`analysis/bingx_cost_gate.py` và `analysis/btc_cost_gate.py` vẫn dùng:

```text
SPREAD_SLIPPAGE_R = 0.05  # PLACEHOLDER [CHUA XAC NHAN]
```

Trong khi sampler đã có dữ liệu sống:

- `data/bingx_gold_samples.csv`: 533 dòng.
- `data/btc_market_samples.csv`: 507 dòng.

`decision_log.md` đã ghi việc này là timed item sau CPI 14/7. Tới audit này, placeholder vẫn còn.

Tác động: đây chưa phải lỗi nguy hiểm theo hướng “duyệt lệnh xấu” vì placeholder đang conservative, nhưng nó là nợ đo lường đã đến hạn. Nếu để lâu, cost gate sẽ vừa không chính xác, vừa làm người dùng mất niềm tin vào các gate số học.

## Bản chất sâu hơn

Project đã đi qua ba giai đoạn:

1. Research notebook: kiểm định giả thuyết, ghi Confirmed/Rejected.
2. Live-data helper: state JSON, alert watcher, dashboard, sampler.
3. Semi-discretionary trading operation: memo xác suất, lệnh thật, journal, CAL, rollup, dead-man watcher.

Nhiều file/rule vẫn được tổ chức như giai đoạn 1-2, nhưng rủi ro hiện tại thuộc giai đoạn 3. Giai đoạn 3 cần “operating governance”: nguồn trạng thái hiện tại duy nhất, lifecycle rõ cho component, audit trail cho watcher, và cửa kiểm trước khi hành động thật. Hiện các thứ đó có từng mảnh, nhưng chưa thành một hệ thống đóng vòng.

Nói bằng ngôn ngữ low-tech: trước đây project cần “sổ tay nghiên cứu”. Bây giờ project cần thêm “sổ trực ca”. Sổ tay có rất nhiều kiến thức đúng, nhưng nếu sổ trực ca không rõ ai đang trực, chuông nào đang sống, rule nào là rule mới nhất, và hành động thật có đi lệch kế hoạch không, thì hệ thống vẫn lạc.

## Vấn đề thật được chốt

### P0 — Source-of-truth drift

Có nhiều bản đồ cùng tồn tại và không đồng bộ: `AGENTS.md`, `CLAUDE.md`, `thread_handoff.md`, `system_architecture.md`, `decision_log.md`, dashboard, state JSON, project memory ngoài folder. Đây là lỗi gốc vì mọi người/AI đều bắt đầu từ bản đồ.

### P1 — Execution discipline gap

Decision Memo, phase2, phase3, journal đều có rule đúng, nhưng hành động thật vẫn nhiều lần override. Hệ thống hiện ghi nhận deviation sau khi xảy ra, chưa chặn hoặc làm nổi bật đủ mạnh trước khi đặt lệnh/thay đổi lệnh.

### P2 — Monitoring without durable evidence

Health watcher giúp phát hiện một số outage, nhưng không ghi lịch sử alert/recovery. Với sự cố sleep/manual sleep, watcher không thể hoạt động; với sự cố sau wake, không có log để chứng minh.

### P3 — Lifecycle ambiguity

Một file/component có thể là live, stale, paused, archived, experimental, generated, hay historical, nhưng trạng thái đó chưa được ghi ở một nơi machine-readable và human-readable. Ví dụ BTC context state, stale docs, placeholder cost gate.

## Chẩn đoán cuối

Nếu chỉ chọn một câu: **project đang thiếu một “canonical operating state + governance loop” hơn là thiếu thuật toán.**

Research layer đã rất mạnh. Data freshness layer XAUUSD tương đối tốt. Dashboard đã hữu ích. Nhưng lớp vận hành hiện tại chưa có nguồn sự thật duy nhất và chưa có vòng đóng đủ cứng từ:

```text
memo trước lệnh -> kế hoạch/risk đã khóa -> hành động thật -> deviation guard -> journal -> CAL/rollup -> cập nhật source-of-truth
```

Do đó, tối ưu tiếp theo chỉ nên bắt đầu sau khi sửa đúng vấn đề này, không nên nhảy thẳng sang ML/NLP/GraphRAG/database.

## Các câu hỏi cần xác nhận trước khi đi giải pháp

1. `operating_state.md` có bắt buộc phải nằm ngoài folder không, hay nên có bản canonical trong project folder?
2. `AGENTS.md` hay `CLAUDE.md` là entrypoint có thẩm quyền cho Codex/Claude Code? Nếu cả hai, chúng phải được đồng bộ bằng cách nào?
3. BTC context state (`btc_context_snapshot_state.json`, `btc_recent_swings_state.json`) là live, paused, hay dead artifact?
4. Với lệnh thật, mục tiêu là chỉ ghi deviation trung thực sau lệnh, hay cần một pre-flight gate bắt buộc trước khi vào/thoát/sửa lệnh?
5. Dead-man watcher local có cần audit log “alert fired/recovered” không, dù vẫn chấp nhận không gửi gì ra ngoài máy?