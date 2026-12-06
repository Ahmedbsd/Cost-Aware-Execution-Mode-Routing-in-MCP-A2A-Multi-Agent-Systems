# Progress Tracker

**Current phase:** Phase 6 — Final paper → **complete draft assembled (`07_Paper/final_paper.md`), waiting for the researcher's review**
**Phases 1–4:** approved implicitly when the next phase was launched (D023–D025 treated as accepted)
**Phase 5:** done; 540 measured runs analysed (M4 accepted implicitly when Phase 6 was launched).

## Phase 6 Deliverables (2026-12-04)
| Deliverable | File | Status |
|-------------|------|--------|
| 12 sections (abstract, introduction, background, related work, problem, approach, methodology, results, discussion, threats, conclusion, availability) | `07_Paper/sections/00–11_*.md` | ✅ draft |
| Assembled paper (≈ 10.6k words, 6 figures incl. 2 Mermaid diagrams, 8 tables, 30 references) | `07_Paper/final_paper.md` | ✅ |
| Citation resolution, reference list, figure and table checks | `07_Paper/build_paper.py` → `verification_report.md`, `references/references.md` | ✅ 0 problems |
| ACM-format PDF (acmart sigconf, 14 pages; TikZ diagrams, ACM reference format) | `07_Paper/pdf/paper_acm.pdf`, built by `07_Paper/build_pdf.py` (`latex/paper.tex`) | ✅ |
| Project clean-up: uncited sources, unused Colab path, exploratory smoke runs, unused Gemini adapter, templates removed; bibliography verified (30 entries, all cited) | see decision log, clean-up note | ✅ |
| Open for the author | names, affiliation, venue, repository URL | ⏳ |

## Phase 5 Milestones
| Milestone | Content | Tests | Status |
|-----------|---------|-------|--------|
| **M1** | Experimental design frozen; dataset + tasks; 4 MCP servers; ToolBox; LLM adapters; ReAct agent; trace/metrics; evaluator; runner; **C1** | **13/13 passed** (`06_Experiments/evaluation/milestone1_test_report.txt`) | ✅ built · ⏳ approval |
| **M2** | 4 A2A specialists (a2a-sdk 1.3.1, A2A v1.0 JSON-RPC, Agent Cards) + A2A delegation client with metric merging + **C2** static orchestrator (rule table, M2 / fixed sequential M3 + synthesis) + failure handling | **21/21 passed** (`06_Experiments/evaluation/milestone2_test_report.txt`) | ✅ built · ⏳ approval |

### M2 verification log (2026-11-30)
| Check | Result |
|-------|--------|
| A2A JSON-RPC round trip, Agent Card served at the well-known path | ✅ |
| Specialist tokens and MCP calls merged into the orchestrator's run totals | ✅ test_agent_cards_and_delegation_metrics |
| C2 rules: calibration coverage 15/15 (after the D034 `margin` fix, calibration only) | ✅ |
| C2 M2 path (1 agent, no orchestrator LLM call) and M3 path (pipeline + synthesis) | ✅ ScriptedLLM e2e |
| Real-LLM C2 smoke (`_smoke/`, not analysed) | ✅ S01 (M2: 1 A2A, 1 MCP, 2.1 s net) · ✅ M01 (M3: 2 A2A, 2 MCP, 4.8 s net) · ✗ C01: first a 170 s A2A timeout (fixed, D035), then the **free-tier daily quota was exhausted** (D037) |
| Specialist crash / daily-quota stop / invalid-run marking | ✅ 3 new tests (D036) |
| **Blocking:** free-tier daily cap makes the measured benchmark infeasible | ⏸ D037 |
| **M3** | **C3** CAEM-Router (BM25 joint index, fast path, LLM profile, feasibility, P̂ − λ·Ĉ, DAG-parallel M3, escalation, calibration script) + **C2-H** (A030-style heuristic) + Ollama adapter + guards (D039, D041). C1-R and C3-LLM dropped (D033-R) | **31/31 passed** | ✅ built · ⏳ approval |

### M3 verification log (2026-11-30)
| Check | Result |
|-------|--------|
| Index ranks the relevant server; profile parsing and DAG levels; estimator fit, crossover shape, online update | ✅ unit tests |
| C3 fast path (no routing LLM call) · full path → M3 with 2 parallel + 1 dependent delegation · escalation M1→M2 · calibration end-to-end | ✅ ScriptedLLM e2e |
| C2-H heuristic: simple / comparison / policy / hidden-complexity cases | ✅ |
| Ollama installed (0.40.19), qwen2.5:3b and qwen3:4b pulled; adapter works over the real API | ✅ |
| Local model quality and speed on this laptop | ❌ medium/complex infeasible (D042); evidence in `raw_results/_smoke/C1/` |
| M4 | Measured runs (all configurations, interleaved) + analysis + figures | 31/31 re-run on Kaggle | ✅ done · ⏳ approval (D042-R–D047) |

