## 5. System Architecture and the CAEM-Router

### 5.1 Architecture

All configurations share one four-layer architecture (Figure 1). A single **orchestrator** is both an MCP host and an A2A client.

- **Specialists.** Four specialist agents (Sales, Inventory, Finance, Policy) are A2A v1.0 servers. Each publishes an Agent Card with one skill and runs a ReAct-style tool loop [@A012] over its own MCP server.
- **Tool servers.** The four MCP servers (sales, inventory, finance, knowledge) expose 16 tools in total. The *same* servers, with identical neutral descriptions in a fixed order, are reached by the orchestrator in M1 and by the specialists in M2/M3. Changing the execution mode therefore never changes the tools available. This follows the "A2A agent utilising MCP internally" pattern [@A028] and avoids the description-order and wording effects reported in [@A008; @A017].

```mermaid
flowchart TB
    T([Task]) --> R
    subgraph ORCH["Orchestrator (MCP host + A2A client)"]
        R["Routing policy<br/>C1: always M1 · C2: rule table · C2-H: keyword rule · C3: CAEM-Router"]
        X["Execution engine"]
        S["Synthesis (M3 only, LLM, no tools)"]
        R --> X --> S
    end
    subgraph A2A["A2A v1.0 specialists (opaque; Agent Card + ReAct loop)"]
        SA["SalesAgent"]; IA["InventoryAgent"]; FA["FinanceAgent"]; PA["PolicyAgent"]
    end
    subgraph MCP["MCP 2026-07-28 tool servers (Streamable HTTP, shared)"]
        S1[("sales · 4 tools")]; S2[("inventory · 4 tools")]; S3[("finance · 4 tools")]; S4[("knowledge · 4 tools")]
    end
    X -- "M1: tools/call" --> MCP
    X -- "M2: SendMessage (1 agent)" --> A2A
    X -- "M3: SendMessage (DAG levels, parallel within a level)" --> A2A
    SA --> S1
    IA --> S2
    FA --> S3
    PA --> S4
    S --> ANS([JSON answer])
    X --> ANS
```
*Figure 1. Implemented architecture. Every configuration uses the same LLM, specialists and MCP servers; only the routing policy differs.*

### 5.2 CAEM-Router

CAEM-Router (configuration C3) routes each task in up to six steps (Figure 2).

1. **Capability retrieval.** At start-up, a joint index is built from the MCP tool descriptions (`tools/list`) and the Agent Card skills, with each entry linked to the capability (server) that owns it, following the joint tool–agent indexing idea of [@A032]. The index is lexical (BM25 with a small synonym list written before any run) rather than dense, to keep the router deterministic and free of an additional model. For a task, the top-*k* entries (*k* = 8) are retrieved. A capability is kept when its best score reaches at least half of the top score, and the *margin* is the score gap between the first and second capability.
2. **Fast path.** If exactly one capability is retrieved and the margin is at least θ = 1.0, the router chooses M1 without any LLM routing call. This is a cascade in the spirit of the zero-cost heuristic of [@A030].
3. **Task profile (full path).** Otherwise, one LLM call returns a JSON list of sub-goals, each with a capability and its dependencies, forming a directed acyclic graph (DAG). Features are derived from it: number of capabilities, number of sub-goals, tools in scope, agents needed and DAG depth.
4. **Feasibility.** M1 is always feasible, because the orchestrator can reach every server. M2 is feasible only if the task needs one capability, and M3 only if it needs two or more.
5. **Cost-aware selection.** For each feasible mode *m*, the router computes the score
   $$\text{score}(m) = \hat P(\text{success}\mid m, f) - \lambda\,\hat C(m, f), \qquad \lambda = 0.3,$$
   and picks the highest. If scores are within δ = 0.02, it picks the cheaper mode. This is the established utility-minus-cost form [@A036; @A034], applied to execution modes.

6. **Execution and escalation.** M1 runs the tool loop over the needed servers only. M2 sends the task to the covering specialist. M3 executes the DAG level by level: specialists within a level are called in parallel, each receives the findings of earlier levels, and a final LLM call (without tools) synthesises the JSON answer. If the answer lacks the required keys, the router escalates once to another mode.

**Estimator.** The estimator is calibrated, not trained, so that every decision remains inspectable.

- *Predicted tokens and latency* follow simple parametric forms motivated by prior measurements. For M1, tokens grow with the number of tools in scope and quadratically with the number of sub-goals, reflecting one accumulating context [@A030; @A025]. For M2, they grow with a fixed delegation overhead [@A007]. For M3, they grow with the number of agents plus synthesis, and latency with the DAG depth, the critical path.
- *Normalised cost:* Ĉ = tokens/tok_ref + μ·latency/lat_ref with μ = 1, where the reference values are the calibration means.
- *Success probability:* P̂(success | m, f) is the Laplace-smoothed calibration success rate of mode *m* in the task's capability bucket (1, 2, or ≥ 3 capabilities).
- *Fitting and online adaptation:* the coefficients are fitted by least squares on the calibration runs, in which every feasible mode was forced once per calibration task. During testing, only the cost predictions adapt, through an exponential moving average of observed-to-predicted cost (α = 0.2). Success estimates are not updated online, because ground truth is unknown at run time.

```mermaid
flowchart LR
    Q([Task]) --> RET["1 Retrieve top-k tools & skills<br/>(joint BM25 index)"]
    RET --> FP{"2 One capability<br/>and margin ≥ θ?"}
    FP -- yes --> M1F["M1 (fast path, no routing LLM call)"]
    FP -- no --> PR["3 LLM task profile<br/>sub-goals + dependency DAG"]
    PR --> FE["4 Feasible modes<br/>M1 always; M2 if 1 capability; M3 if ≥ 2"]
    FE --> SC["5 score = P̂ − λ·Ĉ<br/>(tie → cheaper)"]
    SC --> EX["6 Execute M1 / M2 / M3"]
    M1F --> EX
    EX --> OK{"Required JSON keys present?"}
    OK -- no, once --> ESC["Escalate to the other mode"]
    OK -- yes --> A([Answer])
    ESC --> A
```
*Figure 2. CAEM-Router decision workflow (configuration C3).*

### 5.3 Baseline policies

- **C1 – MCP-only.** The orchestrator always uses M1 with all 16 tools. This is the single-agent design of [@A030].
- **C2 – static rule-based orchestration.** A keyword rule table, written from the specialists' skill descriptions, maps the question to the specialists it mentions. One match leads to M2. Two or more matches (or none) lead to M3, executed as a fixed *sequential* pipeline (Policy → Inventory → Sales → Finance) followed by synthesis. C2 never uses M1 and never adapts. It corresponds to the fixed workflows of [@A007; @A029].
- **C2-H – keyword complexity heuristic.** A replication of the hybrid router of [@A030]. A question is classified as complex if it names at least two products or contains cue words (e.g. *compare*, *total*, *policy*). Simple questions go to M1 with all tools; complex ones go to the matched specialists in *parallel*, followed by synthesis. The heuristic makes no LLM call.

All four policies use the same agent loop code, LLM, settings, tools and specialists. They differ only in how a task is routed and executed.
