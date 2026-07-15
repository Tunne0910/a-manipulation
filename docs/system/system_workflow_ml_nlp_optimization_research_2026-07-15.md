# Research memo - system design, workflow, ML/NLP tối ưu cho project

Ngày: 2026-07-15

Phạm vi: nghiên cứu source ngoài để tối ưu hệ thống, workflow, framework, ML/NLP cho project hiện tại. Tài liệu này KHÔNG đưa nhận định thị trường, KHÔNG tạo tín hiệu mua/bán, KHÔNG thay vai trò Cowork đọc hướng thị trường.

## Đọc nhanh cho người low-tech

Nếu chỉ đọc 2 phút, hiểu project như một "phòng điều hành" có nhiều sổ tay, nhật ký, bảng theo dõi và chuông báo. Vấn đề chính không phải là thiếu thêm một AI thông minh hơn để đoán hướng thị trường. Vấn đề chính là cần làm cho phòng điều hành này ít quên việc, ít lệch file, dễ tra lại lý do, và dễ biết chỗ nào đang sống/chỗ nào đã cũ.

Thứ tự nên làm:

1. Gắn nhãn cho từng file quan trọng: file này dùng để làm gì, ai/script nào ghi, script nào đọc, bao lâu thì được xem là cũ.
2. Thêm máy kiểm tra lỗi đơn giản: thiếu cột CSV, JSON sai field, state quá cũ, memo có rồi nhưng journal chưa ghi.
3. Tạo một "sổ sự kiện" chung: mỗi lần watch level đổi, alert bắn, memo tạo, journal cập nhật thì ghi thêm một dòng append-only.
4. Làm công cụ hỏi đáp nội bộ có trích nguồn: hỏi "vì sao rule này tồn tại?" thì trả lời bằng link tới file/heading, không đoán.
5. Dùng NLP để nhắc thiếu thông tin trong memo/journal, không dùng NLP để quyết định mua/bán.

Nói ngắn gọn: tối ưu đúng là biến project thành hệ thống dễ kiểm tra và dễ nhớ, không biến nó thành máy dự báo giá.

## Kết luận ngắn

Bản chất vấn đề của project hiện không phải là thiếu một mô hình ML dự báo giá. Bản chất là một hệ thống quyết định người + AI có nhiều tri thức rải rác trong `docs/`, `logs/`, CSV, JSON state, dashboard và script chạy nền. Vì vậy tối ưu đúng là:

1. Biến tri thức rải rác thành hệ có contract: schema, owner, provenance, trạng thái sống/chết.
2. Biến workflow thủ công thành event ledger append-only có kiểm tra thiếu bước.
3. Dùng ML/NLP như lớp hỗ trợ tìm kiếm, trích xuất, kiểm tra chất lượng log, calibration và review, không dùng để sinh hướng lệnh.
4. Giữ local-first/file-first hiện tại, chỉ thêm database/read model khi có nhu cầu phân tích lặp lại rõ ràng.
5. Tăng observability cho chính hệ thống: freshness, data contract pass/fail, job health, missing-log alerts.

## Bản chất vấn đề

Project đang có 6 nút nghẽn thật:

- Tri thức phân mảnh: một phần ở `docs/`, một phần ở `logs/decision_log.md`, một phần ở `trade_journal.csv`, `no_trade_log.csv`, `mcp/decision_memos_log.json`, một phần ở state JSON sống.
- Contract còn nằm trong văn bản: nhiều schema đã được mô tả rất rõ trong docs, nhưng chưa có validator máy chạy đều đặn để báo "file này lệch contract".
- Workflow vẫn dựa vào trí nhớ người: đã có rule ghi decision/journal, nhưng chưa có watchdog cho "memo có rồi nhưng journal/decision_log chưa có".
- State sống và lịch sử chưa có một event spine chung: dashboard đọc state tốt, nhưng review dài hạn vẫn phải nối bằng tay qua nhiều file.
- ML/NLP có nguy cơ làm hỏng kỷ luật nếu dùng sai: dự án đã có bài học overfitting và pseudo-edge, nên ML chỉ được phép hỗ trợ retrieval/QC/calibration cho tới khi có protocol kiểm định riêng.
- UX cho người low-tech cần lớp tóm tắt: graph Mermaid kỹ thuật không đủ; cần dashboard và map "mở file nào để làm gì".