### M4 run log (2026-12-03/04, Kaggle 2× T4, qwen2.5:14b, net timeout 300 s)
| Job | Content | Status |
|-----|---------|--------|
| select | Model selection on calibration split (D043/D045) | ✅ 14b chosen (8/15 vs 6/15) |
| rep1 | C3 calibration + C1, C2, C2-H, C3 rep 1 | ✅ C1 21/45 · C2 27/45 · C2-H 21/45 · C3 19/45 |
| rep2 | C1, C2, C2-H rep 2 | ✅ C1 17/45 · C2 27/45 · C2-H 21/45 |
| rep3 (version 1) | C1, C2, C2-H rep 3 | ✅ C1 19/45 · C2 22/45 · C2-H 24/45 (version 2 = accidental duplicate, not used, D047) |
| c3-rep23 | C3 reps 2–3 (rep-1 calibration reused) | ✅ C3 21/45, 20/45 |
| **Analysis** | `06_Experiments/analysis/analyze.py` → `analysis/results_summary.md`, `analysis/tables/*.csv`, `figures/fig1–4*.png` | ✅ 540 valid runs. Success: C2 56.3% · C2-H 48.9% · C3 44.4% · C1 42.2%. No pairwise difference significant after Bonferroni (best: C1 vs C2, p=0.028 raw / 0.17 adj.). C3 uses the fewest tokens (sig. vs C1 and C2-H). λ sweep and oracle routing accuracy **not run** (time) |
| Observation (not yet analysed) | C3 rep 1 routed 12/15 complex tasks to M1: in calibration, M3 solved 0/5 complex tasks, so the estimator learned that M3 does not pay off with this model. Not changed (no tuning on the test split) | 📝 for the analysis |

### M1 verification log (2026-11-30)
| Check | Result |
|-------|--------|
| MCP SDK 2.3.0 ↔ protocol 2026-07-28 over HTTP | ✅ live round-trip (`protocol: 2026-07-28`) |
| 16 tools discovered in deterministic order; actionable tool errors | ✅ (after a `ToolError` fix) |
| Metric counting (discovery vs tools/call vs A2A) | ✅ test_toolbox_discovery_and_calls_are_counted |
| ReAct step limit | ✅ |
| C1 end-to-end → JSONL with all metrics, success scored vs ground truth | ✅ (ScriptedLLM) |
| Wrong answer → failure | ✅ |
| Gemini adapter: request config (temp 0, seed 42, no auto function calling), tool-call parsing, token accounting | ✅ offline stub |
| Ground truth reproducible from frozen data | ✅ |
| Real-LLM smoke run of C1 (gemini-2.5-flash, 1 task/tier, `raw_results/_smoke/`, **not analysed**) | ✅ pipeline works with the real model. S01 ✓ (2 LLM calls, 1 MCP, 1.5 s); M01 ✓ (3 LLM, 2 MCP, 2.5 s net); C01 ✗, a genuine model error (applied reorder qty = level − stock instead of 2×level − stock per POL-01); ground truth and evaluator verified correct |
| Issues found by the smoke run, fixed | v1 API rejects tools → v1beta; thinking on by default → disabled; free-tier 429 → pacing + retry + net latency (D031, D032); tests 14/14 |
| Open | D033: request volume vs free-tier quota |

## Phase 4 Deliverables
| Deliverable | File | Status |
|-------------|------|--------|
| Novelty check: MasRouter, AgentOrchestra (D021) | `01_Literature/Orchestration_Analysis/A036_A037_novelty_check.md` | ✅ |
| 1. Proposed architecture | `04_Proposed_Approach/architecture.md` | ✅ |
| 2. Architecture diagram | `04_Proposed_Approach/diagrams/architecture.md` (Mermaid) | ✅ |
| 3. Routing decision workflow | `04_Proposed_Approach/routing_algorithm.md` §1 + `diagrams/routing_workflow.md` | ✅ |
| 4. Routing algorithm (pseudocode) | `04_Proposed_Approach/routing_algorithm.md` §3–4 | ✅ |
| 5. Design decisions (DD1–DD14) + 6 candidate designs compared | `04_Proposed_Approach/design_decisions.md` Parts A–D | ✅ |
| 6. Expected advantages & limitations + novelty check | `04_Proposed_Approach/design_decisions.md` Parts E–F | ✅ |

## Phase 3 Deliverables
| Deliverable | File | Status |
|-------------|------|--------|
| 5 analysis sheets | `01_Literature/Orchestration_Analysis/A031–A035_analysis.md` | ✅ |
| Review of 6 strategies + comparison + "what already exists" | `03_Existing_Approaches/orchestration_review.md` | ✅ |
| Research problem, gap, refined RQ, hypotheses, contribution | `03_Existing_Approaches/problem_formulation.md` | ✅ (proposed) |
| Gap re-check | `03_Existing_Approaches/research_gaps.md` (Phase 3 section) | ✅ |
| Matrix (20 rows), inventory, bibliography, research_questions.md | `01_Literature/`, `00_Project_Management/` | ✅ |

