# Review đề xuất tái thiết system theo 7 zone

**Ngày review:** 2026-07-15  
**Mục đích:** tài liệu phản biện kiến trúc để gửi Claude trước khi bắt đầu build lại system.  
**Phạm vi:** system design, workflow, state, governance, safety, UX vận hành và khả năng học của hệ thống. Tài liệu không phân tích thị trường, không đưa hướng lệnh và không thay đổi boundary vai trò hiện tại.

---

## 1. Kết luận điều hành

Đề xuất 7 zone đi đúng hướng ở tầng bản chất, đặc biệt ở hai điểm:

1. System là vòng lặp `THÔNG TIN -> QUYẾT ĐỊNH -> KẾT QUẢ -> HỌC` dưới bất định, bằng tiền thật, với người và AI cùng tham gia.
2. Mục tiêu bất biến là giữ **decision integrity**, theo thứ tự `survive -> learn -> validate edge -> scale hoặc stop`.

Tuy nhiên, chưa nên dùng nguyên đề xuất hiện tại làm blueprint triển khai. Bốn phần còn thiếu có thể làm kiến trúc tiếp tục trôi dù đã tạo đủ Z1-Z7:

1. Domain object model.
2. State machine và invariants.
3. Permission/override matrix.
4. Event/trigger contract.

Nhận định chính xác hơn về Z6 là:

> Project không hoàn toàn thiếu state hoặc orchestration. Project thiếu một **Workflow Control Plane canonical, versioned và contract-enforced** để quản lý identity, lifecycle, event routing và open loops của các object quyết định.

Vì vậy, nên giữ 7 zone làm bản đồ dễ hiểu cho con người, nhưng đổi cách gọi từ **7 zone atomic** thành **7 bounded capabilities**. Các thành phần atomic thực sự nằm bên trong từng capability.

---

## 2. Những điểm đúng nên giữ

- Mô hình gốc `Thông tin -> Quyết định -> Hành động/Đứng ngoài -> Kết quả -> Học`.
- `Decision integrity` là mục đích dài hạn đúng hơn việc xây một bộ tool dự báo.
- Reality/evidence phải được nạp trước diễn giải.
- Z2 sở hữu nội dung nhận định; Z6 chỉ lưu, phục vụ và điều phối.
- Pre-flight phải xảy ra trước hành động; journal hậu kiểm không thể thay thế guard trước hành động.
- Human và AI phải đọc được cùng một trạng thái vận hành canonical.
- No-action/no-trade phải là một quyết định first-class, không phải khoảng trống dữ liệu.
- Z7 phải bảo vệ toàn bộ hệ thống về policy, health, audit và recovery.

---

## 3. Những điểm cần sửa trong mô hình hiện tại

| Vấn đề | Vì sao chưa đúng | Điều chỉnh đề nghị |
|---|---|---|
| Gọi 7 zone là `atomic` | Z1 gộp dữ liệu, nguồn macro và constraint; Z5 gộp record, evaluation và learning; Z7 gộp governance, observability và recovery | Gọi là `bounded capabilities`; định nghĩa các component atomic bên trong |
| Kết luận `Z6 thiếu hẳn` | Project đã có state JSON, watcher, Task Scheduler, dashboard, memo và watch level | Nói rõ phần thiếu là control plane canonical và machine-readable |
| Dùng Anchor làm hub trung tâm | Anchor dễ thành god object, chứa cả nội dung, workflow và trạng thái vận hành | Hub kỹ thuật phải là `case_id + event ledger + state machine`; anchor chỉ là một domain object có version |
| Z5 cập nhật anchor sau kết quả | Sửa anchor cũ sau khi biết outcome tạo hindsight contamination | Đóng `anchor vN`, append outcome/lesson, sau đó tạo `anchor vN+1` |
| Z1 gọi mọi thứ là `reality` | Feed có thể stale/sai; tin ngoài là source claim; driver thường là diễn giải | Đổi Z1 thành `Evidence & Constraints`; bắt buộc provenance, freshness và epistemic label |
| Hard-code `driver -> structure -> tape` vào Z2 | Đây là framework phân tích hiện tại, không phải invariant của kiến trúc | Lưu `method_id` và `method_version`; cho phép phương pháp tiến hóa mà không đổi control plane |
| Z6 và Z7 cùng sở hữu missing-step | Ownership bị chồng lấn | Z6 phát hiện transition/open-loop thiếu; Z7 kiểm tra vi phạm policy và phát cảnh báo |
| `Trigger chạy zone` | Zone là ranh giới năng lực, không phải runtime step | Trigger gọi command hoặc state transition cụ thể |
| `survive -> learn -> edge` | Edge không được đảm bảo; học có thể dẫn tới kết luận dừng | Dùng `survive -> learn -> validate/reject edge -> scale hoặc stop` |

