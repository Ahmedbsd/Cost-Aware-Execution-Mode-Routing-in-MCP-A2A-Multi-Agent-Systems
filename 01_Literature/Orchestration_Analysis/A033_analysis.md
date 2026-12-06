# [A033] Gradientsys: A Multi-Agent LLM Scheduler with ReAct Orchestration

> **[SRC]** = stated in the paper · **[INT]** = our interpretation · **[?]** = missing or unclear

| Field | Value |
|-------|-------|
| Authors | Song, X. (Emory); Wang, Z. (Gradient Network); Wu, S. (UT Arlington); Shi, T. (Toronto); Ai, L. (Gradient Network) |
| Year / Venue | 2025 · arXiv 2507.06520v1 (cs.MA), 28 pp. Peer review [?] |
| Type | System + small benchmark |

**Architecture [SRC] (§2–4):**
- A **centralized LLM Scheduler** runs a ReAct loop over a **Tool Registry** of agents. Each entry holds an endpoint, a description, an optional I/O type signature, **max parallel calls** and **cost per 1k tokens**. "The scheduler uses this for planning and load management."
- **One-to-many parallel dispatch** for independent subtasks; a hybrid sync/async dispatcher. Calls that exceed an agent's capacity are queued or rerouted.
- Retry and replan on failure; capacity and token gating; observability via SSE.
- The **agents are MCP-compatible tools** ("Each agent conforms to an MCP-compatible schema"). **No A2A.**

**Evaluation [SRC]:**
- GAIA, against a MinionS-style baseline (Table 2): accuracy **24.1 % vs 15.0 %**, latency **35 s vs 52 s**, normalized cost **0.22 vs 1.00**.
- A 33-task GAIA slice against Genspark (Table 4): 25 vs 23 correct; 34.6 s vs 90.1 s; $0.0038 vs $0.0125.

**Findings [SRC]:**
1. LLM-driven dynamic planning with parallel dispatch can raise success while cutting latency and cost (§5).
2. The registry carries **cost and capacity metadata** for scheduling (§2).

**Limitations:**
- [INT] Small evaluations (one 33-task slice), and the baselines are not standard multi-agent baselines.
- [INT] The text says "a **4.3×** improvement in speed", but its own Table 4 gives 90.1 / 34.6 ≈ **2.6×**, an internal inconsistency.
- [INT] It is not stated *how* the LLM uses the cost metadata (prompted or computed) [?].
- [INT] MCP only; no delegation to autonomous agents.

**Relevance [INT]:**
- An instance of **centralized, dynamic, cost-metadata-aware scheduling**, but at the **tool level within MCP**.
- Shows that "registry with cost/capacity, then LLM scheduler" exists, so a cost-aware LLM router is **not new in itself**.
- **Medium–High** relevance.
