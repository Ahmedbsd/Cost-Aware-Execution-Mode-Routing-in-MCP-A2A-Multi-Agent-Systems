# Literature Analysis — [A025] GatewayBench: Unified Capability and Security Evaluation Platform for MCP Gateways

> **Labels:** **[SRC]** = stated in the paper (section, table or figure given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A025 |
| Authors | Zheng, Y. (Tsinghua); Chen, Z. (U. Chicago); Li, H.; Li, B. (UIUC) |
| Year / Venue | 2026 · arXiv 2610.23449v1 (16 Oct 2026), "Preprint", 15 pp. |
| Peer-reviewed | [?] Not stated |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] "the first systematic benchmark of MCP gateways": how gateway design affects agent **capability, efficiency and security** as the number of tools grows (Abstract; §1).

## 3. Problem Addressed
[SRC] "as the number of available tools grows, agents may struggle with tool discovery and selection, leading to degraded task performance, increased computational overhead, and potentially greater exposure to malicious tools" (Abstract). The MCP gateway sits between the agent and upstream servers and "shap[es] the tool surface exposed to the reasoning model" (§3).

## 4. Methodology
[SRC]
- **Gateway taxonomy (§3, Fig. 2):** *flattened* gateways expose every tool from every server in one list; *hierarchical* gateways expose **meta-tools for tool discovery**, so the agent retrieves only the tools it needs.
- **Benchmark (§4):** 524 tasks over 6 domains; a pool of **11,118 real tools from 251 MCP servers**; 0 / 500 / 1,000 / 1,500 task-irrelevant "noisy" tools injected; verifiable judges check environment state.
- **Experiments (§5.1):** 7 gateways; models GPT-5.1 and GPT-5.4; harnesses OpenAI Agents SDK and OpenClaw; one factor varied at a time; 450 benign + adversarial tasks; **a single run** "due to time and cost constraints".
- **Metrics:** task success rate (TSR); attack success rate, direct (ASRd) and indirect (ASRind: tool injection and environment injection); task time; tokens per turn.

## 5. Technologies & Protocols
MCP, MCP gateways (agentcore, agentgateway, litellm, lunar, enkrypt, strata…), OpenAI Agents SDK, OpenClaw, GPT-5.1, GPT-5.4.

## 6. Evaluation — key numbers
| Result | Value | Ref |
|--------|-------|-----|
| Tokens per turn, **flattened**, 0 → 1,500 noisy tools (GPT-5.4) | **8.3k → 233.3k** | §5.2, Fig. 5 |
| Tokens per turn, **hierarchical**, 0 → 1,500 | 9.1k → 12.6k | §5.2, Fig. 5 |
| Task time with 0 noisy tools: flattened vs hierarchical | **20.8 s vs 30.1 s** (flattened is faster) | §5.2 |
| Task time with 1,500 noisy tools: flattened vs hierarchical | **64.1 s vs 38.7 s** (crossover between 500 and 1,000 tools) | §5.2 |
| Benign TSR drop, 0 → 1,500 tools | Flattened −10.0 / −3.9 / −6.0 pts; hierarchical ≤ −5.5 pts (0 under GPT-5.4) | §5.2, Table 3 |
| Indirect attack success, mean (hierarchical vs flattened) | e.g. 19.6 % vs 60.5 % | §5.2, Table 2 |
| Weaker model (GPT-5.1): mean TSR drop | Hierarchical −37.6 pts vs flattened −11.9 pts | §5.2 |

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | "the underlying model and agent harness jointly affect how well a gateway performs" | [SRC] | §5 |
| F2 | Flattened gateways are "faster and cheaper on small tool sets but suffer from linear growth in task time and token consumption as more noisy tools are injected" | [SRC] | §5 |
| F3 | Hierarchical (discovery-based) gateways are more robust to indirect tool injection and scale better, **but add discovery turns** and can fail badly with weaker models ("invokes hallucinated tools") | [SRC] | §5.2 |
| F4 | **Exposing all tool schemas in the context costs tokens on every turn**, because "every turn's prompt carries all tool schemas" | [SRC] | §5.2 |
| F5 | The gateway "should be designed and evaluated together with other harness components" | [SRC] | §6 |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | Single run, with no variance or confidence intervals | [SRC] | §5.1 |
| L2 | Only OpenAI models | [INT] | §5.1 |
| L3 | MCP-only: no A2A or multi-agent setting | [INT] | — |
| L4 | Preprint, not peer-reviewed | [INT] | p.1 |

## 9. Relevance to Our Project
- **RQs:** RQ1 (MCP limitations at scale), **RQ4** (the cost of direct tool use depends on tool-set size), RQ5 (metric design).
- **Configurations:** C1 especially.
- [INT] **Important for the fairness and design of our experiment:**
  1. **A confound to control.** In C1 (single agent, MCP only), the one agent sees **all** tools. In C2/C3, each specialist sees only its own subset. By F2 and F4, C1 would be penalised in tokens *just because of tool-list size*, not because of its orchestration. **We must report the tool count per agent and the tokens spent on tool schemas**, and/or include a C1 variant with a tool-retrieval step. → To be decided in Phase 4 (candidate decision).
  2. **There is a cost crossover** (time: 20.8 s vs 30.1 s with few tools, reversed with many). This supports our hypothesis H1/H4 that *the best routing depends on task and context size*, and that discovery or delegation steps have a fixed overhead that pays off only beyond some scale. This is **evidence by analogy** (gateway design, not A2A), not direct support.
  3. **F1 (model × harness interaction):** results are model-dependent. Our study uses one LLM (master rule), so we must state that our conclusions are conditional on that model.
  4. **Metrics to copy:** TSR, tokens per turn, task time. These line up with our planned metrics.
- **Relevance:** **High** (methodological).

## 10. Potential Research Gaps
[INT] Discovery-based gateways are a *form of routing* inside MCP: they choose which tools to show. Nobody here compares that with routing to **agents** (A2A). The question of "tool retrieval vs agent delegation" is open in this source.

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A017 | Quantifies A017 gap G2 | The cost of the tool surface as tools grow |
| A008 | Consistent | Selection depends on how the tool surface is exposed and ordered |
| A011, A018 | Related | Tool retrieval / selection stage of the tool-learning pipeline |

## 12. Key Quotations
> "a flattened gateway keeps the entire tool list in the agent's context throughout the task, so every turn's prompt carries all tool schemas, whereas a hierarchical one keeps all but the retrieved tools out of context." (§5.2)

> "What flattened gateway saves in turns on a small tool set it more than repays in context once the tool set is large." (§5.2)

## 13. Questions for the Researcher
None.