---

## 4. Chẩn đoán nhân quả cần thận trọng hơn

`Z6 còn thiếu` là một candidate causal explanation mạnh, nhưng chưa đủ bằng chứng để coi là nguyên nhân duy nhất.

Counterfactual cần xét:

- Nếu có Z6 nhưng pre-flight chỉ là checklist dễ bỏ qua, execution deviation vẫn có thể tiếp diễn.
- Nếu có Z6 nhưng feed vẫn có poll-gap, alert vẫn có thể bỏ sót event.
- Nếu có Z6 nhưng anchor được sửa in-place, hindsight contamination vẫn xảy ra.
- Nếu có Z6 nhưng role/permission không rõ, AI hoặc script vẫn có thể vượt boundary.
- Nếu có Z6 nhưng không có version control/rollback, reconstruction vẫn có thể tạo source-of-truth drift mới.

Kết luận: Z6 là điểm leverage cao, nhưng phải được xây cùng state machine, authority, event semantics và validation. Không nên xem Z6 như một object duy nhất có thể tự chữa mọi failure mode.

---

## 5. Domain object model tối thiểu

Trước khi quyết định folder hoặc file, cần chốt các object sau:

| Object | Vai trò | Tính chất |
|---|---|---|
| `EvidenceItem` | Một quan sát/source claim cụ thể | Có nguồn, thời điểm, freshness, epistemic label |
| `ConstraintSet` | Ràng buộc vốn, chi phí, quyền, hạ tầng và safety | Có version và phạm vi áp dụng |
| `Case` | Container cho một tình huống cần theo dõi/ra quyết định | Có asset, horizon, owner và lifecycle |
| `AnchorVersion` | Mô hình/thesis tại một thời điểm | Immutable sau khi freeze; versioned |
| `DecisionSnapshot` | Bản đóng băng của context dùng để ra quyết định | Tham chiếu đúng evidence, constraint và anchor version |
| `Setup` | Kế hoạch hành động cụ thể | Có trigger, risk, invalidation, expiry và status |
| `ActionEvent` | Hành động đã xảy ra | Append-only; gồm actor, time, reason và snapshot reference |
| `NoActionEvent` | Quyết định đứng ngoài | First-class event, không phải thiếu action |
| `OutcomeEvent` | Kết quả quan sát được | Tách khỏi diễn giải/lesson |
| `Review` | Đánh giá process sau outcome | Có process grade và deviation |
| `LessonProposal` | Bài học được đề xuất | Chưa trở thành rule cho tới khi được duyệt |
| `HealthEvent` | Stale, outage, recovery hoặc schema failure | Append-only và audit được |

### ID và liên kết tối thiểu

Mỗi object quan trọng cần có:

```text
object_id
case_id
asset
horizon
schema_version
created_at_utc
created_by
status
source_refs
supersedes
correlation_id
```

---

## 6. State machine đề nghị

Lifecycle chung cho một case quyết định:

```text
DRAFT
  -> REVIEWED
  -> FROZEN
  -> ACTIONED | NO_ACTION | EXPIRED | SUPERSEDED
  -> RESOLVED
  -> LEARNED
  -> CLOSED
```

### Invariants bắt buộc

1. `FROZEN` object không được sửa nội dung; thay đổi phải tạo version mới.
2. `ACTIONED` phải tham chiếu một `DecisionSnapshot` đã freeze.
3. `NO_ACTION` phải có reason và context tương tự action thật.
4. `RESOLVED` phải có outcome hoặc lý do `void/expired` rõ ràng.
5. `LEARNED` phải tham chiếu review và lesson đã được duyệt.
6. `SUPERSEDED` phải trỏ tới object thay thế.
7. Mọi override phải có actor, timestamp và reason.
8. Không được xóa event quan trọng để làm sạch current state.

