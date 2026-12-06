# [A034] Orchestrating Intelligence: Confidence-Aware Routing for Efficient Multi-Agent Collaboration across Multi-Scale Models (OI-MAS)

> **[SRC]** = stated in the paper · **[INT]** = our interpretation · **[?]** = missing or unclear

| Field | Value |
|-------|-------|
| Authors | Wang, J.; Zhao, S.; Liu, J.; Wang, H.; Li, W.; Qin, B.; Liu, T. (HIT; CASIA) |
| Year / Venue | 2026 · arXiv 2601.04861v2 (cs.AI), 13 pp. Peer review [?] |
| Type | Method + benchmark evaluation |

**Problem [SRC]:** MAS "typically deploy large language models (LLMs) uniformly across all agent roles, failing to account for the varying cognitive demands of different reasoning stages" (Abstract).

**Method [SRC] (§3):**
- **State-dependent two-level routing.** At each reasoning turn a *role router* activates roles (decomposer, generator, refiner, verifier, ensembler, early-stop…), and a *model router* picks a model scale from a pool (Qwen 3B/7B, Llama 8B/70B).
- The routing policy is **trained** with a reinforcement-learning-style objective: a sparse correctness reward minus a computational-cost term C(r_t, m_t) (§3.3).
- **Confidence** is used as a signal of task complexity, to avoid relying on large models when it isn't needed.

**Evaluation [SRC] (§4):**
- Benchmarks: GSM8K, MATH, MedQA, GPQA, MBPP; out-of-distribution test on HumanEval.
- Baselines: LLM-Debate, GPTSwarm, AFlow, MaAS, **MasRouter** (which routes collaboration modes, roles and LLMs).
- "improving accuracy by up to 12.88% while reducing cost by up to 79.78%" (Abstract).

**Findings [SRC]:**
1. Adaptive, cost-penalised routing over roles and models improves the accuracy–cost trade-off (Abstract; §4.2).
2. Prior routing (e.g. MasRouter) "is static, determined once at the beginning of a task and unable to adapt to evolving states" (§5.1, line ~264).

**Limitations:**
- [SRC] Memory governance not studied; the balance may not hold "in highly concurrent, large-scale deployments"; safety is not a focus (Limitations).
- [INT] Pure reasoning benchmarks: **no tools, no MCP, no A2A, no external agents**.
- [INT] Requires training data with ground-truth answers.

**Relevance [INT]:**
- **The strongest prior art for "cost-aware adaptive routing"** in multi-agent LLM systems.
- It routes **roles and model sizes**, not **execution modes** (tool vs delegate vs coordinate) across **protocol boundaries**.
- Its **reward = success − λ·cost** formulation is directly relevant to how we would *define* a cost-aware objective (Phase 4, not now).
- Also points to **MasRouter** (Yue et al., 2025) as a further related router, not yet in our corpus.
- **High** relevance.
