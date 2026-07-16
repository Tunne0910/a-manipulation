# Review Phase 1 · Mảnh 2/5 — State Machine (VÒNG 2)

**Ngày:** 2026-07-16
**Đối tượng:** draft **v2** (reality-first + 1-event-1-transition).
**Verdict:** sau khi fix 5 blocker + 2 edit → mảnh 2 approve được → sinh ra **v3**.
**Provenance:** review ngoài (AI reviewer), Mduc route vào; Cowork thẩm định + fold. Bản ghi verbatim để giữ trail v1→v2→v3. *(Ref dòng gốc trỏ attachment cục bộ đã lược.)*

---

## Các blocker còn lại

### 1. Chưa định danh được exposure episode/risk scope
State dựa vào "exposure trong risk scope", nhưng `Case` hiện không sở hữu `account_id + venue + risk_scope_id`. Nếu nhiều Case hoặc nhiều position cùng instrument, reducer chưa biết fill thuộc Case nào. Cần khóa invariant:
```
exposure_scope = account_id + execution_venue + venue_symbol + risk_scope_id
exposure_episode_id = identity của một chuỗi flat → exposed → flat
```
Không được tính exposure bằng net quantity đơn thuần; tài khoản hedge có thể net bằng 0 nhưng vẫn còn gross exposure.

### 2. `RESOLUTION_PENDING → EXPOSED` chưa phân biệt late-fill và lần vào mới
Cho quay lại `EXPOSED` khi thấy exposure khác 0, nhưng quy định lần vào mới phải là Case mới. Guard cần thêm:
- Cùng `exposure_episode_id` hoặc fill lineage cũ: quay lại Case cũ.
- Entry mới sau khi đã flat: materialize Case mới.
- Chỉ kiểm tra `exposure != 0` là chưa đủ.

### 3. Case counterfactual có thể đóng trong khi order vẫn đang hoạt động
Guard chỉ yêu cầu chưa exposed và không còn Setup sống. Nhưng Setup đã `CONSUMED` ngay khi Decision EXECUTE, trong khi order có thể vẫn `SENT/ACKNOWLEDGED` và chưa fill. Guard phải thêm:
```
no working order
no pending command
no unresolved fill
no live exposure
```
Nếu không, Case có thể CLOSED rồi order mới fill, tạo ra recovery incident hoàn toàn có thể tránh được.

### 4. Materialization mới chỉ xử lý world-fact có exposure khác 0
Chưa bao phủ: external action ngoài Case nhưng hiện đã flat; một exposure episode mở và đóng giữa hai lần watcher đọc; manual cancel/modify/close không tìm thấy Case; fill/reconciliation fact cho thấy episode đã kết thúc. P-H yêu cầu mọi world-fact có Case. Cần thêm materialization path sang `OPEN` hoặc `RESOLUTION_PENDING`, không chỉ `∅ → EXPOSED`. Dedup theo `world_fact_id` cũng chưa đủ: một episode có nhiều fill với ID khác nhau. Phải dedup/materialize theo `exposure_episode_id`.

### 5. Draft v2 đang mâu thuẫn canonical mảnh 1 v2.2
Quy định Case từng exposed luôn qua `RESOLUTION_PENDING`. Trong khi `system_contracts.md` hiện ghi "không-open-fact → skip PENDING" và deferred vẫn yêu cầu `LEARNED/CLOSED`. Khi approve mảnh 2 phải amend đồng thời: mô tả `CaseResolution`; quy tắc skip `RESOLUTION_PENDING`; enum terminal `LEARNED/CLOSED` thành `CLOSED + learning_outcome`; deferred section của mảnh 1.

## Hai chỉnh sửa quan trọng khác
- **Setup `CONSUMED` ngay khi Decision EXECUTE là hơi sớm.** Nên consume khi exposure thực sự mở; nếu order reject/no-fill, setup vẫn có thể còn hợp lệ. Chống execute trùng là trách nhiệm của Decision/Command idempotency.
- **`LESSON_APPROVED` hiện chỉ yêu cầu `lesson_proposal_id`.** Muốn thật sự "đóng vòng học", nên yêu cầu thêm `lesson_application_ref`/knowledge update, hoặc ghi rõ LessonProposal được approve nhưng lifecycle áp dụng lesson vẫn còn mở. `REJECTED` cũng cần tham chiếu proposal bị reject.

## Kết
Sau khi sửa 5 blocker trên, mảnh 2 có thể approve. Phần kiến trúc chính của v2 đã đúng hướng; các vấn đề còn lại chủ yếu nằm ở identity và reconciliation boundary — đây chính là nơi không nên để mơ hồ trước khi sang event schema.