`Current operating state` phải là materialized view được dựng từ event/object history. Nó không nên là nơi duy nhất giữ sự thật.

---

## 7. Ranh giới Anchor cần định nghĩa lại

### Ownership đề nghị

- Z2 tạo `AnchorDraft` và sở hữu ý nghĩa/nội dung.
- Z3 review rồi đóng băng context thành `DecisionSnapshot`.
- Z4 chỉ tham chiếu `snapshot_id`; không được sửa anchor hoặc setup.
- Z5 append outcome/review và tạo `LessonProposal`.
- Z2 dùng lesson đã duyệt để tạo `AnchorVersion` tiếp theo.
- Z6 quản lý ID, persistence, version, lifecycle, routing và current view; không tự tạo nội dung phân tích.

### Field tối thiểu của Anchor

```text
anchor_id
case_id
version
asset
horizon
method_id
method_version
created_at_utc
valid_from_utc
valid_until_utc
owner
status
evidence_refs
constraint_set_id
epistemic_summary
invalidation
open_loops
supersedes
```

Không nên có một anchor toàn hệ thống. Anchor phải namespace theo `asset + horizon + case_id`, vì có thể tồn tại nhiều case hoặc giả thuyết đồng thời.

---

## 8. Định nghĩa lại 7 zone

### Z1 - Evidence & Constraints

Sở hữu evidence thô, source claims, data quality, freshness và constraint. Không chứa kết luận nhân quả chưa được diễn giải.

### Z2 - Sensemaking

Biến evidence thành model/anchor draft theo một `method_version` cụ thể. Mọi claim phải giữ nhãn `Observed / Supported / Inferred / Assumed / Unknown`.

### Z3 - Commitment & Guard

Biến anchor thành setup và `DecisionSnapshot` đã freeze. Chạy pre-flight, kiểm tra constraint, risk và các open evidence gap trước hành động.

### Z4 - Action & Position

Ghi nhận action/no-action và việc quản lý position dựa trên snapshot đã freeze. Không được sửa lịch sử quyết định để hợp thức hóa outcome.

### Z5 - Outcome & Learning

Tách ba lớp: factual outcome, process review và lesson proposal. Chỉ lesson được duyệt mới được đưa vào knowledge/rule hoặc anchor version mới.

### Z6 - Workflow Control Plane

Quản lý identity, version, lifecycle, state transition, event routing, open loops, current views, idempotency và recovery. Không làm market reasoning.

### Z7 - Assurance & Recovery

Quản lý policy, role boundary, permission, schema validation, audit, health SLO, backup, rollback và disaster recovery.

---

## 9. Event/trigger contract bắt buộc

`CASE -> TRIGGER` chưa đủ. Mỗi trigger/event cần tối thiểu:

```text
event_id
event_type
case_id
source
actor
occurred_at_utc
observed_at_utc
freshness
payload_schema_version
idempotency_key
priority
expires_at_utc
dedup_key
acknowledged_by
retry_count
resulting_transition
correlation_id
```

Hệ thống phải định nghĩa cách xử lý:

- Event đến trùng.
- Event đến muộn hoặc stale.
- Hai trigger mâu thuẫn.
- Trigger xuất hiện trong lúc case đã expired/superseded.
- Script crash sau khi ghi một phần.
- Retry sau restart.
- Poll-gap khiến event không được quan sát trực tiếp.
- Trigger cần human acknowledgement nhưng không được phản hồi.

Trigger nên tạo command rõ như:

```text
request_anchor_review
request_preflight
expire_setup
record_action
request_journal
resolve_case
request_lesson_review
raise_health_alert
```

Không dùng khái niệm mơ hồ kiểu “chạy Z2” hoặc “bắn Z5”.

---

## 10. Permission và safety boundary

### Authority matrix đề nghị

| Actor | Được làm | Không được làm |
|---|---|---|
| Mduc | Approve, override, execute, resolve authority conflicts | Không được có override vô danh/không reason nếu muốn giữ audit integrity |
| Cowork | Phân tích, tạo anchor/setup/memo, đề xuất update | Không tự thực thi lệnh hoặc thay đổi code vận hành ngoài boundary đã duyệt |
| Codex | Đọc dữ liệu cơ học, sửa/test system code, validate contract | Không tự phân tích hướng thị trường hoặc tạo đề xuất lệnh |
| Background script | Ghi đúng state/event thuộc ownership được cấp | Không tự mở rộng quyền, không sửa object của writer khác |

