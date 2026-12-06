# Literature Analysis — [A030] Empirical Comparison of Agent Communication Protocols for Task Orchestration

> **Labels:** **[SRC]** = stated in the paper (section given) · **[INT]** = our interpretation · **[?]** = missing or unclear
> ⚠ **Most important Phase 2 source for our project**: it already compares MCP-only, A2A multi-agent and a hybrid router.

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A030 |
| Author | Dobrovolskyi, I. V. (independent researcher, Sunnyvale, CA) |
| Year / Venue | 2026 · arXiv 2603.22823. The PDF uses the template of the journal *Radio Electronics, Computer Science, Control* (p-ISSN 1607-3274), but its volume, DOI and dates are placeholders ("2000", "Received 00.00.2000") |
| Peer-reviewed | **[?] Unknown.** Acceptance is not confirmed by the PDF |
| Code / data | https://github.com/IvanDobrovolsky/mcp-vs-a2a-bench (MIT) (Data availability) |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] "develop a systematic pilot benchmark comparing tool integration, multi-agent delegation, and hybrid architectures for standardized queries at three levels of complexity", and quantify time, context, cost, error recovery and implementation complexity (Abstract).

## 3. Problem Addressed
[SRC] "No previous study has benchmarked these protocols head-to-head with controlled experiments" (§2). "the absence of empirical data to guide practitioners in selecting between MCP and A2A" (§2).

## 4. Architecture / Methodology
[SRC] (§3–§4)
- **Application:** an "Open Source Health Analyzer" that queries 4 public APIs (GitHub, npm, OSV.dev, Stack Overflow).
- **Architecture A, MCP-only:** one agent and 4 MCP tool servers over stdio. The agent decides which tools to call, and every response accumulates in **one context window** (Fig. 1).
- **Architecture B, A2A multi-agent:** a coordinator plus 4 specialist agents. Each specialist is a FastAPI server with an Agent Card at `/.well-known/agent.json` and JSON-RPC. The coordinator "discovers agents, plans a delegation, dispatches them **in parallel**, and synthesizes the results"; each specialist keeps its own context (Fig. 2).
- **Architecture C, Hybrid:** "a routing layer classifies query complexity using **keyword-based heuristics at zero LLM cost**. Simple queries are routed directly through MCP; complex queries are delegated via A2A" (Fig. 3).
- **Note [SRC]:** "The A2A specialist agents in this study use **direct API calls internally**; in production, they could use MCP" (§6). So the A2A arm does **not** combine A2A with MCP.
- **Design:** 30 queries (10 simple single-source, 10 medium multi-source, 10 complex multi-project), × 5 runs × 3 architectures = **450 executions**. One LLM (Claude Sonnet, `claude-sonnet-4-20250514`). Everything ran on **localhost**.
- **Metrics:** latency, total tokens, cost (at $3 / $15 per Mtok), number of LLM calls, number of API calls, LoC and cyclomatic complexity.
- **Statistics:** bootstrap 95 % CI (10,000 resamples), Mann–Whitney U with Bonferroni correction, Cliff's δ.
- **Correctness check:** numbers in the output compared with the API JSON; "no divergences … zero failures" (§4).

## 5. Technologies & Protocols
MCP (stdio), A2A (HTTP, JSON-RPC, Agent Card via the **older** `agent.json` path), FastAPI, Claude Sonnet 4.

