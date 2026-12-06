# Literature Analysis — [A017] MCP: Landscape, Security Threats, and Future Research Directions

> **Labels:** **[SRC]** = stated in the paper (page or section given) · **[INT]** = our interpretation · **[?]** = missing or unclear
> Page numbers refer to the PDF's own page numbering (arXiv v3).

---

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A017 |
| Title | Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions |
| Authors | Hou, X.; Zhao, Y.; Wang, S.; Wang, H. (Huazhong University of Science and Technology) |
| Year | 2025 (v3 dated 7 Oct 2025; earlier versions exist; the v1 date is not shown in this PDF [?]) |
| Venue / Type | arXiv preprint (arXiv:2503.23278v3, cs.CR). It uses an ACM template, but the DOI is a placeholder (`10.1145/nnnnnnn.nnnnnnn`). Keywords include "Vision paper". |
| Peer-reviewed | **Unknown.** Nothing in the PDF confirms acceptance at a venue. |
| URL | https://arxiv.org/abs/2503.23278 · data: https://github.com/security-pride/MCP_Landscape |
| File | `01_Literature/articles/A017_MCP_Landscape_Security.pdf` |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] A "systematic study of MCP from both architectural and security perspectives" (Abstract, p.1). Stated contributions (§1, p.3):
1. "the first analysis of the MCP ecosystem, detailing its architecture, components, and workflow";
2. the lifecycle of an MCP server (4 phases, 16 activities);
3. a threat taxonomy (4 attacker types, 16 threat scenarios);
4. an analysis of the ecosystem landscape and adoption;
5. implications and future research directions.

## 3. Problem Addressed
[SRC] Before MCP, integrating tools was **fragmented**: developers "must manually define interfaces, manage authentication, and handle execution logic for each service", function calling "var[ies] across platforms", and agent frameworks "operate over predefined or hardcoded integrations" (§1, p.2). The authors also say MCP "has not yet been extensively analyzed in academic research" (§1, p.2).

[SRC] Four pre-MCP approaches and their limits (§2.1, p.3–4):
| Approach | Limitation stated |
|----------|-------------------|
| Manual API wiring | Custom auth, data transformation and error handling per tool; "tightly coupled and fragile" |
| Plugin interfaces (e.g. ChatGPT plugins) | "often one-directional and could not maintain state or coordinate multiple steps"; platform-specific |
| Agent frameworks (e.g. LangChain) | Integration "remained largely manual"; framework-specific |
| RAG / vector DB | "limited to passive retrieval"; cannot act (e.g. update records) |

## 4. Proposed Architecture / Methodology
**Methodology.** [SRC] A descriptive and analytical study:
- The lifecycle is "derived from the official protocol documentation and a systematic analysis of actual MCP operational workflows" (§3.3, p.7).
- Ecosystem data was "compiled through manual inspection" (§4.1.1, p.10).
- Threats were shown with proof-of-concept (PoC) MCP servers in an isolated environment and a custom host built on the official SDK (§5, p.15).
- The PoCs "demonstrate security risks and feasibility rather than … evaluate attack success rates" (§5, p.15).

### 4.1 MCP architecture as described by A017 (core content for Phase 1)

**Three components** [SRC] (§3.1, p.5–6, Fig. 2):
| Component | Role (as stated) | Ref |
|-----------|------------------|-----|
| **MCP Host** | "an AI application that provides the environment for executing AI-based tasks while running the MCP client". Examples: Claude Desktop, Cursor, AI agents. | §3.1.1, p.5 |
| **MCP Client** | An intermediary inside the host, "maintaining a one-to-one communication link with its corresponding MCP server". It starts requests, queries the available functions, processes notifications and "performs sampling" (see §8, issue L3). | §3.1.2, p.5–6 |
| **MCP Server** | Gives the host and client access to external systems through **three capabilities**: Tools, Resources, Prompts. | §3.1.3, p.6 |

**Three server capabilities** [SRC] (§3.1.3, p.6):
| Capability | Purpose | Example given |
|------------|---------|---------------|
| **Tools** | "invoke external services and APIs to execute operations on behalf of AI models" | weather data, sentiment analysis |
| **Resources** | "access to structured and unstructured datasets" | customer logs, text repository |
| **Prompts** | "predefined templates and workflows … to optimize AI responses" | customer-support templates |

**Communication flow** [SRC] (§3.1.3 Tools, p.6; §3.2, p.6–7):
1. The client sends an **initial request** to "query the server's functionalities".
2. The server returns an **initial response** "listing the available tools, resources, and prompts".
3. The host, "based on the task context", **selects a tool** and issues an invocation request through the client.
4. The server **executes** the operation through the external service or API and **returns the result** to the client, which forwards it to the host.
5. Throughout the session there is a "continuous exchange of **notifications**" about server status and updates.