## Phase 2 Deliverables
| Deliverable | File | Status |
|-------------|------|--------|
| 5 analysis sheets | `01_Literature/Integration_Analysis/A026–A030_analysis.md` | ✅ |
| 1. Integration literature review | `03_Existing_Approaches/integration_review.md` | ✅ |
| 2. Architecture comparison table | `03_Existing_Approaches/architecture_comparison.md` | ✅ |
| 3. Limitations table | `03_Existing_Approaches/limitations.md` | ✅ |
| 4. Research gaps (evidence-based) | `03_Existing_Approaches/research_gaps.md` | ✅ |
| Matrix updated (15 rows), inventory, bibliography | `01_Literature/` | ✅ |

## Phase Status
| Phase | Name | Status | Approved |
|-------|------|--------|----------|
| 0 | Project setup | ✅ Done | ✅ Yes |
| 1 | MCP & A2A study | ✅ Done (10/10 core sources analysed) | ✅ Yes (implicit) |
| 2 | MCP + A2A integrations | ✅ Done (5/5 sources analysed) | ✅ Yes (implicit) |
| 3 | Orchestration approaches | ✅ Done (5/5 sources analysed) | ✅ Yes (implicit) |
| 4 | Proposed approach design | ✅ Done (CAEM-Router design) | ⏳ Pending |
| 5 | Implementation & experiments | ✅ Done (540 runs) | ✅ Yes (implicit) |
| 6 | Final paper | ✅ Draft assembled | ⏳ Pending review |

## Phase 1 Deliverables
| Deliverable | File | Status |
|-------------|------|--------|
| 10 analysis sheets (5 A2A + 5 MCP) | `01_Literature/A2A_Analysis/`, `01_Literature/MCP_Analysis/` | ✅ |
| Literature matrix (10 rows) | `01_Literature/literature_matrix.xlsx` (built from `.json`) | ✅ |
| MCP architecture, flow, capabilities, limitations | `02_Protocol_Study/MCP/mcp_architecture.md` | ✅ |
| A2A architecture, flow, capabilities, limitations | `02_Protocol_Study/A2A/a2a_architecture.md` | ✅ |
| Diagram 1: MCP | `02_Protocol_Study/architecture_diagrams/mcp_architecture.md` (Mermaid) | ✅ |
| Diagram 2: A2A | `02_Protocol_Study/architecture_diagrams/a2a_architecture.md` (Mermaid) | ✅ |
| Detailed comparison (26 dimensions + similarities) | `02_Protocol_Study/protocol_comparison.md` | ✅ |

## Task Log
| Date | Phase | Task | Output | Status |
|------|-------|------|--------|--------|
| 2026-11-27 | 0 | Set up the workspace, structure, management documents, templates and README | `00_Project_Management/`, `README.md` | Done |
| 2026-11-27 | 1 | Registered and retrieved 27 sources | `01_Literature/articles/`, `article_inventory.md`, `bibliography.bib` | Done |
| 2026-11-27 | 1 | Reduced the Phase 1 corpus to 5 + 5 (D014) | `article_inventory.md` | Done |
| 2026-11-27 | 1 | Analysed A017, A019, A025, A011, A018 (MCP side) | `01_Literature/MCP_Analysis/` | Done |
| 2026-11-27 | 1 | Analysed A020 (+A006), A007, A005, A024, A008 (A2A side) | `01_Literature/A2A_Analysis/` | Done |
| 2026-11-27 | 1 | Rebuilt the literature matrix (10 rows) | `literature_matrix.{json,xlsx}` | Done |
| 2026-11-27 | 1 | Wrote the protocol syntheses, 2 diagrams and the comparison table | `02_Protocol_Study/` | Done |
| 2026-11-27 | 1 | Logged decisions D014–D016 (corpus, metric definitions, fairness rules) | `decision_log.md` | Done |

## Open Issues (carried to Phase 2+)
- **Novelty risk:** A018 cites close prior work: Tool-to-Agent Retrieval (2511.01854), Gradientsys (2507.06520), Confidence-Aware Routing (2601.04861), MCP-Zero (2506.01056). These must be added and checked in Phase 3.
- **Phase 2 leads** from A007: Li & Xie 2025 (2505.03864); Jeong 2025 (2506.01804; JIIS 31(3)); Tupe & Thube 2025 (IEEE SOSE).
- **SDK support** for MCP 2026-07-28 (stateless, MRTR) and A2A v1.0.0 must be verified before Phase 5.
- Waiting for approval: D004–D007, D010–D016.
- Still to decide: the LLM provider and model, the budget, and the target venue or format for the paper.
