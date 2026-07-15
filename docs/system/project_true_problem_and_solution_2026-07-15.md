# Vấn đề thật và hướng tối ưu hệ thống — 2026-07-15

Tài liệu này gộp 2 lớp đã làm trước đó:

1. `docs/system/project_true_problem_diagnosis_2026-07-15.md` — rà soát vấn đề thật của project.
2. `docs/system/system_workflow_ml_nlp_optimization_research_2026-07-15.md` — nghiên cứu system design/workflow/framework/ML/NLP từ 42 nguồn ngoài.

Phạm vi: chỉ nói về hệ thống, workflow, governance, dữ liệu, tài liệu, calibration và tooling. Tài liệu này KHÔNG phân tích thị trường, KHÔNG đưa hướng lệnh, KHÔNG tạo tín hiệu mua/bán, KHÔNG thay vai trò Cowork đọc hướng thị trường.

## Đọc nhanh cho người low-tech

Hãy hiểu project như một phòng điều hành có nhiều sổ tay, bảng theo dõi, chuông báo, nhật ký và người trực. Vấn đề không phải là thiếu thêm một AI đoán giá. Vấn đề là phòng điều hành đã lớn nhanh, nhưng sổ trực ca chưa đủ rõ:

- Không phải ai mở folder cũng biết file nào là bản mới nhất.
- Có file sống, file cũ, file paused, file generated, nhưng chưa có nhãn trạng thái chung.
- Có chuông báo, nhưng có trường hợp không chứng minh được chuông đã từng reo.
- Có kế hoạch trước lệnh, nhưng hành động thật vẫn nhiều lần đi lệch kế hoạch rồi mới ghi nhận sau.
- Có nhiều tài liệu đúng, nhưng vài bản đồ đang stale hoặc rách.

Câu chốt: **project cần một nguồn trạng thái vận hành duy nhất và một vòng kiểm soát quyết định khép kín, trước khi cần thêm ML/NLP/database.**

Nhìn rộng hơn: **system này không nên được hiểu là một bộ tool dự báo thị trường. Nó nên được hiểu là một operating system giúp một người ra quyết định trong môi trường bất định cao mà vẫn giữ được kỷ luật, trí nhớ hệ thống và khả năng học thật.**

## Kết luận chính

Vấn đề thật của project là **source-of-truth drift + governance loop hở**.

Nói cụ thể hơn: project đã chuyển từ “notebook nghiên cứu” sang “live trading/research operation”, nhưng nhiều cơ chế vẫn vận hành như một bộ tài liệu thủ công thay đổi rất nhanh. Research layer đã mạnh. Live-state XAUUSD đang khá tốt. Dashboard hữu ích. Nhưng tầng vận hành còn thiếu:

- bản đồ hiện hành duy nhất;
- lifecycle rõ cho file/component;
- validator kiểm tra schema/rule;
- event ledger để biết việc gì đã xảy ra;
- missing-step checks để biết việc gì chưa đóng vòng;
- audit trail cho watcher;
- pre-flight discipline trước khi hành động thật;
- lifecycle rõ cho Decision Memo/CAL.

## Điều không phải vấn đề chính

- Không phải thiếu thêm research nguồn ngoài.
- Không phải thiếu một ML model dự báo giá.
- Không phải thiếu database server.
- Không phải cần GraphRAG ngay.
- Không phải XAUUSD live state đang chết tại thời điểm audit.
- Không phải CSV chính đang vỡ schema: `trade_journal.csv` hiện có 34 cột, `no_trade_log.csv` có 15 cột.

## Nhận định lại bằng first principles

Nếu bỏ hết tên file, tool, dashboard, AI, watcher, GraphRAG, ML/NLP sang một bên, còn lại vài sự thật gốc:

1. **Thị trường là bất định.** System không kiểm soát được giá đi đâu.
2. **Người dùng có giới hạn chú ý, cảm xúc và trí nhớ làm việc.** Nhất là khi có tiền thật, đòn bẩy, thời gian gấp và nhiều khung dữ liệu.
3. **Lợi thế nếu có không nằm ở việc đoán đúng mọi lần.** Lợi thế nằm ở việc ra quyết định có điều kiện rõ, quản trị rủi ro, không phá plan, và học đúng từ kết quả.
4. **AI có thể tăng tốc đọc/tổng hợp, nhưng cũng có thể tạo lệch nguồn sự thật.** Nếu không có boundary, 2 AI có thể cùng “có lý” nhưng kết luận lệch nhau.
5. **Một system sống lâu sẽ chết vì entropy trước khi chết vì thiếu feature.** File stale, state mâu thuẫn, pending không đóng, rule cũ lẫn rule mới, alert không có bằng chứng, journal không nối được memo.
6. **Với vốn nhỏ và đòn bẩy cao, lỗi process có thể nguy hiểm hơn lỗi phân tích.** Một lần oversize/entry sớm/override sai có thể làm hỏng toàn bộ lợi thế nghiên cứu.

Vì vậy, câu hỏi gốc không phải:

```text
Làm sao để system dự đoán thị trường tốt hơn?
```

Câu hỏi gốc đúng hơn là:

```text
Làm sao để system giúp người dùng giữ được decision integrity trong một môi trường bất định, áp lực cao, nhiều dữ liệu, nhiều AI, và nhiều trạng thái thay đổi?
```

Ở tầng first principles, vấn đề thật của system nên được định nghĩa lại là:

> **Bảo toàn tính toàn vẹn của quyết định: đúng nguồn sự thật, đúng trạng thái hiện tại, đúng rule hiện hành, đúng pre-flight, đúng ghi nhận sau hành động, và đúng vòng học lại.**

`source-of-truth drift + governance loop hở` là biểu hiện kỹ thuật/vận hành của vấn đề sâu hơn này.

## Mục tiêu dài hạn của system

Mục tiêu dài hạn không nên là “có nhiều automation hơn” hoặc “có AI mạnh hơn”. Mục tiêu dài hạn nên là:

