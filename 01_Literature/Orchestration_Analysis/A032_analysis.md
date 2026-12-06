# [A032] Tool-to-Agent Retrieval: Bridging Tools and Agents for Scalable LLM Multi-Agent Systems

> **[SRC]** = stated in the paper · **[INT]** = our interpretation · **[?]** = missing or unclear

| Field | Value |
|-------|-------|
| Authors | Lumer, E.; Nizar, F.; Gulati, A.; Basavaraju, P. H.; Subbiah, V. K. (PwC U.S.) |
| Year / Venue | 2025 · arXiv 2511.01854v2 (cs.CL), 10 pp. Peer review [?] |
| Type | Method + retrieval benchmark |

**Problem [SRC]:** "given a user query, should the system select a specific tool or leverage an entire agent (e.g., an MCP server)…?" Agent-first retrieval "obscures fine-grained tool functionality", while tool-only retrieval ignores the context of the surrounding bundle (§1). Forwarding every tool description is impractical: "one MCP server with 26 tools can consume over 4,600 tokens" (§1).

**Method [SRC]:**
- Tools and their parent agents are embedded in **one vector space**, linked through ownership metadata (a bipartite graph G = (A, T, E)) (§2).
- Retrieval takes the top-N entities (BM25 + dense), maps each tool to its owner agent, and returns the top-K unique agents (Algorithm 1).
- Two query modes: direct querying and step-wise querying (query decomposition) (§2).

**Evaluation [SRC] (§3, Tables 1–2):**
- LiveMCPBench: 70 MCP servers, 527 tools, 95 questions (on average 2.68 steps and 1.40 agents per question); 8 embedding models.
- Recall@5 = **0.83**, against MCPZero 0.70 and ScaleMCP 0.74.
- The abstract reports +19.4 % Recall@5 and +17.7 % nDCG@5 over the previous state of the art. ⚠ The contributions list (§1) swaps the two figures (17.7 % Recall@5, 19.4 % nDCG@5) [INT: internal inconsistency].
- 39.13 % of the retrieved top-K items come from the agent corpus.

**Findings [SRC]:**
1. Indexing tools and agents together beats agent-only retrieval.
2. The improvements are stable across embedding models.

**Limitations [INT]:**
- The "agents" are **MCP servers** (tool bundles), not autonomous A2A agents.
- It measures **retrieval accuracy only**: no task execution, success rate, latency or cost.
- It never considers delegating to a reasoning agent instead of calling a tool.
- No A2A at all.

**Relevance [INT]:**
- **The closest prior art to "one candidate list of tools and agents"** (our Phase 1 idea, A020 §9).
- Under the analysis-sheet rules, our "joint tool/skill ranking" idea is **not novel**.
- It leaves open (a) whether the retrieved choice actually leads to better *task outcomes or cost*, and (b) whether the same holds with A2A agents that have their own reasoning and LLM cost.
- **High** relevance (capability-based selection; novelty check).
