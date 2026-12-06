# MCP — Architecture, Communication Flow, Capabilities and Limitations

> Phase 1 synthesis. **Protocol mechanics come from the official spec, A019 (revision 2026-07-28)**, per decision D011. The papers supply interpretation, evidence and limitations.
> Labels: **[SRC: ID, location]** = sourced · **[INT]** = our interpretation.
> Diagram: [../architecture_diagrams/mcp_architecture.md](../architecture_diagrams/mcp_architecture.md)

## 1. What MCP is, in one paragraph
MCP is an open protocol that connects an AI application (the **host**) to external **tools, data and prompt templates** offered by **servers**. It uses JSON-RPC 2.0 messages [SRC: A019, index]. It replaces one-off integrations ("each app wires each tool by hand") with a single standard. A tool is written once as a server and can be used by any host [SRC: A017, §2.1 p.3–4; A023]. MCP's design is inspired by the Language Server Protocol [SRC: A019, index; A017, p.2].

## 2. Components
| Component | Role | Source |
|-----------|------|--------|
| **Host** | The AI application (e.g. an IDE or chat app). It creates the clients, enforces consent and security, **coordinates the LLM** and aggregates context. *Orchestration lives here.* | A019, architecture/Host |
| **Client** | One per server (**1:1**). It attaches version and capabilities to every request, routes messages, and isolates servers from each other | A019, architecture/Clients; A017 §3.1.2 |
| **Server** | A focused provider of **Tools / Resources / Prompts**; local (stdio) or remote (HTTP). It cannot see the whole conversation or other servers | A019, architecture/Servers & Design principle 3 |

## 3. Primitives and who controls them
| Primitive | Offered by | Controlled by | Purpose | Source |
|-----------|-----------|---------------|---------|--------|
| **Tools** | Server | **Model** (the LLM decides) | Functions that take actions | A019, server/index; server/tools |
| **Resources** | Server | Application | Data and context identified by a URI | A019, server/resources |
| **Prompts** | Server | User | Reusable templates (e.g. slash commands) | A019, server/prompts |
| **Elicitation** | Client | — | The server asks the user for missing information | A019, index |
| *Sampling, Roots, Logging* | — | — | **Deprecated** in 2026-07-28 | A019, deprecated |

## 4. Base protocol
- **Format:** JSON-RPC 2.0, UTF-8 [SRC: A019, transports/index].
- **Stateless** since 2026-07-28. There is no `initialize` handshake and no sessions; every request carries `_meta` (protocol version, client capabilities, client info) [SRC: A019, changelog 1–2].
- **Discovery:** `server/discover` (versions, capabilities, identity), plus `tools/list`, `resources/list` and `prompts/list` [SRC: A019, server/discover; server/tools].
- **Direction:** only clients send requests; "servers do not initiate JSON-RPC requests". When a server needs something from the client it uses the **Multi Round-Trip Request (MRTR)** pattern [SRC: A019, transports/index; patterns/mrtr].
- **Transports:** stdio (subprocess) and Streamable HTTP (POST + optional SSE response stream) [SRC: A019, transports/index].
- **Errors:** protocol errors (JSON-RPC `error`) versus tool execution errors (`isError: true`, fed back to the LLM for self-correction) [SRC: A019, server/tools].

## 5. Communication flow (one tool call)
1. *(optional)* **Discover:** `server/discover` returns versions and capabilities.
2. **List tools:** `tools/list` returns, for each tool, `name`, `description` and `inputSchema` (+ cache hints).
3. **Select:** the host's LLM chooses a tool from the descriptions ("model-controlled").
4. **Call:** `tools/call {name, arguments}`.
5. **Result:** `content[]` and/or `structuredContent`, with `isError`.
6. *(if needed)* **MRTR:** the server returns `resultType: "input_required"` with `inputRequests`, and the client **retries the same call** with `inputResponses` and a new id.
7. *(optional)* **Subscribe:** `subscriptions/listen` delivers list-changed and resource notifications.

[SRC: A019, architecture sequence diagram; server/tools; patterns/mrtr]

This maps onto the generic tool-learning pipeline **plan → select → call → respond** [SRC: A011, §4.1 p.8]. MCP standardizes *select* (via listed descriptions) and *call*; planning and response generation stay in the host [INT].

## 6. Capabilities (what MCP does well)
| Capability | Evidence |
|------------|----------|
| Decouples tools from models and apps; N + M integrations instead of N × M | [SRC: A017 §2; A023] |
| Runtime discovery of tools with typed schemas | [SRC: A019 server/tools; A017 §1 p.2] |
| A lightweight interaction model: fewer primitives and stages than A2A when reused for coordination (4 vs 10 primitives; 2 vs 6 stages) | [SRC: A007, Table 1 p.14] |
| Structured, multi-part results; actionable error feedback for self-correction | [SRC: A019 server/tools] |
| Server isolation by design (servers cannot see each other or the full conversation) | [SRC: A019 architecture, principle 3] |

## 7. Limitations
| # | Limitation | Evidence |
|---|-----------|----------|
| M-L1 | **No protocol-level session or task state.** Multi-step state needs explicit handles or the optional Tasks extension; state and lifecycle must be built in the application | [SRC: A019 server/tools "Stateful Tools", changelog 6; A007 §6 F2; A017 §6.2 p.29–30] |
| M-L2 | **No native multi-turn agent conversation** (A007's R3 "not met"). *Note:* A007 evaluated an earlier revision; MRTR (2026-07-28) adds client-input rounds but is aimed at user input, not peer dialogue [INT] | [SRC: A007 Table 2; A019 mrtr] |
| M-L3 | **Selection relies on unverified text** (names and descriptions), which can be manipulated or biased; the outcome depends on resolver order (0–100 % wrong-provider execution) | [SRC: A017 §5.1.1–5.1.3; A008 Table 8; A019 index "untrusted" annotations] |
| M-L4 | **Context cost grows with the tool count:** all tool schemas sit in every prompt. Tokens per turn went from 8.3k to 233.3k (0 → 1,500 noisy tools) with a flattened tool list | [SRC: A025 §5.2 Fig. 5; A011 p.9; A018 §6.2.1] |
| M-L5 | **The protocol cannot enforce security**; authorization is optional; there is no runtime isolation or privilege control | [SRC: A019 index, authorization; A017 §5.3.2 p.24, §6.2 p.29] |
| M-L6 | **No concept of a peer agent:** a server is a subordinate tool provider under host control | [SRC: A024 §2.3; A019 architecture] |
| M-L7 | **Fast-moving spec** with breaking changes, so the literature describes outdated mechanics | [SRC: A019 changelog] + [INT: A005 L2, A017 L3] |

## 8. What this means for our project [INT]
- Every configuration uses MCP for tools. **Count `tools/call` separately** from discovery (`server/discover`, `tools/list`) and from MRTR retries.
- **Control the tool-surface confound (M-L4)** between C1 (one agent with all tools) and C2/C3 (specialists with tool subsets).
- **Fix the tool order and description wording** across configurations (M-L3).
- The **adaptive router (C3)** belongs in the **host** layer, which is where MCP places orchestration.