> **Xây một trading/research operating system cho một người + AI coworker, nơi mọi quyết định quan trọng đều có ngữ cảnh, điều kiện, rủi ro, hành động và kết quả được nối thành một vòng học kiểm chứng được.**

Nói low-tech: system phải giống một buồng lái, không phải một đống sổ tay. Khi mở ra, người dùng biết ngay:

- hiện tại project đang ở trạng thái nào;
- việc gì đang live, paused, archived, hay broken;
- quyết định nào đang pending;
- trước khi hành động thật còn thiếu bước nào;
- hành động thật có lệch plan không;
- kết quả này dạy điều gì về process, không chỉ về thị trường;
- AI nào được phép làm gì và không được phép làm gì.

Thứ tự mục tiêu dài hạn nên là:

1. **Survival:** bảo vệ vốn và tránh lỗi process lớn.
2. **Clarity:** người dùng luôn biết trạng thái hiện hành và open loops.
3. **Discipline:** plan -> pre-flight -> action/no-action -> journal không bị đứt.
4. **Learning:** mỗi quyết định tạo dữ liệu học được, có provenance.
5. **Leverage:** AI/tool tăng tốc việc đọc, tìm, kiểm tra, nhắc việc; không cướp quyền quyết định hướng thị trường.
6. **Scalability:** sau này thêm asset, framework, ML/NLP, dashboard mà không làm vỡ source of truth.

Nếu phải chọn một North Star metric không liên quan trực tiếp tới PnL, nên chọn:

```text
Tỷ lệ quyết định thật đi đủ vòng: memo/pre-plan -> pre-flight -> action/no-action -> journal/no-trade -> CAL/lesson -> operating state update.
```

PnL vẫn quan trọng, nhưng PnL đơn lẻ không nói được system tốt hay chỉ may/rủi. Với project này, process integrity mới là chỉ số gần nguyên nhân hơn.

## Người dùng thật của system

System này không phục vụ “trader nói chung”. Người dùng thật hiện tại là một người vận hành nghiên cứu + giao dịch bán thủ công với AI hỗ trợ.

### Primary user: Mduc / human operator

Job chính:

```text
Khi đang phải ra hoặc không ra quyết định trong thị trường sống,
người dùng muốn nhìn thấy trạng thái hiện tại, rule hiện hành, rủi ro và open loops một cách đáng tin,
để có thể hành động hoặc đứng ngoài mà không bị cuốn theo cảm xúc, thiếu nhớ, hoặc nhầm bản đồ.
```

Job phụ:

- Khi quay lại project sau vài giờ/ngày, muốn biết ngay điều gì đã thay đổi.
- Khi chuẩn bị vào lệnh thật, muốn system bắt lỗi lệch plan trước khi hành động.
- Khi đã có kết quả, muốn biết mình đúng process hay chỉ đúng kết quả.
- Khi dùng AI, muốn AI không tự suy luận lẫn nhau và không dựa vào file stale.

Emotional job:

- Giảm cảm giác “mình đang ôm quá nhiều thứ trong đầu”.
- Tăng cảm giác có buồng lái rõ ràng trước khi quyết định.
- Giảm hối tiếc kiểu “biết rule rồi mà lúc đó vẫn làm lệch”.

### Secondary user: Cowork / Claude market-analysis partner

Job chính:

```text
Khi cần đọc thị trường cùng người dùng,
Cowork cần trạng thái sống, rule hiện hành, boundary vai trò và lịch sử quyết định rõ,
để đưa phân tích nhất quán mà không bị nhiễm bởi docs stale hoặc kết luận cũ.
```

Tác động thiết kế:

- Cowork cần `operating_state`, active method, watch levels, memo/journal/CAL state.
- Không nên bắt Cowork tự suy từ toàn folder mỗi lần.
- Không nên để nhiều file cùng tự nhận là “bản mới nhất”.

### Tertiary user: Codex / maintenance agent

Job chính:

```text
Khi được giao sửa code, chạy script, audit system hoặc tạo tài liệu,
Codex cần biết file nào active, file nào archived, quyền hạn nào bị cấm, và output nào là raw vs analysis,
để không vô tình phá boundary thị trường hoặc sửa theo bản đồ cũ.
```

Tác động thiết kế:

- `AGENTS.md`, `CLAUDE.md`, `operating_state`, inventory phải đồng bộ.
- Mọi script/tool active cần owner, lifecycle, input/output contract.
- Codex không cần “hiểu thị trường hơn”; Codex cần “không làm sai vai trò”.

### Future user: reviewer/auditor/future-self

Job chính:

```text
Khi nhìn lại sau nhiều tuần,
người review muốn biết tại sao quyết định được đưa ra, dựa trên bản nào, kết quả ra sao, và rule nào đã đổi,
để phân biệt học thật với kể chuyện lại sau kết quả.
```

Tác động thiết kế:

- Event ledger, ADR/decision log, CAL lifecycle, provenance là bắt buộc.
- Không chỉ lưu outcome; phải lưu context và version của reasoning.

## Product/UX problem của system

Nếu gọi đây là một “sản phẩm nội bộ”, UX problem lớn nhất không phải giao diện xấu. UX problem là:

> **Người dùng không có một đường đi mặc định đủ rõ từ trạng thái hiện tại -> quyết định -> hành động/không hành động -> ghi nhận -> học lại.**

Hiện system có nhiều mảnh đúng:

- method docs;
- live snapshots;
- watcher;
- dashboard;
- decision memo;
- journal;
- no-trade log;
- CAL;
- research logs.

Nhưng người dùng vẫn phải tự giữ quá nhiều liên kết trong đầu. Đây là gulf of execution/evaluation ở cấp hệ thống:

- **Execution gulf:** trước khi hành động, system chưa ép lộ rõ “tôi đang theo plan nào, risk nào, invalidation nào, có lệch rule không”.
- **Evaluation gulf:** sau hành động, system chưa tự đóng vòng “outcome này cập nhật CAL/rule/operating state thế nào”.
- **Navigation gulf:** khi mở project, chưa có một entrypoint duy nhất trả lời “giờ phải nhìn đâu trước”.

