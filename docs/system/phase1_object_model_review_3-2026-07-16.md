# Review Phase 1 · Mảnh 1/5 — Object Model (VÒNG 3)

**Ngày:** 2026-07-16
**Đối tượng:** proposal **v2.1** (7 core + 5 cross-object invariant).
**Verdict:** `OBJECT MODEL APPROVED · PROCEED TO PHASE 1 · MẢNH 2 — STATE MACHINE` (sau khi vào 1 blocker + 2 clarification) → sinh ra **v2.2**.
**Provenance:** review ngoài (AI reviewer), Mduc route vào; Cowork thẩm định + fold. Bản ghi verbatim để giữ trail. *(Ref dòng gốc trỏ attachment cục bộ đã lược.)*

---

**Kết luận:** v2.1 gần như đã ổn. Năm amendment trước đã được xử lý đúng và kiến trúc không cần thiết kế lại. Tuy nhiên còn một blocker thật trước khi sang state machine, cộng hai chỗ cần làm rõ.

## Blocker: không ghi được hành động thủ công ngoài kế hoạch
Contract hiện quy định: `ExternalActionObserved.ref_decision_id` bắt buộc; observation chỉ tồn tại khi Decision là `EXECUTE`; `NO_ACTION/DEFER` không được có `ExternalActionObserved`.

Nhưng reality có thể là:
```
Decision = NO_ACTION → operator vẫn hành động
Decision = BLOCKED  → operator vẫn override ngoài system
Không hề có Decision/Setup → broker vẫn ghi nhận hành động thật
```
Đây chính là deviation system cần ghi trung thực nhất. Contract không được làm một sự kiện thật trở thành "không hợp lệ nên không ghi được".

**Amendment cần thêm:**
```
ExternalActionObserved.ref_decision_id = nullable
decision_link_status = MATCHED | CONTRADICTS | MISSING
```
Invariant:
```
NO_ACTION / DEFER / BLOCKED → không được có ActionCommand
Nhưng ExternalActionObserved LUÔN được phép ghi, vì nó là sự thật đã xảy ra.
Nếu CONTRADICTS hoặc MISSING → bắt buộc DeviationEvent → integrity_status = UNPLANNED
```
Cardinality nên đổi thành:
```
Decision(EXECUTE) 0..1 → ActionCommand
Case 0..N → ExternalActionObserved
ExternalActionObserved 0..1 → Decision
```
Đồng thời sửa mô tả object số 6: `ExternalActionObserved` sở hữu external fact, không phải "ý định external side-effect".

## Làm rõ 1: `RESOLUTION_PENDING` không nên nằm trong immutable Resolution
CaseResolution vừa có state `PENDING → finalize`, vừa được nói là immutable sau finalize. Cách sạch hơn:
```
Case.current_state = RESOLUTION_PENDING → chờ reconcile → tạo CaseResolution immutable đúng một lần
```
Không tạo CaseResolution mutable từ pending sang final. Với late correction: `ResolutionAdjustment.adjusts_resolution_id`. Dùng `supersedes_resolution_id` chỉ khi Adjustment chứa một bản thay thế đầy đủ; nếu chỉ là delta fee/funding thì từ `adjusts` chính xác hơn.

## Làm rõ 2: ARMED không đồng nghĩa có quyền ra Decision
Bảng owner hiện cho phép `scripted-armed` tạo Decision. Arming chỉ nên cấp quyền thực thi, không cấp quyền hình thành quyết định. Nên chốt:
```
Script chỉ được tạo Decision(EXECUTE) khi:
- SetupVersion đã được human approve/seal;
- trigger evaluation là deterministic;
- automation_policy_id cho phép đúng action đó.
Nếu không:
- script chỉ emit TriggerObserved;
- human/operator tạo Decision.
```
Điều này cũng giữ đúng role boundary hiện tại trong AGENTS.md.

## Source Of Truth
Attachment nói đã roadmap sync, nhưng roadmap trên disk vẫn còn D3 cũ và "~5 core". Khi persist contract, cần update roadmap trong cùng commit.

## Verdict
Sau khi thêm đường `UNPLANNED ExternalActionObserved` và chuyển `RESOLUTION_PENDING` thành Case state:
```
OBJECT MODEL APPROVED
PROCEED TO PHASE 1 · MẢNH 2 — STATE MACHINE
```
Các chi tiết `automation_policy_id`, idempotency scope gồm venue, và schema Adjustment có thể hoàn thiện ở mảnh permission/event/ID như roadmap dự kiến.
