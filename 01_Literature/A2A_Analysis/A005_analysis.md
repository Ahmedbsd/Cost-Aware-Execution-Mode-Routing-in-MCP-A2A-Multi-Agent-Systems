# Literature Analysis — [A005] A Survey of Agent Interoperability Protocols: MCP, ACP, A2A, and ANP

> **Labels:** **[SRC]** = stated in the paper (page or section given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A005 |
| Authors | Ehtesham, A. (Kent State); Singh, A. (Cleveland State); Gupta, G. K. (Youngstown State); Kumar, S. (Northeastern) |
| Year / Venue | 2025 · arXiv 2505.02279v2 (cs.AI), 23 May 2025, 21 pp. |
| Peer-reviewed | [?] Not stated |
| Type | Survey (descriptive). No systematic review method is stated [?] |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] To examine "four emerging agent communication protocols" (MCP, ACP, A2A, ANP), reviewing their "architectural details, integration approaches, communication patterns, and security considerations", comparing their trade-offs and proposing "a phased adoption roadmap" (§1, p.1–2).

## 3. Problem Addressed
[SRC] "inconsistent and fragmented interoperability practices make it difficult to integrate, secure, and scale communication among LLM-driven agents" (§1, p.1). Function-calling ecosystems have static tool definitions and ad hoc security (§3.4, p.4–5).

## 4. Methodology / Content
[SRC] A descriptive survey. §3 gives the history (KQML 1993, FIPA-ACL 2000, SOA/ESB, RAG, function calling, Toolformer, ReAct). §4–§7 describe each protocol's architecture, lifecycle and security table. §8 compares them (Table 7). §9 is the roadmap.

### 4.1 MCP as described [SRC] (§4, p.6–8)
- Host and client manage connections to "one or more MCP Servers"; there are four capabilities, **Tools, Resources, Prompts, Sampling**, each with a control model: tools are *model-controlled*, resources *application-controlled*, prompts *user-controlled*, and sampling *server-controlled* (§4.4, p.7).
- **Three-phase lifecycle: Initialization (version negotiation + capability exchange) → Operation → Shutdown** (§4.5, p.7–8).
- Security threats table across the lifecycle (Table 3, p.8): installer spoofing, name collision, tool poisoning, credential theft, sandbox escape, rug pull, cross-server shadowing, version drift, etc.

### 4.2 A2A as described [SRC] (§5, p.9–12)
- Three actors: **User, Client Agent, Remote Agent** (§5.1, p.9).
- The Client Agent does agent discovery (evaluating Agent Cards), task initiation, error handling ("retries, fallback agent selection"), result presentation and async communication (§5.1.2, p.9–10).
- Components: Agent Card, Skills, Task, Messages (multi-part), Artifacts (§5.2, p.10–11).
- Transport: JSON-RPC 2.0; SSE streaming; push notifications; Agent Card fetched through HTTP GET at `/.well-known/agent.json` (§5.3–5.4, p.11).
- Remote-agent lifecycle: Creation → Operation → Update → Termination (§5.4, p.11).
- Security table (Table 4, p.12): Agent Card spoofing, task injection, push-notification hijacking, capability injection and version drift, orphaned resources.

### 4.3 Comparison (Table 7, p.18) [SRC]
*The text-extracted table layout is scrambled; the entries below are those we could clearly align.*
| Aspect | MCP | A2A |
|--------|-----|-----|
| Architecture | Client–server with JSON-RPC primitives | "Peer-like Client ↔ Remote Agent" |
| Discovery | "Manual registration or static URL lookup" | "Agent Card retrieval via HTTP" |
| Core components | Tools, Prompts, Resources, Sampling | Agent Card, Task, Message, Artifact |
| Primary use | "LLM ↔ External Tool/Service integration" | "Trusted enterprise task delegation" / "Multi-agent workflows within organizational trust boundaries" |
| Strengths | "Tight LLM integration; resource injection" | "Inter-agent negotiation; artifact-driven delegation" |
| Limitations | "Centralized server assumption; prompt injection risks" | "Enterprise-centric; assumes agent catalog" |