Vì vậy, giải pháp dài hạn không chỉ là thêm validator hay log. Đó là thiết kế lại experience vận hành:

```text
Open project
  -> see current operating state
  -> see active loops and risks
  -> decide whether this is research/live/review/maintenance mode
  -> follow one workflow checklist
  -> system records event
  -> system surfaces missing closure
```

## Các mode nên tách rõ

Một lỗi thiết kế dễ gặp là cố làm một dashboard/tài liệu phục vụ mọi việc. Project này nên tách mode vì mỗi mode có job khác nhau:

| Mode | Người dùng đang cố làm gì | System phải ưu tiên |
|---|---|---|
| Research mode | Kiểm định giả thuyết, đọc nguồn, tổng hợp method | provenance, placebo, anti-overfit, decision log |
| Live decision mode | Quyết định xem có hành động hay đứng ngoài | current state, watch levels, pre-flight, risk, invalidation |
| Execution mode | Theo dõi hành động đã/đang diễn ra | plan adherence, deviation alert, journal prompt |
| Review mode | Học từ kết quả | process-grade, CAL, lesson, rule update |
| Maintenance mode | Sửa script/docs/system | inventory, schema, stale path, tests, role boundary |

Nếu không tách mode, system sẽ tiếp tục bị “đúng nhưng rối”: nhiều thông tin có giá trị nhưng không biết dùng vào khoảnh khắc nào.
## Bằng chứng từ project hiện tại

### 1. Entrypoint cho agent bị lệch

`CLAUDE.md` đã cập nhật theo reorg `docs/` + `logs/`, nhưng `AGENTS.md` vẫn là bản cũ trước reorg, trỏ tới các path root không còn tồn tại:

- `master_strategy_synthesis.md`
- `system_architecture.md`
- `decision_log.md`
- `hypotheses_to_test.md`

Path đúng hiện tại là:

- `docs/foundations/master_strategy_synthesis.md`
- `docs/system/system_architecture.md`
- `logs/decision_log.md`
- `logs/hypotheses_to_test.md`

Tác động: Codex/agent có thể bắt đầu từ bản đồ sai ngay từ bước đầu tiên.

### 2. `CLAUDE.md` mới hơn nhưng vẫn có lỗi

`CLAUDE.md` dòng 64 bị cắt giữa chừng:

```text
- `docs/met
```

Ngoài ra `CLAUDE.md` và `thread_handoff.md` đều yêu cầu đọc `operating_state.md` trong project memory, nhưng file này không tồn tại trong folder, kể cả khi scan hidden files.

Tác động: project folder không còn self-contained. Nếu một agent chỉ có folder, nó thiếu trạng thái sống mà docs yêu cầu.

### 3. `system_architecture.md` có trạng thái BTC cũ

`system_architecture.md` còn nói Nhóm A-BTC chưa chạy, chờ duyệt audit. Nhưng các nguồn mới hơn nói A-BTC và B-BTC đã chạy và được duyệt:

- `logs/btc_hypotheses_to_test.md`
- `docs/method/market_analysis_method_btc.md`
- `logs/decision_log.md`
- `CLAUDE.md`

Tác động: tài liệu kiến trúc đang lẫn trạng thái cũ với trạng thái mới.

### 4. Dead-man watcher thiếu audit trail

`logs/decision_log.md` ghi sự kiện máy ngủ 2026-07-14 10:04:20Z → 11:28:55Z, khoảng 1h24. Khi máy ngủ, writer và watcher cùng suspend, nên watcher không thể cảnh báo.

Điểm nghiêm trọng hơn: kể cả sau wake cũng không chứng minh được watcher từng nổ hay không, vì `mcp/writer_health_watcher.py` chỉ beep + MessageBox, không ghi event bình thường vào log. `writer_health_watcher_state.json` chỉ giữ outage hiện tại rồi xóa khi recovery.

Tác động: có watcher, nhưng không có bằng chứng bền vững rằng watcher đã cảnh báo.

### 5. Component/file chưa có lifecycle canonical

Ví dụ BTC:

- `data/btc_market_samples.csv` đang tươi và được `asset_registry.json` theo dõi.
- `mcp/btc_context_snapshot_state.json` và `mcp/btc_recent_swings_state.json` dừng ở 2026-07-14T08:32Z.
- Registry không theo dõi 2 state file BTC này.

Có thể 2 file đó là on-demand/paused, nhưng project-on-disk chưa ghi rõ. Đây là cùng loại lỗi với case cũ `range_revert_watcher.py` từng chạy thật nhưng chưa vào bảng kiến trúc.

### 6. Lệnh thật nhiều lần lệch kế hoạch

`trade_journal.csv` hiện có 3 lệnh thật, cả 3 đều `deviated_from_plan=yes`:

- BINGX-001: leverage/mode override, exit trước TP1.
- BINGX-002: entry on-touch trước reject-confirm, exit khác plan, leverage override.
- BINGX-003: vào ngược phân tích stand-aside, oversize khoảng 7%, BE zero-buffer.

Rollup cũng ghi pattern:

- `leverage-override(200x-CROSS)` lặp.
- `disposition-exit` / chốt non trước target xuất hiện 2/2 lệnh đầu.
- Chưa có lệnh process-grade A.

Tác động: hệ thống ghi nhận hậu kiểm tốt, nhưng chưa đủ chặn/làm nổi bật deviation trước khi hành động thật.

### 7. CAL / Decision Memo còn vòng treo

`mcp/decision_memos_log.json` có memo `2026-07-13T03:33Z` vẫn `pending`, trong khi memo `2026-07-13T08:40Z` ghi rõ là thực thi kế hoạch của memo 03:33Z và đã `win`.

Tác động: CAL có nguy cơ tích lũy pending mơ hồ nếu không có trạng thái như `linked_to`, `superseded_by`, `void_duplicate`, `resolved_by_trade`.

### 8. Cost gate vẫn còn placeholder

`analysis/bingx_cost_gate.py` và `analysis/btc_cost_gate.py` còn:

```text
SPREAD_SLIPPAGE_R = 0.05  # PLACEHOLDER [CHUA XAC NHAN]
```

Trong khi sampler đã có dữ liệu:

- `data/bingx_gold_samples.csv`: hơn 500 dòng.
- `data/btc_market_samples.csv`: hơn 500 dòng.

Placeholder hiện conservative, nên chưa phải lỗi duyệt lệnh xấu. Nhưng nó là nợ đo lường đã đến hạn.

## Bản chất sâu hơn

Project đã đi qua 3 giai đoạn:

1. **Research notebook:** kiểm định giả thuyết, ghi Confirmed/Rejected.
2. **Live-data helper:** state JSON, alert watcher, dashboard, sampler.
3. **Semi-discretionary trading operation:** memo xác suất, lệnh thật, journal, CAL, rollup, watcher.

Nhiều file/rule vẫn được tổ chức như giai đoạn 1-2, nhưng rủi ro hiện tại thuộc giai đoạn 3. Giai đoạn 3 cần operating governance: ai là source of truth, component nào đang sống, rule nào hiện hành, việc gì còn open loop, và hành động thật có đi lệch plan không.

Nói ngắn: trước đây project cần **sổ tay nghiên cứu**. Bây giờ project cần thêm **sổ trực ca**.

## Nguyên tắc thiết kế sau khi chẩn đoán

1. **Không thêm AI để quyết định thay người.** AI/NLP chỉ hỗ trợ search, lint, calibration, missing-step, provenance.
2. **Không thêm database trước khi có contract và event spine.** SQLite/DuckDB chỉ là read model sinh lại được từ file.
3. **File-first vẫn đúng.** Nhưng file phải có owner, lifecycle, schema, write policy, freshness policy.
4. **Append-only cho sự kiện quan trọng.** Điều đã xảy ra không nên chỉ nằm trong state overwrite.
5. **Một nguồn trạng thái vận hành canonical.** Người và agent phải biết mở đâu trước.
6. **Pre-flight trước, journal sau.** Journal hậu kiểm không thay thế được guard trước hành động.
7. **Dashboard chỉ nên hiển thị thứ hành động được.** Ít số hơn nhưng rõ open loops hơn.
8. **ML/NLP phải có nhãn “support only”.** Không dự báo hướng, không chấm setup như signal model.

## Target Operating Model

Mô hình đích nên là:

```text
Canonical operating state
  -> inventory/lifecycle registry
  -> schemas/contracts
  -> event ledger append-only
  -> missing-step checks
  -> dashboard open loops
  -> search/NLP/calibration support
