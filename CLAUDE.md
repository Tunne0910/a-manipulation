# Bản đồ thư mục — đọc file này TRƯỚC, không đọc lần lượt mọi file

Dự án nghiên cứu + hệ thống thủ công+AI cho XAUUSD/forex (vốn thật $200, đòn bẩy 1:1000, Exness Standard). Gốc giờ CHỈ còn file entry (`CLAUDE.md`, `AGENTS.md`, `thread_handoff.md`, `README.md`) + log CSV sống + dashboard. Tài liệu gom vào `docs/` (foundations/method/system/research), nhật ký append-only vào `logs/`, code ở `mcp/`+`analysis/`, dữ liệu ở `data/`, lịch sử ở `archive/`. Dùng bản đồ này thay vì browse folder. (Reorg 2026-07-13.)

**🔄 Việc đầu tiên MỖI thread (đổi 2026-07-15):** đọc **`operating_state.md` trong project memory** (Cowork-owned, thay hoàn toàn Part B của handoff cũ) — trong đó có sẵn freshness ritual (dashboard `system_status.html` là nguồn đọc tin cậy, đối chiếu giờ UTC thật) + trạng thái sống. KHÔNG còn khối handoff dán tay; `thread_handoff.md` chỉ còn là pointer. Kiến thức nền trong `docs/` (mục 1 dưới) = đọc **on-demand** khi cần đúng phần đó, không phải nghi thức đầu thread.

**Lưu ý 2 memory store TÁCH BIỆT (thêm 2026-07-15):** `operating_state.md` nằm trong **Cowork project-memory**, KHÔNG sync sang memory của Claude Code (`~/.claude/projects/.../memory/` chỉ có MEMORY.md riêng) — Claude Code session sẽ KHÔNG tìm thấy file này và điều đó là bình thường, không phải lỗi. Session Claude Code làm việc từ prompt tự-chứa do Cowork soạn; chỉ dẫn "đọc operating_state.md" ở đoạn trên là dành cho Cowork.

## 1. Nền tảng gốc — on-demand (đọc khi cần hiểu sâu, KHÔNG bắt buộc đầu thread)