## Nguồn ngoài đã nghiên cứu

Ít nhất 20 nguồn, ưu tiên official docs, standards, hoặc paper.

| # | Nguồn | Ý chính dùng cho project |
|---|---|---|
| 1 | [Google SRE - Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/) | Alert phải bám triệu chứng và hành động được, không bắn nhiễu. |
| 2 | [Google SRE - Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) | Định nghĩa SLI/SLO cho hệ thống theo thứ người dùng thật sự cần. |
| 3 | [Google SRE - Postmortem Culture](https://sre.google/sre-book/postmortem-culture/) | Postmortem không đổ lỗi, tập trung học và sửa hệ thống. |
| 4 | [OpenTelemetry Observability Primer](https://opentelemetry.io/docs/concepts/observability-primer/) | Observability gồm khả năng hiểu trạng thái bên trong qua output. |
| 5 | [OpenTelemetry Signals](https://opentelemetry.io/docs/concepts/signals/) | Tách metrics, logs, traces; project nên có log/event rõ hơn, không chỉ file state. |
| 6 | [Azure - Background Jobs](https://learn.microsoft.com/en-us/azure/architecture/best-practices/background-jobs) | Job nền cần timeout, retry, logging, monitoring, không phụ thuộc UI. |
| 7 | [Azure - Retry Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry) | Retry phải phân biệt transient fault và lỗi thật. |
| 8 | [Azure - Circuit Breaker Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) | Khi dependency lỗi liên tục, dừng gọi để tránh lỗi lan. |
| 9 | [AWS Builders Library - Idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | Mọi ghi append/update cần idempotency key để retry không nhân đôi. |
| 10 | [Martin Fowler - Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html) | Dùng chuỗi event append-only làm nguồn sự thật, read model sinh lại được. |
| 11 | [Martin Fowler - Idempotent Receiver](https://martinfowler.com/articles/patterns-of-distributed-systems/idempotent-receiver.html) | Bên nhận phải nhận biết message trùng để xử lý an toàn. |
| 12 | [Temporal Workflows](https://docs.temporal.io/workflows) | Workflow bền vững cần event history, replay và deterministic steps. |
| 13 | [Airflow DAGs](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html) | DAG tốt khi có dependency rõ giữa job; hiện project chưa nhất thiết cần Airflow. |
| 14 | [Prefect Workflows](https://docs.prefect.io/v3/develop/write-flows) | Flow/task có retries, timeout, artifacts; phù hợp nếu Task Scheduler bắt đầu quá tải. |
| 15 | [Dagster Data Contracts](https://docs.dagster.io/guides/test/data-contracts) | Data contract là first-class, test schema phải nằm cùng pipeline. |
| 16 | [JSON Schema](https://json-schema.org/overview/what-is-jsonschema) | JSON state/memo cần schema máy kiểm tra được. |
| 17 | [Frictionless Data Package](https://specs.frictionlessdata.io/data-package/) | CSV/tabular data nên có mô tả resource/schema chuẩn. |
| 18 | [Great Expectations](https://docs.greatexpectations.io/docs/home/) | Expectation suite để kiểm tra chất lượng dữ liệu. |
| 19 | [Pandera](https://pandera.readthedocs.io/en/stable/) | DataFrame schema phù hợp CSV của project và Python/pandas hiện có. |
| 20 | [Pydantic Models](https://docs.pydantic.dev/latest/concepts/models/) | Runtime validation cho JSON/config/input/output của script. |
| 21 | [W3C PROV Data Model](https://www.w3.org/TR/prov-dm/) | Chuẩn hóa provenance: entity, activity, agent. Rất hợp để biết file nào do ai/script nào tạo. |
| 22 | [FAIR Principles](https://www.nature.com/articles/sdata201618) | Dữ liệu cần Findable, Accessible, Interoperable, Reusable. |
| 23 | [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) | Mỗi dataset lớn nên có "datasheet": nguồn, coverage, giới hạn, caveat. |
| 24 | [Model Cards](https://arxiv.org/abs/1810.03993) | Nếu có model ML/NLP, phải có mục đích, dữ liệu, metric, giới hạn, không dùng mơ hồ. |
| 25 | [scikit-learn Common Pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) | Chống data leakage, inconsistent preprocessing, random-state mơ hồ. |
| 26 | [scikit-learn TimeSeriesSplit](https://scikit-learn.org/stable/modules/cross_validation.html#time-series-split) | Time series phải split theo thời gian, không shuffle như dữ liệu độc lập. |
| 27 | [scikit-learn Probability Calibration](https://scikit-learn.org/stable/modules/calibration.html) | Dùng calibration curve/Brier-style thinking cho xác suất Cowork/CAL, không chỉ win/loss thô. |
| 28 | [Google Rules of ML](https://developers.google.com/machine-learning/guides/rules-of-ml) | Trước ML phức tạp cần baseline, pipeline, monitoring, feature discipline. |
| 29 | [Hidden Technical Debt in ML Systems](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) | ML tạo nợ kỹ thuật ẩn nếu thiếu boundary, monitoring, data dependencies. |
| 30 | [The Probability of Backtest Overfitting](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253) | Backtest tài chính rất dễ overfit; tối ưu nhiều chiến lược làm tăng xác suất edge ảo. |
| 31 | [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | AI cần quản trị rủi ro, scope, trustworthiness, evaluation. |
| 32 | [Microsoft HAX Toolkit](https://www.microsoft.com/en-us/haxtoolkit/) | Human-AI interaction cần rõ khi nào AI không chắc, con người kiểm soát gì. |
| 33 | [CRISP-ML(Q)](https://arxiv.org/abs/2003.05155) | ML process phải có quality assurance xuyên suốt, không chỉ train model. |
| 34 | [Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401) | RAG đúng vai trò: lấy nguồn ngoài/tri thức riêng để trả lời có căn cứ. |
| 35 | [Sentence-BERT](https://arxiv.org/abs/1908.10084) | Embeddings giúp semantic search nhanh hơn cho kho tài liệu. |
| 36 | [BEIR](https://arxiv.org/abs/2104.08663) | BM25 là baseline retrieval mạnh; dense retrieval không tự động tốt hơn. |
| 37 | [GraphRAG paper](https://arxiv.org/abs/2404.16130) | GraphRAG hữu ích cho câu hỏi toàn cục trên corpus, nhưng cần kiểm soát entity/summary. |
| 38 | [Microsoft GraphRAG docs](https://microsoft.github.io/graphrag/) | Cách triển khai graph-based retrieval/summarization khi corpus lớn. |
| 39 | [LlamaIndex docs](https://docs.llamaindex.ai/en/stable/) | Framework index/retrieval cho tài liệu riêng, hữu ích nếu build knowledge assistant. |
| 40 | [Haystack docs](https://docs.haystack.deepset.ai/docs/intro) | RAG pipeline dạng component, hợp khi cần production hóa retrieval. |
| 41 | [SQLite appropriate uses](https://www.sqlite.org/whentouse.html) | SQLite hợp cho local app/file-backed system, không cần server DB vội. |
| 42 | [Architectural Decision Records](https://adr.github.io/) | Ghi quyết định kiến trúc thành ADR để thấy rationale/tradeoff. |

## Kiến trúc tối ưu đề xuất

Không đổi trục chính của project. Thêm 4 lớp mỏng quanh hệ hiện tại:

```text
Lớp 1 - Contracts
  schemas/*.json, schemas/*.py
  validate CSV/JSON/state/journal/memo

Lớp 2 - Event spine
  logs/project_events.jsonl
  mọi event quan trọng có idempotency_key, source_file, timestamp, actor

Lớp 3 - Read models
  dashboard blocks, CSV summary, optional SQLite/DuckDB generated from files
  không thay source of truth

Lớp 4 - NLP/ML assistant
  local search/RAG with citations
  memo/journal linting
  calibration and process review
  không sinh hướng lệnh
```

## Khuyến nghị ưu tiên

### P0 - Làm ngay, ít rủi ro

1. Thêm schema và validator cho file sống.

   File nên có schema:
   - `watch_levels.csv`
   - `trade_journal.csv`
   - `no_trade_log.csv`
   - `mcp/context_snapshot_state.json`
   - `mcp/recent_swings_state.json`
   - `mcp/watch_levels_state.json`
   - `mcp/decision_memos_log.json`
   - `mcp/upcoming_events.json`
   - `mcp/asset_registry.json`

   Cách làm:
   - JSON dùng JSON Schema hoặc Pydantic.
   - CSV dùng Pandera hoặc Frictionless Data Package.
   - Tạo script `analysis/validate_project_contracts.py`.
   - Dashboard thêm block "Contract status": pass/fail, file lỗi, lý do lỗi.

2. Tạo `docs/project_inventory.yml`.

   Mục đích: một registry máy đọc được cho toàn bộ file active. Mỗi entry có:
   - `path`
   - `type`: doc, script, state, journal, data, output
   - `owner`: Cowork, Codex, script, Mduc
   - `write_policy`: append-only, generated, manual, read-only
   - `schema`
   - `source_of_truth`: true/false
   - `archive_policy`
   - `related_files`

   Đây là bản máy đọc của `project_map_for_humans.html` và `project_knowledge_graph.md`.

3. Tạo event ledger append-only: `logs/project_events.jsonl`.

   Không thay `decision_log.md`. Ledger này là spine máy đọc được. Ví dụ event:

   ```json
   {
     "event_id": "2026-07-15T08:00:00Z|decision_memo|xauusd|hash",
     "timestamp_utc": "2026-07-15T08:00:00Z",
     "event_type": "decision_memo_created",
     "asset": "XAUUSD",
     "actor": "Cowork",
     "source_file": "mcp/decision_memos_log.json",
     "related_files": ["watch_levels.csv", "no_trade_log.csv"],
     "idempotency_key": "decision_memo|2026-07-15T08:00:00Z|XAUUSD"
   }
   ```

   Giá trị: biết event nào đã xảy ra, event nào còn thiếu bước đóng-vòng, và sinh read model/dashboard dễ hơn.

4. Thêm missing-step checks.

   Các check cụ thể:
   - Có Decision Memo mới nhưng `mcp/decision_memos_log.json` chưa append.
   - Có Decision Memo/no-trade nhưng `no_trade_log.csv` chưa có dòng.
   - Có thay đổi system/rule nhưng `logs/decision_log.md` chưa có entry cùng ngày.
   - Có trade đóng nhưng `trade_journal.csv` chưa đủ 34 cột hoặc thiếu `process_grade`.
   - Có watch level fire hết nhưng chưa có level mới hoặc ghi nhận "không cần level mới".

### P1 - Tối ưu tri thức và workflow

5. Build local knowledge search trước, RAG sau.

   Thứ tự đúng:
   - Bước 1: lexical search/BM25 trên `docs/`, `logs/`, root docs, bỏ `archive/`.
   - Bước 2: chunk có ID ổn định: `path#heading#chunk_index`.
   - Bước 3: câu trả lời bắt buộc trả citation path + heading.
   - Bước 4: chỉ thêm embeddings/SBERT nếu lexical search không đủ.
   - Bước 5: GraphRAG chỉ dùng cho câu hỏi toàn cục kiểu "project hiện có những rule nào mâu thuẫn nhau?", không dùng cho câu hỏi cần số sống.

   Lý do: BEIR cho thấy BM25 vẫn là baseline mạnh; dense retrieval không tự động tốt hơn. Với project này, citation quan trọng hơn độ "mượt".

6. NLP linter cho memo/journal.

   Không để LLM tự quyết định nội dung. Dùng NLP/LLM như checklist:
   - Có What/When/Where/Why/How-to-apply chưa?
   - Có nguồn/file pointer chưa?
   - Có field `process_grade`, `outcome_reason`, `reality_vs_plan` chưa?
   - Có dấu hiệu HARK: giải thích sau khi biết outcome nhưng không trỏ thesis ban đầu?
   - Có tự động dùng từ cấm/khẳng định quá mức: "confirmed", "edge", "chắc chắn" khi N nhỏ?

   Output là warning để người xác nhận, không tự sửa journal.

7. Calibration dashboard cho Nhóm CAL.

   Với `mcp/decision_memos_log.json`:
   - Group theo `stated_probability`.
   - Count pending/win/loss/void.
   - Tính observed hit rate khi N đủ.
   - Plot calibration curve khi có đủ mẫu.
   - Khi N nhỏ, chỉ hiện "insufficient sample", không kết luận.

   Đây là ML/statistics đúng vai: đo calibration của quyết định người+AI, không tạo signal mới.

8. Read model bằng SQLite hoặc DuckDB, chưa cần database server.

   Source of truth vẫn là file. Tạo script build read model:
   - `build_read_model.py`
   - đọc CSV/JSON/log
   - validate schema
   - xuất `tmp/project_read_model.sqlite` hoặc DuckDB
   - dashboard/report đọc từ read model

   Lý do: SQLite hợp local app; thêm server DB lúc này làm tăng vận hành mà chưa giải quyết vấn đề cốt lõi.

### P2 - Chỉ làm khi project lớn hơn

9. Cân nhắc Prefect/Dagster nếu Task Scheduler quá nhiều.

   Điều kiện nâng cấp:
   - Có hơn 8-10 job định kỳ.
   - Job có dependency rõ: job B chỉ chạy khi job A pass schema.
   - Cần retry/timeout/artifact UI thống nhất.

   Không nên dùng Airflow/Temporal ngay:
   - Airflow mạnh cho DAG lớn, nhưng nặng cho local single-user.
   - Temporal mạnh cho workflow dài và durable, nhưng thừa nếu chỉ là polling/state writer.

10. Graph database chưa cần.

   Trước mắt dùng edge list:
   - `docs/project_graph_edges.csv`
   - `source,target,relation,reason,source_file`

   Nếu graph lớn và cần query phức tạp mới cân nhắc graph DB. Hiện vấn đề là clarity và provenance, không phải thiếu database graph.

## ML/NLP được phép và không được phép

### Được phép

- Search tài liệu có citation.
- Tóm tắt docs theo nguồn.
- Phát hiện thiếu field trong journal/memo.
- Gợi ý tag `bias_tags`, `outcome_reason`, `regime_tag`, nhưng phải có người xác nhận.
- Calibration report cho xác suất đã ghi.
- Clustering lesson/review để tìm pattern học tập, chỉ ghi là giả thuyết.
- Detect duplicate hoặc conflict giữa docs/rules.

### Không được phép nếu chưa có protocol riêng

- Dự báo hướng giá.
- Chấm setup tốt/xấu như một model tín hiệu.
- Tự nâng pattern journal thành rule giao dịch.
- Train model từ forward-log N nhỏ rồi dùng live.
- Dùng embedding similarity để nói "cơ chế này giống cơ chế kia nên áp dụng được".
- Backtest nhiều biến thể rồi chọn kết quả đẹp mà không có kiểm soát overfitting.

## Framework chọn theo bản chất vấn đề

| Nhu cầu | Chọn trước | Khi nào đổi |
|---|---|---|
| Validate JSON state/config | JSON Schema + Pydantic | Nếu schema rất nhiều version, thêm registry versioning. |
| Validate CSV/journal | Pandera hoặc Frictionless | Nếu cần expectation dashboard đẹp, thêm Great Expectations. |
| Job local định kỳ | Task Scheduler + health watcher hiện tại | Nếu dependency/retry/phân quyền phức tạp, thêm Prefect/Dagster. |
| Event history | JSONL append-only | Nếu query nặng, build SQLite/DuckDB read model. |
| Knowledge graph | CSV edge list + Markdown/HTML map | Nếu query graph phức tạp, mới cân nhắc graph DB. |
| Search docs | BM25/lexical first | Nếu recall kém, thêm SBERT embeddings/hybrid search. |
| RAG | Citation-first local RAG | Nếu hỏi câu toàn cục, thử GraphRAG trên docs/logs đã clean. |
| ML | Calibration/QC only | Chỉ xét signal model khi có protocol chống leakage/overfit riêng. |

## Roadmap triển khai đề xuất

### Sprint 1: Contract và inventory

Deliverables:
 - `docs/project_inventory.yml`
 - `schemas/json/*.schema.json`
 - `schemas/csv/*.schema.yml` hoặc `analysis/project_schemas.py`
 - `analysis/validate_project_contracts.py`
 - Dashboard block: contract status

Acceptance:
 - Chạy validator pass trên file hiện tại hoặc báo lỗi cụ thể.
 - Validator không sửa file.
 - Lỗi schema không làm `live_state_writer.py` chết.

### Sprint 2: Event spine và missing-step watcher

Deliverables:
 - `logs/project_events.jsonl`
 - `analysis/build_project_events.py`
 - `analysis/check_missing_workflow_steps.py`
 - Dashboard block: open loops

Acceptance:
 - Nếu memo mới thiếu journal/no_trade_log, check báo đúng.
 - Nếu system decision thiếu `decision_log.md`, check báo đúng.
 - Event có idempotency key, chạy lại không nhân đôi.

### Sprint 3: Knowledge search cho người dùng

Deliverables:
 - `analysis/build_knowledge_index.py`
 - `analysis/search_knowledge.py`
 - `docs/project_search_usage.md`

Acceptance:
 - Query "ai được ghi watch_levels_state.json" trả đúng file và heading.
 - Query "BTC có kế thừa XAUUSD không" trả đúng `decision_hierarchy.md`/`market_analysis_method_btc.md`.
 - Không trả lời nếu không có nguồn.

### Sprint 4: NLP linter và calibration

Deliverables:
 - `analysis/lint_decision_memos.py`
 - `analysis/lint_trade_journal.py`
 - `analysis/calibration_report.py`
 - `logs/calibration_report.md`

Acceptance:
 - Warning rõ, không tự sửa.
 - N nhỏ thì report ghi "insufficient sample".
 - Không sinh khuyến nghị hướng lệnh.

## Các anti-pattern cần tránh

- Thêm DB trước khi có schema và event spine.
- Thêm RAG trước khi có chunk/citation ổn định.
- Dùng GraphRAG để làm đẹp bản đồ nhưng không giải quyết missing log/schema.
- Train ML signal trên forward-log nhỏ.
- Để LLM tự viết lại journal sau outcome mà không khóa thesis ban đầu.
- Dashboard thêm quá nhiều số nhưng không có action.
- Tự động hóa decision thay vì tự động hóa kiểm tra workflow.

## Kết luận áp dụng cho project

Tối ưu đúng nhất là "hệ thống hóa tri thức và workflow", không phải "AI hóa phân tích". Project đã có lợi thế lớn: file-first, rõ owner, có dashboard, có state JSON, có log forward. Phần còn thiếu là máy kiểm tra contract và vòng đóng workflow.

Nếu làm theo thứ tự P0 -> P1, project sẽ được:

- Ít quên log hơn.
- Ít lệch schema hơn.
- Dễ onboard người mới hơn.
- Dễ hỏi lại "vì sao quyết định này tồn tại?" hơn.
- Dùng ML/NLP có kỷ luật hơn, phục vụ retrieval/QC/calibration thay vì tạo thêm edge ảo.

