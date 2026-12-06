# Design Decisions: Routing Criteria, Candidate Designs, Recommendation, Novelty Check

> Phase 4. **Design only; nothing is implemented.** Labels: **[SRC: ID §]** = from literature · **[INT]** = our design reasoning.
> Inputs:
> - refined RQ and hypotheses H0–H5: [../03_Existing_Approaches/problem_formulation.md](../03_Existing_Approaches/problem_formulation.md)
> - novelty check of MasRouter and AgentOrchestra: [../01_Literature/Orchestration_Analysis/A036_A037_novelty_check.md](../01_Literature/Orchestration_Analysis/A036_A037_novelty_check.md)
>
> Contents:
> - Part A: routing criteria
> - Part B: candidate designs compared
> - Part C: recommendation
> - Part D: design decisions, explained one by one (deliverable 5)
> - Part E: novelty check
> - Part F: expected advantages and limitations (deliverable 6)

---

## Part A — Candidate routing criteria

The router must choose one of three **execution modes**:
- **M1, direct MCP:** the orchestrator calls the MCP tools itself.
- **M2, single A2A delegation:** the task goes to one specialist agent.
- **M3, multi-agent coordination:** the task is split across several specialists, in parallel or in sequence.

| Criterion | What it measures | Why it matters (evidence) | How it can be observed **before** execution | Use? |
|-----------|-----------------|---------------------------|---------------------------------------------|------|
| **C-a Capability coverage** | Which tools or agent skills are needed, and whether one tool set, one agent, or several agents cover them | Selection by capability is the protocols' own model [SRC: A019 tools; A020 §8]. Joint tool and agent ranking improves routing [SRC: A032 Table 1] | Retrieval over a joint index of tool descriptions and Agent Card skills [INT, method from A032] | **Yes, primary** |
| **C-b Task complexity** | The number of sub-goals and data sources | Drives the MCP/A2A crossover [SRC: A030 §5]; used by AgentMaster [SRC: A026 §3.1] | An LLM task profile (number of subtasks); keywords as the cheap alternative [SRC: A030 §3] | **Yes**, but derived from C-a and C-d, not from keywords |
| **C-c Expected execution cost** | Predicted tokens, latency and calls per mode | Fixed delegation overhead [SRC: A007 Table 1; A030 §6]; MCP context growth [SRC: A025 Fig. 5; A030 §5]; cost-penalised routing works [SRC: A034 §3.3; A036 Eq. 13] | A **calibrated cost model** per mode, as a function of the profile features [INT] | **Yes, primary** |
| **C-d Task dependencies** | Whether subtasks are independent (parallelizable) or sequential | Parallel dispatch reduces latency [SRC: A033 §2; A027 §2.1]; planning orders dependent subtasks [SRC: A011 §4.2] | The task profile outputs a small dependency graph (DAG) [INT] | **Yes** |
| C-e Context size / tool surface | How many tool schemas and results enter one context | Tokens grow with the tool count (8.3k → 233.3k per turn) [SRC: A025 Fig. 5]; context isolation is A2A's advantage [SRC: A030 §6] | The number of retrieved tools and the expected result volume [INT] | Yes, **as an input to the cost model (C-c)** |
| C-f Need for multi-turn state or clarification | Whether the task is long-running or needs `input-required` | A2A has native task state [SRC: A020 §3.4; A007 R3] | A profile flag | Yes, as a feasibility flag |
| C-g Trust and security of agents | Unverified skills, identity across hops | [SRC: A024 Table 2; A008 Table 8] | Not observable in our trusted lab | **No**: a threat to validity, out of scope |
| C-h Router confidence | How sure the profiler or retriever is | Confidence as a complexity signal [SRC: A034 §3.3] | Retrieval score margin, plus profile self-consistency [INT] | Yes, **only to trigger escalation or fallback** |

**Chosen criteria:** C-a, C-c and C-d as the core; C-b as derived (not keyword-based); C-e inside the cost model; C-f as a flag; C-h for fallback. C-g is excluded.

