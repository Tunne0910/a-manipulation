# Review Phase 1 · Mảnh 1/5 — Object Model

**Ngày review:** 2026-07-16  
**Đối tượng:** proposal Object Model gồm `Case / Snapshot / Anchor / Action / Outcome`.  
**Phạm vi:** system design, object ownership, immutability, cardinality, replay/audit và execution safety. Tài liệu không phân tích thị trường hoặc đưa hướng lệnh.

---

## 1. Verdict

```text
REFINE OBJECT MODEL BEFORE PHASE 1.2
```

Chưa nên duyệt nguyên trạng để chuyển sang state machine. Hướng tổng thể tốt, đặc biệt P-A và P-B, nhưng model hiện tại còn các lỗi semantic/cardinality sẽ buộc phá state machine về sau nếu khóa ngay bây giờ.

### Phần có thể duyệt

- **P-A:** Snapshot và mỗi AnchorVersion là write-once; event chỉ trỏ tới object bằng ID.
- **P-B:** Case chỉ giữ identity; current state là projection được reduce từ event, không phải god object.
- Event-sourcing chọn lọc, hybrid với file thường.
- Method tách khỏi control plane và có version.
- No-action phải được ghi first-class và audit được.
- Snapshot được tạo tại semantic checkpoint, không chụp liên tục.

### Phần phải chỉnh trước mảnh 2

1. Định nghĩa rõ Case boundary.
2. Tách `Anchor` khỏi `Setup/DecisionPlan`.
3. Tách `Decision`, `ActionCommand` và `ExecutionReport`.
4. Sửa cardinality `Outcome ↔ Action`.
5. Không dùng `Outcome → Anchor vN+1` để thay Review/Lesson.
6. Khóa namespace instrument/source/venue/account/risk-scope.

---

## 2. Blocker 1 — Action đang gộp ba khái niệm khác nhau

Proposal hiện dùng `Action` để biểu diễn đồng thời:

- Ý định/quyết định muốn ENTER, EXIT hoặc MODIFY.
- Kết quả pre-flight PASS/BLOCK.
- Hành động thực tế với broker.
- Quyết định NO_ACTION.

Điều này cho phép illegal state:

```text
Action(
  type = ENTER,
  guard_verdict = BLOCK,
  order_ref = null
)
```

Không thể biết object đó là một ý định bị chặn, một quyết định đứng ngoài hay một hành động đã thực hiện.

### Sửa đề nghị

```text
Decision
  disposition = EXECUTE | NO_ACTION | BLOCKED | DEFER

ActionCommand
  chỉ sinh khi Decision.disposition = EXECUTE

ExecutionReport
  broker accepted/rejected/filled/partially-filled/cancelled
```

`NO_ACTION` cần first-class, nhưng về semantic nó là **Decision**, không phải external Action.

### Invariant

- `Decision=NO_ACTION/BLOCKED/DEFER` không được có `ActionCommand`.
- `Decision=EXECUTE` có tối đa một initial `ActionCommand` cho cùng intent/idempotency scope.
- Action thực tế luôn trỏ về Decision đã freeze.

---

## 3. Blocker 2 — Idempotency chưa được bảo đảm

Mệnh đề “Action có `idempotency_key` nên replay không double-order” chưa đúng về mặt cơ chế.

Failure case:

```text
1. Process gửi order.
2. Broker nhận order.
3. Process chết trước khi ghi Action/order_ref.
4. Process retry.
5. Broker nhận order lần hai.
```

Chỉ đặt key trong Action record không ngăn được trường hợp trên.

### Cơ chế tối thiểu

1. Persist `ActionRequested(command_id, idempotency_key)` trước external side effect.
2. Event store enforce uniqueness của `idempotency_key` trong đúng scope.
3. Dùng cùng key làm broker client-order-id nếu venue hỗ trợ.
4. Nếu crash, reconcile broker/account trước khi retry.
5. Ghi `ExecutionReport` sau mỗi response/fill, không sửa ActionCommand cũ.

### Scope

`case_id` đủ cho ordering của workflow trong một Case, nhưng không đủ cho max-position/max-size nếu nhiều Case dùng chung account. Cần thêm:

```text
account_id
risk_scope_id
execution_venue
```

Risk guard cho scripted execution phải lock/check theo account hoặc risk scope, không chỉ theo Case.

### Manual và scripted khác nhau

- **Scripted path:** hard gate; ARMED + guard PASS + idempotent command trước send.
- **Manual path:** advisory guard + explicit override; system không thể vật lý chặn thao tác ngoài code.

Không được ghi chung “real-order cần ARMED + PASS” cho cả hai đường. `execution/EXECUTION_MANIFEST.md` hiện xác nhận live execution thủ công nằm ngoài code.

---

