# REVIEW PHASE 1 - MẢNH 3/5: EVENT CONTRACT DRAFT V1

**Ngày review:** 2026-07-16  
**Đối chiếu:** `system_contracts.md` mảnh 1 v2.2 + mảnh 2 v3, `system_rebuild_roadmap.md`, và draft Event Contract v1.  
**Verdict:** **CHƯA APPROVE - cần v2.**

Draft v1 đã đúng ở tầng nguyên tắc: ledger giữ nguyên nhân, state là projection; world-fact không bị semantic validation từ chối; phân biệt `event_id` với dedup identity; `RESOLVED` là crash checkpoint; và không tự nhận deterministic replay đồng nghĩa exactly-once. Tuy nhiên implementation model hiện có một vòng tròn routing khiến world-fact ngoài Case chưa có nơi ghi an toàn, cùng một số giả định sai về ordering và episode derivation. Đây là lỗi nền, không nên để sang Phase 3 mới phát hiện.

---

## 1. Blocker phải sửa trước khi approve

### B1 - Envelope bắt buộc `case_id`, nhưng Case chỉ được biết sau khi xử lý world-fact

Draft §2 bắt mọi event có `case_id` và `sequence per-case`. Trong khi §7 lại yêu cầu reducer đọc fill theo `exposure_scope`, derive episode, rồi mới route/materialize Case. Hai việc tạo vòng tròn:

```text
cần case_id để append fact
→ cần episode để biết case_id
→ cần append/process fact để derive episode
```

Nếu watcher crash trước khi route xong, fact có thể chưa từng được ghi, trái P-H "world-fact luôn được nhận". Per-case stream cũng không đủ để rebuild episode xuyên qua nhiều Case liên tiếp trong cùng exposure scope.

**Sửa bắt buộc:** tách hai aggregate stream tối thiểu:

```text
EXPOSURE_SCOPE stream: raw WORLD_FACT, ordered trong scope
CASE stream: CONTROL event + immutable reference tới world-fact đã route
```

Envelope nên dùng:

```text
stream_type = EXPOSURE_SCOPE | CASE | SYSTEM
stream_id
stream_sequence
case_id?          # chỉ bắt buộc trong CASE stream
```

Luồng an toàn:

1. Persist raw world-fact vào scope stream/inbox trước.
2. Router derive/update episode từ scope stream.
3. Materialize hoặc chọn Case.
4. Append `WorldFactLinkedToCase`/event tương đương vào Case stream, tham chiếu raw `event_id`.
5. Crash giữa bước 1 và 4: router quét fact chưa route và tiếp tục idempotent.

`ExternalActionObserved` domain object sau routing vẫn có `case_id`, nên không phá invariant mảnh 1. Chỉ raw-ingestion record được phép chưa có Case.

### B2 - Source-of-truth giữa event và bảy core object chưa được khóa

Draft có cả `DecisionRecorded`, `ResolutionFinalized`, `AnchorSealed` trong ledger, trong khi mảnh 1 cũng định nghĩa Decision, CaseResolution, AnchorVersion là object write-once. Chưa rõ:

- Event chứa toàn bộ object hay chỉ reference?
- Object file hay event payload là canonical?
- Crash sau khi tạo object nhưng trước append event xử lý thế nào?
- Làm sao atomic giữa `ResolutionFinalized` và unique `CaseResolution.case_id` trong file store?

Nếu không chốt, system sẽ có hai nguồn sự thật và đúng lỗi drift mà event sourcing định giải.

**Đề xuất tối thiểu:**

- Pipeline object nhỏ (`Case`, `Decision`, `ActionCommand`, `CaseResolution`, `Review`) nằm đầy đủ trong payload của event tạo nó; object view là projection từ ledger.
- Artifact lớn/độc lập (`EvidenceSnapshot`, Anchor/Setup document nếu tách file) có thể lưu content-addressed; event chứa `object_id + content_hash + schema_version`. File được ghi trước, event commit nó vào lifecycle. File orphan sau crash chưa có event thì không có hiệu lực và có thể garbage-collect.
- `ResolutionFinalized.payload.case_resolution` là nguồn canonical; unique resolution enforce trên event/dedup index theo `case_id`, không tạo thêm một resolution record độc lập ngoài transaction logic.

Claude có thể chọn hướng khác, nhưng phải chọn **một** và ghi rõ authority/atomicity cho từng core object.