---

## Part B — Candidate designs compared

| ID | Design | How it decides | Prior art | Training data? | Router overhead | Adaptivity | Interpretability | Fit with our gap |
|----|--------|---------------|-----------|---------------|-----------------|-----------|------------------|------------------|
| **R0** | Static rules (workflow) | Fixed mapping, task type → agent(s) | A007, A029 | No | None | None | High | **Baseline C2** |
| **R1** | Keyword complexity heuristic | Keywords → simple (M1) / complex (M3) | **A030** | No | None (no LLM call) | None | High | **Baseline (replicates A030)** |
| **R2** | LLM-as-router (zero-shot prompt) | One LLM prompt over tool and skill descriptions picks the mode | A027, A026 | No | 1 LLM call per task | Medium | Low–Medium | Possible, but its accuracy is unmeasured in prior work (that is the gap) |
| **R3** | Retrieval-only routing | Joint tool/skill retrieval plus coverage thresholds | A032, A035 | No | An embedding lookup (cheap) | Low–Medium | High | Selects *what*, not *how much coordination*; no cost |
| **R4** | Learned router (supervised / RL) | A trained policy maximizes utility − λ·cost | **A034, A036** | **Yes** (labelled tasks) | A small model | High | Low | Strong, but needs training data we lack; heavy; reproducibility risk |
| **R5** | **Profile → cost-aware utility scoring, with a cascade fast path and calibrated online cost estimates** | Cheap retrieval features first; an LLM profile (subtasks and DAG) only when needed; score each mode by estimated success − λ·cost; escalate on failure | Combines A032 (retrieval), A034/A036 (utility − λ·cost), FrugalGPT-style cascade (cited in A018 §6.2.2), A033/A005 (retry and fallback) | **No** (calibration runs only) | 0 LLM calls on the fast path; 1 on the full path | Medium–High (estimates update with observed costs) | **High** (every score is logged) | **Best fit** |

### Comparison against what we need
| Requirement (from Phases 1–3) | R0 | R1 | R2 | R3 | R4 | R5 |
|-------------------------------|----|----|----|----|----|----|
| Chooses among **all three modes** (M1, M2, M3) | ✗ (fixed) | ◐ (M1/M3 only) | ✓ | ◐ | ✓ | ✓ |
| **Cost-aware** (H3) | ✗ | ◐ (implicitly) | ✗ (unless prompted) | ✗ | ✓ | ✓ |
| **Low overhead on simple tasks** (H4 risk) | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ (fast path) |
| **No training data needed** (feasibility) | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ |
| **Each decision is explainable and auditable**, which we need in order to measure routing accuracy (SQ2) | ✓ | ✓ | ✗ | ✓ | ✗ | ✓ |
| Robust to wording that hides complexity (H2) | ✗ | ✗ | ✓ | ◐ | ✓ | ✓ |
| Simple enough to implement and reproduce (master rule) | ✓ | ✓ | ✓ | ✓ | ✗ | ◐ |

---

## Part C — Recommendation

**Recommend R5, the "Cost-Aware Execution-Mode Router" (CAEM-Router)**, for Configuration 3.

Reasons:
- It is the only design that meets all the needs above without training data.
- It keeps **R0, R1 and R2 as baselines or ablations**, so we can answer SQ2 (routing accuracy) and SQ3 (router overhead) directly.
  - R2 (zero-shot LLM routing) becomes an **ablation**, "C3-LLM". This lets us test whether the scoring helps compared with simply asking an LLM.

**Resulting experimental set (to confirm in the methodology):**

| Config | Routing | Modes available |
|--------|---------|-----------------|
| C1 | none (MCP only) | M1 |
| C2 | R0 static rules | M2 / M3, predefined |
| C2-H | R1 keyword heuristic (A030 replication) | M1 / M3 |
| **C3** | **R5 CAEM-Router** | **M1 / M2 / M3** |
| C3-LLM *(ablation)* | R2 zero-shot LLM router | M1 / M2 / M3 |
| Oracle *(evaluation reference only)* | the best mode per task, measured after the fact | — |

