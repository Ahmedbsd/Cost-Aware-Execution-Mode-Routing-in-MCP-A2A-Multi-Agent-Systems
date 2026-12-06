# Problem Formulation (Phase 3 output, PROPOSED, waiting for approval)

> Built only from the collected literature (Phases 1–3: 20 analysed sources).
> Labels: **[SRC: ID §]** = sourced · **[INT]** = our reasoning.
> **No solution design is included here** (master rule: wait for approval before Phase 4).

---

## 1. Research problem

**In plain words:**
In a system that uses MCP and A2A together, the orchestrator must keep deciding *how* to handle each incoming task:
- **(a)** call MCP tools itself;
- **(b)** hand the task to one specialist agent over A2A;
- **(c)** split the task across several agents over A2A.

A wrong choice is expensive, and today the choice is either fixed in advance or made by methods whose accuracy and cost nobody has measured.

**Evidence that the choice matters:**
- Direct MCP is about **2× faster on simple tasks** (8.9 s vs 19.8 s), while multi-agent A2A uses **3.1× fewer tokens and costs 39 % less on complex tasks** [SRC: A030 §5]. The best mode depends on the task.
- Single-context designs grow costly with the number of tools and the length of tool outputs. Tokens per turn went from 8.3k to 233.3k as tools were added [SRC: A025 Fig. 5], and context accumulation drives A030's crossover [SRC: A030 §6].
- Delegation has fixed overheads: discovery, task creation, state progression; 6 vs 2 coordination stages per interaction [SRC: A007 Table 1]. MCP's advantage is "no agent discovery, and no delegation LLM call" [SRC: A030 §6].

**Evidence that current decision methods are insufficient:**
- They are **static**: fixed workflows [SRC: A007 p.7; A029 §IV.B.3] or keyword rules [SRC: A030 §3].
- Or they are **adaptive but unmeasured**: "routing … success rates are not yet measured" [SRC: A027 §4]; "misclassification of query complexity" [SRC: A026 §6].
- **Strong adaptive, cost-aware routers exist, but not for this decision.** OI-MAS routes *roles and model sizes* with a cost-penalised trained policy, on reasoning tasks without tools or protocols [SRC: A034 §3–4]. Gradientsys schedules *MCP tools* with cost metadata [SRC: A033 §2]. Tool-to-Agent Retrieval ranks tools and MCP servers but measures retrieval only [SRC: A032 §3].
- Neither protocol specifies a selection policy; selection is left to the host or client [SRC: A019 architecture; A020; A005 §5.1.2].

**Problem statement (proposed):**
> *In standards-based multi-agent systems that combine MCP (agent–tool) and A2A (agent–agent), there is no empirically validated method for deciding, per task, between direct MCP tool execution, single-agent A2A delegation and multi-agent A2A coordination in a way that accounts for both task success and execution cost. Existing systems either fix this decision in advance, use keyword heuristics whose accuracy is unreported, or rely on LLM routing whose accuracy and cost have not been measured.*

---

## 2. Research gap (supported by literature)

| Element of the gap | Status in the literature | Evidence |
|--------------------|-------------------------|----------|
| Routing between direct MCP execution and A2A delegation | **Exists**, heuristic or unspecified | A030 §3; A026 §3.1 |
| Adaptive, cost-aware routing in MAS | **Exists**, for roles and model scales, not execution modes or protocols | A034 §3; A033 §2 |
| Joint tool + agent selection | **Exists**, retrieval accuracy only, "agents" = MCP servers | A032 §2–3 |
| Measured **routing accuracy** for execution-mode decisions | **Not found** | A027 §4 ("not yet measured"); A026 §6 (misclassification observed, not quantified); A030 (not reported) |
| **Adaptive / cost-aware** policy for this decision, **compared with static and heuristic** routers | **Not found**; named as future work | A030 Conclusions ("developing adaptive routing that explores the data crossover point"); A007 §6; A018 §9.4 |
| Evaluation in a **full A2A+MCP stack** (A2A agents that use MCP tools) | **Not found** among benchmarks | A030 §6 (specialists used direct APIs) |
| Tasks where modes differ in **success**, not only cost | **Not found** in A030 (100 % success) | A030 §4; A011 §6.2 calls for holistic evaluation |

**Gap statement (proposed):**
> *Prior work has (i) measured an MCP-vs-A2A cost crossover using a keyword router [A030], (ii) built A2A+MCP frameworks with unevaluated LLM routing [A026, A027], and (iii) developed cost-aware adaptive routers for model and role selection outside protocol settings [A034, A033]. **No study we reviewed evaluates adaptive, cost-aware routing across the three execution modes (direct MCP, single A2A delegation, multi-agent A2A coordination) in a full A2A+MCP stack, measuring routing accuracy together with task success and cost against static and heuristic baselines.***

