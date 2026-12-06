# Literature Analysis — [A026] AgentMaster: A Multi-Agent Conversational Framework Using A2A and MCP Protocols

> **Labels:** **[SRC]** = stated in the paper (section given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A026 |
| Authors | Liao, C. C. (Stanford); Liao, D.; Gadiraju, S. S. (George Mason) |
| Year / Venue | 2025 · **EMNLP 2025 System Demonstrations**, pp. 52–72 (per the PDF footer); arXiv 2507.21105 |
| Peer-reviewed | Yes (demo track) |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] Present "a pilot study of AgentMaster, a novel modular multi-protocol MAS framework with **self-implemented** A2A and MCP" for multimodal information retrieval and analysis (Abstract).

## 3. Problem Addressed
[SRC] LLM-based MAS suffer from "static coordination, limited memory, and rigid communication". "very few applications exist where both protocols are employed within a single MAS framework" (Abstract; §1).

## 4. Architecture
[SRC] (§2–§3, Figs. 1–2)
- **Four components:** a unified conversational interface; a **Multi-Agent Center**; the protocols (A2A + MCP); a **State Management Layer** (vector DB + context cache that "maintain the MCP state").
- **Agent hierarchy:** an *orchestrator agent* (decomposes, delegates "based on their capabilities", handles errors, synthesizes), *domain agents* (SQL, IR, image; can have sub-agents) and *general agents* (open-domain fallback).
- **MCP ↔ A2A interaction:** "All agents communicate through the A2A protocol … Additionally, each agent is integrated with the MCP protocol" (§2.2). In the case study, "Each agent exposes an **MCP server endpoint** for standardized invocation" (§3.3).
- **Orchestration / routing (§3.1):** a **complexity assessment module** decides "whether a query requires multi-agent collaboration or can be handled by a single retrieval agent. **For simple queries, the Coordinator dispatches requests directly to an appropriate MCP client.** In contrast, complex queries trigger agent clients that dynamically coordinate multiple retrieval workflows." [?] *How* the complexity is assessed (LLM, rules, threshold) is **not described**.
- **Deployment:** Flask microservices, local and AWS; GPT-4o mini for every agent (§4).

## 5. Technologies & Protocols
Self-implemented A2A and MCP ("without relying on existing libraries such as Google's A2A SDK"), JSON-RPC, Flask, AWS, vector DB, GPT-4o mini, FHWA public datasets.

## 6. Evaluation
[SRC] (§4)
- Individual agents were evaluated in earlier work.
- 6 complex queries decomposed into 2–8 sub-questions (Table 1); each was verified by re-submitting the sub-questions on their own.
- 23 questions overall. G-Eval average 87.1 %; BERTScore F1 96.3 % (Table 2).
- A feature-level comparison of MAS-0, A2A-only, MCP-only and AgentMaster (Table 3) is **qualitative**.
- **No latency, token, cost or baseline measurements.**

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | A working A2A+MCP framework with a hierarchical orchestrator, domain agents and general agents | [SRC] | §2 |
| F2 | **Complexity-based routing:** simple → direct MCP client; complex → multi-agent coordination | [SRC] | §3.1 |
| F3 | High semantic-quality scores (G-Eval 87.1 %, BERTScore F1 96.3 %) on 23 questions | [SRC] | Table 2 |
| F4 | "occasional instances of **misclassifying single queries as complex** … resulting in incorrect responses" | [SRC] | §4.1; Limitations |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | Misclassification of complexity, leading to "unnecessary decomposition or incomplete responses" | [SRC] | §6 Limitations |
| L2 | LLM-as-a-judge bias; small test set (23 questions); "lacks established security safeguards" | [SRC] | §6 |
| L3 | The routing mechanism is not specified, so it is not reproducible from the paper | [INT] | §3.1 |
| L4 | No efficiency metrics and no baseline; Table 3's comparison is asserted, not measured | [INT] | Table 3 |
| L5 | Custom protocol implementations, so conformance with the official specs is unknown | [SRC] + [INT] | §1 |
| L6 | Factual slips: it says MCP was "announced in May 2024" and A2A "in May 2025" (A023: Nov 2024; A021: Apr 2025) | [INT], checked | §1 |

## 9. Relevance to Our Project
- **RQs:** RQ2, RQ4; novelty check.
- [INT]
  1. **A second prior instance of "simple → MCP, complex → multi-agent A2A" routing** (with A030). The *idea* behind our C3 is therefore established. Its **routing accuracy** was flagged as a problem (F4) but **not measured**.
  2. The architecture (orchestrator → domain agents, each with MCP) matches our C2/C3 design and can serve as a reference.
- **Relevance:** **High**.

## 10. Potential Research Gaps
[SRC→INT] Measuring and reducing routing (complexity) misclassification; efficiency evaluation of A2A+MCP routing.

## 11. Relation to Other Sources
A030 (the same routing idea, measured); A027 (orchestrator routing over A2A); A007 cites it as [36].

## 12. Key Quotation
> "For simple queries, the Coordinator dispatches requests directly to an appropriate MCP client. In contrast, complex queries trigger agent clients that dynamically coordinate multiple retrieval workflows." (§3.1)