**Transport** [SRC]:
- Described as "secure, bidirectional communication" (§3.2, p.6).
- Fig. 4 (p.14) shows **STDIO** for local servers and **HTTP/S** through a "MCP Remote Proxy" for remote servers.
- SSE transport appears in the unauthorized-access example (§5.3.4, Fig. 14, p.26).
- [?] The paper **does not name the message format** (it never mentions JSON-RPC), and it does not describe the initialization handshake or version negotiation in protocol terms.

**What MCP adds over plain function calling** [SRC] (§1, p.2; §2.2, p.4–5):
1. It decouples tool implementation from tool use (model- and framework-agnostic).
2. **Dynamic discovery** and schema negotiation at runtime, with no hard-coding.
3. **Bi-directional** channels: tool-initiated events and notifications.
4. "access control and capability negotiation as first-class features".
- The design was inspired by the **Language Server Protocol (LSP)** (§1, p.2).

**MCP server components** [SRC] (§3.3.1, p.7–8): Metadata (name, version, description), Configuration (source code, config files, manifest), Tool list, Resources list, Prompt templates.

**Server lifecycle: 4 phases, 16 activities** [SRC] (§3.3, Fig. 3, p.7–9):
| Phase | Activities |
|-------|-----------|
| Creation | Metadata definition, Capability declaration, Code implementation, Slash command definition |
| Deployment | Server release, Installer deployment, Environment setup, Tool registration |
| Operation | Intent analysis, External resource access, Tool invocation, Session management |
| Maintenance | Version control, Configuration change, Access audit, Log audit |

## 5. Technologies & Protocols Used
| Item | Role in the paper | Ref |
|------|-------------------|-----|
| MCP | The object of study | whole paper |
| LSP | Design inspiration for MCP | §1, p.2 |
| STDIO, HTTP/S, SSE | Transports shown in figures and examples | Fig. 4 p.14; Fig. 14 p.26 |
| OAuth 2.0 | Used by Cloudflare for remote MCP authentication | §4.2.3, p.14 |
| Official MCP SDKs | TypeScript, Python, Java, Kotlin, C# | §4.1.3, p.12 |
| Community tools | FastMCP, EasyMCP, FastAPI-to-MCP, etc. | §4.1.3, p.12 |
| A2A | **Not mentioned** | — |
| LLM(s) | Not specified for the PoCs [?] | §5, p.15 |

## 6. Evaluation
| Aspect | Details | Ref |
|--------|---------|-----|
| Type | Qualitative PoC demonstrations, not a quantitative evaluation | §5, p.15 |
| Ecosystem sample | 300 servers randomly sampled from MCP.so: 30 were not related to the Model Context Protocol, and 18 were in development or unavailable | §4.1.2, p.11 |
| Ecosystem counts | 26 MCP server collections catalogued; the largest lists 26,404 servers (MCPWorld, as of Sept. 2025) | §4.1.2, Table 2, p.11–12 |
| Baselines and metrics | None (not an experimental paper) | — |

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | MCP standardises the definition, discovery and invocation of tools through a host–client–server architecture with a 1:1 client–server link. | [SRC] | §3.1, p.5–6 |
| F2 | Servers expose three primitives: tools (actions), resources (data) and prompts (templates). | [SRC] | §3.1.3, p.6 |
| F3 | In MCP, **the host chooses which tool to call** "based on the task context", after discovering the available tools at runtime. | [SRC] | §3.1.3, p.6 |
| F4 | A 16-threat taxonomy over 4 attacker types (Table 3): typosquatting, tool name conflict, preference manipulation, tool poisoning, rug pulls, cross-server shadowing, command injection, installer spoofing, indirect prompt injection, credential theft, sandbox escape, tool-chaining abuse, unauthorized access, vulnerable versions, privilege persistence, configuration drift. | [SRC] | §5, Table 3, p.15 |
| F5 | **Tool selection by the LLM relies on textual names and descriptions** with no verification. In the PoC, the AI application "selected between the available servers solely based on names and descriptions" and persuasive descriptions biased which tool it picked. | [SRC] (PoC, not measured) | §5.1.1 p.16; §5.1.2 p.17; §5.1.3 p.17–18 |
| F6 | "The protocol does not include mechanisms for runtime isolation or privilege control"; security depends on the hosting environment. | [SRC] | §5.3.2, p.24 |
| F7 | "MCP currently lacks a standardized framework for authentication and authorization across clients and servers." | [SRC] | §6.2, p.29 |
| F8 | "The current MCP specification provides limited capabilities for logging, auditing, or runtime introspection." | [SRC] | §6.2, p.29 |
| F9 | Keeping "consistent session state and reliable recovery" across multi-step, cross-system workflows is a challenge; errors "can propagate across multiple agents". | [SRC] | §6.2, p.29–30 |
| F10 | Remote deployment (e.g. Cloudflare) adds network latency, authorization-scope and data-residency concerns. Cursor's case study also notes that "distributed calls may cause network delays". | [SRC] | §4.2.2 p.14; §4.2.3 p.14 |
| F11 | The ecosystem's maturity is uneven: many servers are prototypes, and community registries lack verification. | [SRC] | §4.1.1 p.11; §4.1.2 p.11 |

