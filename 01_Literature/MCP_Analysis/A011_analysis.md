# Literature Analysis — [A011] Tool Learning with Large Language Models: A Survey

> **Labels:** **[SRC]** = stated in the paper (page or section given) · **[INT]** = our interpretation · **[?]** = missing or unclear
> **Role in Phase 1:** the conceptual foundation for agent-to-tool interaction, i.e. what MCP standardizes. It predates MCP and **does not mention MCP** (0 occurrences).

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A011 |
| Authors | Qu, C.; Dai, S.; Wei, X.; Cai, H.; Wang, S.; Yin, D.; Xu, J.; Wen, J.-R. (Renmin Univ.; Baidu; ICT-CAS) |
| Year / Venue | 2024 · *Frontiers of Computer Science* (review article, per the PDF header) · arXiv 2405.17935v3 (4 Nov 2024), 33 pp. |
| Peer-reviewed | Yes (journal). Volume and pages [?] |
| Date analysed | 2026-11-27 |
| Sections read | §1 (overview), §2, §4.1–4.3 (intros), §6.1–6.2 headings and text, §7 |

## 2. Research Objective
[SRC] A "comprehensive survey of tool learning with LLMs" based on "more than 150 papers", covering why tool learning matters and how it works (§7, p.23).

## 3. Problem Addressed
[SRC] The literature on tool learning is fragmented, and its definitions are "vague and inconsistent" (§2, p.5).

## 4. Methodology / Content
[SRC]
- **Definition of a tool** (quoting Wang et al. 2024): "a function interface to a computer program that runs externally to the LM, where the LM generates the function calls and input arguments" (§2, p.5). RAG is "a specific instance of tool learning" (p.5).
- **Four stages** (§4.1, Fig. 3, p.8–9):
  1. **Task planning**: decompose the question into sub-questions with dependencies and order (§4.2).
  2. **Tool selection**: either *retriever-based* (filter the top-k tools first) or *LLM-based*. Retrieval is needed because "real-world systems usually have a vast number of tools, rendering it impractical to incorporate the descriptions of all tools as input for LLMs due to the constraints related to length and latency" (p.9).
  3. **Tool calling**: extract parameters in the required format and handle errors (§4.4).
  4. **Response generation**: integrate the tool outputs (§4.5).
- **Two paradigms** (p.9): **one-step task solving** (plan everything upfront, no feedback) versus **iterative task solving** (adjust sub-tasks "progressively based on tool feedback").
- Benchmarks and toolkits (§5); challenges (§6).

## 5. Technologies & Protocols
Function calling, retrievers, ReAct-style iteration, ToolEval, ToolBench (referenced). **No protocol** (MCP or A2A) is discussed.

## 6. Evaluation
None (this is a survey).

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | Tool use follows a 4-stage pipeline: plan → select → call → respond | [SRC] | §4.1, p.8 |
| F2 | With many tools, putting every description into the LLM context is impractical (length, latency), so retrieval is used first | [SRC] | p.9 |
| F3 | Iterative (feedback-driven) tool use came after one-step planning and is now the dominant paradigm | [SRC] | p.9 |
| F4 | **High latency** is a key challenge: "even simple queries using ChatGPT with plugins can take 5 seconds". The authors recommend "enabling [LLMs] to better assess **when the use of tools is genuinely necessary**" | [SRC] | §6.1, p.22 |
| F5 | There is a lack of "rigorous and comprehensive evaluation" that considers "efficiency, precision, cost, and practicality holistically", with attribution of gains to individual stages | [SRC] | §6.2, p.22 |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | Predates MCP; no protocol-level view | [INT] | — |
| L2 | Single-agent only: delegation to other agents is not covered | [INT] | — |
| L3 | A survey: claims are aggregated from other works, not tested | [INT] | — |

## 9. Relevance to Our Project
- **RQs:** RQ1 (the conceptual model behind MCP), **RQ4**.
- [INT]
  1. **Vocabulary for describing what an MCP agent does internally.** MCP standardizes **stage 3 (calling)** and supports **stage 2 (selection)** through `tools/list` descriptions (A019). Planning (stage 1) and response (stage 4) are left to the host or LLM.
  2. **F4 is a direct precedent for our routing question** at the tool level: *deciding when a tool is genuinely needed*. Our C3 extends that question to a three-way choice: tool vs delegate to an agent vs coordinate several agents. Whether this extension is new must be checked in Phase 3.
  3. **F5** supports our evaluation design: report efficiency (time, tokens), precision (success) and cost together, and attribute the difference between C2 and C3 to the routing component alone.
  4. **F2** agrees with A025's measurement: exposing many tools costs context. This reinforces the tool-count confound noted in A025.
  5. **One-step vs iterative** is a design dimension for our agents. It should be held **constant** across configurations (e.g. all agents ReAct-style, iterative).
- **Relevance:** **Medium–High** (foundations).

## 10. Potential Research Gaps
[SRC→INT] An "awareness of when tool use is necessary" (F4) is named as future work. How that extends to agent delegation is not discussed.

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A018 | Extends | A018 moves from single-call to multi-tool orchestration |
| A025 | Empirically confirms F2 | Token and latency cost of large tool sets |
| A019 | Standardizes | Stages 2–3 via `tools/list` and `tools/call` |

## 12. Key Quotations
> "real-world systems usually have a vast number of tools, rendering it impractical to incorporate the descriptions of all tools as input for LLMs due to the constraints related to length and latency" (p.9)

> "It is essential to explore ways to reduce latency, such as enhancing the awareness of LLMs in tool utilization, enabling them to better assess when the use of tools is genuinely necessary." (p.22)

## 13. Questions for the Researcher
None.
