# Diagram 3 — Proposed Architecture (CAEM-Router)

```mermaid
flowchart TB
    T([Task]) --> CI

    subgraph ORCH["L2 · Orchestrator = MCP host + A2A client"]
        direction TB
        CI["Capability Index<br/>MCP tool descriptions + A2A skills<br/>(joint, with ownership links)"]
        TP["Task Profiler<br/>fast features · optional LLM profile<br/>(sub-goals, DAG, flags)"]
        FF["Feasibility Filter<br/>M1 / M2 / M3 possible?"]
        CE["Cost & Success Estimator<br/>Ĉ(mode), P̂(mode)<br/>calibrated + online update"]
        MS["Mode Selector<br/>argmax P̂ − λ·Ĉ"]
        EX["Execution Engine"]
        ME["Monitor & Escalation<br/>timeouts · depth limit · M1→M2→M3"]
        DL[("Decision Log")]
        CI --> TP --> FF --> CE --> MS --> EX
        EX <--> ME
        MS -. scores .-> DL
        ME -. outcome, cost .-> DL
        ME -. observed cost .-> CE
    end

    subgraph SPEC["L3 · A2A Specialist Agents (opaque)"]
        A1["Agent A<br/>Agent Card · ReAct"]
        A2["Agent B<br/>Agent Card · ReAct"]
        A3["Agent C<br/>Agent Card · ReAct"]
    end

    subgraph TOOLS["L4 · MCP Tool Servers (shared, same descriptions)"]
        S1[(Server 1)]
        S2[(Server 2)]
        S3[(Server 3)]
    end

    EX -->|"M1 · MCP tools/call (retrieved subset)"| TOOLS
    EX -->|"M2 · A2A SendMessage"| A1
    EX -->|"M3 · A2A parallel / sequential (DAG)"| A2
    EX -->|"M3"| A3
    A1 -->|MCP| S1
    A2 -->|MCP| S2
    A3 -->|MCP| S3
    A1 -.->|MCP| S2
    EX --> R([Answer])
```

**Legend:**
- Solid arrows are control and data flow; dotted arrows are logging and feedback.
- Specialists may share MCP servers.
- The orchestrator reaches the **same** servers in M1 (DD2, DD3).
