# Project knowledge graph — active project, excluding archive

Generated: 2026-07-15

Scope: this map covers the active project tree and intentionally excludes `archive/`, `.git/`, `__pycache__/`, and compiled cache files. Large generated outputs such as `analysis/*.htm` reports are represented as grouped output nodes instead of individual files.

Boundary: this file maps relationships between project knowledge, scripts, data, state files, and logs. It does not add market interpretation, trade direction, or new trading conclusions.

## 1. Concept Graph

```mermaid
flowchart TB
  project["Project: XAUUSD/forex research + manual-AI trading system"]

  subgraph foundations["docs/foundations — conceptual base"]
    master["master_strategy_synthesis.md\nmaster synthesis and source of the big picture"]
    hierarchy["decision_hierarchy.md\n5-level decision map"]
    marketfp["market_first_principles.md\nmarket mechanism lens"]
    methodfp["trading_method_first_principles.md\nwhat a trading method must contain"]
    defs["definitions.md\nglossary"]
    timeframe["concept_timeframe_explained.md\ntimeframe as sampling rule"]
  end

  subgraph method["docs/method — operating method"]
    catalog["confirmed_mechanisms_catalog.md\nconfirmed/rejected lookup"]
    mam["market_analysis_method.md\n4-layer market-reading cascade"]
    mambtc["market_analysis_method_btc.md\nBTC empty framework"]
    p1["phase1_pretrade_decision_framework.md\npre-trade context"]
    p2["phase2_conviction_risk_sizing.md\nconviction to risk sizing"]
    p3["phase3_position_management_debias.md\nposition management debias"]
    p4["phase4_forward_log_review.md\nforward-log review"]
    p5["phase5_alerting_when_to_check_in.md\nalerting and check-in triggers"]
  end

  subgraph research["docs/research — research memory"]
    rsum["research_summary.md\nlong-term research summary"]
    rmethods["research_trading_methods_landscape.md\n24 method landscape"]
    regime["market_regime_detection_research.md\nregime detection research"]
    bingxdoc["bingx_execution_research.md\nBingX execution research"]
  end

  subgraph system["docs/system — system contracts"]
    arch["system_architecture.md\ncomponent IO and runtime contracts"]
    multiasset["system_architecture_multi_asset_plan.md\nmulti-asset topology"]
    review["system_design_review_2026-07-11.md\nsystem design review"]
    rules["working_rules.md\nAI/project operating rules"]
  end

  subgraph logs["logs and live journals"]
    hyp["logs/hypotheses_to_test.md\nA-Z7b test ledger"]
    btchyp["logs/btc_hypotheses_to_test.md\nBTC hypothesis ledger"]
    dlog["logs/decision_log.md\nappend-only decision timeline"]
    rcorr["logs/rule_corrections.md\nrule corrections"]
    rollup["logs/trade_review_rollup.md\ntrade learning rollup"]
    tradej["trade_journal.csv\nactual trades"]
    notrade["no_trade_log.csv\nno-trade decisions"]
  end

  project --> foundations
  project --> method
  project --> research
  project --> system
  project --> logs

  hyp --> catalog
  btchyp --> mambtc
  catalog --> master
  rsum --> master
  rmethods --> master
  regime --> mam
  bingxdoc --> p2
  master --> hierarchy
  hierarchy --> mam
  hierarchy --> p1
  hierarchy --> p2
  hierarchy --> p3
  hierarchy --> p4
  hierarchy --> p5
  hierarchy --> arch
  defs --> mam
  marketfp --> methodfp
  methodfp --> mam
  timeframe --> mam
  rules --> arch
  arch --> p5
  p4 --> tradej
  p4 --> notrade
  dlog --> master
  rcorr --> rules
  rollup --> p4
```

## 2. Decision-Level Graph

This is the conceptual spine from `docs/foundations/decision_hierarchy.md`.

```mermaid
flowchart LR
  c0["Level 0: raw evidence\nGroups A-Z7b and BTC groups\nQuestion: was a mechanism verified?"]
  c1["Level 1: market assessment\n4 layers in market_analysis_method.md\nQuestion: what is the current context?"]
  c2["Level 2: mode\nCurrently swing-mode only\nQuestion: how is entry/SL/TP constructed?"]
  c3["Level 3: execution phases\nphase1 to phase5 docs\nQuestion: what happens before/during/after a trade?"]
  c4["Level 4: system infrastructure\nsystem_architecture.md\nQuestion: which script/file/job owns the data?"]

  c0 -->|"feeds constraints and allowed mechanisms"| c1
  c1 -->|"produces memo context, ceiling, trigger, invalidation"| c2
  c2 -->|"sets sl_type and construction style"| c3
  c3 -->|"creates log/state needs"| c4

  hyp["logs/hypotheses_to_test.md"] --> c0
  catalog["docs/method/confirmed_mechanisms_catalog.md"] --> c0
  mam["docs/method/market_analysis_method.md"] --> c1
  hierarchy["docs/foundations/decision_hierarchy.md"] --> c2
  phaseDocs["docs/method/phase1-5_*.md"] --> c3
  arch["docs/system/system_architecture.md"] --> c4
```