### B3 - Dedup scope hiện sai với contract cũ và sai cho event thay đổi theo thời gian

§9 đề xuất unique `(case_id, idempotency_key)`. Điều này mâu thuẫn mảnh 1: command key phải unique theo `(account_id, risk_scope_id, execution_venue)`, không phải theo Case. Retry bị gán sang Case khác vẫn có thể gửi double-order nếu chỉ dedup per-case.

Với world-fact, `(exposure_scope, reality_ref)` cũng chưa đủ:

- Cùng một order có ACK, PARTIAL, FILLED; nếu `reality_ref=order_id`, status sau sẽ bị dedup mất.
- Snapshot reconciliation cùng account có nhiều version.
- Fee/funding cần settlement identity riêng.
- `ExternalActionObserved` ở mảnh 1 cố ý không semantic-idempotent; chỉ retry của cùng observation record mới dedup.

**Sửa bắt buộc:** dedup key typed theo event:

| Loại | Dedup domain đề xuất |
|---|---|
| `CommandRequested` | `(account_id,risk_scope_id,execution_venue,command_idempotency_key)` |
| `FillObserved` | `(source_system,account_id,execution_venue,fill_id)` |
| `OrderStatusObserved` | `(source_system,order_id,source_status_sequence)` |
| `AccountReconciled` | `(source_system,account_id,snapshot_cursor)` |
| `FeeFundingObserved` | `(source_system,settlement_id)` |
| manual observation retry | `(producer,observation_id)`; không semantic-dedup hai observation khác id |

Store cần unique riêng cho `event_id`, `(stream_id,stream_sequence)`, typed `dedup_key`, command effect key và `CaseResolution.case_id`. Không dùng một universal `(case_id,idempotency_key)` cho tất cả.

### B4 - Append order và domain order đang bị đồng nhất

§5 đúng khi nói ledger không được sắp xếp lại bằng timestamp tùy ý. Nhưng kết luận "late fact cứ áp theo ingest sequence" lại không đủ để derive episode.

Ví dụ close-fill xảy ra sau open-fill nhưng được ingest trước. Nếu reducer áp tuyệt đối theo ingest sequence, nó có thể xử lý close trên gross=0, rồi coi open-fill đến trễ là episode mới. Episode boundary và Case routing sai dù ledger vẫn deterministic.

Cần phân biệt:

```text
stream_sequence  = thứ tự append/audit, store cấp
source_sequence  = thứ tự authoritative từ broker/source nếu có
occurred_at      = dữ liệu thời gian, không tự đủ làm ordering key
```

- Ledger luôn append theo `stream_sequence`.
- Exposure/episode projection dùng `source_sequence` hoặc position-version authoritative để rebuild domain order.
- Late fact có source order cũ phải trigger recompute phần scope bị ảnh hưởng.
- Nếu source không cung cấp thứ tự đáng tin, trạng thái episode phải `RECONCILIATION_REQUIRED/ATTRIBUTION_UNCERTAIN`, không được giả vờ final.

Acceptance test #4 hiện tại cần đổi: late fill không bị bỏ hay reorder ledger, nhưng domain projection phải trở về đúng source order.

### B5 - Episode derivation từ `Σ|qty| theo side` chưa đúng cơ học position

Absolute fill quantity không tự cho biết gross exposure tăng hay giảm. Một BUY có thể mở long hoặc đóng short; hedge mode cần position side/id; reversal có thể đóng episode cũ và mở episode mới trong **một fill** mà gross không đi qua zero ở dữ liệu snapshot.

Schema Fill tối thiểu cần một trong các dạng authoritative:

```text
position_id + position_side + signed_position_delta
```

hoặc:

```text
long_qty_after + short_qty_after + source_position_version
```

Khi đó:

```text
gross = Σ abs(open_position_qty), không phải Σ abs(fill.qty)
```

Cần khóa thêm:

- account mode `NETTING|HEDGING`;
- `reduce_only`/position effect khi source có;
- reversal-cross-zero tạo boundary đóng episode cũ và mở episode mới;
- fee/funding route bằng `ref_fill_id/ref_order_id/exposure_episode_id`, không chỉ scope, vì fee trễ có thể thuộc episode trước;
- episode ID derive từ canonical source fact identity (`opening_fill_id`/snapshot ref), không từ ingest-generated `event_id`;
- nếu phát hiện exposure bằng reconciliation snapshot mà thiếu opening fill, mint deterministic synthetic boundary từ `snapshot_cursor` và đánh dấu provenance `RECONSTRUCTED`.

