# Dự án XAUUSD/forex — hệ thống nghiên cứu + giao dịch thủ công-AI

*Trang này cho người mới vào (kể cả người không phải Mduc) hiểu nhanh dự án là gì và bắt đầu ở đâu. Chi tiết điều hướng cho AI: xem `CLAUDE.md`.*

## Đây là gì

Một dự án **nghiên cứu định lượng + hệ thống bán-thủ-công** để giao dịch **vàng (XAUUSD)**, mở rộng sang **BTC**, với **vốn thật nhỏ (~$200)**. Không phải một EA "bấm nút ăn tiền". Bản chất là:

1. **Nghiên cứu evidence-first:** thử rất nhiều giả thuyết giao dịch, mỗi cái phải qua kiểm định thống kê nghiêm (placebo cùng domain, split-half, outlier-trim) trước khi tin.
2. **Kết luận cốt lõi (quan trọng, đọc trước khi kỳ vọng):** sau khi thử hàng chục hướng, **KHÔNG có "công thức" chỉ hướng (mua/bán) cơ học nào sống sót** trên vàng ở các khung đã thử. Cái sống sót chỉ là các tín hiệu về **biến động/thời điểm** (khi nào thị trường đáng tin), không phải hướng.
3. **Vì vậy hệ thống hiện tại =** con người + AI **đọc hướng trực tiếp** (không có rule thay thế), cộng một cơ chế **đo lường xem cái đọc đó có hơn tung đồng xu không** (gọi là "Nhóm CAL" — mỗi nhận định được gán xác suất rồi chấm đúng/sai theo thời gian).

Nói ngắn: dự án thành thật về việc **chưa tìm ra edge cơ học**, và tập trung vào **kỷ luật ra quyết định + đo lường** thay vì tự huyễn hoặc.

## Hệ thống chạy thế nào (luồng sống)

```
Máy Mduc (MT5 + Task Scheduler chạy 24/7 khi máy bật)
  → script ghi trạng thái mỗi 2-5 phút (giá, biến động, cấu trúc swing, cảnh báo mức)
  → dashboard system_status.html (xem nhanh) + file state JSON
  → AI (Cowork) đọc trạng thái → phân tích 4 tầng → ĐỀ XUẤT lệnh + xác suất
  → Mduc TỰ quyết định vào/không → ghi nhật ký (trade_journal / no_trade_log)
```
AI **không bao giờ tự đặt lệnh** (không có công cụ nào làm được, kể cả nếu muốn). Mọi script đọc thị trường là **CHỈ ĐỌC** (ngoại lệ duy nhất: 2 script đo slippage trên tài khoản DEMO, có 3 lớp guard).

## Bắt đầu đọc ở đâu

1. `docs/foundations/master_strategy_synthesis.md` — tổng hợp TOÀN BỘ (đọc cái này là hiểu bức tranh trong vài phút).
2. `docs/foundations/decision_hierarchy.md` — bản đồ khái niệm: các file nối với nhau thế nào.
3. `docs/method/market_analysis_method.md` — phương pháp đọc thị trường + ra đề xuất đang dùng.
4. `docs/system/system_architecture.md` — bản đồ kỹ thuật từng script/component.

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `docs/foundations/` | Nền tảng gốc — thị trường là gì, phương pháp trade là gì, tổng hợp chiến lược |
| `docs/method/` | Phương pháp đọc thị trường + đề xuất lệnh (cascade 4 tầng, 5 Giai đoạn, catalog cơ chế) |
| `docs/system/` | Kiến trúc hệ thống + quy tắc vận hành |
| `docs/research/` | Nhật ký nghiên cứu (khảo sát phương pháp, regime detection, thực thi BingX) |
| `logs/` | Kho append-only: decision_log (dòng thời gian quyết định), rule_corrections (rule từng sai), hypotheses_to_test (mọi test A→Z) |
| `data/` | CSV giá + vĩ mô (XAUUSD nhiều khung, DXY, real-yield, COT, tick...) |
| `analysis/` | Script test giả thuyết + tool tính toán (enumerator setup, leverage guard, cost gate) |
| `mcp/` | Script sống chạy trên máy (writer trạng thái, alert watcher, sampler) + state JSON |
| `archive/` | File lịch sử/đã thay thế — không cần đọc trừ khi tra cứu quá khứ |
| Gốc | Entry (`CLAUDE.md`, `thread_handoff.md`), log CSV sống, dashboard `system_status.html` |

## Nguyên tắc bất di bất dịch

- **Evidence-first:** không copy phương pháp có sẵn mà không kiểm chứng bằng dữ liệu thật.
- **Placebo cùng domain:** mọi Confirmed/Rejected phải so với baseline cùng loại, không chỉ so với ngẫu nhiên.
- **Không tự huyễn hoặc:** một hiện tượng "có thật về thống kê" nhưng quá nhỏ để vượt chi phí giao dịch = **Rejected như edge** (ghi nhận là hiện tượng, không dùng để vào lệnh).
- **Con người quyết định cuối:** AI phân tích + đề xuất; Mduc chịu trách nhiệm mọi lệnh.
