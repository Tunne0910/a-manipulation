# REVIEW #2 - PHASE 1 MẢNH 3/5: EVENT CONTRACT V2

**Ngày review:** 2026-07-16  
**Đối chiếu:** Event Contract v2, Object Model v2.2 và State Machine v3.  
**Verdict:** **TỐT HƠN RÕ RỆT, NHƯNG CHƯA APPROVE CANONICAL - cần v2.1/v3 nhỏ.**

V2 đã xử lý đúng cả tám blocker của vòng trước ở cấp kiến trúc: scope stream giải orphan fact, pipeline object có một nguồn canonical, dedup typed, source order tách append order, episode dựa position inventory, một event có nhiều projection effect, file append được harden, và schema/correction được version hóa. Phần còn thiếu là semantics của **process manager xuyên hai stream**, cách sửa routing khi late fact đổi episode, và cách correction tương tác với lịch sử terminal.

---

## 1. Blocker còn lại

### B1 - Router không phải projection thuần; đây là process manager/saga có side effect

§5 gọi Router là "projection idempotent", nhưng Router lại:

- materialize Case;
- append `CaseOpened`;
- append `WorldFactLinkedToCase`;
- có thể tạo incident/deviation.

Projection thuần chỉ đọc events và tạo view rebuildable; nó không append domain events. Nếu replay projection mà tự phát event, system có thể phát lại Case/link sau crash hoặc rebuild.

**Cần đổi contract:**

```text
ScopeReducer      = pure projection, không side effect
EpisodeRouter     = idempotent process manager/saga
CaseReducer       = pure projection
```

EpisodeRouter cần canonical idempotency key:

```text
materialization_key = hash(exposure_scope_id, exposure_episode_id, case_role)
```

Một trong hai cơ chế phải được khóa:

1. `case_id` derive deterministic từ `materialization_key`; hoặc
2. writer enforce global unique `materialization_key → case_id` bằng cách kiểm canonical ledger dưới lock.

`CaseOpened/CaseMaterialized` phải lưu `materialization_key + causation raw_event_id`. Crash sau CaseOpened nhưng trước fact-link phải tìm lại đúng Case đã tạo, không được dựa riêng vào index cache.

### B2 - Late source-order có thể đổi routing đã ghi, nhưng chưa có link-correction protocol

§8 nói late fact sẽ recompute scope. Tuy nhiên nếu recompute làm episode split/merge hoặc đổi boundary, các `WorldFactLinkedToCase` cũ có thể sai. Case stream append-only nên không thể chỉ cập nhật index.

Ví dụ:

1. Fact B được ingest trước và link Case X.
2. Fact A đến trễ với source order trước B.
3. Recompute cho thấy B thuộc episode/Case Y.

Contract hiện chưa nói:

- unlink/supersede link cũ bằng event nào;
- Case X đã nhận state transition thì sửa projection ra sao;
- Case materialize nhầm được merge/close/supersede thế nào;
- Case đã RESOLVED/CLOSED có được reroute fact hay chỉ adjustment/recovery.

**Cần thêm routing lifecycle:**

```text
WorldFactAllocatedToCase {
  raw_event_id,
  allocation_id,
  case_id,
  episode_id,
  role,
  allocation_status: PROVISIONAL | FINAL
}

WorldFactAllocationCorrected {
  supersedes_allocation_id,
  new_case_id/new_episode_id,
  reason
}
```

- Trước reconciliation watermark, allocation có thể `PROVISIONAL`.
- `ResolutionFinalized` chỉ được phép khi mọi allocation ảnh hưởng episode đã `FINAL` hoặc reconciliation policy chấp nhận rủi ro rõ ràng.
- Correction sau CaseResolution không rewrite lịch sử terminal; nó tạo `ResolutionAdjustment`/integrity incident/recovery theo policy.

### B3 - Reversal một fill cần allocation cho hai Case, không chỉ một `WorldFactLinkedToCase`

§7 đã nhận diện đúng reversal-cross-zero tạo hai episode. Nhưng catalog chỉ có singular `WorldFactLinkedToCase`. Một fill reversal có phần quantity:

- đóng episode A/Case A;
- mở episode B/Case B.

Cùng raw event phải được tham chiếu bởi **hai allocation có quantity slice/role khác nhau**. Nếu chỉ link nguyên fill vào một Case, PnL, gross, fee và episode boundary sẽ sai; nếu link nguyên fill vào hai Case, sẽ double-count.

Nên thay link đơn bằng allocation:

```text
role = OPEN | INCREASE | REDUCE | CLOSE | REVERSAL_OPEN | COST | RECONCILE
allocated_qty
allocated_cost?
position_before/after ref
```

Invariant: tổng allocation quantity/cost của một raw fact phải bằng canonical fact total, trừ phần được đánh dấu unallocated/open-loop.

### B4 - Correction hiện có thể làm replay tạo một lịch sử state bất khả thi