## 4. Blocker 3 — `1 Outcome ↔ 1 Action` sai cardinality

Một Case có thể có chuỗi:

```text
ENTER
→ MODIFY SL
→ EXIT_PARTIAL
→ MODIFY
→ EXIT_FINAL
```

Một ActionCommand cũng có thể tạo nhiều execution report:

- accepted;
- rejected;
- partial fill;
- nhiều fill;
- cancel;
- fee/funding;
- broker reconciliation.

Vì vậy không thể khóa `1 Outcome ↔ 1 Action`.

### Cardinality đề nghị

```text
Case 1 ── N Decision
Decision 0 ── 1 ActionCommand
ActionCommand 0 ── N ExecutionReport
Case 0 ── 1 terminal CaseResolution
```

`CaseResolution` tổng hợp toàn bộ action/fill của Case. Nó không thuộc riêng một EXIT action.

### No-action

No-action vẫn có thể cần evaluation/counterfactual resolution nhưng không có fill, exit price hoặc broker order. Do đó Outcome hiện tại với field bắt buộc `fill/exit/result_R/net_usd` không dùng chung được cho NO_ACTION.

### MODIFY

MODIFY là một `Decision + ActionCommand` và có `ExecutionReport`, nhưng không tạo terminal `CaseResolution`.

Partial close phải được biểu diễn là `EXIT_PARTIAL`, có fill và realized PnL riêng. Final resolution tổng hợp tất cả phần đã đóng.

---

## 5. Blocker 4 — Anchor đang gộp Z2 và Z3

Anchor hiện chứa cả:

- thesis/lean/invalidation;
- target;
- sizing intent;
- kế hoạch hành động và các nhánh điều kiện.

Như vậy Anchor đang gộp interpretation của Z2 với setup/commitment của Z3.

Failure modes:

- Thesis vẫn hợp lệ nhưng một setup đã expired.
- Nhiều setup có thể sinh từ cùng một thesis.
- Chỉ thay entry/expiry/risk cũng buộc tạo Anchor mới.
- Action trỏ Anchor nhưng không nói rõ nhánh/setup nào được kích hoạt.

### Sửa đề nghị

```text
AnchorVersion
  thesis
  epistemic summary
  invalidation
  evidence refs
  method version

SetupVersion / DecisionPlan
  scenario/branch
  trigger
  intended action
  entry/exit management intent
  risk/size intent
  expiry
  based_on_anchor_version_id
```

Decision phải trỏ đúng `setup_version_id`, không chỉ trỏ chung tới Anchor.

---

## 6. Blocker 5 — Outcome không tự động trở thành learning

Proposal hiện nói Review/Lesson để Phase 5 nhưng vòng học đã đóng bằng:

```text
Outcome → Anchor vN+1
```

Hai ý này mâu thuẫn. Outcome chỉ là điều đã xảy ra; nó chưa chứng minh bài học nào là đúng.

### Vòng đúng

```text
CaseResolution
→ Review
→ LessonProposal
→ APPROVE | REJECT | NEED_MORE_EVIDENCE
→ có thể update Knowledge/Method hoặc được Case mới tham chiếu
```

### Quy tắc Anchor version

- Anchor vN+1 được tạo khi Case vẫn mở và thesis thay đổi do evidence mới.
- Không append Outcome vào Anchor cũ.
- Không tự động tạo Anchor mới chỉ vì Case có kết quả.
- Sau terminal resolution, đóng Case.
- Nếu tình huống tiếp tục, mở Case mới với `follow_up_of_case_id` và có thể tham chiếu lesson đã duyệt.

Roadmap D3 nên được viết lại từ:

```text
freeze vN → append outcome → vN+1
```

thành:

```text
AnchorVersion immutable.
Case đang mở + evidence/thesis thay đổi → AnchorVersion mới.
Post-outcome learning đi qua Review/Lesson; không sửa lịch sử Anchor.
```

---

## 7. Blocker 6 — Case boundary chưa được định nghĩa

Không thể thiết kế state machine nếu chưa biết “một Case” bắt đầu và kết thúc ở đâu.

### Default đề nghị

Một Case đại diện cho **một decision opportunity có cùng instrument, horizon, governing thesis và terminal condition**.

Case có thể chứa:

- nhiều Snapshot;
- nhiều AnchorVersion khi evidence thay đổi;
- nhiều SetupVersion/scenario;
- nhiều Decision, gồm NO_ACTION tạm thời;
- nhiều ActionCommand và ExecutionReport.

Case kết thúc khi:

- terminal outcome được resolve;
- opportunity hết hạn;
- governing thesis bị invalidated và không còn setup sống;
- bị supersede bởi Case khác.

Sau khi Case đóng, không reopen bằng cách sửa state. Mở Case mới với `follow_up_of_case_id`.