### 4.4 Roadmap [SRC] (§9, p.17–18)
Stage 1 MCP (tool invocation) → Stage 2 ACP → Stage 3 A2A (enterprise collaboration) → Stage 4 ANP (open agent markets).

## 5. Technologies & Protocols
MCP, ACP, A2A, ANP; JSON-RPC 2.0, REST, SSE, push notifications, DIDs (did:wba), JSON-LD, OAuth 2.1, mTLS, JWS.

## 6. Evaluation
None. The comparison is qualitative.

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | The four protocols "address distinct layers of agent interoperability"; MCP covers tool invocation, A2A covers inter-agent task delegation | [SRC] | §10, p.18; Table 7 |
| F2 | "no single protocol suffices across all contexts"; a phased, complementary adoption is recommended | [SRC] | §10 |
| F3 | In A2A, the **client agent** selects the remote agent by "inspecting the advertised capabilities through its Agent Card", and handles "fallback agent selection" | [SRC] | §5.1, §5.1.2, p.9–10 |
| F4 | MCP limitations: centralized server assumption, prompt-injection risks. A2A limitations: enterprise-centric, assumes an agent catalog | [SRC] | Table 7 |
| F5 | Both protocols carry lifecycle-wide security risks (Tables 3–4) | [SRC] | p.8, p.12 |
| F6 | Future research: "protocol interoperability bridges, trust frameworks … and **standardized evaluation benchmarks**" | [SRC] | §10, p.18 |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | No stated survey method (search strategy, inclusion criteria) | [INT] | — |
| L2 | **Out of date for MCP:** it describes the Initialization handshake and Sampling as core. Both were removed or deprecated in MCP 2026-07-28 (A019) | [INT], checked against A019 | §4.4–4.5 vs A019 changelog |
| L3 | **Out of date for A2A:** the card path `/.well-known/agent.json` and the methods `tasks/send` / `tasks/sendSubscribe` (Table 4) are from the 2025 draft. A2A v1.0.0 uses `/.well-known/agent-card.json` and `SendMessage` (A020 §8.2, §9.4) | [INT], checked against A020 | p.11–12 vs A020 |
| L4 | No empirical evaluation | [SRC]/[INT] | — |
| L5 | Some claims are not backed by detail (e.g. MCP "supports DIDs optionally" in Table 7) | [INT] | Table 7 |

## 9. Relevance to Our Project
- **RQs:** RQ1 (structure and comparison), background for RQ2.
- [INT]
  1. A useful **structuring template** for our comparison table: architecture, discovery, identity and auth, message format, components, transport, session, scope, strengths, limitations.
  2. **F3** is relevant to routing: the survey places agent selection inside the A2A *client agent*, which matches A020 L5. Selection logic is the client's job, not the protocol's.
  3. **F6** (the need for standardized evaluation benchmarks) supports our experimental contribution C3/C4.
  4. Its MCP and A2A descriptions must **not** be used for protocol mechanics, because of L2 and L3; A019 and A020 are authoritative there (D011).
- **Relevance:** **Medium–High** (structure and context; not mechanics).

## 10. Potential Research Gaps
[SRC→INT] There are no benchmarks comparing protocols (F6), and nothing on runtime selection between MCP and A2A.

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A019 / A020 | Superseded on mechanics | See L2, L3 |
| A017 | Overlaps | Its MCP threat table closely mirrors A017's taxonomy (both use lifecycle phases) |
| A007, A008 | Cited by them | Used as background by both |

## 12. Key Quotations
> "The comparative evaluation demonstrates that no single protocol suffices across all contexts; instead, a phased, complementary adoption strategy … offers a practical pathway" (p.18)

## 13. Questions for the Researcher
None.