### Pre-flight không thể được hiểu như một hard guard duy nhất

Nếu Mduc có thể thao tác trực tiếp ngoài system, Z3 không thể vật lý ngăn hành động. Phải tách:

- **Manual execution:** soft guard + deliberate friction + explicit override + deviation capture.
- **Script execution:** hard gate; không có valid snapshot/pre-flight thì không được gửi action.

Project hiện có script active gọi `order_send`, nên execution capability phải được cô lập rõ, có manifest/permission và arming protocol. Không nên để script real-order nằm lẫn với analysis script thông thường mà chỉ dựa vào tên file để phân biệt.

---

## 11. UX cho người dùng low-tech

Không nên biến 7 zone thành 7 menu người dùng phải hiểu. Đây là kiến trúc nội bộ. Giao diện nên chỉ có các mode theo job:

| Mode | Câu hỏi người dùng cần trả lời |
|---|---|
| Current | Bây giờ system đang ở trạng thái nào? Có gì stale hoặc cần chú ý? |
| Decide | Có case/setup nào cần quyết định? Thiếu điều kiện gì? |
| Act | Kế hoạch đã freeze là gì? Pre-flight pass hay đang override? |
| Review | Còn action/no-action nào chưa journal, resolve hoặc learn? |
| Maintain | Feed, watcher, schema, backup và component có khỏe không? |

Default screen chỉ cần ưu tiên:

1. Current state có timestamp/freshness.
2. Actionable open loops.
3. Next required action và owner.
4. Warning/override đang mở.
5. Link tới evidence chi tiết khi cần.

---

## 12. Metrics và validation còn thiếu

Không thể kết luận reconstruction thành công chỉ vì đã tạo đủ file hoặc zone.

### North Star

```text
Tỷ lệ quyết định thật hoàn thành đủ vòng:
case/anchor -> frozen snapshot -> pre-flight -> action/no-action
-> outcome -> review -> lesson -> operating-state update.
```

### Guardrail metrics

- Tỷ lệ action có pre-flight trước timestamp hành động.
- Tỷ lệ explicit override và lý do override.
- Tỷ lệ deviation khỏi frozen plan.
- Số case/memo pending quá hạn.
- Thời gian để người dùng mới xác định current state và next action.
- Số stale-state incident.
- Alert detection time và recovery time.
- Tỷ lệ alert false-positive/false-negative quan sát được.
- Số object không có owner/lifecycle/schema version.
- Tỷ lệ event bị duplicate hoặc không liên kết được vào case.
- Khả năng restore từ backup và rebuild current view từ event history.

### Giả định cần kiểm chứng

1. Một canonical operating state thật sự giảm thread drift.
2. Pre-flight không trở thành checklist bị click bỏ qua.
3. Event routing giảm open loop mà không tạo alert fatigue.
4. Versioned anchor đủ dễ dùng trong tình huống thời gian gấp.
5. Người dùng hiểu current state trong vài phút mà không cần đọc toàn bộ docs.

---

## 13. Baseline hiện tại cần cập nhật trước khi build

Một số kết luận trong tài liệu chẩn đoán trước đã được sửa trong lúc reconstruction:

- `AGENTS.md` đã dùng `CLAUDE.md` làm bản đồ canonical.
- Dòng gãy trong `CLAUDE.md` đã được sửa.
- Trạng thái A/B-BTC trong architecture đã được cập nhật.
- BTC context/swing state đã được ghi rõ là on-demand trong `mcp/asset_registry.json`.
- `writer_health_watcher.py` đã có `writer_health_alerts.log` và ghi alert/recovery.

Các vấn đề còn hiện hữu:

- Operating state vẫn nằm trong Cowork project-memory, không phải canonical artifact mọi agent trong folder đều đọc được.
- Memo `2026-07-13T03:33Z` vẫn pending và chưa có `linked_to/superseded_by/resolved_by`.
- Cost gate vẫn dùng `SPREAD_SLIPPAGE_R = 0.05` placeholder.
- Pre-flight mới tồn tại trong tài liệu, chưa có implementation.
- Event spine và state machine chưa tồn tại.
- Project folder hiện không phải Git repository, nên thiếu version history và rollback cho code/config/docs trong quá trình reconstruction.
- Poll-gap của watcher vẫn là known limitation.
- Real-order scripts vẫn tồn tại trong active `analysis/`, cần safety classification rõ.