```

Vòng quyết định đích:

```text
Decision Memo
  -> pre-flight gate
  -> hành động thật hoặc no-trade
  -> event ledger
  -> journal/no_trade_log
  -> CAL resolution
  -> rollup/lesson
  -> cập nhật operating state nếu rule/component đổi
```

## Giải pháp chi tiết

### Layer 0 — Canonical Operating State

Mục tiêu: mọi thread/agent/người dùng biết trạng thái sống hiện tại nằm ở đâu.

Deliverables đề xuất:

- `docs/system/operating_state.md` hoặc `OPERATING_STATE.md` ở root.
- Nếu vẫn muốn Cowork-owned memory ngoài folder, folder vẫn cần một bản mirror hoặc pointer có timestamp rõ.
- `thread_handoff.md` chỉ trỏ tới file này, không trỏ tới nguồn không có trong folder.

Nội dung tối thiểu:

- Thời điểm cập nhật UTC.
- State source chính: dashboard/file nào.
- Active assets: XAUUSD/BTC, trạng thái live/paused.
- Active jobs/components.
- Open loops: memo pending, trade open, watcher issue, cost placeholder.
- Rules mới nhất cần nhớ.
- Link tới docs nền nếu cần đọc sâu.

Acceptance:

- Một người chỉ có folder project vẫn biết đọc file nào đầu tiên.
- `CLAUDE.md`, `AGENTS.md`, `thread_handoff.md` không mâu thuẫn nhau.
- File có timestamp và owner.

### Layer 1 — Entrypoint Sync

Mục tiêu: không để agent bắt đầu từ bản đồ sai.

Việc cần làm:

- Đồng bộ `AGENTS.md` theo `CLAUDE.md` sau reorg.
- Sửa dòng rách trong `CLAUDE.md`.
- Quyết định một trong hai mô hình:
  - `CLAUDE.md` là canonical, `AGENTS.md` chỉ là adapter cho Codex; hoặc
  - cả hai cùng sinh từ một file template.

Acceptance:

- Grep không còn path root cũ cho docs đã move.
- Các path trong entrypoint đều tồn tại.
- Có mục rõ: Codex không phân tích thị trường/hướng lệnh.

### Layer 2 — Project Inventory + Lifecycle Registry

Mục tiêu: biết file/component nào sống, cũ, paused, generated, manual, append-only.

Deliverable:

```text
docs/project_inventory.yml
```

Schema gợi ý:

```yaml
files:
  - path: watch_levels.csv
    role: structural level watch input
    type: csv
    lifecycle: live
    owner: Cowork/Mduc
    writer: manual
    readers:
      - mcp/alert_watcher.py
      - mcp/live_state_writer.py
    write_policy: manual_append_or_edit
    schema: schemas/csv/watch_levels.schema.yml
    freshness:
      kind: expiry_per_row
      field: expires_utc
    source_of_truth: true

  - path: mcp/btc_context_snapshot_state.json
    role: BTC context snapshot
    type: json
    lifecycle: paused_or_unknown
    owner: TBD
    writer: mcp/btc_context_snapshot.py
    readers: []
    action_required: decide_live_paused_dead