### B6 - "Một event 1:1 một reducer-effect" là invariant sai

Một `FillObserved` hợp lệ có thể đồng thời:

- thay đổi position projection;
- mở/đóng episode;
- chuyển Case state;
- consume Setup;
- cập nhật order projection;
- tạo integrity/deviation projection.

Đó không phải compound cause; đó là **một sự thật có nhiều hệ quả deterministic**. Ép 1:1 effect sẽ khiến hệ thống hoặc bỏ hệ quả, hoặc đẻ derived events thành nguồn sự thật thứ hai.

Nên đổi nguyên tắc thành:

> Một event = một semantic occurrence bất biến. Event có thể cập nhật nhiều projection/aggregate effects một cách deterministic và atomic theo reducer version. Derived transition labels không phải canonical events.

`ExposureObservedOpen/Flat` vẫn là nhãn projection. Notification/outbox phục vụ orchestrator được phép có, nhưng phải rebuildable và không được thành source-of-truth.

### B7 - File JSONL + check-before-append chưa phải cơ chế exactly-once

§9 nói single-writer + atomic append + check-before-append, nhưng chưa xử lý:

- torn/partial JSON line khi process hoặc máy chết;
- event append xong nhưng dedup index chưa update;
- hai process cùng check trước khi append;
- OS buffer chưa flush nhưng order đã được gửi;
- lock stale sau crash;
- index hỏng và rebuild khác ledger.

Nếu giữ D10 no-DB, contract phải yêu cầu tối thiểu:

1. Một dedicated writer sở hữu exclusive lock/lease; mọi producer gửi qua nó.
2. Store cấp `stream_sequence`; caller chỉ gửi `expected_stream_version` cho CONTROL concurrency, không tự cấp sequence.
3. Record có framing/checksum; append xong phải flush + durable sync trước khi ACK.
4. Startup scan phát hiện/quarantine hoặc truncate **chỉ corrupt tail**, không sửa history hợp lệ.
5. Dedup/index là projection rebuildable từ ledger; check và append nằm trong cùng writer critical section.
6. `CommandRequested` phải durable-ACK trước external side-effect.
7. Crash tests chứng minh các invariant; trước đó chỉ được gọi **effectively-once requirement**, không tuyên bố exactly-once đã đạt.

Nếu broker hỗ trợ client-order-id idempotent thì side effect có thể effectively-once. Nếu không, semantics thực tế là at-least-once delivery + reconciliation.

### B8 - Thiếu schema evolution và correction semantics

Ledger bất biến nhưng envelope chưa có `schema_version`. D11 đã chốt schema phải evolve. Nếu payload thay đổi sau Phase 3, reducer cũ/mới không biết cách đọc record lịch sử.

Thêm bắt buộc:

```text
schema_version
producer_version
source_system
source_sequence/source_cursor?
```

§12 cũng chưa đủ khi chỉ nói `...Corrected`/`...Reverted`. Correction phải typed:

```text
correction_of_event_id
correction_mode = VOID | REPLACE | DELTA
reason
```

Reducer phải định nghĩa correction ảnh hưởng projection thế nào. Không append cả fact cũ và fact sửa rồi cộng cả hai. Generic suffix `...Reverted` không được thay thế catalog/schema rõ ràng.

---

## 2. Finding quan trọng khác

### H1 - "WORLD_FACT luôn append" cần tách semantic acceptance khỏi transport durability

CAS conflict, disk full hoặc writer down vẫn có thể làm append thất bại tạm thời. Contract đúng nên là:

- world-fact không bao giờ bị **semantic validation** reject;
- producer phải ghi vào durable inbox/retry queue;
- chỉ ACK source cursor sau durable append;
- poison fact được quarantine nhưng vẫn lưu raw + alert, không drop.

### H2 - `causation_id/correlation_id` không nên optional chung chung

Anti-hindsight và audit phụ thuộc chúng. Nên quy định theo type:

- generated CONTROL event: `causation_event_id` bắt buộc;
- `CommandRequested`: ref Decision + causation event bắt buộc;
- planned broker fact: link command/order khi reconcile được;
- unplanned fact: nullable nhưng phải có `link_status=MISSING` + deviation;
- object id và event id là namespace khác nhau, không dùng một `causation_id` mơ hồ cho cả hai.

