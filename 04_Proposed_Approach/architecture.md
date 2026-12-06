# Proposed Architecture: CAEM-Router in an MCP + A2A System

> Phase 4 deliverables 1 (architecture) and 2 (diagram). **Design only; not implemented.**
> Rationale for each choice: [design_decisions.md](design_decisions.md) (DD1–DD14). Routing logic: [routing_algorithm.md](routing_algorithm.md).
> Diagrams: [diagrams/architecture.md](diagrams/architecture.md), [diagrams/routing_workflow.md](diagrams/routing_workflow.md)

## 1. Overview in one paragraph
A single **Orchestrator** (the host and A2A client) receives each task. Its **CAEM-Router** looks up which tools and agent skills are relevant, estimates the success and cost of the three execution modes, and picks one:
- **M1:** call MCP tools directly;
- **M2:** delegate to one A2A specialist;
- **M3:** coordinate several specialists.

Each specialist is an A2A server that reaches its tools through MCP. All modes use the **same MCP tool servers**, so a mode change does not change the tools available.

## 2. Layers and components

| Layer | Component | Responsibility | Protocol |
|-------|-----------|----------------|----------|
| **L1 Interface** | Task entry / benchmark runner | Submits a task, receives the answer; attaches the task ID for logging | — |
| **L2 Orchestration (host)** | **Capability Index** | A joint index of (a) MCP tool descriptions and (b) A2A Agent Card skills, with ownership links (tool → MCP server; skill → agent; agent → MCP servers it uses). Built at start-up from `tools/list` and Agent Cards [DD5] | MCP discovery, A2A discovery |
| | **Task Profiler** | (i) Cheap features: retrieval scores, coverage, margin. (ii) On the full path only: an LLM profile giving sub-goals, a dependency DAG, and flags (multi-turn, clarification) [DD8, DD9] | LLM |
| | **Feasibility Filter** | Removes modes that cannot work (M1 without accessible tools, M2 without one covering agent, M3 with fewer than 2 agents) [DD10] | — |
| | **Cost & Success Estimator** | Estimates Ĉ (tokens, latency, calls) and P̂(success) per mode from features, using a calibration table updated online [DD6, DD7] | — |
| | **Mode Selector** | argmax over feasible modes of P̂ − λ·Ĉ; applies budgets [DD6] | — |
| | **Execution Engine** | M1: MCP tool loop over the retrieved tool subset. M2: a single A2A task. M3: DAG-ordered A2A fan-out, then synthesis [DD4, DD12] | MCP client(s), A2A client |
| | **Monitor & Escalation** | Timeouts, failure detection, one bounded escalation M1 → M2 → M3, delegation-depth limit [DD11] | — |
| | **Decision Logger** | Records features, every mode's scores, the choice, the outcome, cost, and MCP/A2A call counts (as defined in D015) [DD13] | — |
| **L3 Specialists** | A2A Specialist Agents (e.g. *Data*, *Code*, *Web/Docs*, *Analysis*) | Each is an A2A server with an Agent Card (skills) and an internal ReAct tool loop over its own MCP tools [DD2] | A2A server; MCP client |
| **L4 Tools** | MCP Tool Servers | The same servers serve the orchestrator (M1) and the specialists; deterministic tool order; neutral descriptions [DD3] | MCP server |
| **Cross-cutting** | Common LLM, seeds, config | The same LLM and settings for every component and configuration (master rule) | — |

## 3. Diagram (deliverable 2)
The main diagram is in [diagrams/architecture.md](diagrams/architecture.md) (Mermaid). A compact text version:

```
                ┌──────────────────────────── L2 ORCHESTRATOR (host + A2A client) ────────────────────────────┐
 Task ───────►  │  Capability Index ─► Task Profiler ─► Feasibility ─► Cost & Success ─► Mode Selector       │
                │        ▲                 (fast path / full path)        Estimator        (P̂ − λ·Ĉ)            │
                │        │                                                                    │                │
                │  Decision Logger ◄──── Monitor & Escalation ◄──── Execution Engine ◄───────┘                │
                └────────┼────────────────────────────┬──────────────────────┬──────────────────────────────────┘
                         │ M1: MCP (tools/call)       │ M2: A2A SendMessage  │ M3: A2A fan-out (DAG)
                         ▼                            ▼                      ▼
                ┌──────── L4 MCP TOOL SERVERS ◄──── L3 A2A SPECIALIST AGENTS (Agent Card + ReAct + MCP) ───────┐
                │  data · web/docs · code · compute · …        (each specialist uses MCP for its own tools)       │
                └─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

## 4. How the configurations map onto this architecture
| Config | What is switched on |
|--------|---------------------|
| C1 MCP-only | Orchestrator + MCP tools only (M1 always). Two variants: **all tools** vs **retrieved subset** [DD4] |
| C2 Static | Fixed rule table → M2/M3 (no profiler or estimator) |
| C2-H Heuristic | A keyword rule → M1 or M3 (A030 replication) |
| **C3 CAEM** | All L2 components |
| C3-LLM (ablation) | One LLM prompt chooses M1/M2/M3 (no estimator) |

The tools, specialists, LLM, tasks and seeds are **identical** in every configuration.

## 5. Interaction with the protocols (pinned versions, D010)
- **MCP 2026-07-28** (stateless): the orchestrator and the specialists call `tools/list` and `tools/call`. Cross-call state, if any, goes through explicit handles [A019]. ⚠ SDK support for this revision must be verified before Phase 5; a fallback is listed in the open issues.
- **A2A v1.0.0:** Agent Cards are fetched at start-up; delegation uses `SendMessage` (or streaming); `input-required` is handled by the orchestrator [A020].