1. **`docs/foundations/master_strategy_synthesis.md`** — tổng hợp TOÀN BỘ dự án: mọi domain đã test (A→Z7b), tách bạch constraint EA-architecture vs sự thật thị trường, 24 phương pháp trade phổ biến, chiến lược cuối cùng. Đọc file này là đủ để hiểu bức tranh toàn cảnh trong vài phút.
1b. **`docs/foundations/decision_hierarchy.md`** (thêm 2026-07-09) — bản đồ KHÁI NIỆM: 5 cấp từ nhỏ nhất (Nhóm test thống kê) tới lớn nhất (hạ tầng hệ thống), + bảng đối chiếu mọi trục đánh số song song (Nhóm/Tầng/Giai đoạn/Mức/Mode/sl_type/Phase-cũ) để không nhầm lẫn. Đọc file này để biết CÁC FILE KHÁC nối với nhau thế nào trước khi đọc sâu bất kỳ file nào bên dưới.
1c. **`docs/foundations/market_first_principles.md`** (thêm 2026-07-10) — NỀN TẢNG GỐC của "nhận định thị trường": thị trường là gì, vì sao giá di chuyển (Kyle/Glosten-Milgrom — dòng lệnh mang thông tin thật = permanent/trending vs dòng lệnh thanh khoản-tồn kho = temporary/mean-reverting), phân rã actor (NHTW/CTA/MM/retail) theo thời hạn+loại dòng lệnh, đối chiếu lại TOÀN BỘ Confirmed/Reject cũ qua lăng kính "có actor thật đứng sau không". Đọc TRƯỚC `docs/method/market_analysis_method.md` — giải thích TẠI SAO cascade 4 tầng có ý nghĩa, không chỉ liệt kê PHẢI làm gì.
1d. **`docs/foundations/trading_method_first_principles.md`** (thêm 2026-07-10) — NỀN TẢNG GỐC của tầng CHIẾN LƯỢC (nối tiếp 1c): phương pháp trade là gì về bản chất (edge = kỳ vọng dương có cơ chế thật đứng sau, không phải rule đẹp), vì sao entry/exit/sizing/invalidation PHẢI cùng bám 1 cơ chế nguồn (Van Tharp, Kelly Criterion), giải thích lý do kỹ thuật đằng sau 4 lần thất bại tìm exit rule (Z2/Z3/Z4), vì sao KHÔNG dùng khung đóng gói sẵn (ICT/SMC — lõi liquidity sweep đã Reject dứt điểm trên chính dữ liệu XAUUSD, xem E1/G1), và lắp ráp cụ thể phương pháp bán-discretionary của dự án (entry=Tầng 3 người đọc, exit gắn cơ chế kích hoạt, sizing=checklist bằng chứng thay vì cảm tính). Đọc SAU 1c, TRƯỚC khi sửa `docs/method/phase2_conviction_risk_sizing.md`/`docs/method/phase3_position_management_debias.md`.
2. **`watch_levels.csv`** + `mcp/watch_levels_state.json` — trạng thái theo dõi SỐNG hiện tại (nếu có). `alert_watcher.py` chạy độc lập trên máy Mduc qua Windows Task Scheduler, không phụ thuộc chat có mở hay không — LUÔN kiểm tra 2 file này trước khi giả định "chưa có gì đang diễn ra". **Thêm 2026-07-09:** `mcp/context_snapshot_state.json` + `mcp/recent_swings_state.json` — cùng pattern, tự ghi mỗi 5 phút qua Task Scheduler `XAUUSD-LiveStateWriter` (độc lập `alert_watcher.py`), đọc trực tiếp thay vì soạn prompt nhờ Claude Code chạy tay. **Cập nhật 2026-07-13:** state đã mở rộng full ladder **D1/H4/H1/M30/M15/M5/M1** (7 khung) + render đủ trên dashboard — chỉ còn cần nhờ Claude Code khi cần khung KHÁC 7 khung này hoặc chi tiết bar/volume thô ngoài swing, xem `docs/system/system_architecture.md` mục 4b. **Dashboard viết lại shell v4 (2026-07-14):** sidebar + KPI + đồng hồ phiên + lịch tin (`mcp/upcoming_events.json`, Cowork-owned) + CAL, có dấu, self-contained — chi tiết mục 4h.
3. **`no_trade_log.csv`** (thêm 2026-07-08) — nhật ký quyết định KHÔNG vào lệnh, mở rộng Giai đoạn 4 (xem `docs/method/phase4_forward_log_review.md` mục 1b). Đọc để biết pattern "fail risk check vì SL cấu trúc quá rộng so với $200 vốn" có lặp lại thường xuyên không.

## 2. Đang vận hành thật — đọc khi cần đúng phần đó