Cross-stream reference không thể so sequence số học. Anti-forward-ref chỉ dùng sequence khi cùng stream; khác stream phải kiểm tra referenced event/object đã durable-commit trước.

### H3 - "reject hoặc append CommandRejected" chưa phải contract

Không nên để hai hành vi tùy implementation. Đề xuất:

- invalid domain command không append vào accepted Case stream;
- attempted command được ghi vào append-only security/audit rejection stream với reason và actor;
- user/runtime nhận deterministic rejection result.

Permission chi tiết để mảnh 4, nhưng audit behavior cần khóa từ mảnh 3.

### H4 - Reconciliation không được im lặng overwrite fill projection

`AccountReconciled` là observation authoritative tại một checkpoint, nhưng nếu khác fill-derived state thì phải tạo discrepancy/open-loop. Reducer không nên vừa giữ fill history vừa âm thầm lấy snapshot đè lên mà không provenance.

Nên có projection:

```text
reconciliation_status = MATCHED | MISMATCH | SOURCE_INCOMPLETE
```

Mismatch có thể sửa state safety ngay theo broker truth, đồng thời bắt buộc incident/recovery và backfill lineage.

### H5 - Recovery relation không nên overload `follow_up_of_case_id`

Follow-up là opportunity tiếp theo; recovery là remediation do fact trễ/sai attribution của lifecycle cũ. Nên đặt riêng `recovery_of_case_id` hoặc typed relationship. Việc này ảnh hưởng event routing và analytics, nên ít nhất khóa tên/semantics ở mảnh 5.

### H6 - Fee/funding và manual action không được tự thay đổi exposure

Chỉ Fill/authoritative position reconciliation được đổi exposure projection. `ManualActionObserved` ghi hành vi/integrity; `OrderStatusObserved(ACK)` không tạo exposure; fee/funding chỉ route cost. Catalog nên ghi rõ để reducer không double-count cùng một hành động qua manual observation và broker fill.

---

## 3. Envelope v2 đề xuất

Một envelope tối thiểu thực thi được:

```json
{
  "event_id": "ulid",
  "schema_version": 1,
  "type": "FillObserved",
  "origin_class": "WORLD_FACT",
  "producer": {"type": "watcher", "id": "mt5-writer", "version": "..."},
  "stream": {"type": "EXPOSURE_SCOPE", "id": "...", "sequence": 42},
  "case_id": null,
  "dedup": {"domain": "BROKER_FILL", "key": "..."},
  "time": {"occurred_at": "...", "recorded_at": "..."},
  "source": {"system": "...", "cursor": "...", "sequence": 18821},
  "causation_event_id": null,
  "correlation_id": "broker-order/position lineage",
  "payload": {},
  "integrity": {"status": "UNASSESSED", "warnings": []}
}
```

Ghi chú:

- `stream.sequence` do store cấp.
- CONTROL append request có thể mang `expected_stream_version` ngoài stored envelope.
- `case_id=null` chỉ hợp lệ ở raw scope/system stream trước routing; Case domain object sau materialization không null.
- Khi route, Case stream append reference tới raw event; không copy/sửa raw fact.
- Payload schema versioned theo `type + schema_version`.

---

## 4. Store topology tối thiểu cho D10 no-DB

Không nên chỉ có file per-case. Đề xuất:

```text
ledger/
  scopes/<scope_id>.jsonl       # raw world-fact canonical
  cases/<case_id>.jsonl         # control + fact-link events
  system/audit_rejections.jsonl
  snapshots/...                 # cache, rebuildable
  indexes/...                   # cache, rebuildable
```

Một writer process chịu trách nhiệm append tất cả stream. Scope stream giải vòng tròn identity/routing; Case stream giữ workflow dễ replay. Index toàn cục chỉ là projection, không được là nơi duy nhất giữ fact→episode→case mapping.

Nếu muốn đơn giản hơn nữa, một global canonical ledger có `stream_type/stream_id` cũng hợp lệ ở scale hiện tại; per-case snapshot/index phục vụ đọc nhanh. Điều không hợp lệ là **chỉ** có per-case files trong khi raw fact chưa biết Case.

---

## 5. Trả lời ba câu cần chốt

### Câu 1 - Ledger pure projection hay lưu derived event?

**Chốt pure canonical ledger:** raw world-fact + accepted control occurrence là source; state/episode/transition là projection.

