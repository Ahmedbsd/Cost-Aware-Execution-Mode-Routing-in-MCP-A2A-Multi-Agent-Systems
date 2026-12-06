# A2A — Architecture, Communication Flow, Capabilities and Limitations

> Phase 1 synthesis. **Protocol mechanics come from the official spec, A020 (v1.0.0), with its companion docs A006**, per decision D011. The papers supply interpretation, evidence and limitations.
> Labels: **[SRC: ID, location]** = sourced · **[INT]** = our interpretation.
> Diagram: [../architecture_diagrams/a2a_architecture.md](../architecture_diagrams/a2a_architecture.md)

## 1. What A2A is, in one paragraph
A2A is an open protocol that lets **independent, opaque AI agents** discover each other, delegate tasks and collaborate as **peers**, whatever framework or vendor built them [SRC: A020 §1]. It was launched by Google in April 2025 [SRC: A021] and is now governed by the Linux Foundation [SRC: A020; A024 §1]. Its normative definition is a Protocol Buffers file (`a2a.proto`) [SRC: A020 §1.4].

## 2. Actors and components
| Element | Role | Source |
|---------|------|--------|
| **User** | Starts the request (a human or a system) | A020 §2.2; A005 §5.1.1 |
| **A2A Client (client agent)** | Acts for the user: **discovers and selects** a remote agent, sends tasks, follows progress, handles errors and fallback | A020 §2.2; A005 §5.1.2; A008 Fig. 2 |
| **A2A Server (remote agent)** | Exposes an A2A endpoint and processes tasks. *Opaque*: it does not reveal its internal tools, memory or plans | A020 §1.2, §2.2 |
| **Agent Card** | JSON self-description: identity, `supportedInterfaces`, capabilities (streaming, push), `securitySchemes`, **skills** (id, name, description, tags, examples, modes) | A020 §8, §8.5 |
| **Task** | **Stateful** unit of work with a lifecycle and a server-generated `taskId` | A020 §2.2, §3.4.2 |
| **Message / Part** | One turn (role user/agent), made of Parts (text, file, data) | A020 §2.2 |
| **Artifact** | The output of a task, made of Parts | A020 §2.2 |
| **Context** | `contextId` groups related tasks and messages (conversation continuity) | A020 §3.4.1 |

## 3. Bindings and format
- The operations are defined independently of any binding. There are three standard bindings: **JSON-RPC 2.0, gRPC, HTTP+JSON/REST**, which must be functionally equivalent [SRC: A020 §3, §5.1].
- Built on HTTP(S), JSON-RPC 2.0 and SSE; HTTPS/TLS is **required** in production [SRC: A020 §1.2, §7.1].
- Core operations: `SendMessage`, `SendStreamingMessage`, `GetTask`, `ListTasks`, `CancelTask`, `SubscribeToTask`, push-notification config CRUD, `GetExtendedAgentCard` [SRC: A020 §3.1, §9.4].

## 4. Task lifecycle
- **In progress:** e.g. `working`.
- **Interrupted (resumable):** `input-required`, `auth-required`.
- **Terminal:** `completed`, `canceled`, `rejected`, `failed`.

[SRC: A006 docs/life-of-a-task; A020 §3.2.2]

An agent may answer with a direct **Message** (stateless, for simple interactions) or a **Task** (stateful) [SRC: A020 §3.1.1; A006 life-of-a-task].

## 5. Communication flow (one delegation)
1. **Discover:** GET `https://{domain}/.well-known/agent-card.json` (or a registry, or configuration); read skills and interfaces [SRC: A020 §8.2–8.3].
2. **Authenticate:** obtain the credentials named in `securitySchemes` out of band, then send them with every request [SRC: A020 §7.3].
3. **Send:** `SendMessage{message: role=user, parts=[…]}` [SRC: A020 §3.1.1, §6.1].
4. **Process:** the server returns a `Task{id, contextId, status}` or a direct `Message`.
5. **Updates:** by **polling** (`GetTask`), **streaming** (SSE `TaskStatusUpdateEvent` / `TaskArtifactUpdateEvent`), or **push** webhooks [SRC: A020 §3.5].
6. *(if needed)* **Multi-turn:** the state is `input-required`, so the client sends a new message with the **same `taskId` and `contextId`** [SRC: A020 §3.4.3].
7. **Result:** the state is `completed`, and the output comes back as **Artifacts** [SRC: A020 §6.1].

Official layering with MCP: "An A2A Client agent might request an A2A Server agent to perform a complex task. The Server agent, in turn, might use MCP to interact with several underlying tools" [SRC: A020 App. B].

## 6. Capabilities (what A2A does well)
| Capability | Evidence |
|------------|----------|
| Native, **stateful, multi-turn** task handling (`input-required`, `contextId`, `taskId`) | [SRC: A020 §3.4; A007 R3 / Table 2] |
| Designed for **long-running, asynchronous** work (streaming, push, polling) | [SRC: A020 §1.1, §3.5; A021] |
| Capability **discovery through Agent Cards and skills** | [SRC: A020 §8; A005 §5.2] |
| **Opaque execution**: collaboration without exposing internals (protects intellectual property) | [SRC: A020 §1.2] |
| Enterprise auth schemes (OAuth2/OIDC, mTLS, API keys) | [SRC: A020 §4.5, §7] |
| Modality-agnostic Parts (text, files, structured data) | [SRC: A020 §1.2] |

## 7. Limitations
| # | Limitation | Evidence |
|---|-----------|----------|
| A-L1 | **Higher implementation and coordination complexity:** +51 % LoC, 10 vs 4 primitives, 6 vs 2 stages per interaction, compared with MCP | [SRC: A007 Table 1 p.14] |
| A-L2 | **Skill claims are self-asserted and unattested**, yet they drive agent selection; Agent Card signing is optional | [SRC: A024 §6 (3); A020 §8.4] |
| A-L3 | **No identity propagation across delegation hops**; context-ID injection; circular delegation deadlock; **no timeout from interrupted states** (11 vulnerabilities under full compliance) | [SRC: A024 Table 2] |
| A-L4 | **Authorization is implementation-specific**; token lifetime and scope are coarse | [SRC: A020 §7.5; A008 §4.1.4–4.1.5] |
| A-L5 | **Opacity:** the client cannot see what the remote agent does or what it costs | [SRC: A020 §1.2; A024 §2.3] + [INT] |
| A-L6 | **The spec defines no agent-selection policy**; selection is left to the client | [SRC: A005 §5.1.2; A008 Fig. 2] + [INT: A020 L5] |
| A-L7 | No native super-task tracing across a whole multi-agent collaboration (also true of MCP) | [SRC: A007 R5] |
| A-L8 | Enterprise-centric; assumes an agent catalog | [SRC: A005 Table 7] |

## 8. What this means for our project [INT]
- **Count `SendMessage` / `SendStreamingMessage` calls** as "A2A calls". Report Agent Card fetches, `GetTask` polls and `input-required` follow-up turns separately.
- **Add engineering safeguards** in C2/C3: a delegation-depth limit and per-task timeouts (A-L3).
- **Agent selection is the client's job (A-L6).** That is exactly where the C2 rules and the C3 adaptive router sit.
- Skills and tool descriptions are both **text capability descriptions**. A router could rank them together. ⚠ Similar ideas exist (Tool-to-Agent Retrieval, cited in A018), so **novelty is unverified**; Phase 3 must check.
