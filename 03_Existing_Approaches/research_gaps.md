# Potential Research Gaps (Phase 2 status)

> Phase 2 deliverable 4. Rule: **every gap must cite its evidence**, and **no gap is a novelty claim.** A gap here means "*not addressed in the sources reviewed so far*" (Phase 1: 10 sources; Phase 2: 5 sources + A007).
> Confidence: **High** = stated as open by ≥ 2 sources, or stated by 1 source and confirmed absent in all the others · **Medium** = stated by 1 source · **Low** = our inference only.
> **Status:** must be re-checked in **Phase 3** against orchestration and routing work, especially the leads from A018: Tool-to-Agent Retrieval (arXiv 2511.01854), Gradientsys (2507.06520), Confidence-Aware Routing (2601.04861), MCP-Zero (2506.01056).

## ⚠ First: what is NOT a gap
| Idea | Why it is not a gap | Evidence |
|------|---------------------|----------|
| Combining MCP and A2A in one architecture | Done in several frameworks (P1 pattern) | A026, A027, A029; A020 App. B |
| Comparing MCP-only, A2A multi-agent and a hybrid | Done, with 450 runs and statistical tests | A030 |
| Routing simple queries to MCP and complex ones to A2A | Done (heuristic and model-based) | A030 §3; A026 §3.1 |
| Showing that MCP is cheaper on simple tasks and A2A on complex ones | Measured once (crossover) | A030 §5 |
| LLM-based selection of agents from Agent Card skills | Done (0/1/*k* agents) | A027 §2.1 |

→ **Our originally planned C1/C2/C3 study, as framed in Phase 0, is largely covered by A030 + A026 + A027.** [INT]

## Gaps

| ID | Gap | Evidence it is open | Confidence |
|----|-----|---------------------|------------|
| **G1** | **Routing quality is not measured** in A2A+MCP systems: how often does the router choose the right mode, and what does a wrong choice cost? | A027 §4 ("success rates are not yet measured"); A026 §6 (misclassification observed, not quantified); A030 reports no router accuracy (INT) | **High** |
| **G2** | **Adaptive (non-heuristic) routing** between direct MCP execution and A2A delegation, e.g. LLM-based, learned or feedback-driven, evaluated against a heuristic router | A030 future work: "developing adaptive routing that explores the data crossover point"; A007 §6 future work: coordination "synthesised or adapted at runtime"; A018 §9.4 names "adaptive orchestration" as open (Phase 1) | **High**, but **Phase 3 must check** Tool-to-Agent Retrieval, Gradientsys and Confidence-Aware Routing first |
| **G3** | **Benchmarking a true A2A+MCP stack** (specialists using MCP tools) against MCP-only: A030's A2A arm used direct APIs | A030 §6 ("specialist agents … use direct API calls internally; in production, they could use MCP") | **Medium** (one source states it; no other source we reviewed fills it) |
| **G4** | **A three-way decision under one policy** (direct MCP tool / single-agent delegation / multi-agent coordination), compared on cost and success | Partly covered: A030 does direct vs multi-agent; A027 does 0/1/*k* agents but with no direct-tool option at orchestrator level (INT, LIM-13); A026 does simple vs complex. No reviewed source evaluates all three together (INT) | **Medium–Low** (an inference from absence; must be re-checked in Phase 3) |
| **G5** | **Tasks where architectures differ in success, not only in cost**: A030 had 100 % success everywhere | A030 §4 (zero failures) (INT); A011 §6.2 (Phase 1) calls for holistic evaluation of "efficiency, precision, cost" | **Medium** |
| **G6** | **Generalisation of the MCP/A2A crossover** to other models, domains and networked (non-localhost) deployments | A030 §6 and Conclusions (explicitly stated) | **High** (stated by the authors), but it is a *replication* gap, not a conceptual one |
| **G7** | **Fairness confounds** in MCP-only vs multi-agent comparisons: tool-surface size per agent, context isolation, parallelism | A025 Fig. 5 (Phase 1: schema tokens grow with tool count); A030 §6 (context isolation drives the crossover). Neither separates these factors (INT) | **Low–Medium** (inference) |
| **G8** | **Cross-protocol observability** (super-task tracing across A2A and MCP) | A007 R5; A028 §6.1 (3), §6.2 (3) | **High**, but outside our performance focus |
| **G9** | **Integrated A2A+MCP security / governance** (compounded risks, identity across hops) | A028 §6.1; A008 §8 (Ph.1); A024 Table 2 (Ph.1); A027 §4 (consent not enforced) | **High**, but out of scope (note in future work) |
| **G10** | **Semantic mapping from A2A tasks and skills to MCP tool parameters** | A028 §3.2, §4 (P2), §6.2 (1) | **Medium**, not in our scope |

## Candidate positioning for our study (to decide in Phase 3/4, NOT a claim) [INT]
Based on G1–G7, a defensible contribution could be:
> *"A controlled evaluation of **routing policies** (static / heuristic / adaptive) in a **true A2A+MCP stack**, measuring **both routing accuracy and end-to-end cost and success** on tasks designed so that architectures can fail differently, replicating and extending A030."*

This would draw on G1, G2, G3, G5 and partly G6. **It is an option to discuss, not a decision.** Its novelty depends on the Phase 3 check.

## Phase 3 re-check (2026-11-27) of the gaps above against A031–A035
| Gap | Result of the re-check | Evidence |
|-----|-----------------------|----------|
| G1 routing quality | **Still open.** A032 measures retrieval accuracy, not routing outcome in execution | A032 §3 |
| G2 adaptive routing | **Narrowed.** Adaptive, cost-aware routing *exists* for roles and model scales (A034) and for MCP tool scheduling (A033). It is still open for the **execution-mode** decision across MCP/A2A | A034 §3; A033 §2 |
| G3 full A2A+MCP stack benchmark | Still open | none of A031–A035 uses A2A |
| G4 three-way decision | Still open in the reviewed sources; residual risk from MasRouter and AgentOrchestra (not reviewed) | A034 baseline list; Phase 2 search snippet |
| "Joint tool + agent ranking" | **Closed (not a gap)**: done by Tool-to-Agent Retrieval | A032 |

→ The consolidated gap is stated in [problem_formulation.md](problem_formulation.md) §2.

## Questions for the researcher
1. Do you agree to **re-frame** the project from "is adaptive orchestration better?" (already partly answered by A030) to "**which routing policy, how accurate, at what cost, in a full A2A+MCP stack?**"
2. Should Phase 3 begin with the four routing leads from A018, which are the strongest threat to G2?
