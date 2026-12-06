# Literature Analysis — [A029] A Study on the MCP × A2A Framework for Enhancing Interoperability of LLM-based Autonomous Agents

> **Labels:** **[SRC]** = stated in the paper (section given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A029 |
| Author | Jeong, C. (Hyper Automation Team, Samsung SDS) |
| Year / Venue | 2025 · arXiv 2506.01804, 12 pp. *(A related paper by the same author, "A Practical MCP–A2A Integration Framework…", appeared in J. Intelligence and Information Systems 31(3), per A007 ref [33]. It is not the same document [?])* |
| Peer-reviewed | [?] |
| Type | Technical analysis + implementation methodology + case study. **No quantitative evaluation** |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] "an in-depth technical analysis and implementation methodology" of A2A and MCP, exploring "how the two protocols can complement each other" (Abstract).

## 3. Problem Addressed
[SRC] "Prior studies have focused primarily on the features and applications of either A2A or MCP individually" (Abstract).

## 4. Architecture
[SRC] (§III)
- **Five-layer architecture (Fig. 3):** user interface; **agent management** (lifecycle, Agent Cards, coordination); **core protocol** (A2A + MCP); **tool integration** (MCP, JSON-Schema tool descriptions); security (OAuth 2.0).
- **Agent modules (§III.D):** an A2A communication module, an MCP tool module, the agent core (planning, decisions), a context manager and a security manager. Google ADK is suggested as an implementation route.
- **Case study (§IV.B), a stock information system:** LangChain + LangGraph. Specialized agents (price lookup, news, company status, analysis) communicate with A2A-style JSON messages through an **agent registry**; tools (`stock_data`, `web_scraper`, `financial_data`, `analysis_engine`) are reached through MCP.
- **Orchestration:** "The orchestrator agent analyzes user requests and calls appropriate agents **in sequence**" through a **LangGraph state workflow** (§IV.B.3), i.e. a predefined graph.

## 5. Technologies & Protocols
A2A (custom `A2AMessage` class), MCP, LangChain, LangGraph, Google ADK (suggested), yfinance and Alpha Vantage, OAuth 2.0.

## 6. Evaluation
None. Only code excerpts and descriptions.

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | A layered reference architecture for A2A + MCP | [SRC] | §III.A |
| F2 | The case study demonstrates *feasibility* of A2A agents using MCP tools under a LangGraph orchestrator | [SRC] | §IV.B |
| F3 | Future needs: "performance bottlenecks, **message routing**, and state management in systems with hundreds or thousands of collaborating agents" | [SRC] | §V.C |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | Long-term stability untested; one domain (stocks); security analysis "insufficient" | [SRC] | §V.B |
| L2 | No measurements of any kind | [INT] | — |
| L3 | **The A2A implementation is a custom JSON message class plus a registry**; conformance with the A2A spec is not shown | [INT] | §IV.B.1 |
| L4 | Quantitative claims are cited from secondary sources (e.g. "more than three times higher", "reduce agent development costs by up to 60%") without verification | [SRC] + [INT] | §IV.C |
| L5 | Orchestration is a fixed LangGraph workflow, so no adaptive routing | [INT] | §IV.B.3 |

## 9. Relevance to Our Project
- **RQs:** RQ2.
- [INT] A representative of the **static, workflow-defined orchestration** family. It is useful as a reference for our **C2 (static rules)**, not for C3. Its secondary statistics must **not** be cited as evidence.
- **Relevance:** **Medium** (architecture reference only).

## 10. Potential Research Gaps
[SRC] Message routing and state management at scale (§V.C).

## 11. Relation to Other Sources
Cited by A026 and A007 (A007 cites both Jeong papers). It is consistent with A028's pattern P1.

## 12. Key Quotation
> "The orchestrator agent analyzes user requests and calls appropriate agents in sequence to generate comprehensive responses." (§IV.B.3)
