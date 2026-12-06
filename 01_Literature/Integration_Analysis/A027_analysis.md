# Literature Analysis — [A027] EREBOTS 4.0: A framework for conversational assistants with A2A agents and MCP tools

> **Labels:** **[SRC]** = stated in the paper (section given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A027 |
| Authors | Pacioni, E.; Calvaresi, D.; Coman, A. C.; Jaggi, I.; Crocetti, V.; Manzo, G.; Schumacher, M. (HES-SO Valais-Wallis; U. Extremadura) |
| Year / Venue | 2026 · arXiv 2610.36221v1 (cs.MA). A software-paper format ("Required Metadata", code-metadata table) |
| Peer-reviewed | [?] |
| Code | github.com/aislab-hevs/erebots4.0, v1.0.0, MIT |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] An open-source framework that "composes specialists over A2A and MCP", so that routing strategies and delegation policies become "things a researcher can change one at a time and measure" (§1, contributions C1–C3).

## 3. Problem Addressed
[SRC] "each study rebuilds the same infrastructure, and results are hard to replicate"; common toolkits (LangGraph, CrewAI, AutoGen, ADK) leave the substrate to the researcher (Abstract; §1).

## 4. Architecture
[SRC] (§2.1, Fig. 1)
- **The flow of one turn:** message → context loading → **LLM planning** → **A2A delegation** → **MCP tool calls** → streamed answer → persistence.
- **Registry:** `agents.yaml` lists one URL per agent. The orchestrator fetches each **Agent Card** (name, description, skills, endpoint).
- **Routing:** "A routing prompt presents these capabilities to the orchestrator's LLM, together with recent conversation turns." The selected names are validated against the registry and "bounded by a configured maximum"; **an empty selection gives a direct response from the orchestrator.**
- **Delegation:** with one specialist, the orchestrator relays the stream. With several, it makes **concurrent A2A calls**, each specialist being told the others' responsibilities; the results are synthesized by an extra LLM call or concatenated.
- **Topology:** "Specialists do not call one another. The orchestrator holds the only A2A client, and the interaction graph is a **star**."
- **Tool access:** each specialist (`BaseSpecialist`) does **MCP discovery** and runs "a bounded cycle of model calls, tool invocations, and tool results". "Its A2A skills say what it can be asked for, and its MCP tool schemas say what it can execute."
- **Clarification:** `ask_user` puts the A2A task into `input-required`; on resume the orchestrator bypasses routing after checking ownership and expiry.
- **Security:** Keycloak OIDC, service-account tokens for A2A and MCP routes, `prepare_tool_args` pins `user_id` (§2.2).

## 5. Technologies & Protocols
Python 3.13, FastAPI, **official a2a-sdk 1.1.2 (A2A v1.0)**, **mcp 1.29.1**, OpenAI-compatible LLM APIs, SQLAlchemy, Keycloak, SSE, Docker (Table 1; §2.3).

## 6. Evaluation
[SRC] (§2.3)
- 567 automated tests with **stubbed model calls**.
- The official **A2A TCK** reports no failures at MUST, SHOULD or MAY level; 97 requirements passed (union of two runs).
- **No measurement of routing quality, latency or tokens.**

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | A spec-conformant A2A + MCP stack: an orchestrator routes over A2A to specialists that use MCP tools | [SRC] | §2.1 |
| F2 | **LLM-based routing** over Agent Card skills, selecting 0, 1 or *k* agents per turn (0 = direct answer, *k* = concurrent fan-out) | [SRC] | §2.1 |
| F3 | Partial-failure tolerance: "A failing call removes one contribution and leaves the rest" | [SRC] | §2.1 |
| F4 | A2A TCK conformance: 97 requirements, no failures | [SRC] | §2.3, Table 2 |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | "**routing and the decision to ask the user depend on the model, and their success rates are not yet measured**" | [SRC] | §4 |
| L2 | Specialists do not negotiate; no specialist-to-specialist calls (star topology) | [SRC] | §2.1; §4 |
| L3 | Consent flags are stored but not enforced; one queued clarification per fan-out; replicas not coordinated | [SRC] | §4 |
| L4 | Concurrent specialists cannot see each other's updates within a turn | [SRC] | §2.1 |
| L5 | **The orchestrator cannot call MCP tools itself**: its choice is "direct LLM answer" vs "delegate", not "direct tool execution" vs "delegate" [INT, from the routing description; to confirm in the code] | [INT] | §2.1 |

## 9. Relevance to Our Project
- **RQs:** RQ2, RQ4.
- [INT]
  1. **The closest existing *infrastructure*** to our C2/C3: an A2A v1.0 + MCP stack, LLM routing over skills, fan-out. It could even serve as a **platform for our experiments**, which is exactly the use it advertises ("Comparing routing strategies … means holding everything else fixed").
  2. **It explicitly leaves routing evaluation open (L1).** This is evidence for a gap: *measured* routing quality and cost in an A2A+MCP stack.
  3. Its 0/1/*k*-agent choice is a form of adaptive coordination. Our "direct MCP vs delegate vs coordinate several" adds the **direct-tool option at orchestrator level** (L5, to confirm).
- **Relevance:** **High**.

## 10. Potential Research Gaps
- [SRC] Routing success rates not measured (L1).
- [SRC] "Future work will address whether agents' negotiation outperforms orchestrators' routing" (§5).

## 11. Relation to Other Sources
A026 and A030 (other routing designs); A020 (it conforms to v1.0.0); A024 (hop limits and loop detection are discussed as needed if specialists ever call each other, §5).

## 12. Key Quotation
> "routing and the decision to ask the user depend on the model, and their success rates are not yet measured." (§4)