C2-H and C3-LLM go beyond the three configurations originally planned in Phase 0. They follow from D019, the refined research question. **To approve (D023).**

---

## Part D — Design decisions (deliverable 5)

| # | Decision | Rationale | Evidence |
|---|----------|-----------|----------|
| DD1 | The router sits in the **orchestrator / host layer**, not inside either protocol | Neither protocol defines selection; MCP places orchestration in the host; A2A leaves selection to the client | A019 architecture; A005 §5.1.2; A008 Fig. 2 |
| DD2 | **Integration pattern P1**: specialists are A2A servers and use MCP for their tools. The orchestrator also holds MCP clients so that M1 is possible | P1 is the de facto pattern. A **true A2A+MCP stack** fills gap G3, which A030 did not cover | A028 §4; A020 App. B; A030 §6 |
| DD3 | **Same MCP servers and the same tool descriptions in every mode and configuration**; deterministic tool order | Removes description and order bias as confounds | A008 Table 8; A017 §5.1.3; A019 (deterministic order SHOULD) |
| DD4 | In M1 the orchestrator sees only the **retrieved tool subset** (top-k), not every tool | Controls the tool-surface confound and context bloat; C1 is run both with and without retrieval, as an ablation | A025 Fig. 5; A035; A032 |
| DD5 | **Joint index of MCP tool descriptions and A2A Agent Card skills**, with ownership links (tool → server, skill → agent) | Proven retrieval method; gives coverage features cheaply. *Explicitly reused, not novel* | A032 §2 |
| DD6 | **Score = P̂(success \| mode, features) − λ · Ĉ(mode, features)**, with λ set by the experimenter | The established utility − cost formulation, adapted to execution modes. λ makes the trade-off explicit and lets us sweep it | A034 §3.3; A036 Eq. 13 |
| DD7 | **Calibrated, not learned, estimates.** Ĉ and P̂ start from a **calibration set** (tasks kept separate from the test set) and are updated online with exponential moving averages | No training data is needed; reproducible; still adaptive. Avoids the data needs of A034/A036 | A034, A036 (contrast) |
| DD8 | **Cascade fast path:** if retrieval shows one capability covered by orchestrator-accessible tools with a high margin and no dependencies, choose **M1 with no LLM routing call** | Directly targets H4 (router overhead on simple tasks); cascade idea from model routing | A030 §6, Table 1 (Hybrid 10.6 s vs MCP 8.9 s); FrugalGPT via A018 §6.2.2 |
| DD9 | **The LLM task profile is called only on the full path.** It returns sub-goals, a dependency DAG and flags (multi-turn, clarification) | Complexity is derived from structure, not keywords, which addresses H2 | A026 §6; A030 §3 (keyword limits); A011 §4.2 |
| DD10 | **Mode feasibility constraints** (applied before scoring): M1 only if all needed tools are orchestrator-accessible; M2 only if one agent covers every capability; M3 needs ≥ 2 covering agents | Prevents impossible choices; coverage comes from DD5 | A020 §8; A032 |
| DD11 | **Bounded escalation:** if the chosen mode fails or exceeds its budget, escalate once (M1 → M2 → M3), with a depth limit and per-task timeouts | Robustness; guards against A2A delegation deadlock and the missing timeout from interrupted states | A024 Table 2 (#10, #11); A033 §2 (retry/replan); A005 §5.1.2 (fallback) |
| DD12 | **M3 runs DAG-ordered dispatch**: independent subtasks in parallel through concurrent A2A calls; dependent ones in sequence; synthesis by the orchestrator | Parallelism lowers latency; the star topology keeps it simple | A033 §2; A027 §2.1; A030 §3 |
| DD13 | **Every decision is logged**: features, scores for every mode, chosen mode, outcome, cost | Needed to compute routing accuracy against the oracle (SQ2) and misrouting cost | A027 §4 (gap: not measured) |
| DD14 | **No trust or security logic in the router** (lab agents are trusted) | Out of scope; recorded as a threat to validity | A024; A008 |

---

## Part E — Novelty check of the design

| Design element | Already established? | By whom | How we present it |
|----------------|---------------------|---------|-------------------|
| Routing simple → MCP, complex → A2A | **Yes** | A030 (heuristic), A026 | Baseline C2-H; cite it |
| Joint tool + agent (skill) index | **Yes** | A032 | "We reuse Tool-to-Agent Retrieval's joint index" |
| Utility − λ·cost routing objective | **Yes** | A034, A036 (also FrugalGPT/RouteLLM, cited in A018) | "We adapt this established formulation" |
| Choosing the collaboration mode / number of agents | **Yes** | A036 (modes), A027 (0/1/*k*), A026 | Cite; our modes differ (see the next row) |
| Cascade / fast path to avoid router cost | **Yes** (model cascades) | FrugalGPT (A018 §6.2.2) | Cite |
| Retry / fallback / escalation | **Yes** | A033, A005 | Cite |
| DAG-ordered parallel dispatch | **Yes** | A033, A027, A011 | Cite |
| **A decision space that crosses protocol boundaries**: direct MCP tool call vs **opaque** A2A agent(s) whose model and internals the router can't control, with a cost model that includes **protocol overhead** (card discovery, task lifecycle, schema tokens) | **Not found** in the 23 sources reviewed | — | Present as an **adaptation / integration**, *not* a new paradigm |
| **Measuring routing accuracy against an oracle, and misrouting cost**, for execution-mode routing in an A2A+MCP stack | **Not found** | (A027 §4 says it hasn't been measured) | The main **empirical** contribution (C2) |

**Conclusion [INT]:** the CAEM-Router is an **integration of established techniques**, applied to a decision space the literature has not evaluated. The claimed contributions stay **empirical** (C1–C4 in problem_formulation.md). The mechanism is not claimed to be novel.

---

## Part F — Expected advantages and limitations (deliverable 6)

### Expected advantages (hypothesised, to be tested)
| # | Advantage | Linked hypothesis |
|---|-----------|------------------|
| EA1 | Keeps MCP's speed on simple tasks through the fast path (no router LLM call) | H1, H4 |
| EA2 | Delegates or coordinates when context growth would make M1 expensive | H1, H3 |
| EA3 | More robust than keyword routing when the wording hides complexity, because the decision uses capability coverage and dependency structure | H2 |
| EA4 | An explicit, tunable success–cost trade-off (λ); a Pareto analysis is possible | H3 |
| EA5 | Fully logged decisions, so routing accuracy and misrouting cost can be measured (a contribution in its own right) | SQ2 |
| EA6 | No training data; reproducible with fixed seeds and a fixed calibration set | Master rule |

### Expected limitations (known in advance)
| # | Limitation | Mitigation / how it will be reported |
|---|-----------|--------------------------------------|
| EL1 | **Router overhead on the full path** (one profile LLM call) may cancel the gains on medium tasks | The fast path; measured explicitly (SQ3, H4) |
| EL2 | **Cost estimates for opaque A2A agents are approximate** (internals hidden) | Calibration plus online updates; estimation error is reported |
| EL3 | **Depends on description quality** (tools and skills are unverified text) | Identical, neutral descriptions; noted as a threat to validity [A024; A008] |
| EL4 | The calibration set biases the estimates toward its task distribution | Disjoint calibration and test sets; sensitivity analysis |
| EL5 | λ and the thresholds are hyperparameters, so results depend on them | Report a λ sweep and threshold sensitivity |
| EL6 | One LLM and one domain (master rule), so conclusions are conditional on them | Stated explicitly (cf. A025 F1, A030 L1) |
| EL7 | Star topology: specialists don't talk to each other | A design simplification [A027]; future work |
| EL8 | Localhost deployment may understate A2A network costs | Optionally inject latency; noted [A030 §6] |
| EL9 | **The mechanism is not novel**, only its application and evaluation | Framed honestly (Part E) |