Claude cần re-baseline từng finding thành `OPEN / FIXED / PARTIAL / ACCEPTED RISK / STALE` trước khi dùng diagnosis cũ để quyết định build.

---

## 14. Thứ tự triển khai đề nghị

### Phase 0 - Re-baseline

- Kiểm kê trạng thái hiện tại.
- Đánh dấu finding cũ theo lifecycle.
- Chốt North Star, user jobs và non-goals.
- Thiết lập local version control/rollback phù hợp, chưa cần remote.

### Phase 1 - Contract trước code

- Chốt object model.
- Chốt state machine và invariants.
- Chốt permission matrix.
- Chốt event/trigger contract.
- Chốt naming/namespace cho multi-asset và multi-horizon.

### Phase 2 - Canonical state

- Tạo machine-readable canonical state trong project folder.
- Tạo human-readable operating view từ cùng nguồn.
- Cowork project-memory chỉ là cache/view, không phải source of truth duy nhất.

### Phase 3 - Event spine

- Tạo append-only event ledger.
- Có idempotency và replay.
- Rebuild được current state từ events.
- Missing-step/open-loop checker chạy từ state machine.

### Phase 4 - Guard và safety

- Pre-flight cho action/no-action.
- Explicit override event.
- Isolate real-order capability.
- Watcher health/audit đưa về chung event model khi phù hợp.

### Phase 5 - Close learning loop

- Giải quyết memo pending.
- Tách outcome/review/lesson.
- Version anchor và rule update.
- Hoàn thiện cost model từ dữ liệu thật.

### Phase 6 - UX và support tooling

- Dashboard theo mode/job, không theo folder hoặc zone.
- Open loops và next action là trung tâm.
- Search/NLP chỉ hỗ trợ retrieval, lint, provenance và calibration.

---

## 15. Ship gate trước khi bắt đầu reconstruction lớn

Không bắt đầu rewrite lớn nếu chưa trả lời được tất cả câu sau:

- Object nào là source of truth cho từng loại thông tin?
- Ai có quyền tạo, freeze, override, resolve và supersede?
- Anchor cũ có immutable không?
- Action có tham chiếu đúng snapshot không?
- No-action có được ghi như first-class event không?
- Trigger có idempotency, expiry và dedup không?
- Current state có rebuild được sau crash/corruption không?
- Manual action và scripted action có guard khác nhau không?
- Real-order capability có được nhận diện bằng policy thay vì tên folder không?
- Có rollback nếu reconstruction làm hỏng workflow đang sống không?
- Metric nào chứng minh system giảm drift/deviation/open loops?
- Kết quả thất bại sẽ buộc quay lại giả định nào?

Nếu chưa trả lời được, verdict là:

```text
REFINE ARCHITECTURE BEFORE BUILD
```

Nếu đã chốt object model, state machine, authority và event contract, có thể triển khai Z6 theo từng lát nhỏ, giữ tương thích với workflow đang chạy và kiểm chứng sau mỗi phase.

---

## 16. Chỉ thị ngắn có thể dùng làm đầu bài cho Claude

> Giữ 7 zone như bản đồ bounded capabilities, không coi chúng là runtime steps và không coi Anchor là god object. Trước khi build, hãy re-baseline project hiện tại rồi định nghĩa domain object model, immutable/versioned Anchor, explicit state machine, permission/override matrix và event/trigger contract. Hub kỹ thuật phải là case identity + append-only event spine + state reducer; current operating state chỉ là materialized view. Z2 sở hữu ý nghĩa Anchor, Z3 freeze DecisionSnapshot, Z4 chỉ ghi action/no-action tham chiếu snapshot, Z5 append outcome/review/lesson và tạo đề xuất version mới, Z6 quản lý lifecycle/routing/idempotency, Z7 quản policy/health/audit/backup/rollback. Tách manual soft guard khỏi scripted hard gate, isolate mọi real-order capability, và định nghĩa metric/rollback trước khi reconstruction lớn.
