# Literature Analysis — [A019] Model Context Protocol Specification (rev. 2026-07-28)

> **Labels:** **[SRC]** = stated in the spec (file and section given) · **[INT]** = our interpretation · **[?]** = missing or unclear
> File paths are relative to `01_Literature/articles/A019_MCP_Specification_2026-07-28/`.

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A019 |
| Title | Model Context Protocol Specification, revision 2026-07-28 |
| Authors | MCP project / Core Maintainers (no individual authors) |
| Year | 2026 |
| Type | Official normative specification (RFC 2119 keywords). The authoritative source is `schema.ts` (`index.mdx`) |
| Peer-reviewed | No. Community governance through Spec Enhancement Proposals (SEPs) |
| Source | GitHub `modelcontextprotocol/modelcontextprotocol`, commit `bd5bc16` (see SOURCE.txt) |
| Date analysed | 2026-11-27 |
| Pages read | `index`, `architecture/index`, `changelog`, `deprecated`, `server/index`, `server/tools`, `server/discover`, `server/resources` and `server/prompts` (introductions), `client/sampling` (introduction), `basic/transports/index`, `basic/patterns/mrtr`, `basic/authorization/index` (scope) |
| Not read | `schema.mdx` (full type reference), the authorization sub-pages, the utilities, and the *extensions* (Tasks, Skills, Apps), which are **not part of the downloaded spec folder** [?] |

## 2. Objective of the document
[SRC] MCP "enables seamless integration between LLM applications and external data sources and tools" (`index`, Overview).

## 3. Problem addressed
[SRC] The spec defines a standard way to "share contextual information with language models, expose tools and capabilities to AI systems, build composable integrations" (`index`). It is inspired by LSP.

## 4. Architecture

### 4.1 Components [SRC] (`architecture/index`, Core Components)
| Component | Responsibilities (as specified) |
|-----------|--------------------------------|
| **Host** | "container and coordinator". It creates and manages client instances, enforces security policies and consent, handles user authorization, "coordinates AI/LLM integration" and "manages context aggregation across clients" |
| **Client** | Created by the host. It communicates with **exactly one server** (1:1), "attaches protocol version and capabilities to every request", routes messages and maintains the security boundary between servers |
| **Server** | Exposes resources, tools and prompts. It can ask for client input through `InputRequiredResult`, and can be a local process or a remote service |

**Design principles** [SRC] (`architecture/index`): (1) servers are easy to build, because the "host applications handle complex orchestration responsibilities"; (2) servers are composable; (3) servers "should not be able to read the whole conversation, nor 'see into' other servers", because the full history stays with the host; (4) features can be added progressively.

### 4.2 Primitives and who controls them [SRC] (`server/index`, table; `index`)
| Primitive | Side | Controlled by | Purpose |
|-----------|------|---------------|---------|
| **Tools** | Server | **Model** | "Functions exposed to the LLM to take actions" |
| **Resources** | Server | **Application** | Data and context identified by a URI |
| **Prompts** | Server | **User** | Templates (e.g. slash commands) |
| **Elicitation** | Client | — | The server asks the user for more information |
| Sampling, Roots, Logging | Client / Server | — | **Deprecated** in 2026-07-28 (`deprecated`) |

### 4.3 Base protocol and message format [SRC]
- **JSON-RPC 2.0**, UTF-8 (`index`; `basic/transports/index`, Messages).
- **Stateless**: "every request is self-contained and carries its own protocol version and capabilities" (`architecture/index`). The `initialize` / `notifications/initialized` handshake was **removed** in this revision (`changelog`, Major change 2).
- Each request carries `_meta` with `io.modelcontextprotocol/protocolVersion`, `clientCapabilities` and (SHOULD) `clientInfo` (`changelog` 2).
- **`server/discover`**: servers MUST implement it to advertise their versions, capabilities and identity. Clients MAY call it first (`server/discover`).
- All results carry `resultType`: `"complete"` or `"input_required"` (`changelog` 8).
- **Message directions**: "servers do not initiate JSON-RPC requests and clients do not send JSON-RPC responses" (`basic/transports/index`, Messages).

### 4.4 Transports [SRC] (`basic/transports/index`)
- **stdio**: newline-delimited JSON-RPC between the client and a subprocess it launched.
- **Streamable HTTP**: each message is an HTTP POST to one MCP endpoint, and replies arrive as JSON or as a request-scoped SSE stream. Sessions (`Mcp-Session-Id`) were removed (`changelog` 1).
- The old HTTP+SSE transport is deprecated (`deprecated`).

### 4.5 Communication flow (tool call) [SRC] (`architecture/index` sequence diagram; `server/tools`)
1. *(optional)* The client sends `server/discover`; the server replies with its versions and capabilities.
2. The client sends `tools/list`; the server returns the tools, each with `name`, `title`, `description` and `inputSchema` (JSON Schema), plus the cache hints `ttlMs` and `cacheScope`.
3. The host or LLM picks a tool ("model-controlled"), and the client sends `tools/call` with `name` and `arguments`.
4. The server returns `result.content[]` (text, image, audio, resource link, embedded resource) or `structuredContent`, with `isError`.
5. **If the server needs more input** (multi round-trip request, MRTR), it returns `resultType: "input_required"` with `inputRequests` (e.g. `elicitation/create`). The client collects the input and **retries the same request** with `inputResponses` and a new JSON-RPC id (`basic/patterns/mrtr`; `server/tools`, Input Required).
6. *(optional)* `subscriptions/listen` opens a long-lived stream for change notifications such as `notifications/tools/list_changed` (`changelog` 4).