| File | Nội dung |
|---|---|
| `docs/system/system_architecture.md` | Bản đồ HỆ THỐNG (không phải phân tích thị trường) — đầu vào/đầu ra/cơ chế từng script, watch_levels/state file, luồng dữ liệu end-to-end, rủi ro đã rà soát + trạng thái. Đọc trước khi sửa bất kỳ file `.py` hoặc thêm component mới |
| `docs/method/market_analysis_method.md` | Cascade 4 tầng (KHI NÀO/TRIGGER/HƯỚNG/XÁC NHẬN) — phương pháp đọc thị trường + ra đề xuất lệnh đang dùng. **Cập nhật 2026-07-12: contract memo mới (mục 5a/6) — bắt buộc xác suất chủ quan bucket 50-70% + kế hoạch quản lý tuyên-bố-trước theo tercile, cấm trung lập ngầm; đo calibration qua Nhóm CAL (`logs/hypotheses_to_test.md`), schema memo log +5 field.** **Cập nhật 2026-07-11: mục 8/8b/8c (toàn bộ nhánh scalping — sniper_micro/scalp_bidir/scalp_range_revert) ĐÃ ĐÓNG, Mduc quyết định quay lại DUY NHẤT swing-mode (mục 3a/3f/3g).** Hạ tầng tự động liên quan (`mcp/sniper_watcher.py`, `mcp/range_revert_watcher.py`, zone/log CSV) đã chuyển vào `archive/` — xem `docs/system/system_architecture.md` mục 6. Nội dung mục 8/8b/8c giữ lại làm lịch sử, không còn vận hành sống |
| `docs/research/market_regime_detection_research.md` (thêm 2026-07-10) — nghiên cứu lại "nhận định thị trường" từ đầu sau khủng hoảng `scalp_range_revert` (net_drift tự chế không phân biệt được gì). Khảo sát Variance Ratio Test (Lo-MacKinlay, có nền học thuật), Hurst exponent (rủi ro ước lượng chuỗi ngắn), Kaufman ER/Choppiness/ADX (chưa test). Test VR trên dữ liệu M1 thật: có phân biệt hướng nhưng OUTLIER-FRAGILE nghiêm trọng (giống bài học Z7) — KHÔNG đủ bằng chứng dùng ngay. Repo ngoài `HKUDS/Vibe-Trading` đã xem — không áp dụng được (không có XAUUSD/scalping). Đọc trước khi tiếp tục nghiên cứu regime detection |
| `docs/research/bingx_execution_research.md` (thêm 2026-07-11) | Nghiên cứu thực thi qua BingX GOLD-USDT futures thay Exness cho phần size/đòn bẩy (granularity mịn hơn 10 lần Exness min-lot) — GIỮ NGUYÊN MT5/Exness làm hạ tầng phân tích, chỉ đổi phần thực thi. Chưa dùng vốn thật, còn thiếu funding rate lịch sử thật + model chi phí đầy đủ trước khi triển khai — xem mục 7 file đó |
| `docs/system/system_design_review_2026-07-11.md` (thêm 2026-07-11) | Rà soát system design chuẩn cho `docs/system/system_architecture.md`: kết luận KHÔNG cần database ở quy mô hiện tại (đối chiếu tiêu chí DB vs CSV/JSON thật), nhưng phát hiện lỗ hổng thật đáng vá — "không ai theo dõi người theo dõi" (rủi ro #5/#11 cũ) có pattern chuẩn (dead man's switch, VD healthchecks.io free tier) chưa áp dụng. Đọc trước khi quyết định có thêm hạ tầng giám sát mới hay đổi kiến trúc lưu trữ |
| `docs/system/system_architecture_multi_asset_plan.md` (thêm 2026-07-11; **mục 6 ĐÃ QUYẾT 2026-07-12**) | Kiến trúc thêm BTC futures (vốn $200 riêng, tách XAUUSD) sao cho về sau thêm asset khác không lỗi: adapter pattern cho nguồn dữ liệu (MT5 vs REST API sàn), quy ước đặt tên `<asset>_` thay vì liệt kê thủ công, tách `market_analysis_method_core.md` (quy trình dùng chung) khỏi phần Confirmed/Rejected riêng từng asset, Task Scheduler job riêng theo LOẠI nguồn dữ liệu (không phải theo asset). Mục 6: chốt thực thi/sampling BingX BTC-USDT (funding 8h ≠ 4h GOLD), dữ liệu research Binance BTCUSDT perp qua data.binance.vision, poll 5 phút, hoãn bọc MT5Adapter. Đọc TRƯỚC khi giao Claude Code bất kỳ việc gì liên quan BTC |
| `docs/method/market_analysis_method_btc.md` (thêm 2026-07-12) | Khung phương pháp BTC — Tầng 1/2/4 RỖNG chờ bằng chứng riêng, nguyên tắc số 0: KHÔNG kế thừa Confirmed/Rejected từ XAUUSD |
| `logs/btc_hypotheses_to_test.md` (thêm 2026-07-12) | Hypotheses BTC: Nhóm 0-BTC audit PASS; Nhóm A-BTC ĐÃ CHẠY + duyệt 2026-07-12 — Confirmed: A1 range Mỹ/Á 1,35x, A2 volume 1,76x, A4a cuối tuần yên tĩnh, A4b tail cuối tuần thấp (ngược lo ngại gốc); Rejected: A3 (artifact ranh giới ngày), A5 (funding settlement thua placebo). Nhóm B-BTC (swing/fractal M15) duyệt 2026-07-12: B1 Confirmed (thực thi được trên $200, nút thắt là margin không phải granularity, sàn chi phí 1,4-2R), B2 bounce-sau-phá-đáy Confirmed-hiện-tượng/Rejected-khai-thác (0,4R < sàn chi phí, cùng họ E1/G1 XAUUSD), B3 hằng số tercile đã tính |

**Quy ước đặt tên đa-asset (rule 1 lần, thay cho liệt kê):** mọi file tiền tố `btc_` (hoặc `<asset>_` sau này) là bản sao vai trò 1-1 với file XAUUSD cùng tên gốc — hiểu vai trò/schema bằng cách trỏ về mục mô tả file gốc. Asset mặc định (không tiền tố) = XAUUSD, không đổi tên file XAUUSD nào đang chạy thật.
| `docs/method/phase1_pretrade_decision_framework.md` | Bối cảnh sống trước lệnh (session/regime/volume spike/mức tròn) |
| `docs/method/phase2_conviction_risk_sizing.md` | Mức conviction → risk% → công thức size lệnh trên vốn thật |
| `docs/method/phase3_position_management_debias.md` | Quản lý lệnh sau entry — debias disposition effect |
| `docs/method/phase4_forward_log_review.md` | Nhật ký forward-log (`trade_journal.csv`) — cách kiểm chứng quyết định thủ công |
| `docs/method/phase5_alerting_when_to_check_in.md` | Đặc tả gốc cơ chế cảnh báo (`alert_watcher.py` build theo đây, mới làm phần structural-level-watch) |
| `docs/method/confirmed_mechanisms_catalog.md` | Bảng tra nhanh Confirmed/Rejected theo nhóm |
| `docs/research/research_trading_methods_landscape.md` | Khảo sát 24 phương pháp trade phổ biến, có nguồn |
| `docs/foundations/definitions.md` | Glossary thuật ngữ dùng chung Cowork/Claude Code |
| `docs/foundations/concept_timeframe_explained.md` | Bản chất "timeframe" — vì sao/khi nào quan trọng |
| `logs/rule_corrections.md` | Nhật ký rule/giả định từng sai và cách đã sửa |
| `docs/system/working_rules.md` | Quy tắc vận hành cho AI (Cowork + Claude Code) trong project này |

## 3. Kho dữ liệu thô đầy đủ — CHỈ tra số liệu cụ thể, KHÔNG đọc hết

- `logs/hypotheses_to_test.md` (~200KB) — chi tiết từng nhóm test A→Z7b
- `logs/decision_log.md` (~200KB) — lịch sử quyết định theo ngày
- `docs/research/research_summary.md` — tường thuật lịch sử các nỗ lực xây chiến lược

## 4. `archive/` — ~47 file lịch sử, KHÔNG cần đọc trừ khi hỏi cụ thể về lịch sử cũ

- **Dọn 2026-07-13 (từ gốc → archive, bớt loạn gốc; nội dung KHÔNG mất):** `roadmap.md` (đã đóng), `ea_reject_reclassification_for_manual.md` (superseded bởi `docs/foundations/master_strategy_synthesis.md` Phần II), `skill_addendum_ket_hop_nhieu_domain.md` (đã build thành skill `market-truth`), `prompt_claude_code_live_state_writer_2026-07-09.md` + `prompt_claude_code_sniper_watcher_2026-07-09.md` (prompt cũ, kết quả đã absorb)

- `phase6_*`, `phase7_8_backtest_results.md`, `phase8b_*` — EA đầu tiên (GoldFadeBreakout) và NewsStraddleBreakout/LondonFix EA, cả 2 đã Reject dứt điểm
- `phase3b_*` — domain map ban đầu, đã absorb vào `docs/method/confirmed_mechanisms_catalog.md`
- `phase5_method_filter.md` — tự ghi "Proposed, cần duyệt", đã bị thay thế
- `plan_2026-07-05_next_steps.md`, `m15_m30_cost_first_and_signal_report.md` — báo cáo point-in-time đã cũ
- `real_cost_and_account_type_report.md`, `slippage_verification_report.md`, `spread_verification_report.md` — verify chi phí/execution, kết luận đã absorb vào `docs/research/research_summary.md`
- `research_findings_phase1_2.md`, `research_target_feasibility.md`, `research_timeframe_methods.md` — research nguồn ngoài giai đoạn đầu, đã absorb vào `docs/research/research_trading_methods_landscape.md`/`docs/method/market_analysis_method.md`
- **21 file `prompt_claude_code_*.md`** — prompt đã gửi 1 lần, kết quả đã absorb vào `logs/hypotheses_to_test.md`/`logs/decision_log.md`, không cần đọc lại
- **`prompt_research_xauusd_2026-07-08.md`** + **`research_report_tsmom_execution_chartpattern_2026-07-08.md`** (thêm 2026-07-08) — prompt gửi 1 AI research ngoài (TSMOM/gold, thực thi Exness quanh tin, chart pattern) + báo cáo trả về. Đã tự verify (đọc raw script + search nguồn), phát hiện vài sai lệch (HMR Exness, domain mismatch SHFE-vs-XAUUSD, caveat SWZ bị bỏ sót) — kết luận ĐÃ absorb có sửa lỗi vào `docs/foundations/master_strategy_synthesis.md` Phần III/IV, không cần đọc lại báo cáo gốc trừ khi muốn tra chi tiết

## 5. Thư mục con (cấu trúc sau reorg 2026-07-13)

- `docs/foundations/` — nền tảng gốc (master_strategy_synthesis, decision_hierarchy, market_first_principles, trading_method_first_principles, definitions, concept_timeframe_explained)
- `docs/method/` — phương pháp đang dùng: market_analysis_method (+ _btc), confirmed_mechanisms_catalog, phase1-5 (pretrade/conviction-sizing/position-debias/forward-log/alerting)
- `docs/system/` — hệ thống & vận hành: system_architecture (+ _multi_asset_plan), system_design_review_2026-07-11, working_rules, project_true_problem_diagnosis/_and_solution + system_workflow_ml_nlp_optimization_research (review 2026-07-15)
- `docs/research/` — nghiên cứu nguồn: research_summary, research_trading_methods_landscape, market_regime_detection_research, bingx_execution_research
- `logs/` — nhật ký append-only: hypotheses_to_test.md (+ btc_), decision_log.md, rule_corrections.md, trade_review_rollup.md
- `mcp/` — code sống (alert_watcher/live_state_writer/writer_health_watcher) + state json (context_snapshot/recent_swings/watch_levels/writer_health/decision_memos_log/upcoming_events/asset_registry)
- `analysis/` — script test giả thuyết + kết quả (A→Z7b, BTC), cost gate (bingx/btc), journal_io, trade_review_bayes
- `data/` — OHLCV thô (xauusd_*, btc_*) + samples (bingx_gold_samples, btc_market_samples)
- `archive/` — ~66 file lịch sử (xem mục 4)

## (Thêm 2026-07-13) Artifact mới — hệ học sau lệnh + kỷ luật xây artifact
- `logs/trade_review_rollup.md` + `analysis/trade_review_bayes.py` — cỗ máy tích luỹ note thành bài học (phase4 mục 4b); Bayesian win-rate + CI honest ở n nhỏ. KHÁC Nhóm CAL.
- `analysis/journal_io.py` — safe-append trade_journal (ép invariant newline + col-count, chống tái diễn lỗi CSV dính dòng). Dùng khi thêm dòng journal.
- `trade_journal.csv` giờ **34 cột** (6 field learning: bias_tags/outcome_reason/regime_tag/reality_vs_plan/process_grade/one_lesson).
- Skill **`system-design`** (đã đóng gói .skill) — lăng kính tự-vấn TRƯỚC khi build/sửa artig, bổ trợ `market-truth`. phase3 mục 1b: bài học chốt-non nạp dạng DEBIAS (không phải rule).
- **Dead-man's-switch (rủi ro #5) — ĐÃ VÁ 2026-07-13/14** (materialize 13/7: writer chết lặng khi máy ngủ, mù 1.5h). Kiến trúc cuối, quyết định **"không gì rời máy"**: **(1)** Lớp 1 chống-sleep XONG (`powercfg` standby/hibernate-timeout AC+DC=0). **(2)** `mcp/writer_health_watcher.py` + Task Scheduler `XAUUSD-WriterHealthWatch` (mỗi 5', Interactive-only) — bắt writer-chết-lúc-máy-THỨC (VD MT5 auth fail), popup local `MessageBoxW` hard-to-miss + beep; đọc-only 3 state file qua chính `_freshness_components()` của `live_state_writer.py` (DRY); verify đủ (a)–(g)+(c thật); cờ `--selftest` = nút thử-chuông. **(3)** Phát hiện máy-chết-TỪ-NGOÀI: CÓ Ý THỨC KHÔNG làm (drill 13/7: scheduled-cloud không có bridge → pull bất khả thi; heartbeat-out vi phạm nguyên tắc). Residual: máy chết hẳn (điện/crash/reboot) không cảnh báo chủ động, lưới = re-sync đầu phiên. Xem `docs/system/system_architecture.md` rủi ro #5 + decision_log 2026-07-13/14 + memory `project_dead_man_switch_resolution`.