Nhưng sửa câu "1 event = 1 reducer effect" thành "1 event = 1 semantic occurrence, có thể có nhiều deterministic projection effects". Orchestrator có thể dùng derived notification/outbox, miễn nó rebuildable, dedup được và không trở thành source-of-truth.

### Câu 2 - Một event-stream file per Case?

**Không chốt per-case-only.** Chọn hybrid `scope stream + case stream`, hoặc một global stream có typed stream identity. Per-case-only không thể persist orphan world-fact trước khi derive Case và không rebuild được episode order xuyên Case một cách độc lập.

### Câu 3 - `AccountReconciled` on-change + heartbeat?

**Đồng ý nhưng chưa đủ.** Dùng:

- on-change;
- heartbeat thưa để chứng minh feed còn sống;
- forced reconciliation lúc startup/recovery;
- trước retry command sau crash;
- trước `ResolutionFinalized`;
- khi fill-derived state và broker snapshot lệch.

Heartbeat health có thể ở scope/system stream; không dùng heartbeat thay bằng chứng reconciliation tại resolution gate.

---

## 6. Acceptance tests cần thêm/sửa

1. Orphan fill được durable append trước khi có Case; crash trước routing; restart vẫn materialize đúng một Case.
2. Hai fill khác ID cùng episode route cùng Case; episode mới sau flat route Case mới.
3. ACK và FILLED cùng `order_id` đều được lưu, không dedup nhầm.
4. Cùng command idempotency key bị retry từ Case khác vẫn không double-send trong cùng execution scope.
5. Close-fill ingest trước open-fill nhưng source sequence ngược: ledger giữ append order, domain replay vẫn dựng đúng episode.
6. Source không có ordering đáng tin: projection vào reconciliation-required, không tự finalize episode.
7. Hedge long+short net=0 nhưng gross>0: Case vẫn EXPOSED.
8. Một reversal fill đóng episode A và mở episode B: tạo hai boundary đúng, không nhập chung Case.
9. Reconciliation phát hiện exposure nhưng thiếu opening fill: synthetic episode ID deterministic + provenance reconstructed.
10. Fee đến sau khi episode B mở nhưng ref fill của episode A: adjustment route về Case A.
11. Crash sau raw fact append/trước fact-link: router retry không duplicate.
12. Crash sau object artifact write/trước commit event: artifact orphan không tác động state.
13. `ResolutionFinalized` event durable nhưng process chết trước projection update: rebuild tạo đúng một CaseResolution.
14. JSONL bị partial tail: startup giữ toàn bộ valid records, quarantine/truncate chỉ tail lỗi và alert.
15. Writer ACK `CommandRequested` chỉ sau durable sync; crash ngay sau ACK không làm gửi command lần hai khi broker đã nhận.
16. Correction `VOID/REPLACE/DELTA` rebuild state đúng và không double-count original.
17. Missing cross-stream ref ở CONTROL bị reject; WORLD_FACT malformed vẫn raw-store + quarantine/alert.
18. Mất derived notification sau state change: missing-step checker/outbox rebuild vẫn phát `ReviewRequested` đúng một lần.
19. `AccountReconciled` mismatch fill projection: safety state theo broker truth, đồng thời tạo discrepancy open-loop.
20. Replay bằng reducer/schema version được hỗ trợ cho ledger cũ; migration không đổi event history.

---

## 7. Verdict gửi Claude

**Draft v1 có nền tư duy đúng nhưng chưa thể canonical vì routing topology hiện không thực thi được với orphan world-fact.** V2 cần xử lý tối thiểu:

1. Thay per-case envelope bắt buộc bằng typed stream và durable scope fact stream.
2. Khóa source-of-truth/atomicity giữa events và core objects.
3. Sửa dedup scope theo từng event type và execution scope.
4. Tách append order khỏi broker/source order.
5. Derive episode từ position inventory authoritative, xử lý hedge/reversal/missing-fill.
6. Sửa invariant thành one semantic event → many deterministic projection effects.
7. Đặc tả crash-safe file append, schema version và typed correction.

Sau khi các blocker trên được sửa và acceptance tests có expected result rõ, mảnh 3 mới đủ chắc để sang permission matrix. Nếu chưa sửa B1/B4/B5, mảnh 4 sẽ đang phân quyền trên một ledger chưa biết chắc fact thuộc stream/Case nào.
