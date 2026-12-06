# MCP vs A2A — Detailed Comparison

> Phase 1 deliverable. Pinned versions: **MCP 2026-07-28 (A019)** and **A2A v1.0.0 (A020 + A006)** (D010).
> Every cell is sourced as **[ID, location]**. **[INT]** marks our interpretation.
> Details: [MCP/mcp_architecture.md](MCP/mcp_architecture.md) · [A2A/a2a_architecture.md](A2A/a2a_architecture.md) · Diagrams: [architecture_diagrams/](architecture_diagrams/)

## 1. Summary in three sentences
- **MCP connects an agent to its tools and data** (vertical). **A2A connects an agent to other agents** (horizontal) [A020 App. B; A024 §2.3; A005 §10].
- MCP is **lighter and stateless**; A2A has **native stateful, multi-turn tasks** but is **heavier to implement** [A019 changelog; A007 Table 1–2].
- Both rely on **unverified text descriptions** for capability selection, and **neither defines how to choose** between using a tool and delegating to an agent [A008 Table 8; A024 §6; INT].

## 2. Comparison table

| # | Dimension | MCP (2026-07-28) | A2A (v1.0.0) |
|---|-----------|------------------|--------------|
| 1 | **Purpose** | Connect LLM applications to external tools, data and prompts [A019 index] | Interoperability and collaboration between independent, opaque agents [A020 §1] |
| 2 | **Relationship type** | Agent → tool (vertical); servers are "subordinate tool providers under full host control" [A024 §2.3] | Agent ↔ agent (horizontal); "opaque, autonomous peers" [A024 §2.3; A020 §1.2] |
| 3 | **Origin / governance** | Anthropic, Nov 2024 [A023]; SEP-based process [A019 changelog] | Google, Apr 2025 [A021]; Linux Foundation [A020; A024 §1] |
| 4 | **Main roles** | Host, Client (1:1 with a server), Server [A019 architecture] | User, A2A Client (client agent), A2A Server (remote agent) [A020 §2.2] |
| 5 | **Where orchestration lives** | In the **host** ("Host applications handle complex orchestration") [A019 architecture, principle 1] | In the **client agent** (task formulation, remote-agent selection) [A005 §5.1.2; A008 Fig. 2] |
| 6 | **Capability units** | Tools (model-controlled), Resources (application), Prompts (user) [A019 server/index] | Skills declared in the Agent Card; work is exchanged as Task / Message / Part / Artifact [A020 §2.2, §8.5] |
| 7 | **Discovery** | `server/discover` + `tools/list` (and the other list calls), with cache hints; servers are configured by the host [A019 server/discover, tools] | Agent Card at `/.well-known/agent-card.json`, registries, or configuration [A020 §8.2] |
| 8 | **Capability description** | `name`, `description`, `inputSchema` (JSON Schema), optional `outputSchema` [A019 server/tools] | Skill `id`, `name`, `description`, `tags`, `examples`, input/output modes [A020 §8.5] |
| 9 | **Message format** | JSON-RPC 2.0 [A019 transports] | Binding-independent operations; JSON-RPC 2.0, gRPC and REST bindings; normative proto [A020 §1.4, §3, §5] |
| 10 | **Transport** | stdio; Streamable HTTP (POST + optional SSE) [A019 transports] | HTTP(S) (TLS required in production), SSE, webhooks, gRPC [A020 §7.1, §3.5] |
| 11 | **Core operations** | `tools/list`, `tools/call`, `resources/read`, `prompts/get`, `subscriptions/listen`… [A019] | `SendMessage`, `SendStreamingMessage`, `GetTask`, `ListTasks`, `CancelTask`, `SubscribeToTask`, push config [A020 §3.1] |
| 12 | **State model** | **Stateless**: no session or handshake; per-request `_meta`; explicit handles for cross-call state [A019 changelog 1–2; tools "Stateful Tools"] | **Stateful Task** with a lifecycle; `contextId` groups interactions [A020 §2.2, §3.4] |
| 13 | **Long-running work** | Not in the core; optional **Tasks extension** [A019 changelog 6; index] | Native: blocking or non-blocking send, polling, SSE, push [A020 §3.2.2, §3.5] |
| 14 | **Multi-turn / clarification** | MRTR: `input_required` → client retries with input (aimed at the user/client) [A019 mrtr] | `input-required` / `auth-required` states → continue with the same `taskId` and `contextId` [A020 §3.4.3] |
| 15 | **Direction of initiative** | Only clients send requests; servers never initiate [A019 transports] | The client sends; the server pushes updates through streams or webhooks [A020 §3.5] |
| 16 | **Output** | `content[]` (text, image, audio, resource links) / `structuredContent`, `isError` [A019 tools] | Artifacts made of Parts (text, file, data) [A020 §2.2, §3.7] |
| 17 | **Errors** | JSON-RPC protocol errors vs tool execution errors (`isError`) fed back to the LLM [A019 tools] | Typed errors (TaskNotFound, UnsupportedOperation, ContentTypeNotSupported…); task state `failed` [A020 §3.3.2] |
| 18 | **Authentication / authorization** | Authorization is **OPTIONAL** (OAuth on HTTP; stdio uses the environment); the protocol "cannot enforce" security [A019 authorization; index] | Auth through web standards (API key, HTTP, OAuth2, OIDC, mTLS), required per request; authorization is implementation-specific [A020 §4.5, §7.4–7.5] |
| 19 | **Identity of the provider** | Not cryptographically bound to tools; resolution by name and description [A008 §6] | Agent Card signing (JWS) is **optional**; skills are self-asserted [A020 §8.4; A024 §6] |
| 20 | **Visibility of internals** | Servers cannot see the conversation or other servers; the host sees all [A019 principle 3] | Opaque execution: the client sees neither the remote agent's tools nor its reasoning [A020 §1.2] |
| 21 | **Implementation complexity** | Lower: 1255 LoC, 4 primitives, 2 stages per interaction [A007 Table 1] | Higher: 1898 LoC (+51 %), 10 primitives, 6 stages [A007 Table 1] |
| 22 | **Observability** | OpenTelemetry trace propagation through `_meta`; no super-task IDs [A019 changelog minor 2; A007 R5] | No super-task IDs (partial) [A007 R5] |
| 23 | **Known security issues** | Typosquatting, tool poisoning, rug pulls, shadowing, indirect prompt injection… (16 threats) [A017 Table 3]; wrong-provider execution [A008 Table 8] | 11 spec-level vulnerabilities under full compliance (unattested skills, multi-hop identity loss, circular delegation, no timeout from interrupted states…) [A024 Table 2] |
| 24 | **Scalability concern** | Context cost grows with the tool count (8.3k → 233.3k tokens per turn) [A025 Fig. 5] | Coordination overhead per interaction (6 stages) [A007]; [INT] cost per delegation still to be measured |
| 25 | **Typical use** | "LLM ↔ External Tool/Service integration" [A005 Table 7] | "Trusted enterprise task delegation" [A005 Table 7] |
| 26 | **Selection policy defined?** | No: the LLM chooses from descriptions; the outcome depends on order and metadata [A019 tools; A008 Table 8] | No: left to the client agent [A005 §5.1.2; INT A020 L5] |