### Khi nào tách Case

Tách Case nếu khác một trong các trục độc lập:

- instrument;
- horizon;
- method/governing thesis;
- invalidation;
- terminal evaluation window.

---

## 8. Snapshot cần chi tiết hơn ở mức semantic

### Không dùng một epistemic label cho toàn payload

Snapshot có thể đồng thời chứa:

- observed feed;
- derived metric;
- inferred structure;
- assumption;
- unknown.

Do đó cần `evidence_items[]`, mỗi item có:

```text
claim_or_field
value
epistemic_label
source_ref
source_as_of_utc
captured_at_utc
producer
derivation_method_version
freshness_status
```

Nhãn nên đủ năm trạng thái:

```text
OBSERVED | SUPPORTED | INFERRED | ASSUMED | UNKNOWN
```

### Live state khác immutable Snapshot

- Poller tiếp tục cập nhật live cache/state overwrite như hiện tại.
- Control plane chỉ freeze Snapshot khi một workflow step thực sự sử dụng dữ liệu.
- Không tạo immutable Snapshot mỗi poll.

### Semantic checkpoint

Tạo Snapshot khi:

1. Freeze AnchorVersion.
2. Freeze/duyệt SetupVersion.
3. Chạy Decision/pre-flight.
4. Trước ActionCommand.
5. Ghi nhận manual action nếu chưa có Snapshot hợp lệ.

Manual action ghi sau sự kiện phải có:

```text
capture_mode = POST_HOC
occurred_at_utc
recorded_at_utc
integrity_warning
```

### Constraints

Snapshot nên lưu cả:

- `constraint_set_version_id`;
- resolved constraint values tại thời điểm quyết định.

Như vậy audit vẫn tự chứa nhưng constraint có lifecycle/version riêng.

---

## 9. Namespace instrument/source/venue hiện chưa đúng

`Case.symbol/venue` là quá ít vì nguồn evidence và execution venue có thể khác nhau.

### Tách đề nghị

```text
Case:
  instrument_id
  horizon

Snapshot:
  evidence_source_ids[]
  source_symbol_ids[]

ActionCommand:
  execution_venue
  venue_symbol
  account_id
  risk_scope_id
```

`instrument_id` là định danh canonical của domain. Broker/source symbol chỉ là adapter-specific identifier.

`method_id/method_version` nên được freeze trên AnchorVersion hoặc SetupVersion. Case có thể giữ default method reference, nhưng không được là nơi duy nhất lưu version đã dùng để ra quyết định.

---

## 10. Ownership và immutability cần chính xác hơn

### Anchor

Tách authority:

```text
authored_by
approved_by
sealed_by
sealed_at_utc
```

System có thể kỹ thuật seal/persist object sau human approval. “System không freeze được” nên hiểu là system không có authority tự quyết định nội dung, không phải system không được ghi trạng thái sealed.

### ActionCommand

Toàn object phải immutable, không chỉ `id/ref`.

Broker response không append vào ActionCommand. Nó sinh `ExecutionReport` mới.

### Outcome/Resolution

Nếu system ghi facts và operator bổ sung note sau đó, note phải là `OperatorAnnotation` hoặc Review event riêng. Không sửa Resolution đã finalize.

### Case current state

`current_state` là projection/materialized view, không phải field trong immutable Case source record.

---

## 11. Track A / Track B cần đủ dữ liệu tái lập

Chỉ lưu `result_R` và `result_net_usd` chưa đủ để audit lại.

### Cần lưu hoặc dẫn chiếu

```text
initial_risk_usd
actual_risk_usd
risk_basis_version
equity_at_decision
gross_pnl_usd
fees_usd
funding_usd
other_cost_usd
net_pnl_usd
result_R_gross
result_R_net
```

Không gắn semantic Track B cố định với `$200`, vì equity sẽ thay đổi theo thời gian. `$200` là giá trị tại một thời điểm, không phải invariant của schema.

`close_reason` cũng nên tách:

```text
decision_reason
execution_reason
terminal_reason
```

Ví dụ invalidation có thể là lý do operator quyết định đóng, trong khi broker execution thực tế vẫn là manual market close.

---

## 12. Model tối thiểu đề nghị

### Core domain objects

| Object | Sở hữu gì |
|---|---|
| `Case` | Identity, scope và lifecycle của một decision opportunity |
| `EvidenceSnapshot` | Evidence + resolved constraints tại semantic checkpoint |
| `AnchorVersion` | Thesis/interpretation immutable |
| `SetupVersion` | Scenario, trigger, plan, risk intent và expiry |
| `Decision` | Chọn setup + guard result + disposition EXECUTE/NO_ACTION/BLOCKED/DEFER |
| `ActionCommand` | External side-effect intent được persist trước send |
| `CaseResolution` | Terminal aggregate result của toàn Case |

