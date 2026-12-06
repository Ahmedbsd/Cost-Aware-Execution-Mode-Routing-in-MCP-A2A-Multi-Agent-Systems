# Literature Analysis — [A018] The Evolution of Tool Use in LLM Agents: From Single-Tool Call to Multi-Tool Orchestration

> **Labels:** **[SRC]** = stated in the paper (section given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A018 |
| Authors | Xu, H.; Li, C.; Ma, X.; Ou, X.; Zhang, Z.; He, T.; Liu, X.; Wang, Z.; Liang, J.; Chu, Z.; Liu, R.; Mu, R.; Tu, D.; Liu, M.; Qin, B. (Harbin Institute of Technology; Harvard; Huawei) |
| Year / Venue | 2026 · arXiv 2603.22862v2 (cs.SE), 2 Apr 2026, 35 pp. ACM template with a placeholder venue |
| Peer-reviewed | [?] Not stated |
| Date analysed | 2026-11-27 |
| Sections read | §1.1, §2 (formulation), §3.2, §6.2 (incl. 6.2.1–6.2.2), §7.1, §9.1, §9.4, §10; MCP mentions |

## 2. Research Objective
[SRC] To review "recent progress in multi-tool LLM agents", unify task formulations, and organize the field along six dimensions: inference-time planning, training, safety, efficiency, capability completeness, and benchmarks (Abstract).

## 3. Problem Addressed
[SRC] "can a model select an appropriate tool and produce a valid call? That abstraction is no longer sufficient … a key challenge lies not only in tool access, but also in **orchestration**" (§1.1).

## 4. Methodology / Content
[SRC]
- **Formal model (§2):** a task Q; an environment with latent state S and observations O; a tool inventory D whose schemas give name, description, constraints and return format; an execution interface `Exec(tool, args; state) → (feedback, new state)`.
- **Long-horizon orchestration (§3.2):** "cognitive division of labor, standardized semantic routing, and long-term dynamic memory".
- **Efficiency (§6):** parallel execution, async decoupling, speculative reasoning (§6.1); cost and budget: **dynamic tool search** (§6.2.1), **adaptive model routing** (§6.2.2), caching (§6.2.3).
- **Completeness (§7):** capability-boundary perception, autonomous tool expansion, open-environment adaptation.

## 5. Technologies & Protocols
Survey-level. MCP is mentioned 5 times, mainly as a reference spec (2025-06-18) and through MCP-related works (MCP-Zero, MCP-Bench). **A2A: 0 mentions.**

## 6. Evaluation
None (this is a survey).

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | The field has shifted from single calls to **orchestration** under state, failure, latency, cost and safety constraints | [SRC] | §1.1; §10 |
| F2 | "filling massive tool descriptions into the context all at once leads to wasted resources and performance degradation"; the mainstream fix is query-based dynamic tool retrieval (ToolLLM, AnyTool) | [SRC] | §6.2, §6.2.1 |
| F3 | **Adaptive model routing**: "dynamically matches model size to task difficulty" (FrugalGPT cascades, RouteLLM, SwiftSage) | [SRC] | §6.2.2 |
| F4 | Long-horizon competence depends "on how **execution responsibilities are routed and monitored**". Examples: HuggingGPT (semantic routing across expert models), Gradientsys (a multi-agent scheduler), and **Tool-to-Agent Retrieval**, which "jointly index[es] tools and their parent agents" | [SRC] | §3.2 |
| F5 | Models lack **capability-boundary awareness** and tend to hallucinate tools when the toolkit is insufficient | [SRC] | §7.1 |
| F6 | Open problems include "jointly optimize cost, latency, and quality under strict budget constraints" and "**adaptive orchestration**" | [SRC] | §9.4 |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | No coverage of A2A or of agent-to-agent protocols | [INT] | — |
| L2 | Broad survey: individual claims are summarized, not verified | [INT] | — |
| L3 | Preprint; peer review unknown | [INT] | p.1 |

## 9. Relevance to Our Project
- **RQs:** RQ1 (the agent-to-tool side), **RQ3/RQ4** (routing), and the novelty check.
- [INT]
  1. **⚠ Novelty alert for the Phase 3 check.** F4 points to works that are **very close to our C3 idea**:
     - *Tool-to-Agent Retrieval* (Lumer et al., 2025, arXiv 2511.01854) jointly indexes tools *and* agents. This resembles our "single candidate list of MCP tools and A2A skills" idea (A020 §9, item 2).
     - *Gradientsys* (Song et al., 2025, arXiv 2507.06520) is a multi-agent LLM scheduler with ReAct orchestration.
     - *Confidence-Aware Routing* (Wang et al., 2026, arXiv 2601.04861) routes across multi-scale models.
     - *MCP-Zero* (Fei et al., 2025, arXiv 2506.01056) performs active tool discovery.

     **These are not in our corpus yet. Recommendation: add them for Phase 3.**
  2. **F3 (model routing) is a different but related kind of routing**: it chooses *which model*, while we choose *which execution mode*. That distinction must be explicit in our problem statement.
  3. **F2** joins A011 F2 and A025 F2/F4 as a **third independent source** on tool-context cost. Our tool-count confound is well supported.
  4. **F5:** boundary awareness, i.e. knowing that the local tools are not enough, is a plausible **trigger signal for delegation** in C3. This is a design idea only.
  5. **Formal model (§2):** a ready vocabulary (task, state, tool inventory, Exec) we can extend for the problem formulation in Phase 4, e.g. adding an agent inventory alongside the tool inventory.
- **Relevance:** **High** (it directly links tool use to orchestration and routing).

## 10. Potential Research Gaps
[SRC→INT] "Adaptive orchestration" and joint optimization of cost, latency and quality are named as open (F6). The survey treats orchestration only *within* tool use. It **never discusses** protocol-level delegation to independent agents (A2A).

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A011 | Successor | Moves from the 4-stage single-tool pipeline to multi-tool orchestration |
| A025 | Consistent | Context cost of large tool sets |
| A007 | Complementary | A007 names runtime-adaptive coordination as its future work; A018 names adaptive orchestration as open |
| New leads | To add (Phase 3) | Lumer et al. 2025; Song et al. 2025; Wang et al. 2026; Fei et al. 2025 |

## 12. Key Quotations
> "These systems suggest that long-horizon competence depends not only on reasoning quality, but also on how execution responsibilities are routed and monitored." (§3.2)

> "Efficiency depends on decomposition, routing, and reuse." (§10)

## 13. Questions for the Researcher
- Should the four routing-related works listed in §9 be added to the corpus for Phase 3? (Recommended.)
