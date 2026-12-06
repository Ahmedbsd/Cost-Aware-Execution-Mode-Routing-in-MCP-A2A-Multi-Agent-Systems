# Novelty Check (D021): [A036] MasRouter and [A037] AgentOrchestra

> **[SRC]** = stated in the paper · **[INT]** = our interpretation · Read on 2026-11-30, focused on routing (abstract, formalization, discussion).

## [A036] MasRouter: Learning to Route LLMs for Multi-Agent Systems
| Field | Value |
|-------|-------|
| Authors | Yue, Y.; Zhang, G.; Liu, B.; Wan, G.; Wang, K.; Cheng, D.; Qi, Y. (Tongji; Wuhan; NTU; IDEA) |
| Year / Venue | 2025 · arXiv 2502.11133v1 (cs.LG). Peer review [?] |

**What it does:**
- [SRC] It defines **Multi-Agent System Routing (MASR)**: for each query, pick a **collaboration mode** T (e.g. "Chain, Tree, LLM-Debate"; experiments also use Star, self-consistency and ensembles), **agent roles** R, and an **LLM per agent** M (§3.1–3.2).
- [SRC] A **trained cascaded controller network** builds the multi-agent system step by step.
- [SRC] The objective maximizes **utility U(S; q, a) − λ · cost C(S; q)**, where cost covers "LLM calls" and tokens (§3, Eq. 13; notation table).
- [SRC] Results: +1.8 to 8.2 % over the state of the art on MBPP; up to 52.07 % less overhead on HumanEval (Abstract).

**What it does NOT do [INT]:**
- **No tools, no MCP, no A2A.** Every option is a configuration of LLM agents that the router fully controls (it picks their models).
- **No "direct tool execution" option.**
- It needs labelled training queries.
- It measures accuracy and cost, **not routing accuracy against an oracle**.

**Impact on our gap [INT]:** "cost-aware selection of collaboration mode" (single, chain, star…) is **established**. We must not claim cost-aware *coordination-mode* routing as new. What remains distinct:
- (a) the decision crosses **protocol boundaries**, between a direct MCP tool call and **opaque remote A2A agents** whose models and internals the router **cannot choose or see** (A020 §1.2);
- (b) the **evaluation** of routing accuracy and misrouting cost in such a stack.

## [A037] AgentOrchestra: Orchestrating Multi-Agent Intelligence with the Tool-Environment-Agent (TEA) Protocol
| Field | Value |
|-------|-------|
| Authors | Zhang, W.; Zeng, L.; Xiao, Y.; Li, Y.; Cui, C.; Zhao, Y.; Hu, R.; Liu, Y.; Zhou, Y.; An, B. (Skywork AI; NTU) |
| Year / Venue | 2025–2026 · arXiv 2506.12508v6 (28 May 2026), 51 pp. Peer review [?] |

**What it does:**
- [SRC] It proposes a **new protocol, TEA**. It argues that A2A and MCP "do not adequately support lifecycle-aware coordination across agents, tools, and environments", and allows tools, environments and agents to change roles (e.g. Agent-to-Tool) (Abstract; Table 1; App.).
- [SRC] **AgentOrchestra** is "a hierarchical multi-agent framework in which a central planner coordinates specialized sub-agents", with "tree-structured routing", and a Tool Generator that creates missing tools (Abstract; §1).
- [SRC] It reaches 89.04 % on the GAIA test set.
- [SRC] It admits that "multi-agent coordination can introduce latency and switching overhead, which motivates future work on **more adaptive routing and selective invocation policies**" (App. E.1).

**What it does NOT do [INT]:**
- It replaces MCP and A2A with its own protocol.
- It has no cost-aware choice between direct tool use and delegation.
- The planner always delegates hierarchically.

**Impact on our gap [INT]:** it **supports** the gap. Its authors name adaptive and selective invocation as open. Hierarchical central planning itself is established.

## Conclusion of D021 [INT]
The refined gap (D019) **survives, narrowed**. Phase 4 must:
- **build on** MasRouter, OI-MAS (A034), Tool-to-Agent Retrieval (A032) and A030;
- present the router as an **adaptation of the established utility − λ·cost routing idea** to a protocol-heterogeneous decision space (MCP tool vs opaque A2A agents), plus its **evaluation**;
- not present the router as a new routing paradigm.