## 3. Live System Data Flow

```mermaid
flowchart TB
  mt5["MT5 terminal\nExness demo / read-only market access"]
  mcpserver["mcp/mt5_readonly_server.py\nMCP read-only tools"]
  contextcli["mcp/context_snapshot.py\nmanual context snapshot"]
  swingscli["mcp/get_recent_swings.py\nmanual recent swings"]
  writer["mcp/live_state_writer.py\nscheduled every 5 min"]
  alert["mcp/alert_watcher.py\nscheduled every 2 min"]
  health["mcp/writer_health_watcher.py\nlocal dead-man alert"]

  contextState["mcp/context_snapshot_state.json"]
  swingState["mcp/recent_swings_state.json"]
  watchCsv["watch_levels.csv"]
  watchState["mcp/watch_levels_state.json"]
  memoLog["mcp/decision_memos_log.json"]
  events["mcp/upcoming_events.json"]
  dashboard["system_status.html"]

  cowork["Cowork\nmarket interpretation and Decision Memo owner"]
  codex["Codex/Claude Code\nmechanical script execution and code changes"]
  mduc["Mduc\nfinal human decision"]

  mt5 --> mcpserver
  mt5 --> contextcli
  mt5 --> swingscli
  mt5 --> writer
  mt5 --> alert

  writer --> contextState
  writer --> swingState
  writer --> dashboard
  writer -. reads freshness .-> watchState
  writer -. reads latest memo .-> memoLog
  writer -. reads calendar .-> events

  watchCsv --> alert
  watchState --> alert
  alert --> watchState
  alert -->|"Windows toast / ntfy"| mduc

  health -. reads freshness via live_state_writer helpers .-> contextState
  health -. reads freshness via live_state_writer helpers .-> swingState
  health -. reads freshness via live_state_writer helpers .-> watchState
  health -->|"local popup/beep on stale writer"| mduc

  contextState --> cowork
  swingState --> cowork
  watchCsv --> cowork
  watchState --> cowork
  memoLog --> dashboard
  dashboard --> mduc
  mduc --> cowork
  cowork --> memoLog
  cowork --> watchCsv
  codex --> contextcli
  codex --> swingscli
  codex --> mcpserver
```

## 4. Research And Backtest Flow

```mermaid
flowchart LR
  subgraph data["data/ — raw and sampled data"]
    xau["XAUUSD OHLC and tick data\nxauusd_m1/m5/m15/m30/h1/d1, Dukascopy ticks"]
    macro["Macro/calendar data\nCPI, NFP, PPI, FOMC, jobless, retail sales"]
    cross["Cross-market data\nDXY, real yield, COT, VIX, WGC"]
    btc["BTC historical and funding data\nbtc_15m/1h/1d, btc_funding_binance"]
    samples["Live venue samples\nbingx_gold_samples.csv, btc_market_samples.csv"]
  end

  subgraph analysis["analysis/ — tools and tests"]
    fetchers["fetch_*.py and gen_*.py\ndata construction"]
    tests["test_group_*.py, test_ict_*.py, test_news_*.py\nhypothesis tests"]
    perm["permutation_test.py and placebo utilities\nstatistical controls"]
    costs["bingx_cost_gate.py, btc_cost_gate.py, leverage_guard.py\nexecution/risk gates"]
    enum["setup_enumerator.py\nfeasible setup menu"]
    outputs["results_*.txt, logs, reports *.htm\nresearch outputs"]
  end

  subgraph docsout["documentation outputs"]
    hyp["logs/hypotheses_to_test.md"]
    catalog["docs/method/confirmed_mechanisms_catalog.md"]
    rsum["docs/research/research_summary.md"]
    master["docs/foundations/master_strategy_synthesis.md"]
  end

  data --> fetchers
  data --> tests
  data --> perm
  samples --> costs
  tests --> outputs
  perm --> outputs
  outputs --> hyp
  outputs --> catalog
  outputs --> rsum
  catalog --> master
  rsum --> master
  costs --> enum
  enum -. consumes .-> state["mcp/context_snapshot_state.json\nmcp/recent_swings_state.json"]
```

## 5. Multi-Asset Runtime Graph

```mermaid
flowchart TB
  registry["mcp/asset_registry.json\nasset/component registry"]
  dashboard["system_status.html\nmulti-asset dashboard"]

  subgraph xau["XAUUSD"]
    xctx["mcp/context_snapshot_state.json\nsource: live_state_writer.py"]
    xsw["mcp/recent_swings_state.json\nsource: live_state_writer.py"]
    xwatch["mcp/watch_levels_state.json\nsource: alert_watcher.py"]
    xmethod["docs/method/market_analysis_method.md\nXAUUSD method"]
  end

  subgraph btc["BTC"]
    bsamples["data/btc_market_samples.csv\nsource: btc_market_sampler.py"]
    bctx["mcp/btc_context_snapshot_state.json"]
    bsw["mcp/btc_recent_swings_state.json"]
    bmethod["docs/method/market_analysis_method_btc.md\nBTC empty framework"]
  end

  registry --> dashboard
  registry --> xctx
  registry --> xsw
  registry --> xwatch
  registry --> bsamples
  xctx --> dashboard
  xsw --> dashboard
  xwatch --> dashboard
  bsamples --> dashboard
  xmethod -. asset-specific evidence only .-> xau
  bmethod -. does not inherit XAUUSD conclusions .-> btc
```

