# CASE WORKSHEET v3 — evidence-refined, hai-tầng-theo-áp-lực

**Sửa từ v2 sau khi test với EVIDENCE NGOÀI** (lens #7: bài test có-thể-fail — và v2 fail 2 chỗ). Nguồn ở cuối.
**Evidence caveat:** các % cụ thể trong blog app (vd "80% bỏ journal") là số marketing chưa kiểm chứng → KHÔNG dùng làm fact; chỉ dùng **hướng định-tính** vì trùng nhiều nguồn độc lập + neo vào chuyên gia thật (Steenbarger; decision-journal lineage Duke/Mauboussin).

## Evidence đổi được gì
- **CONFIRM (giữ):** ghi thesis+invalidation TRƯỚC outcome giảm hindsight/outcome-bias; tách process≠luck ("resulting"); **review > ghi chép** (nơi tạo giá trị); invalidation = **con số** không phải vùng; catalyst-vs-dead-zone; đủ "why" để hiểu lại sau.
- **GAP → THÊM:** **confidence % lúc quyết định + calibration khi review** (decision-journal coi là cơ chế học lõi) — nối thẳng vào **CAL** dự án đã có (`mcp/decision_memos_log.json`).
- **CHALLENGE → SỬA:** friction = killer số 1 → **pre-commit phải <60s**. Tách 2 tầng theo áp-lực: tầng nhanh khi vào lệnh, tầng đầy đủ lúc rảnh. (v2 gộp hết vào MOMENT-1 = quá nặng để dùng live.)

---
## TẦNG 1 — PRE-COMMIT NHANH (<60s, điền LIVE trước khi vào → đóng dấu FROZEN)
*Đây là phần bias-reducing giá-trị-cao nhất và PHẢI nhanh, nếu không sẽ bị bỏ. 7 câu (edgeflo) + confidence, ánh xạ vào construct dự án:*
```
CASE <id> · <instrument> · scope <BingX GOLD-USDT> · <utc>
1. Market read (Tầng-3) có ăn hướng lệnh không?            → ...
2. Khớp một SETUP đã biết (không phải bịa)?                → ...   [feedback: don't manufacture]
3. INVALIDATION = con số chính xác (không phải vùng):      → <price>
4. Target + R:R:                                           → ...
5. Size cho stop này (tính, không nhắm): r(advisory)      → ... (risk THẬT = Mduc, không police)
6. Catalyst hay dead-zone?                                 → ...
7. Trong-plan? (không revenge/FOMO)                        → ...
CONFIDENCE %: <__%>  → nếu ≥60% ghi CAL (decision_memos_log); 50-55% KHÔNG vào mẫu chấm
DISPOSITION: EXECUTE | NO_ACTION | DEFER | (BLOCKED)
🔒 FROZEN @<utc>   (không sửa sau — accountability trail chống hindsight)
```
*NO_ACTION cũng FROZEN 1 dòng (đứng-ngoài là quyết định thật, cần review). Nếu guard đỏ mà vẫn vào = ghi override, không police.*

## TẦNG 2 — GHI & HỌC (lúc rảnh: trong lúc giữ / sau khi đóng)
Đây là tầng rigor của contract (không chặn việc vào lệnh):
```
② EVIDENCE snapshot (bổ sung chi tiết + nhãn OBSERVED|SUPPORTED|INFERRED|ASSUMED|UNKNOWN + source; capture_mode LIVE|POST_HOC)
③ ANCHOR (thesis) + SETUP(s) (scenario/trigger/exit-intent/expiry) — nếu cần tách nhánh

④ FILL/STATE LOG (append-only; STATE suy ra, không nhập tay):
   occurred_at(broker) | recorded_at | event(F1..) | fill_ref | side/qty/price/gross_after | reconciled_against | link(MATCHED|CONTRADICTS|MISSING) | →STATE
   (exposure đổi CHỈ khi fill/reconcile xác nhận — reality-first)

⑤ RESOLUTION (flat + reconcile): close_reason · linked_fills · frozen R-basis(equity_at_decision,initial_risk) · Track A R_gross · Track B net_usd · fee · funding · exit_price(riêng)

⑥ REVIEW (CỔNG — Steenbarger plan→act→review→refine; nơi tạo giá trị):
   - as_recorded vs as_reconciled (chỉ khi fill/fee/funding bị sửa) · counterfactual (giá sau thoát) ghi TÁCH
   - process_grade + **luck≠process** (thắng ≠ process đúng)
   - **CALIBRATION: confidence lúc vào (%) vs kết quả** — đúng/sai có khớp độ tự tin? (cơ chế học lõi)
   - learning_outcome: LESSON_APPROVED | NO_CHANGE | REJECTED | NEED_MORE_EVIDENCE
   - nếu APPROVED: lesson + **lesson_application_ref** (đổi rule/checklist/method ở ĐÂU) — Steenbarger "adjust process & practise"; tránh bài-học-chết
   → CLOSED
```

## Nối hệ sẵn có (strangler-fig, không parallel-build)
Tầng-1 confidence% → **CAL** (`decision_memos_log.json`). Tầng-2 → **trade_journal.csv** (34 cột đã có) + **rollup/Bayesian** (`trade_review_bayes.py`) đóng vòng học. Worksheet là **lớp điều-phối 1-case**, không thay 2 file đó.

## Case-boundary + episode (giữ từ review contract)
1 Case = 1 exposure-episode; long-rồi-flat-rồi-short = 2 Case (`follow_up_of_case_id`). Late fact sau terminal → recovery-Case, không reopen.

## Verdict (honest — lens #7 áp vào chính kết luận này)
v3 giờ **khớp evidence ngoài** về cái làm tool loại này được-dùng + hiệu-quả (pre-commit nhanh chống-friction, confidence-calibration, review-drives-change, process≠outcome). Đây là **thiết kế mạnh hơn**, KHÔNG phải bằng chứng nó chạy. **Operational-validity (chính Mduc có dùng nó live under-pressure không) vẫn CHỈ proven được prospectively** — chạy Tầng-1 <60s ở lần vào thật tới, qua các nhánh NO_ACTION/losing/deviation/2-episode. Chưa chạy = chưa proven.

---
**Sources:** [EdgeFlo pre-trade checklist (7 questions, <60s)](https://www.edgeflo.com/blog/pre-trade-checklist) · [TraderLens — why journals fail / friction & review](https://traderlens.app/en/blog/trading-journal-guide) · [Decision journals — pre-decision fields + confidence + resulting](https://transactionintelligence.net/decision-journals-the-missing-link-between-frameworks-and-results/) · [Steenbarger process-over-outcome, plan→act→review→refine (EBC summary)](https://www.ebc.com/forex/brett-n-steenbarger) · [Annie Duke — outcome bias/resulting](https://www.annieduke.com/overcoming-outcome-bias-how-to-improve-learning-decision-making-ft-annie-duke-ovul-sezer/)