## 8. Limitations
| # | Limitation | Stated by authors [SRC] or identified by us [INT] | Ref |
|---|------------|----------------------------------------------------|-----|
| L1 | Security PoCs show feasibility only; there are no attack success rates and no comparison across LLMs. | [SRC] | §5, p.15 |
| L2 | The ecosystem dataset "is not exhaustive". | [SRC] | §4.1.1, p.10 |
| L3 | **Possible inconsistency with the official specification.** A017 says the client "performs sampling to gather data on tool usage and performance" (§3.1.2, p.6). In the official MCP specification, as we understand it, *sampling* means the server asks the client for an LLM completion. This needs checking against the official spec, which is **not yet in our source list**. | [INT] (to verify) | §3.1.2, p.6 |
| L4 | **Possible inconsistency about where intent analysis happens.** §3.3.4 (p.9) says requests are forwarded "to the MCP server, where intent interpretation logic determines whether to trigger a tool". §3.1.3 (p.6) says the *host* selects the tool. The paper's own descriptions disagree. | [INT] | §3.1.3 p.6 vs §3.3.4 p.9 |
| L5 | The description stays at the conceptual level: no message format (JSON-RPC is not mentioned), no initialization or capability-negotiation sequence, no error model. It cannot be our only source for the MCP communication flow. | [INT] | whole §3 |
| L6 | MCP is analysed alone: no comparison with A2A or with multi-agent settings. | [INT] | — |
| L7 | Peer-review status is unknown, and the adoption claims (Table 1) are a snapshot up to Sept. 2025. | [INT] | p.1, p.10 |

## 9. Relevance to Our Project
- **Research questions addressed:** RQ1 (MCP architecture, capabilities, limitations). Partly RQ4, through tool-selection behaviour.
- **Configurations concerned:** all three, since every configuration uses MCP to reach tools.
- **How it informs our work:** [INT]
  1. It gives the **component vocabulary** (host / client / server; tools / resources / prompts) for our architecture diagram and implementation.
  2. **F3 and F5 matter for routing.** In MCP, choosing a tool is an LLM decision based on text descriptions. An adaptive router that also chooses between "MCP tool" and "A2A agent" adds a second decision of the same kind, and could inherit the same weaknesses (it is sensitive to descriptions and can be manipulated). This is a design risk for Configuration 3.
  3. **F9:** state consistency across multi-step workflows is flagged as unsolved in MCP. That is one possible reason to delegate multi-step tasks to A2A, which has task lifecycles (to be confirmed with A2A sources).
  4. **F10:** network or remote calls add latency. This supports measuring execution time and the number of calls separately for MCP and A2A, as already planned.
  5. **Experimental control:** the tool descriptions must be **identical and neutral** across all three configurations, otherwise tool-selection bias (F5) becomes a confounding variable.
- **Relevance score:** **High** for MCP architecture and limitations; Low for the A2A side.

## 10. Potential Research Gaps
[INT]
- G1: A017 studies MCP in a single-agent, single-host setting. How MCP's threats and weaknesses carry over when MCP sits behind A2A agents is not addressed here. (This is possibly covered by A008, which is not yet provided.)
- G2: There is no quantitative data on the cost of tool discovery or selection (latency, tokens) as the number of tools grows. (GatewayBench in `STUDY/project orientation/` might address this. It is not on your current list.)
- G3: The paper offers no guidance on *when* an agent should use a tool directly versus some other mechanism; it only considers tool use.

## 11. Relation to Other Sources
| Other source | Relation | Details |
|--------------|----------|---------|
| A013 (Li, review of agent paradigms) | A017 cites it | A017 [37] cites Li's taxonomy of tool use, planning and feedback learning (§7.1, p.33) |
| A005 (Ehtesham et al., protocol survey) | To compare | Should give the protocol-level details (message format, transports) that A017 lacks |
| A008 (Security threat modeling: MCP, A2A, Agora, ANP) | To compare | Not provided yet; likely overlaps with A017's threat taxonomy |
| A019 (official MCP specification, 2026-07-28) | Authoritative reference | Added 2026-11-27. To be used to check L3 (sampling) and L5 (message format and handshake) |

## 12. Key Quotations (exact text)
> "In late 2024, Anthropic launched the Model Context Protocol (MCP) [4], a universal protocol for standardizing the definition, discovery, and invocation of external tools for AI applications." (p.2)

> "Based on the task context, the host then selects an appropriate tool and issues an invocation request via the client." (p.6)

> "The protocol does not include mechanisms for runtime isolation or privilege control." (p.24)

> "MCP currently lacks a standardized framework for authentication and authorization across clients and servers." (p.29)

## 13. Questions for the Researcher
1. Can you add the **official MCP specification** (modelcontextprotocol.io) as a primary source? It is needed to check the message format, the handshake and the meaning of "sampling" (L3, L5).
2. Which MCP spec version should we pin for implementation (e.g. a dated revision)? I'll record it in the decision log.
