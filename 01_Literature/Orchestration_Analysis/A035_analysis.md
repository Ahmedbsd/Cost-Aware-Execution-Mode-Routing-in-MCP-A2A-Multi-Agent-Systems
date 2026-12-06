# [A035] MCP-Zero: Active Tool Discovery for Autonomous LLM Agents

> **[SRC]** = stated in the paper · **[INT]** = our interpretation · **[?]** = missing or unclear

| Field | Value |
|-------|-------|
| Authors | Fei, X.; Zheng, X. (Xiamen U.); Feng, H. (USTC) |
| Year / Venue | 2025 · arXiv 2506.01056v4 (cs.AI), 11 pp. Peer review [?] |
| Type | Method + dataset + evaluation |

**Problem [SRC]:** current agents "inject pre-defined tool schemas into prompts, reducing models to passive selectors". Retrieval methods rely on "single-round matching based on initial user queries: if the retrieval fails, task completion becomes impossible" (Abstract; §2).

**Method [SRC] (Abstract):**
1. **Active Tool Request**: the model itself writes a structured request describing the tool it needs (a "capability gap").
2. **Hierarchical Semantic Routing**: a two-stage match, server first, then tool.
3. **Iterative Capability Extension**: the agent builds cross-domain toolchains step by step while keeping its context small.

**Evaluation [SRC]:**
- Builds the **MCP-tools** dataset: 308 servers, 2,797 tools.
- Accurate selection among "nearly 3k candidates across 248.1k tokens".
- "**98% reduction in token consumption on APIBank** while maintaining high accuracy".
- Multi-turn performance stays consistent as the ecosystem grows.

**Findings [SRC]:** on-demand, hierarchical tool discovery keeps the context small while preserving selection accuracy.

**Limitations [INT]:**
- A single agent only: no delegation and no A2A.
- Focused on tool *selection* accuracy and token use, not on end-to-end task cost under different coordination modes.
- A032 later reports a higher Recall@5 than MCP-Zero on LiveMCPBench (0.83 vs 0.70).

**Relevance [INT]:**
- An example of **hierarchical (coarse-to-fine) and agent-initiated dynamic selection** within MCP.
- Confirms the context-cost problem of exposing every tool, as A025 found with flattened gateways.
- Its "capability gap" signal is an idea parallel to A018's capability-boundary awareness, a possible *delegation trigger*.
- **Medium–High** relevance.