## 6. Evaluation — key numbers (Table 1)
| Tier | Architecture | Latency (s) | Tokens | Cost ($) |
|------|--------------|-------------|--------|----------|
| Simple | MCP / A2A / Hybrid | **8.9** / 19.8 / 10.6 | 4,671 / **1,988** / 4,040 | 0.0169 / 0.0162 / 0.0162 |
| Medium | MCP / A2A / Hybrid | **30.3** / 36.0 / 34.8 | 9,965 / **6,420** / 6,556 | **0.0435** / 0.0521 / 0.0476 |
| Complex | MCP / A2A / Hybrid | 51.8 / **45.1** / 45.9 | 34,959 / **11,318** / 16,421 | 0.1297 / **0.0789** / 0.0941 |
- LoC: MCP 706, A2A 1,530 (2.2×), Hybrid 1,899 (§5).

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | **Complexity-dependent crossover:** MCP is faster on simple queries (8.9 s vs 19.8 s; δ = −0.90) and medium ones; A2A is faster on complex ones (45.1 s vs 51.8 s; δ = +0.29, small-to-medium) | [SRC] | §5, Fig. 4 |
| F2 | **Token cost is driven by context accumulation:** MCP uses 3.1× more tokens on complex queries (34,959 vs 11,318; δ = +0.84), giving a 39 % cost reduction for A2A | [SRC] | §5 |
| F3 | MCP's advantage is "zero overhead: no HTTP connections, no agent discovery, and no delegation LLM call"; A2A's advantage is "context isolation" | [SRC] | §6 |
| F4 | **The heuristic hybrid "tracks the winner"** at each tier with near-optimal performance | [SRC] | Abstract; §5 |
| F5 | A decision framework: MCP for single-source queries, A2A for complex multi-project orchestration, hybrid routing "when complexity is unknown at runtime" | [SRC] | §6, Fig. 5 |
| F6 | Future work includes "developing **adaptive routing** that explores the data crossover point" | [SRC] | Conclusions |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | One LLM (Claude Sonnet), one domain, localhost only ("network latency … could shift the crossover point"); 5 runs per query limits detection of small effects | [SRC] | §6 |
| L2 | **The A2A arm does not use MCP**: specialists call APIs directly, so it compares MCP vs A2A, not MCP vs A2A+MCP | [SRC] (§6) + [INT] |
| L3 | **The router is a static keyword heuristic**, tuned to a benchmark with 3 hand-labelled tiers. It is not learned or LLM-based, and its accuracy (how often a query lands in the right tier) is not reported | [SRC] (§3) + [INT] |
| L4 | **Task success is near-trivial:** all 450 runs succeeded, so no quality or success-rate differences could be observed | [SRC] (§4) + [INT] |
| L5 | Uses the pre-v1.0 A2A discovery path (`agent.json`) | [INT], checked against A020 §8.2 |
| L6 | Peer-review status unknown; a single author | [INT] |
| L7 | No multi-turn, `input-required` or failure-recovery scenarios, although "error recovery" is listed in the objective | [INT] |

## 9. Relevance to Our Project
- **RQs:** RQ2, **RQ5, RQ6** (it is directly our comparison), and the **novelty check**.
- [INT] **Critical consequences:**
  1. **Our three-configuration design is not new.** A030 already compares a single agent with MCP, multi-agent A2A, and a hybrid with complexity-based routing between MCP and A2A, measuring latency, tokens and cost.
  2. Our **Configuration 3 resembles A030's Hybrid**, except that A030's router is keyword-based. Any contribution must therefore come from **what A030 does not do**, which is listed under L2–L4 and L7 and in its own future work (F6).
  3. **What A030 supports:** H1 (MCP is cheaper or faster on simple tasks) and part of H2/H3. Our study could serve as a **replication and extension** on a different model and domain. This gives it scientific value, but we must present it honestly as such.
  4. **Methodology worth adopting:** query tiers, 5 repetitions, bootstrap CI, Mann–Whitney with Bonferroni, Cliff's δ, programmatic correctness checks.
- **Relevance:** **Very high**.

## 10. Potential Research Gaps (evidence-based)
- [SRC] Adaptive routing beyond the heuristic, exploring the crossover (F6).
- [SRC] Other models, distributed deployments, other domains (Conclusions).
- [INT, from L2] A2A agents that **themselves use MCP** (a true A2A+MCP stack) were not tested.
- [INT, from L4] Tasks where configurations **differ in success rate**, not only in cost.

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A007 | Complementary | A007 measured implementation complexity; A030 measures runtime cost. Both find A2A ≈ 2× more code |
| A025 | Consistent | Single-context token growth (A025: tool schemas; A030: accumulated tool responses) |
| A005 | Builds on | "confirms empirically the complementarity hypothesized qualitatively by Ehtesham et al." (§6) |
| A026 | Similar idea | AgentMaster also routes simple vs complex queries, but reports no efficiency metrics |

## 12. Key Quotations
> "In Architecture C (Hybrid), a routing layer classifies query complexity using keyword-based heuristics at zero LLM cost. Simple queries are routed directly through MCP; complex queries are delegated via A2A." (§3)

> "MCP's advantage on simple queries comes from zero overhead … A2A's advantage on complex queries comes from context isolation" (§6)

## 13. Questions for the Researcher
- Given A030, should our study be **repositioned** (e.g. as a replication and extension with an adaptive or LLM-based router, a true A2A+MCP stack and success-sensitive tasks)? This decision belongs to Phase 3/4, after the orchestration review.