§12 cho `VOID|REPLACE|DELTA`, nhưng chưa nói correction được áp **hồi tố** hay **từ thời điểm ghi correction**.

Ví dụ: Fill mở exposure → Case EXPOSED → đóng → RESOLVED. Sau đó source báo opening fill là VOID. Nếu rebuild loại fill từ đầu, các control event sau đó (`ResolutionFinalized`, Review...) có thể trở thành illegal theo state machine. Nếu không loại, effective position/PnL lại sai.

Phải tách hai nhu cầu:

```text
operational_history_projection = điều system biết và đã làm theo ingest order
reconciled_truth_projection     = facts hiệu lực sau correction/source reorder
```

Khuyến nghị:

- Không rewrite operational lifecycle đã xảy ra.
- Correction cập nhật reconciled truth và current safety state.
- Trước resolution: router có thể phát allocation/state compensation rõ ràng.
- Sau resolution: dùng ResolutionAdjustment + incident/recovery; không làm control history biến thành "chưa từng hợp lệ".
- Review phải xem được cả `as_recorded` và `as_reconciled` khi khác nhau.

Nếu Claude muốn một projection duy nhất, phải đưa ra reducer rule deterministic cho control event trở nên invalid sau correction. Hiện draft chưa có.

### B5 - Unique index vừa được gọi là cache, vừa được dùng làm authority

§2 nói `indexes/` rebuildable, không source-of-truth. Nhưng §9/§11 vẫn dùng dedup index để enforce unique `CaseResolution.case_id` và command keys. Crash sau ledger append nhưng trước index update có thể khiến retry qua check và append trùng nếu writer tin index.

**Cần khóa:**

- Canonical stream state là authority.
- Index chỉ tăng tốc lookup.
- Khi index missing/stale, writer phải scan/rebuild relevant stream trước khi accept.
- Check invariant + append nằm trong cùng writer critical section.
- Cùng dedup key và cùng semantic payload → return existing event/no-op.
- Cùng dedup key nhưng payload hash khác → **IDEMPOTENCY_CONFLICT + quarantine/alert**, tuyệt đối không silent no-op.

Quy tắc payload-conflict cũng áp dụng cho broker fact cùng source identity nhưng payload khác: đây là source correction/conflict, không phải duplicate.

### B6 - Source ordering chưa có completeness/watermark để biết khi nào được finalize

`source_sequence` chỉ có ý nghĩa khi biết:

- sequence thuộc source stream nào;
- có monotonic trong account/position/order hay không;
- gap được phát hiện thế nào;
- đã đọc tới high-watermark nào;
- snapshot version có phủ các fill trước nó hay không.

Nếu không có watermark, `ResolutionFinalized` có thể chạy ngay trước khi một fill cũ chưa ingest xuất hiện.

Thêm tối thiểu:

```text
source_stream_id
source_sequence/source_position_version
observed_high_watermark
gap_status = COMPLETE | GAP_DETECTED | UNKNOWN
```

Resolution guard phải tham chiếu một `reconciliation_checkpoint_id` chứa watermark/snapshot cursor và `gap_status=COMPLETE` hoặc explicit accepted-risk override. Với source không có sequence đáng tin, authoritative account snapshot tại checkpoint là điều kiện bắt buộc.

---

## 2. Finding cần chỉnh nhưng không đổi kiến trúc

### H1 - AnchorVersion/SetupVersion canonicality vẫn còn chữ "nếu"

§9 khóa pipeline objects nhưng đưa Anchor/Setup vào nhóm content-addressed "nếu tách file". Đây là contract nên không để tùy implementation. Chốt v1:

- hoặc full AnchorVersion/SetupVersion nằm trong `AnchorSealed/SetupSealed` payload;
- hoặc event chứa immutable content hash và artifact store là canonical content.

Trong cả hai trường hợp, lifecycle chỉ có hiệu lực sau event commit.

### H2 - `reducer_version` được nhắc nhưng chưa có replay contract

Event cần `schema_version`; snapshot/projection cần:

```text
projection_name
reducer_version
last_stream_sequence/source_watermark
```

Phải định nghĩa upcaster/migration hoặc giữ reducer cũ để replay ledger cũ. Không ghi reducer version tùy tiện vào raw fact để biến implementation thành domain truth.

### H3 - Replay một Case không còn độc lập

Case stream chỉ giữ raw-event reference. Rebuild Case phải dereference scope stream và mọi correction/allocation supersession liên quan. Snapshot invalidation cần dựa cả:

- `case_stream_sequence`;
- `scope_stream_watermark`;
- correction/allocation version.

Nếu chỉ cache theo Case sequence, một correction mới ở scope stream sẽ không invalidate Case projection.

### H4 - Exclusive `lock/lease` cần chọn semantics

Trên một máy, ưu tiên OS exclusive lock do writer process giữ. Nếu dùng lease theo thời gian, cần fencing token để writer cũ không append sau pause dài. Không nên dùng từ `lock/lease` như hai cơ chế tương đương.

