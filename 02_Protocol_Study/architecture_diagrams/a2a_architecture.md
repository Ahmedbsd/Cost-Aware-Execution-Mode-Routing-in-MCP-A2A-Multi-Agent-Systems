# Diagram 2 — A2A Architecture and Communication Flow (v1.0.0)

Sources: A020 (§2.2, §3.1, §3.4, §3.5, §7.3, §8, App. B); A006 (life-of-a-task, a2a-and-mcp); A005 §5. Rendered with Mermaid.

## 2a. Components (with the official MCP layering)

```mermaid
flowchart LR
    U([User]) --> CA

    subgraph CLIENT["A2A Client (client agent)<br/>• discovers & SELECTS remote agent • sends tasks • tracks state"]
        CA[Client agent + LLM]
    end

    subgraph REG["Discovery"]
        WK["/.well-known/agent-card.json"]
        RG["Registry / catalog"]
    end

    subgraph RA1["A2A Server: Remote Agent 1 (opaque)"]
        AC1["Agent Card<br/>skills · interfaces · securitySchemes"]
        E1[Agent logic + LLM]
        M1[MCP client]
    end

    subgraph RA2["A2A Server: Remote Agent 2 (opaque)"]
        AC2["Agent Card"]
        E2[Agent logic + LLM]
        M2[MCP client]
    end

    CA -. "GET Agent Card" .-> WK
    CA -. "query" .-> RG
    WK -.-> AC1
    RG -.-> AC2
    CA <-->|"SendMessage / stream / push<br/>(JSON-RPC · gRPC · REST over HTTPS)"| E1
    CA <-->|"A2A"| E2
    E1 --- M1
    E2 --- M2
    M1 <-->|"MCP"| T1[(Tools / data)]
    M2 <-->|"MCP"| T2[(Tools / data)]
```

**How to read it:**
- Agents talk to each other **horizontally** over A2A. Each agent reaches its own tools **vertically** over MCP (A020 App. B; A024 §2.3).
- The client agent **chooses** which remote agent to use; the protocol has no selection policy (A005 §5.1.2; A008 Fig. 2).

## 2b. Communication flow: one delegated task

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant CA as A2A Client (client agent)
    participant RA as A2A Server (remote agent)
    participant Tools as Remote agent's tools (via MCP)

    User->>CA: Request
    CA->>RA: GET /.well-known/agent-card.json
    RA-->>CA: Agent Card (skills, interfaces, securitySchemes)
    Note over CA: select agent + skill<br/>(client-side policy)
    Note over CA: obtain credentials out-of-band
    CA->>RA: SendMessage {message: role=user, parts[]} + credentials
    RA-->>CA: Task {id, contextId, status: working}
    RA->>Tools: (internal, opaque) tool calls
    Tools-->>RA: results
    alt Streaming
        RA--)CA: TaskStatusUpdateEvent (working…)
        RA--)CA: TaskArtifactUpdateEvent (partial artifact)
    else Polling
        CA->>RA: GetTask {id}
        RA-->>CA: Task {status}
    else Push
        RA--)CA: webhook POST (task update)
    end
    opt Clarification needed
        RA-->>CA: status = input-required
        CA->>User: ask
        User-->>CA: answer
        CA->>RA: SendMessage {same taskId, same contextId}
    end
    RA-->>CA: status = completed + Artifacts
    CA-->>User: Result
```

**Task states:** `working` → (`input-required` | `auth-required`) → terminal `completed` | `failed` | `canceled` | `rejected` (A006 life-of-a-task).
