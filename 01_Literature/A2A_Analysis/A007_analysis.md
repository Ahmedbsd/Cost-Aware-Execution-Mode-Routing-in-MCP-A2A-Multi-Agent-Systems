# Literature Analysis — [A007] A Comparative Study of MCP and A2A for Inter-Agent Coordination in LLM-Based Systems

> **Labels:** **[SRC]** = stated in the paper (page or section given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A007 |
| Authors | Predoaia, I.; Vu, T. M.; Barmpis, K.; Kolovos, D.; García-Domínguez, A. (University of York) |
| Year / Venue | 2026 · arXiv 2607.23884v1 (cs.MA), 18 pp. Self-described "experience report" |
| Peer-reviewed | [?] Not stated |
| Funding | EU Horizon project MOSAICO (Grant 101189664) (p.15) |
| Artefacts | Code and prompts: https://doi.org/10.17605/OSF.IO/YWRFM (ref [9]) |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] "characterise how differing protocol abstractions shape the distribution of coordination responsibilities between protocol mechanisms and application-specific orchestration logic" (§1, p.3). The practical question is whether MCP can be reused for inter-agent coordination or whether A2A is needed (§1, p.3).

## 3. Problem Addressed
[SRC] Practitioners are repurposing MCP for agent coordination. "To the best of our knowledge, the existing literature has neither investigated the use of MCP for enabling inter-agent coordination nor provided an empirical comparison between MCP and A2A in this setting" (§1, p.3).

## 4. Methodology
[SRC]
- **Task:** generate an object-oriented domain model (Emfatic/EMF) from a natural-language prompt (§3.1, p.6).
- **Fixed workflow (Algorithm 1, p.7):** a *collaboration agent* (the orchestrator, no LLM) calls a *solution agent* (LLM, optionally ReAct with tools), then a *syntactic supervisor* (Java parser, no LLM), then a *semantic supervisor* (LLM, few-shot), with retries up to N. "the workflow used in this paper is fixed; computing collaborations on the fly is outside the scope of this work" (p.7).
- **MCP version of the system (§4.1, p.10):** each agent is an **MCP server exposing one tool** that wraps the agent's behaviour. "the root-level tool becomes nearly equivalent to the agent".
- **A2A version (§4.2, p.11):** task and context IDs persist throughout the workflow; `TaskStatusUpdateEvent` and `TaskArtifactUpdateEvent` carry progress; artifacts carry results.
- **LLM:** qwen2.5-coder:32b for the solution and semantic agents (p.11).
- **Validation set:** 30 prompts (10 straightforward, 20 more complex) (§5, p.12).
- **Requirements R1–R7:** discoverability, multi-part messaging, multi-turn, async/streaming, observability, interoperability, access control (§3.2, p.8–9). They are derived from surveys [A022, A005] and from industry partners.

## 5. Technologies & Protocols
MCP SDK, A2A SDK, Java + Python, Langfuse/OpenTelemetry observability, MCP Inspector, qwen2.5-coder:32b.

## 6. Evaluation
| Metric | MCP | A2A | Ref |
|--------|-----|-----|-----|
| Lines of code (cloc) | 1255 | 1898 (≈ +51%) | Table 1, p.14 |
| Coordination primitives | 4 | 10 | Table 1 |
| Coordination stages per interaction | 2 (transport init, tool invocation) | 6 (discovery, task creation, message dispatch, state progression, artifact propagation, completion) | §5.1, p.13 |
| Requirements met | 5 met, 1 partial (R5), 1 not met (R3) | 6 met, 1 partial (R5) | Table 2, p.15 |

[SRC] **Not measured:** success rate, latency and tokens. The study is explicitly "not … a benchmark or performance evaluation" (§1, p.3). [?] Results on the 30 prompts (e.g. how many were validated) are not reported in the text.

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | MCP *can* support inter-agent coordination "in constrained LLM-based systems" with a lighter implementation and lower coordination complexity | [SRC] | Abstract; §6 p.15 |
| F2 | With MCP, "conversational state management and task lifecycle handling must be implemented explicitly at the application layer" | [SRC] | §6 |
| F3 | A2A gives "richer native support for stateful, multi-turn coordination" but "substantially greater implementation and coordination complexity" (+51% LoC, 10 vs 4 primitives, 6 vs 2 stages) | [SRC] | §5.1; Table 1 |
| F4 | The key difference is **multi-turn, stateful task handling** (R3): native in A2A through `input-required`, absent in MCP | [SRC] | §5.2, p.15 |
| F5 | **Neither** protocol natively provides super-task IDs or tracing across a whole multi-agent collaboration (R5 partial for both) | [SRC] | R5, p.14 |
| F6 | The authors' future work: "dynamic, LLM-driven inter-agent coordination, in which coordination structures are synthesised or adapted at runtime rather than fixed a priori" | [SRC] | §6, p.15 |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | One narrow coordination pattern; "design observations rather than general claims" | [SRC] | Abstract; §6 |
| L2 | No performance metrics (time, tokens, success rate) | [SRC] | §1 p.3 |
| L3 | R3 was assessed from the spec, not exercised: "the implemented agents did not perform requests for clarification" | [SRC] | §3.2 R3, p.9 |
| L4 | **Spec-version issue [INT]:** the MCP evaluation cites the MCP "draft" authorization page (ref [10]). The 2026-07-28 MCP revision (A019) adds MRTR and a Tasks extension, which may partly change the R3 verdict. Its conclusions should be read against the MCP revision current at the time | [INT] | ref [10]; A019 changelog |
| L5 | Complexity is measured by LoC and counts of primitives and stages, which are proxies that depend on the SDKs | [INT] | Table 1 |

## 9. Relevance to Our Project
- **RQs:** RQ1, RQ2 (partly), RQ5 (by analogy).
- **Configurations:** C1 vs C2/C3.
- [INT]
  1. It is the **closest empirical comparison** to ours. It confirms the trade-off we intend to *quantify*: MCP is lighter, A2A gives native statefulness. A007 measured complexity only, so **our runtime metrics (time, tokens, calls, success) would fill its gap L2**.
  2. **Its future work (F6) is our topic**: adaptive coordination at runtime. This shows the direction is recognised as open *as of July 2026*. It is **not proof** that no one has done it; we still need the Phase 2–3 novelty check.
  3. **Design lesson:** A007 keeps the workflow fixed across protocols so that the protocol effect is isolated. We should likewise keep agent internals identical across C2 and C3, so that only the routing changes.
  4. Its "MCP server wrapping an agent" pattern is a **possible alternative design** for delegation, but it falls outside our planned C2/C3, which use A2A for delegation.
  5. **Metric idea:** "coordination stages per interaction" is a useful *structural* count to report alongside our A2A call counts.
- **Relevance:** **High**.

## 10. Potential Research Gaps
- [SRC → INT] Runtime selection of coordination structure (F6) is unexplored *in this paper*.
- [INT] No measurement of how protocol overhead affects latency and tokens.

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A019 / A020 | Uses (an earlier MCP revision) | The MCP verdict on R3 may need updating, see L4 |
| A005, A022 | Builds on | The requirements are derived partly from these surveys |
| A026 (AgentMaster) | Cites it as an MCP+A2A application (ref [36]) | Phase 2 |
| Phase 2 leads (cited by A007) | Not yet in our corpus | Li & Xie 2025 (arXiv 2505.03864); Jeong 2025 (arXiv 2506.01804; JIIS 31(3)); Tupe & Thube 2025 (IEEE SOSE) |

## 12. Key Quotations
> "the workflow used in this paper is fixed; computing collaborations on the fly is outside the scope of this work." (p.7)

> "A2A provides explicit protocol-level support for long-running tasks, task states, and input-required interactions, whereas MCP requires these aspects to be realised through explicit orchestration logic implemented in the application layer." (p.15)

## 13. Questions for the Researcher
- Should the three MCP+A2A integration papers cited by A007 (L&X, Jeong ×2, Tupe & Thube) be added for Phase 2?
