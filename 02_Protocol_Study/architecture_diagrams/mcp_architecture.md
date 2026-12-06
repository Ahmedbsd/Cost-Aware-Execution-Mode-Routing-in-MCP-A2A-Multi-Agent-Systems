# Diagram 1 — MCP Architecture and Communication Flow (rev. 2026-07-28)

Sources: A019 (architecture/index, server/tools, basic/patterns/mrtr, changelog); A017 §3. Rendered with Mermaid (VS Code: install a Mermaid preview extension; GitHub renders it natively).

## 1a. Components

```mermaid
flowchart LR
    U([User]) --> H

    subgraph HOST["MCP Host (AI application)<br/>• coordinates the LLM • enforces consent/security • aggregates context"]
        H[Host + LLM]
        C1[MCP Client 1]
        C2[MCP Client 2]
        C3[MCP Client 3]
        H --- C1
        H --- C2
        H --- C3
    end

    subgraph LOCAL["Local machine (stdio)"]
        S1["MCP Server A<br/>Tools · Resources · Prompts"]
        S2["MCP Server B<br/>Tools · Resources · Prompts"]
    end

    subgraph REMOTE["Internet (Streamable HTTP)"]
        S3["MCP Server C<br/>Tools · Resources · Prompts"]
    end

    C1 <-->|"JSON-RPC 2.0 (1:1)"| S1
    C2 <-->|"JSON-RPC 2.0 (1:1)"| S2
    C3 <-->|"JSON-RPC 2.0 over HTTP POST/SSE (1:1)"| S3

    S1 <--> R1[(Files / Git)]
    S2 <--> R2[(Database)]
    S3 <--> R3[(External APIs)]
```

**How to read it:**
- One client per server.
- Servers cannot see each other or the full conversation; the host controls everything that crosses between servers (A019, design principle 3).
- Primitives and who controls them: **Tools** (the model), **Resources** (the application), **Prompts** (the user).

## 1b. Communication flow: one tool call (stateless)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Host as Host + LLM
    participant Client as MCP Client
    participant Server as MCP Server
    participant Ext as External system

    User->>Host: Task / prompt
    opt Up-front discovery
        Client->>Server: server/discover (_meta: version, capabilities)
        Server-->>Client: supported versions, capabilities, identity
    end
    Client->>Server: tools/list
    Server-->>Client: tools[ name, description, inputSchema ] (+ ttlMs)
    Client-->>Host: tool descriptions
    Note over Host: LLM selects a tool<br/>("model-controlled")
    Host->>Client: call tool X with args
    Client->>Server: tools/call {name, arguments, _meta}
    Server->>Ext: execute
    Ext-->>Server: data / effect
    alt Server needs more input (MRTR)
        Server-->>Client: resultType = "input_required" (inputRequests, requestState)
        Client->>Host: ask user (elicitation)
        Host-->>Client: user answer
        Client->>Server: tools/call (retry, NEW id, inputResponses, requestState)
        Server-->>Client: resultType = "complete", content[], isError
    else Normal case
        Server-->>Client: resultType = "complete", content[] / structuredContent, isError
    end
    Client-->>Host: result (errors fed back for self-correction)
    Host-->>User: answer
```

**Key points:**
- No `initialize` handshake and no session: each request carries `_meta`.
- Servers never start requests themselves; they ask through MRTR.
- Any state across calls is carried by explicit handles in tool arguments.