**Honesty notes:**
- This is a **combination and evaluation gap**, not a new paradigm. It is incremental, but explicitly requested as future work by A030 and A007 and left open by A027.
- **Residual novelty risk:** the corpus is targeted, not systematic. Two named works were *not* reviewed: MasRouter (cited by A034, which routes "collaboration modes") and AgentOrchestra (seen in a search snippet). **Recommendation: check both before Phase 4** (see D021).

---

## 3. Refined research question

**Original (Phase 0):** "How can adaptive orchestration improve task execution in multi-agent systems combining MCP and A2A protocols?" This is too broad, and it is partly answered by A030.

**Refined RQ (proposed):**
> **To what extent does a cost-aware adaptive routing policy, one that selects per task between direct MCP tool execution, single-agent A2A delegation and multi-agent A2A coordination, improve the success–cost trade-off compared with (a) an MCP-only single agent, (b) a static rule-based orchestrator and (c) a complexity-heuristic router, in a standards-based MCP+A2A system?**

**Sub-questions:**
| ID | Sub-question | Literature anchor |
|----|-------------|-------------------|
| SQ1 | Does the MCP/A2A **crossover** reported by A030 replicate with a different model, a different domain and a full A2A+MCP stack? | A030 §5–6 |
| SQ2 | How **accurate** is each routing policy (heuristic, adaptive) compared with an *oracle* that knows the best mode per task, and what do misroutings cost? | A026 §6; A027 §4 |
| SQ3 | How much **overhead** does the routing decision itself add, and when does it cancel the benefit? | A030 §6 (MCP's "no delegation LLM call"); A030 Table 1 (Hybrid 10.6 s vs MCP 8.9 s on simple tasks) |
| SQ4 | For which **task characteristics** (number of tools or sources, need for decomposition, ambiguity of wording) does each mode win? | A030 tiers; A025 tool-count effect |

*The "oracle" is an evaluation reference, the best-performing mode per task measured after the fact. It is not a solution component.*

---

## 4. Possible research hypotheses (to test; none assumed true)

| ID | Hypothesis | Basis in literature | Type |
|----|-----------|---------------------|------|
| **H1** (replication) | Direct MCP execution has lower latency than A2A delegation on simple, single-capability tasks, and multi-agent A2A uses fewer tokens than MCP-only on complex, multi-capability tasks | A030 §5; A025 Fig. 5 | Directional, replication |
| **H2** | A keyword-heuristic router's routing accuracy drops on tasks whose wording does not reveal their complexity, compared with tasks whose wording does | Inference from A030 §3 (keyword rules) and A026 §6 (misclassification) | Directional |
| **H3** | A cost-aware adaptive router achieves a better success–cost trade-off than the static and heuristic routers on a mixed workload | A034 (cost-aware routing helps in non-protocol MAS); A030 F6 (open) | Directional, **main** |
| **H4** | On simple tasks, the routing overhead of an adaptive (LLM-based) router makes it slower and more expensive than always using direct MCP | A030 Table 1 (Hybrid slower than MCP on simple tasks even with a zero-cost router); A030 §6 | Directional (a *negative* result is possible and valid) |
| **H5** | On tasks needing several distinct capabilities, configurations able to coordinate several agents reach a higher success rate than MCP-only | A033 Table 2; A034 (MAS > single model); A030 could not test this (100 % success) | Directional, **weaker evidence** |
| **H0** | No routing policy significantly differs from the best fixed configuration (MCP-only or always-A2A) on the success–cost trade-off | — | Null |

---

## 5. Expected contribution (conditional on results; no claim of superiority)

| # | Contribution | Gap addressed | Type |
|---|-------------|---------------|------|
| C1 | **Replication and extension of the MCP/A2A crossover** (A030) with a different LLM and domain and a **full A2A+MCP stack** (A2A agents using MCP tools) | A030 §6; SQ1 | Empirical (replication) |
| C2 | **The first measurement, in the sources we reviewed, of routing accuracy and misrouting cost** for execution-mode decisions in MCP+A2A systems | A027 §4; A026 §6 | Empirical |
| C3 | **A controlled comparison of routing policies** (static rules, complexity heuristic, cost-aware adaptive) on success, latency, tokens, cost, and MCP/A2A call counts | A030 F6; A007 §6 | Empirical |
| C4 | **A reproducible benchmark and harness**: task tiers designed so that modes can differ in *success*, fixed seeds, open code, statistics as in A030 | A011 §6.2; A005 §10; A031 §IX (call for benchmarks) | Artefact |
| C5 | **A literature-based taxonomy** of orchestration strategies for MCP+A2A systems (this review) | — | Review |

**What we will NOT claim:**
- that adaptive routing is a new idea (A027, A033, A034);
- that MCP+A2A integration is new (A026, A027, A029);
- that tool/agent joint selection is new (A032);
- that adaptive routing will win (H0 and H4 remain possible).