## 3. Similarities
| # | Similarity | Evidence |
|---|-----------|----------|
| S1 | Both reuse **web/RPC standards** (JSON-RPC 2.0, HTTP, SSE) | [A019 transports; A020 §1.2] |
| S2 | Both use **client–server roles**, even though A2A treats the endpoints as peers | [A019 architecture; A020 §2.2] |
| S3 | Both offer **runtime discovery** of capabilities through self-descriptions (tool list vs Agent Card) | [A019 server/discover; A020 §8] |
| S4 | In both, capability selection is based on **natural-language descriptions that nothing verifies** | [A017 §5.1; A008 §6; A024 §6] |
| S5 | Both support a **"need more input" loop** (MRTR vs `input-required`) | [A019 mrtr; A020 §3.4.3] |
| S6 | **Security is largely delegated** to implementations (optional auth/signing, non-normative controls) | [A019 index; A020 §7.5, §8.4; A024 §1] |
| S7 | **Neither provides end-to-end tracing** across a multi-agent collaboration | [A007 R5] |
| S8 | Both are **young, fast-changing standards**, so papers quickly go out of date | [A019 changelog; A005 L2–L3 (INT)] |

## 4. Differences that matter for our research question [INT]
| Difference | Why it matters for routing |
|-----------|----------------------------|
| **Stateless tool call vs stateful task** (rows 12–14) | Simple, one-shot needs fit MCP. Multi-step, clarification-heavy or long-running needs fit A2A's native task model better. *A candidate routing signal.* |
| **Light vs heavy interaction** (rows 21, 24) | Delegation has a **fixed overhead** (discovery, task creation, state progression). For small tasks it may cost more than direct MCP execution (H1). Direct MCP also has a cost that grows with the tool count (A025). The trade-off is quantitative, which is why it needs measuring. |
| **Visible tool vs opaque agent** (row 20) | The orchestrator knows a tool's schema but not an agent's internal cost, so an adaptive router must rely on declared metadata or learned estimates. |
| **Who selects** (rows 5, 26) | In both protocols selection happens *outside* the protocol (host / client agent). That is the exact place a C2 rule set or a C3 adaptive router would plug in. |

## 5. Open points carried forward
1. **Novelty check (Phase 3):** related "routing" works found in A018: Tool-to-Agent Retrieval (arXiv 2511.01854), Gradientsys (2507.06520), Confidence-Aware Routing (2601.04861), MCP-Zero (2506.01056). A007 also names runtime-adaptive coordination as future work.
2. **MCP+A2A integrations (Phase 2):** A026 AgentMaster, A027 EREBOTS 4.0, plus leads cited by A007 (Li & Xie 2025; Jeong 2025; Tupe & Thube 2025).
3. **SDK support** for MCP 2026-07-28 and A2A v1.0.0 must be checked before Phase 5.