```

Lifecycle values:

- `live`
- `manual_live`
- `generated_live`
- `append_only_live`
- `paused`
- `experimental`
- `historical`
- `archived`
- `unknown_needs_decision`

Acceptance:

- Mọi file active ở root, `mcp/`, `logs/`, `docs/` đều có entry.
- File `unknown_needs_decision` phải hiện trên dashboard/open-loop report.
- Archive không cần line-by-line, nhưng archive policy phải rõ.

### Layer 3 — Contracts / Schema Validation

Mục tiêu: docs không chỉ mô tả schema bằng chữ; máy kiểm được file lệch.

Files nên có schema trước:

- `watch_levels.csv`
- `trade_journal.csv`
- `no_trade_log.csv`
- `mcp/context_snapshot_state.json`
- `mcp/recent_swings_state.json`
- `mcp/watch_levels_state.json`
- `mcp/decision_memos_log.json`
- `mcp/upcoming_events.json`
- `mcp/asset_registry.json`
- `docs/project_inventory.yml`

Deliverables:

- `schemas/json/*.schema.json` hoặc Pydantic models.
- `schemas/csv/*.schema.yml` hoặc Pandera schemas.
- `analysis/validate_project_contracts.py`.
- Dashboard block: `Contract status`.

Acceptance:

- Validator pass hoặc báo lỗi cụ thể trên file hiện tại.
- Validator không tự sửa file.
- Lỗi schema không làm `live_state_writer.py` chết.
- Có exit code rõ cho CI/manual run.

### Layer 4 — Event Ledger Append-Only

Mục tiêu: có “sổ sự kiện” máy đọc được, không chỉ state overwrite.

Deliverable:

```text
logs/project_events.jsonl
```

Event types nên có:

- `component_status_changed`
- `watch_level_added`
- `watch_level_fired`
- `decision_memo_created`
- `decision_memo_resolved`
- `trade_opened`
- `trade_closed`
- `no_trade_logged`
- `journal_entry_added`
- `rule_changed`
- `system_doc_changed`
- `health_alert_fired`
- `health_recovered`
- `cost_model_updated`

Event mẫu:

```json
{
  "event_id": "2026-07-15T08:00:00Z|decision_memo|XAUUSD|sha256",
  "timestamp_utc": "2026-07-15T08:00:00Z",
  "event_type": "decision_memo_created",
  "asset": "XAUUSD",
  "actor": "Cowork",
  "source_file": "mcp/decision_memos_log.json",
  "related_files": ["watch_levels.csv", "no_trade_log.csv"],
  "idempotency_key": "decision_memo|2026-07-15T08:00:00Z|XAUUSD"
}
```

Acceptance:

- Chạy lại builder không nhân đôi event.
- Event ledger không thay `decision_log.md`; nó là spine máy đọc được.
- Dashboard có thể hiển thị open loops từ event ledger.

### Layer 5 — Missing-Step Checks

Mục tiêu: phát hiện vòng hở trước khi người dùng phải nhớ.

Deliverable:

```text
analysis/check_missing_workflow_steps.py
```

Checks đề xuất:

- Có Decision Memo mới nhưng chưa append `decision_memos_log.json`.
- Có Decision Memo/no-trade nhưng `no_trade_log.csv` chưa có dòng.
- Có trade đóng nhưng `trade_journal.csv` thiếu `process_grade` hoặc `one_lesson`.
- Có memo pending quá ngưỡng mà không có `linked_to`, `superseded_by`, `void`, `win/loss`.
- Có system/rule decision trong docs nhưng `logs/decision_log.md` chưa có entry cùng ngày.
- Có file lifecycle `unknown_needs_decision` trong inventory.
- Có placeholder cost model đã quá hạn.
- Có watcher state recovered nhưng không có `health_recovered` event.

Acceptance:

- Output chia `critical`, `warning`, `info`.
- Không tự sửa.
- Có dashboard block: `Open loops`.

### Layer 6 — Pre-Flight Gate Cho Hành Động Thật

Mục tiêu: giảm `deviated_from_plan=yes` bằng cách kiểm trước, không chỉ ghi sau.

Không được tự đặt lệnh. Gate này chỉ là checklist/tool cảnh báo trước khi Mduc tự bấm.

Deliverable đề xuất:

```text
analysis/preflight_trade_check.py
```

Input có thể là một file tạm/manual JSON hoặc prompt fields:

```yaml
asset: XAUUSD
action: open_trade
direction: SHORT
entry_price: 4044
sl_price: 4056.25
tp_plan: 4024
conviction_tier: Muc1
stated_probability: 55
margin_mode: CROSS
leverage: 200
risk_dollars: 12
memo_timestamp_utc: 2026-07-15T02:17:00Z
```

Checks:

- Có memo hợp lệ gần nhất không?
- Hành động có khớp memo không?
- Xác suất/mức conviction có cho phép trade không?
- Risk có vượt rule không?
- Oversize/sub-threshold có yêu cầu xác nhận ngoại lệ không?
- Entry có đang “on-touch before confirm” nếu memo yêu cầu confirm không?
- Có tin lớn trong window cần flat không?
- Leverage/margin mode có được giải thích không?
- Nếu action là close/modify: có khớp precommit không? Nếu lệch, lý do là invalidation thật hay disposition?

Output:

- `PASS`
- `WARN_REQUIRES_ACK`
- `BLOCK_BY_RULE` nếu vi phạm rule hard đã chốt

Acceptance:

- Không kết luận hướng thị trường.
- Không đặt/sửa/đóng lệnh.
- Ghi được preflight result vào event ledger hoặc journal note.

### Layer 7 — Watcher Audit Trail

Mục tiêu: biết watcher đã cảnh báo hay chưa.

Thay đổi nhỏ trong `mcp/writer_health_watcher.py`:

- Khi `_show_alert()` được gọi vì outage: append log dòng `ALERT_FIRED`.
- Khi recovery: append `RECOVERY_FIRED`.
- Ghi component list, timestamp, reason.
- Không gửi network, giữ nguyên quyết định “không gì rời máy”.

File đề xuất:

```text
mcp/writer_health_watcher_events.log
```

Hoặc ghi vào event ledger qua builder.

Acceptance:

- Selftest cũng ghi `SELFTEST_FIRED`.
- Alert/recovery bình thường không chỉ nằm trong popup.
- State hiện tại vẫn chống spam như cũ.

### Layer 8 — CAL / Decision Memo Lifecycle

Mục tiêu: không để pending mơ hồ.

Mở rộng `resolution` trong `mcp/decision_memos_log.json`:

```json
"resolution": {
  "status": "pending|win|loss|void|superseded|linked",
  "resolved_utc": null,
  "linked_to": "2026-07-13T08:40:00Z",
  "trade_id": "BINGX-002",
  "count_in_cal": false,
  "note": "Memo 08:40Z is execution of this plan; avoid double-count."
}
```

Rules:

- `pending` phải có tuổi tối đa trước khi warning.
- Memo kế thừa memo khác phải có `linked_to` hoặc `superseded_by`.
- `count_in_cal=false` phải có lý do.
- CAL dashboard không tự đoán double-count.

Acceptance:

- Không có memo pending mơ hồ quá ngưỡng.
- Dashboard phân biệt pending thật vs linked/superseded.
- N nhỏ vẫn hiển thị “insufficient sample”.

### Layer 9 — Cost Gate Finalization

Mục tiêu: thay placeholder bằng percentile đo được.

Deliverables:

- `analysis/compute_bingx_spread_slippage.py`
- update constants hoặc generated config:
  - `mcp/cost_model_state.json`
  - hoặc `data/cost_model_bingx_gold.json`
  - `data/cost_model_btc.json`

Input:

- `data/bingx_gold_samples.csv`
- `data/btc_market_samples.csv`
- optional stress windows như CPI/PPI/FOMC nếu có đánh dấu.

Output:

- spread P50/P90/P95/P99.
- basis P50/P95.
- depth warning.
- recommended `spread_slippage_R` theo SL buckets.

Acceptance:

- Nếu mẫu chưa đủ hoặc thiếu stress window, giữ conservative và ghi rõ.
- Không tự nới gate nếu không đủ mẫu.
- Dashboard hiển thị cost model status: placeholder / measured / stale.

### Layer 10 — Knowledge Search / RAG Có Citation

Mục tiêu: hỏi lại project dễ hơn nhưng không để AI đoán.

Thứ tự triển khai:

1. BM25/lexical search trước.
2. Chunk theo `path#heading#chunk_index`.
3. Mọi câu trả lời bắt buộc có citation path + heading.
4. Chỉ thêm embeddings/SBERT nếu lexical recall không đủ.
5. GraphRAG chỉ dùng cho câu hỏi toàn cục, không dùng cho state sống.

Deliverables:

- `analysis/build_knowledge_index.py`
- `analysis/search_knowledge.py`
- `docs/project_search_usage.md`

Acceptance:

- Query “ai được ghi watch_levels_state.json” trả đúng `system_architecture.md`/heading.
- Query “BTC có kế thừa XAUUSD không” trả đúng `market_analysis_method_btc.md`.
- Không trả lời nếu không có nguồn.

### Layer 11 — NLP Linter

Mục tiêu: giúp memo/journal đủ thông tin, không quyết định thay người.

Deliverables:

- `analysis/lint_decision_memos.py`
- `analysis/lint_trade_journal.py`

Warnings:

- Thiếu What/When/Where/Why/How-to-apply.
- Thiếu source pointer.
- Thiếu precommit.
- Thiếu process_grade/one_lesson.
- HARK risk: giải thích sau outcome nhưng không trỏ thesis ban đầu.
- Dùng từ quá mạnh khi N nhỏ.
- Memo dùng `Confirmed/edge` khi chỉ là observation.

Acceptance:

- Chỉ warning, không tự sửa.
- Không sinh hướng lệnh.
- Human xác nhận tag cuối cùng.

## ML/NLP được phép và không được phép

### Được phép

- Search tài liệu có citation.
- Tóm tắt docs theo nguồn.
- Phát hiện thiếu field trong journal/memo.
- Gợi ý tag `bias_tags`, `outcome_reason`, `regime_tag` để người xác nhận.
- Calibration report cho xác suất đã ghi.
- Clustering lesson/review để tìm pattern học tập, chỉ ghi là giả thuyết.
- Detect duplicate hoặc conflict giữa docs/rules.

### Không được phép nếu chưa có protocol riêng

- Dự báo hướng giá.
- Chấm setup tốt/xấu như một model tín hiệu.
- Tự nâng pattern journal thành rule giao dịch.
- Train model từ forward-log N nhỏ rồi dùng live.
- Dùng embedding similarity để nói “cơ chế này giống cơ chế kia nên áp dụng được”.
- Backtest nhiều biến thể rồi chọn kết quả đẹp mà không kiểm soát overfitting.

## Framework chọn theo bản chất vấn đề

| Nhu cầu | Chọn trước | Khi nào đổi |
|---|---|---|
| Operating state | Markdown/YAML trong folder | Nếu nhiều consumer, thêm JSON mirror generated |
| Inventory/lifecycle | `docs/project_inventory.yml` | Nếu rất lớn, sinh HTML map từ YAML |
| Validate JSON | JSON Schema hoặc Pydantic | Nếu version phức tạp, thêm schema registry |
| Validate CSV | Pandera hoặc Frictionless | Nếu cần report đẹp, thêm Great Expectations |
| Event history | JSONL append-only | Nếu query nặng, build SQLite/DuckDB read model |
| Job local | Task Scheduler + local health watcher | Nếu dependency nhiều, cân nhắc Prefect/Dagster |
| Dashboard | HTML static generated | Nếu tương tác nhiều, mới cân nhắc app |
| Search docs | BM25 first | Nếu recall kém, thêm embeddings/hybrid |
| RAG | Citation-first local RAG | GraphRAG chỉ cho câu hỏi toàn cục |
| ML | Calibration/QC only | Signal model chỉ khi có protocol chống leakage/overfit riêng |

## Roadmap triển khai đề xuất

### Sprint -1 — Chốt North Star + user jobs

Deliverables:

- Thêm mục tiêu dài hạn vào `operating_state` hoặc `docs/system/system_north_star.md`.
- Ghi rõ primary/secondary/tertiary/future users.
- Ghi rõ các mode: research, live decision, execution, review, maintenance.
- Chọn 3-5 metric vận hành không phụ thuộc PnL: full-loop rate, preflight coverage, open-loop age, stale-entrypoint count, plan-deviation rate.

Acceptance:

- Người mới đọc 1 file hiểu system tồn tại để làm gì.
- Dashboard/roadmap không tối ưu feature rời rạc mà trace về user job.
- Mọi giải pháp sau đó phải nói rõ phục vụ mode nào và user nào.

### Sprint 0 — Dọn source-of-truth ngay

Deliverables:

- Sửa `AGENTS.md` path sau reorg.
- Sửa dòng rách trong `CLAUDE.md`.
- Tạo `docs/system/operating_state.md` hoặc root `OPERATING_STATE.md`.
- Quyết định trạng thái BTC context/swings: live, paused, hay archive.
- Cập nhật `system_architecture.md` dòng stale về A/B-BTC.

Acceptance:

- Toàn bộ path trong `AGENTS.md`/`CLAUDE.md` tồn tại.
- File operating state có timestamp UTC và owner.
- Không còn source-of-truth mâu thuẫn cho BTC A/B.

### Sprint 1 — Inventory + contracts

Deliverables:

- `docs/project_inventory.yml`
- `schemas/json/*.schema.json` hoặc Pydantic models
- `schemas/csv/*.schema.yml` hoặc Pandera models
- `analysis/validate_project_contracts.py`

Acceptance:

- Validator chạy pass hoặc báo lỗi cụ thể.
- Lifecycle `unknown_needs_decision` được liệt kê.
- Dashboard/report có contract status.

### Sprint 2 — Event spine + open loops

Deliverables:

- `logs/project_events.jsonl`
- `analysis/build_project_events.py`
- `analysis/check_missing_workflow_steps.py`

Acceptance:

- Chạy lại không nhân đôi event.
- Memo pending/linked/superseded rõ.
- Trade closed mà thiếu journal/process-grade bị báo.
- System change mà thiếu decision_log bị báo.

### Sprint 3 — Pre-flight discipline + watcher audit

Deliverables:

- `analysis/preflight_trade_check.py`
- `mcp/writer_health_watcher_events.log` hoặc event builder tương ứng
- dashboard block `Open loops / Preflight / Health audit`

Acceptance:

- Preflight không đặt lệnh, chỉ cảnh báo.
- Alert fired/recovered có log bền.
- Deviation nếu vẫn xảy ra phải có ack reason trước hoặc journal flag sau.

### Sprint 4 — Cost model + CAL cleanup

Deliverables:

- `analysis/compute_bingx_spread_slippage.py`
- generated cost model JSON cho GOLD/BTC
- update `decision_memos_log.json` lifecycle fields
- `analysis/calibration_report.py`

Acceptance:

- Placeholder cost gate được thay hoặc giữ có lý do “insufficient sample”.
- CAL không còn pending mơ hồ.
- N nhỏ hiển thị insufficient sample, không kết luận quá mức.

### Sprint 5 — Search/NLP support

Deliverables:

- `analysis/build_knowledge_index.py`
- `analysis/search_knowledge.py`
- `analysis/lint_decision_memos.py`
- `analysis/lint_trade_journal.py`

Acceptance:

- Search trả citation.
- Linter chỉ warning.
- Không sinh hướng lệnh.

## Acceptance tổng thể

Một hệ thống được coi là đã xử lý đúng vấn đề thật khi nó không chỉ “đúng kỹ thuật”, mà còn giúp người dùng làm đúng việc ở đúng mode.

Checklist tối thiểu:

1. Người dùng hiểu mục tiêu dài hạn của system trong 5 phút đầu.
2. Một người/agent mới mở folder biết file nào là trạng thái vận hành hiện tại.
3. Không có entrypoint stale path.
4. Mọi file active có lifecycle rõ.
5. Watcher alert/recovery có audit trail.
6. Memo/trade/no-trade/journal/CAL không còn vòng treo mơ hồ.
7. Trade thật trước khi hành động có pre-flight check hoặc explicit override.
8. Cost gate không còn placeholder vô thời hạn.
9. Dashboard hiển thị open loops hành động được, không chỉ số đẹp.
10. ML/NLP chỉ hỗ trợ search/lint/calibration, không quyết định hướng.

## Anti-pattern cần tránh

- Nhảy sang ML dự báo giá để né vấn đề governance.
- Thêm database khi schema và event ledger chưa có.
- Dùng GraphRAG làm đẹp bản đồ trong khi entrypoint còn stale.
- Để `operating_state` chỉ nằm ngoài folder mà không có mirror/pointer kiểm chứng được.
- Ghi journal rất kỹ nhưng không có pre-flight trước hành động.
- Có watcher nhưng không log watcher đã cảnh báo.
- Giữ placeholder cost model quá lâu vì “conservative”.
- Đồng bộ docs bằng trí nhớ thay vì inventory/checker.

## Nguồn ngoài đã dùng trong phần giải pháp

| # | Nguồn | Ý chính dùng cho project |
|---|---|---|
| 1 | [Google SRE - Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/) | Alert phải bám triệu chứng và hành động được. |
| 2 | [Google SRE - Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) | SLI/SLO nên bám thứ người dùng thật cần. |
| 3 | [Google SRE - Postmortem Culture](https://sre.google/sre-book/postmortem-culture/) | Học từ lỗi và sửa hệ thống, không đổ lỗi cá nhân. |
| 4 | [OpenTelemetry Observability Primer](https://opentelemetry.io/docs/concepts/observability-primer/) | Observability = hiểu trạng thái bên trong qua output. |
| 5 | [OpenTelemetry Signals](https://opentelemetry.io/docs/concepts/signals/) | Tách metrics/logs/traces; project cần event/log rõ hơn state overwrite. |
| 6 | [Azure Background Jobs](https://learn.microsoft.com/en-us/azure/architecture/best-practices/background-jobs) | Job nền cần timeout, retry, logging, monitoring. |
| 7 | [Azure Retry Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry) | Retry phải phân biệt lỗi tạm thời và lỗi thật. |
| 8 | [Azure Circuit Breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) | Dependency lỗi liên tục thì cần giới hạn lan lỗi. |
| 9 | [AWS Builders Library - Idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | Ghi/retry cần idempotency key. |
| 10 | [Martin Fowler - Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html) | Event append-only giúp tái tạo lịch sử. |
| 11 | [Martin Fowler - Idempotent Receiver](https://martinfowler.com/articles/patterns-of-distributed-systems/idempotent-receiver.html) | Bên nhận cần xử lý message trùng an toàn. |
| 12 | [Temporal Workflows](https://docs.temporal.io/workflows) | Durable workflow dựa trên event history/replay. |
| 13 | [Airflow DAGs](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html) | DAG hợp khi job dependency phức tạp. |
| 14 | [Prefect Workflows](https://docs.prefect.io/v3/develop/write-flows) | Flow/task có retry/timeout/artifact khi Task Scheduler quá tải. |
| 15 | [Dagster Data Contracts](https://docs.dagster.io/guides/test/data-contracts) | Data contract nên là first-class. |
| 16 | [JSON Schema](https://json-schema.org/overview/what-is-jsonschema) | JSON state/memo cần schema máy kiểm được. |
| 17 | [Frictionless Data Package](https://specs.frictionlessdata.io/data-package/) | CSV/tabular data nên có schema chuẩn. |
| 18 | [Great Expectations](https://docs.greatexpectations.io/docs/home/) | Expectation suite cho chất lượng dữ liệu. |
| 19 | [Pandera](https://pandera.readthedocs.io/en/stable/) | DataFrame schema hợp với CSV/pandas. |
| 20 | [Pydantic Models](https://docs.pydantic.dev/latest/concepts/models/) | Runtime validation cho JSON/config. |
| 21 | [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) | Provenance: entity/activity/agent. |
| 22 | [FAIR Principles](https://www.nature.com/articles/sdata201618) | Dữ liệu cần findable/accessibile/interoperable/reusable. |
| 23 | [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) | Dataset cần mô tả nguồn, coverage, caveat. |
| 24 | [Model Cards](https://arxiv.org/abs/1810.03993) | Model ML/NLP cần mục đích, metric, giới hạn. |
| 25 | [scikit-learn Common Pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) | Chống leakage/inconsistent preprocessing. |
| 26 | [scikit-learn TimeSeriesSplit](https://scikit-learn.org/stable/modules/cross_validation.html#time-series-split) | Time series phải split theo thời gian. |
| 27 | [scikit-learn Probability Calibration](https://scikit-learn.org/stable/modules/calibration.html) | Calibration curve/Brier thinking cho xác suất. |
| 28 | [Google Rules of ML](https://developers.google.com/machine-learning/guides/rules-of-ml) | Trước ML phức tạp cần baseline/pipeline/monitoring. |
| 29 | [Hidden Technical Debt in ML Systems](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) | ML tạo nợ kỹ thuật nếu thiếu boundary/monitoring. |
| 30 | [Probability of Backtest Overfitting](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253) | Backtest tài chính rất dễ overfit. |
| 31 | [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | AI cần scope, risk management, evaluation. |
| 32 | [Microsoft HAX Toolkit](https://www.microsoft.com/en-us/haxtoolkit/) | Human-AI interaction cần rõ AI không chắc chỗ nào. |
| 33 | [CRISP-ML(Q)](https://arxiv.org/abs/2003.05155) | ML process phải có quality assurance xuyên suốt. |
| 34 | [Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401) | RAG đúng vai: trả lời có nguồn. |
| 35 | [Sentence-BERT](https://arxiv.org/abs/1908.10084) | Embeddings hỗ trợ semantic search. |
| 36 | [BEIR](https://arxiv.org/abs/2104.08663) | BM25 là baseline mạnh, dense retrieval không tự động hơn. |
| 37 | [GraphRAG paper](https://arxiv.org/abs/2404.16130) | GraphRAG hợp câu hỏi toàn cục trên corpus. |
| 38 | [Microsoft GraphRAG docs](https://microsoft.github.io/graphrag/) | Triển khai graph retrieval cần kiểm soát entity/summary. |
| 39 | [LlamaIndex docs](https://docs.llamaindex.ai/en/stable/) | Framework index/retrieval cho tài liệu riêng. |
| 40 | [Haystack docs](https://docs.haystack.deepset.ai/docs/intro) | RAG pipeline theo component. |
| 41 | [SQLite appropriate uses](https://www.sqlite.org/whentouse.html) | SQLite hợp local file-backed system, chưa cần DB server. |
| 42 | [Architectural Decision Records](https://adr.github.io/) | ADR giúp ghi rationale/tradeoff cho quyết định kiến trúc. |

## Kết luận cuối

Tối ưu đúng cho project là **hệ thống hóa vận hành quanh mục tiêu dài hạn của người dùng**, không phải AI hóa phân tích.

Thứ tự đúng:

1. Sửa source-of-truth drift.
2. Gắn lifecycle/owner/schema cho file active.
3. Thêm event ledger và missing-step checker.
4. Thêm pre-flight discipline cho hành động thật.
5. Thêm watcher audit trail.
6. Làm sạch CAL/cost model.
7. Sau đó mới thêm search/NLP/RAG.

Nếu làm theo thứ tự này, project sẽ ít quên việc hơn, ít lệch file hơn, dễ onboard hơn, và quan trọng nhất: giảm khả năng “biết đúng trên giấy nhưng làm lệch khi vào vận hành thật”.