## 6. Ownership And Write Contracts

```mermaid
flowchart TB
  cowork["Cowork"]
  codex["Codex/Claude Code"]
  scripts["Scheduled/local scripts"]
  mduc["Mduc"]

  manual["Manual or Cowork-owned append/update files"]
  scriptOwned["Script-owned state/output files"]
  codeOwned["Code files"]
  readonly["Read-only inputs"]

  cowork --> manual
  mduc --> manual
  codex --> codeOwned
  scripts --> scriptOwned
  readonly --> scripts
  readonly --> codex
  readonly --> cowork

  manual --> wl["watch_levels.csv\nschema fixed: 5 columns"]
  manual --> memos["mcp/decision_memos_log.json\nappend-only memo log"]
  manual --> events["mcp/upcoming_events.json\nnews/calendar events"]
  manual --> tj["trade_journal.csv\nappend-only actual trades"]
  manual --> ntj["no_trade_log.csv\nappend-only no-trade decisions"]
  manual --> dlog["logs/decision_log.md\nrequired decision timeline"]

  scriptOwned --> wls["mcp/watch_levels_state.json\nonly alert_watcher.py writes"]
  scriptOwned --> ctx["mcp/context_snapshot_state.json\nonly live_state_writer.py writes"]
  scriptOwned --> sw["mcp/recent_swings_state.json\nonly live_state_writer.py writes"]
  scriptOwned --> dash["system_status.html\nonly live_state_writer.py writes"]
  scriptOwned --> samples["data/*_market_samples.csv\nonly sampler scripts append"]
  scriptOwned --> healthState["mcp/writer_health_watcher_state.json\nonly writer_health_watcher.py writes"]

  codeOwned --> mcppy["mcp/*.py"]
  codeOwned --> analysispy["analysis/*.py"]

  readonly --> data["data/*.csv/json"]
  readonly --> docs["docs/**/*.md"]
  readonly --> logs["logs/*.md"]
```

## 7. Active Inventory Summary

| Area | Active role | Representative files |
|---|---|---|
| Entry and orientation | Human/AI onboarding, handoff, current project stance | `README.md`, `AGENTS.md`, `CLAUDE.md`, `thread_handoff.md` |
| Foundations | Conceptual and epistemic base | `docs/foundations/master_strategy_synthesis.md`, `decision_hierarchy.md`, `market_first_principles.md`, `trading_method_first_principles.md`, `definitions.md`, `concept_timeframe_explained.md` |
| Method | Operating method and execution phases | `docs/method/market_analysis_method.md`, `phase1-5_*.md`, `confirmed_mechanisms_catalog.md`, `market_analysis_method_btc.md` |
| System | Component contracts and operational rules | `docs/system/system_architecture.md`, `system_architecture_multi_asset_plan.md`, `system_design_review_2026-07-11.md`, `working_rules.md` |
| Research docs | Long-term research memory | `docs/research/research_summary.md`, `research_trading_methods_landscape.md`, `market_regime_detection_research.md`, `bingx_execution_research.md` |
| Live runtime | MT5/BingX readers, writers, samplers, watchers | `mcp/mt5_readonly_server.py`, `live_state_writer.py`, `alert_watcher.py`, `writer_health_watcher.py`, `btc_market_sampler.py`, `bingx_market_sampler.py` |
| Live state | Current machine-readable state for dashboard/Cowork | `mcp/context_snapshot_state.json`, `recent_swings_state.json`, `watch_levels_state.json`, `decision_memos_log.json`, `upcoming_events.json`, `asset_registry.json` |
| Journals | Forward-log evidence for manual decisions | `trade_journal.csv`, `no_trade_log.csv`, `logs/trade_review_rollup.md` |
| Research data | Raw historical and sampled data | `data/xauusd_*.csv`, `data/dukascopy_xauusd_ticks_*.csv`, `data/dxy_m5.csv`, `data/cot_gold_weekly.csv`, `data/btc_*.csv`, `data/bingx_gold_samples.csv` |
| Research tools | Fetchers, tests, cost gates, reconstructors, enumerators | `analysis/test_group_*.py`, `analysis/test_news_*.py`, `analysis/permutation_test.py`, `analysis/bingx_cost_gate.py`, `analysis/btc_cost_gate.py`, `analysis/setup_enumerator.py` |
| Research outputs | Generated evidence outputs, grouped rather than individually mapped | `analysis/results_*.txt`, `analysis/*.htm`, `analysis/*_log.txt`, `analysis/*.csv` |

## 8. Maintenance Rules For This Graph

- Update this file when a new active component, state file, asset, or ownership contract is added outside `archive/`.
- Keep archived or disabled components out of the graph unless they remain referenced as history inside active docs.
- Keep generated report files grouped unless an individual report becomes an active source of truth.
- Do not use this graph to infer trade direction, conviction, or setup validity; it is a project-structure map only.