### Adjacent records/objects phải định nghĩa relation ngay

| Object/record | Vai trò |
|---|---|
| `ExecutionReport` / `Fill` | Facts từ broker/venue, 0..N cho mỗi ActionCommand |
| `ConstraintSetVersion` | Policy/risk constraints có version |
| `MethodVersion` | Method config tách khỏi control plane |
| `Review` | Đánh giá process sau Resolution |
| `LessonProposal` | Bài học chờ approve/reject |

Đây không phải over-build. Mỗi object trên loại bỏ một semantic conflict có thật; có thể implement file/schema tối giản ở version đầu.

---

## 13. Quan hệ đề nghị

```text
Case
 ├─ EvidenceSnapshot(s)
 ├─ AnchorVersion(s) ──based_on──▶ EvidenceSnapshot(s)
 ├─ SetupVersion(s) ──based_on──▶ AnchorVersion
 ├─ Decision(s) ──ref──▶ SetupVersion + EvidenceSnapshot
 │    ├─ NO_ACTION / BLOCKED / DEFER
 │    └─ EXECUTE ──▶ ActionCommand
 │                    └─ ExecutionReport(s) / Fill(s)
 ├─ CaseResolution (terminal aggregate)
 └─ Review ──▶ LessonProposal

current_state(Case) = reduce(events)
```

### Anchor/scenario rule

- Một Case mặc định có một current AnchorVersion.
- Một AnchorVersion có thể có nhiều SetupVersion/scenario.
- Decision phải trỏ đúng SetupVersion được chọn.
- Hai thesis độc lập theo horizon/method/invalidation khác nhau phải là hai Case.

---

## 14. Trả lời ba câu Claude đang chờ chốt

### 1. Độ mịn Snapshot

**Chốt:** Snapshot tại semantic checkpoint: freeze Anchor, freeze Setup, mỗi Decision/pre-flight và trước mỗi ActionCommand. Không snapshot liên tục; live poll state vẫn overwrite như hiện tại.

### 2. MODIFY

**Chốt:** MODIFY là Decision + ActionCommand, có ExecutionReport nhưng không sinh terminal CaseResolution. Partial close dùng `EXIT_PARTIAL`; realized facts được ghi qua Fill/ExecutionReport và tổng hợp khi resolve Case.

### 3. Một hay nhiều Anchor song song

**Chốt:** một current AnchorVersion cho mỗi Case, nhiều SetupVersion/scenario dưới Anchor. Action/Decision trỏ đúng setup branch. Nếu khác horizon, method, governing thesis hoặc invalidation độc lập thì tách Case.

---

## 15. Acceptance gate để được chuyển sang state machine

Chỉ sang mảnh 2 khi proposal sửa trả lời rõ các câu sau:

- Case bắt đầu/kết thúc theo invariant nào?
- No-action là Decision hay Action?
- Guard BLOCK tạo object/event nào?
- Action intent được persist trước hay sau broker side effect?
- Crash sau broker accept được reconcile thế nào?
- Một ActionCommand có bao nhiêu ExecutionReport/fill?
- Outcome thuộc Action, Setup hay Case?
- Partial exit và MODIFY được model thế nào?
- Anchor có còn chứa execution plan không?
- Scenario branch có ID riêng không?
- Sau terminal outcome có tạo Anchor trong cùng Case không?
- Review/Lesson có thể bị bypass không?
- Evidence claim có provenance/epistemic label riêng không?
- Source venue và execution venue có được tách không?
- Account/risk scope nào dùng cho max-position guard?
- Manual và scripted execution khác enforcement thế nào?

Nếu chưa trả lời hết:

```text
DO NOT DESIGN THE CASE STATE MACHINE YET
```

---

## 16. Phản hồi ngắn có thể gửi nguyên văn cho Claude

> Chưa duyệt model 5 object nguyên trạng. Giữ P-A/P-B, nhưng sửa P-C thành “NO_ACTION là first-class Decision, không phải external Action”. Trước mảnh state machine, cần: (1) định nghĩa Case boundary; (2) tách AnchorVersion khỏi SetupVersion; (3) tách Decision, ActionCommand và ExecutionReport; (4) đổi Outcome thành terminal CaseResolution, không 1:1 với Action; (5) không tự động Outcome→Anchor vN+1 — learning phải qua Review/Lesson; (6) persist idempotent command trước broker side effect và có reconciliation; (7) tách instrument/evidence source/execution venue/account/risk scope. Chốt 3 câu: Snapshot tại semantic checkpoint, MODIFY không tạo terminal resolution, một current Anchor mỗi Case nhưng nhiều SetupVersion/scenario dưới nó. Chỉ sang mảnh 2 sau khi các cardinality và invariants này được sửa rõ.