### H5 - Durable inbox là thành phần thật, không chỉ một câu retry

Store topology nên thể hiện inbox/outbox hoặc ghi rõ source nào replayable. Producer chỉ ACK cursor sau scope append. Với manual observation không có upstream replay, durable local inbox là bắt buộc; disk full phải alert và block ACK, không giữ fact chỉ trong RAM.

### H6 - Recovery link đã đúng hướng nhưng cần amendment canonical

V2 nói `recovery_of_case_id` sẽ đặt tên ở mảnh 5, trong khi mảnh 2 canonical hiện vẫn ghi `follow_up_of_case_id` cho recovery. Khi approve mảnh 3, thêm explicit amendment marker để không có hai semantic cùng tồn tại trong tài liệu.

---

## 3. Kiến trúc thực thi đề xuất

```text
Producer
  → Durable inbox
  → ScopeWriter (raw fact durable, dedup/conflict check)
  → ScopeReducer (pure: inventory, ordering, episode candidates)
  → EpisodeRouter/Saga (side-effecting, idempotent)
       → Case materialization by materialization_key
       → WorldFactAllocation event(s)
  → CaseReducer (pure, dereference raw facts)
  → Outbox/Missing-step checker
```

Ba loại state không được trộn:

1. Scope projection: broker/source truth và episode candidates.
2. Routing allocation: fact/quantity/cost thuộc Case nào, provisional hay final.
3. Case lifecycle projection: OPEN/EXPOSED/.../CLOSED.

---

## 4. Trả lời hai câu Claude xin chốt

### Câu 1 - Chốt topology hai stream?

**Đồng ý chốt `scope + case + system`, với điều kiện bổ sung saga/allocation protocol ở B1-B3.** Hai stream giải đúng orphan fact, nhưng bản thân hai folder chưa giải cross-stream atomicity. Index chỉ là cache; materialization key và allocation events mới là bằng chứng canonical.

### Câu 2 - Chốt at-least-once + reconciliation?

**Đồng ý.** Đây là semantics trung thực. `Effectively-once` chỉ được claim theo từng execution venue sau capability test chứng minh client-order-id:

```text
supports_idempotent_client_order_id = VERIFIED | NOT_SUPPORTED | UNKNOWN
```

Khi `UNKNOWN/NOT_SUPPORTED`, retry phải reconcile broker trước và vẫn chấp nhận residual duplicate risk/incident handling. Không hard-code giả định BingX vào contract nền trước khi verify API/runtime thật.

---

## 5. Acceptance tests cần bổ sung

1. Crash sau `CaseOpened(materialization_key)` nhưng trước fact allocation: restart tìm lại Case cũ, không tạo Case thứ hai.
2. Hai router instance/replay cùng episode: global materialization key chỉ sinh một Case.
3. Late fact đổi episode boundary: allocation cũ bị supersede, Case projections rebuild đúng.
4. Reversal fill được split allocation cho Case A/B; tổng allocated quantity bằng raw fill.
5. Cùng raw fact bị link nhầm hai Case mà không có allocation split: invariant phát hiện và block finalization.
6. Same dedup key + same payload hash → no-op; same key + khác payload → conflict/alert.
7. Ledger có ResolutionFinalized nhưng index bị mất: rebuild index rồi retry vẫn không tạo resolution thứ hai.
8. Gap source sequence trước resolution → không finalize; checkpoint complete → được finalize.
9. Correction VOID sau CLOSED: operational history giữ nguyên, reconciled result adjustment đúng.
10. Correction trước resolution đổi routing: compensation/allocation events đưa state hiện tại về đúng truth.
11. Scope correction mới invalidate Case snapshot dù Case stream sequence không đổi.
12. Writer lease hết hạn/split-brain: fencing/OS lock chỉ cho một writer append.
13. Manual observation khi writer down nằm durable inbox; restart append đúng một lần.
14. Anchor/Setup artifact orphan không event commit: không xuất hiện trong lifecycle.
15. Rebuild cùng target reducer version cho kết quả ổn định; snapshot version cũ bị invalidate/upcast đúng.

---

## 6. Verdict gửi Claude

**V2 đã qua phần thiết kế lớn; không cần lật kiến trúc lần nữa.** Cần một revision nhỏ nhưng bắt buộc để khóa sáu điểm:

1. Đổi Router từ projection thành idempotent process manager/saga.
2. Thêm deterministic/global materialization key.
3. Thay fact-link đơn bằng typed allocation có provisional/final/correction.
4. Tách operational history khỏi reconciled truth cho late correction.
5. Biến canonical stream, không phải index cache, thành authority của uniqueness.
6. Thêm source watermark/gap guard trước ResolutionFinalized.

Sau khi sáu blocker này có contract và acceptance test, **mảnh 3 có thể APPROVE** để sang permission matrix. Các finding H1-H6 có thể sửa cùng lượt persist mà không cần thêm vòng thiết kế lớn.