### 4.6 State and long-running work [SRC]
- "MCP has no protocol-level session". Servers that need state should return an **explicit handle** (e.g. `basket_id`) and accept it as an argument on later calls (`server/tools`, Stateful Tools, a non-normative section).
- Long-running asynchronous work ("Tasks") has been **moved out of the core into an optional extension** (`io.modelcontextprotocol/tasks`) (`changelog` 6; `index`, Extensions).

### 4.7 Errors [SRC] (`server/tools`, Error Handling)
There are two levels. (1) **Protocol errors**: JSON-RPC `error`, e.g. unknown tool `-32602`. (2) **Tool execution errors**: a result with `isError: true` and an actionable message. Clients "SHOULD provide tool execution errors to language models to enable self-correction".

### 4.8 Security model [SRC]
- "MCP itself cannot enforce these security principles at the protocol level" (`index`, Implementation Guidelines).
- Tool descriptions and annotations "should be considered untrusted, unless obtained from a trusted server" (`index`, Tool Safety).
- There "SHOULD always be a human in the loop with the ability to deny tool invocations" (`server/tools`).
- **Authorization is OPTIONAL**. On HTTP it is OAuth-based; stdio implementations "SHOULD NOT follow this specification, and instead retrieve credentials from the environment" (`basic/authorization/index`).
- Servers MUST validate inputs, enforce access control, rate-limit calls and sanitize outputs (`server/tools`, Security).

## 5. Technologies & Protocols
JSON-RPC 2.0; JSON Schema 2020-12 (for `inputSchema` and `outputSchema`); stdio; HTTP POST + SSE; OAuth 2.x (optional); OpenTelemetry trace propagation through `_meta` (`changelog`, minor change 2).

## 6. Evaluation
None (this is a specification).

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | Host–client–server architecture with a strict 1:1 client↔server link; the host does the orchestration | [SRC] | `architecture/index` |
| F2 | JSON-RPC 2.0 messages; since 2026-07-28 the protocol is **stateless**, with no handshake and no session | [SRC] | `changelog` 1–2 |
| F3 | Tools are **model-controlled**: the LLM picks them from `name`, `description` and `inputSchema` | [SRC] | `server/index`; `server/tools` |
| F4 | Servers never start requests; server→client needs use MRTR (`InputRequiredResult` + retry) | [SRC] | `basic/transports/index`; `basic/patterns/mrtr` |
| F5 | There is no protocol-level state: multi-step state goes through explicit handles in tool arguments; Tasks is only an extension | [SRC] | `server/tools` Stateful Tools; `changelog` 6 |
| F6 | Security is mostly delegated to implementers; authorization is optional | [SRC] | `index`; `basic/authorization/index` |
| F7 | Sampling (the server asking the client for an LLM completion), Roots and Logging are deprecated | [SRC] | `deprecated`; `client/sampling` |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | The protocol cannot enforce its own security principles | [SRC] | `index` |
| L2 | No built-in session or task state in the core; long-running or multi-turn work needs the optional Tasks extension or application-level handles | [SRC] + [INT] | `server/tools`; `changelog` 6 |
| L3 | It is a fast-moving standard: this revision contains several **breaking changes** (handshake removed, sessions removed, MRTR). Papers that describe earlier revisions (e.g. A017) are partly out of date | [SRC] (changelog) + [INT] | `changelog` |
| L4 | **Implementation risk (INT):** SDKs may not yet implement 2026-07-28. To be checked before Phase 5 | [INT] | — |
| L5 | MCP has **no notion of a peer agent**: the server is a capability provider, not a reasoning partner. Delegating to an agent is outside its scope | [INT] (based on F1 and F3) | — |

## 9. Relevance to Our Project
- **RQs:** RQ1 (main source for MCP mechanics); RQ4.
- **Configurations:** all three. Every MCP call in our experiments follows §4.5.
- [INT] **Consequences for the design:**
  1. **Metric definition:** "number of MCP calls" should count `tools/call` requests. `tools/list` and `server/discover` should be counted **separately** as discovery overhead, and MRTR retries should be counted too.
  2. **Fairness:** because the LLM chooses tools from their descriptions (F3, and A017 F5), tool names and descriptions must be identical across configurations.
  3. **Where the routing decision lives:** the spec puts orchestration in the **host** (F1). In Config 3, the adaptive router is therefore a **host-level** component, above the MCP clients. It is not part of MCP.
  4. **Statelessness:** multi-step tasks over MCP-only (Config 1) keep all their state in the host's LLM context. That is a plausible cause of longer token usage on complex tasks. It is a hypothesis for us to test, not a finding.
- **Relevance:** **High**.

## 10. Potential Research Gaps
[INT] The spec says nothing about **when** a host should call a tool versus hand a task to another agent. That decision is outside MCP's scope, which leaves room for a host-level policy, our Config 3. Whether others have already proposed such a policy is a question for Phases 2–3.

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A017 | **Partly contradicts / updates** | A017 describes the client "perform[ing] sampling to gather data on tool usage"; the spec defines sampling as the server requesting LLM completions via the client, and it is now deprecated. This **resolves A017 L3**. A017's "initial request / initial response" handshake was removed in 2026-07-28. A017 also describes earlier revisions (SSE sessions) |
| A020 | Complement | A2A covers agent↔agent; see the Phase 1 comparison |

## 12. Key Quotations
> "MCP is a stateless protocol: every request is self-contained and carries its own protocol version and capabilities." (`architecture/index`)

> "Tools in MCP are designed to be **model-controlled**, meaning that the language model can discover and invoke tools automatically based on its contextual understanding and the user's prompts." (`server/tools`)

> "While MCP itself cannot enforce these security principles at the protocol level, implementors **SHOULD** …" (`index`)

## 13. Questions for the Researcher
- Should Phase 5 target 2026-07-28 even if the SDKs lag behind, or the last revision the SDKs fully support (2025-11-25)? To decide in Phase 4 (D010 follow-up).
