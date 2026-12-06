# Diagram 4 — CAEM-Router Decision Workflow

```mermaid
flowchart TD
    A([Incoming task]) --> B["1 · Retrieve top-k tools & skills<br/>from the joint Capability Index"]
    B --> C{"2 · Fast path?<br/>1 capability · orchestrator tools cover it<br/>· margin ≥ θ"}
    C -- yes --> M1F["Choose M1<br/>(no LLM routing call)"]
    C -- no --> D["3 · LLM task profile<br/>sub-goals · dependency DAG · flags"]
    D --> E["4 · Feasibility filter<br/>M1? M2? M3?"]
    E --> F["5 · Estimate per feasible mode<br/>Ĉ = tokens + μ·latency (calibrated)<br/>P̂(success) (calibrated)"]
    F --> G{"6 · Select<br/>argmax P̂ − λ·Ĉ<br/>(tie → cheaper)"}
    G -- M1 --> X1["Direct MCP<br/>ReAct over retrieved tools"]
    G -- M2 --> X2["Single A2A delegation<br/>SendMessage to best covering agent"]
    G -- M3 --> X3["Multi-agent coordination<br/>DAG levels: parallel within, sequential across<br/>→ synthesis"]
    M1F --> X1
    X1 --> H{"8 · Failed or<br/>over budget?"}
    X2 --> H
    X3 --> H
    H -- "yes & no escalation yet" --> I["Escalate once<br/>M1 → M2 → M3"]
    I --> H2{"Failed again?"}
    H2 -- any --> J
    H -- no --> J["9 · Log decision, scores, outcome, cost<br/>Update estimates (EMA)"]
    J --> K([Answer])
```
