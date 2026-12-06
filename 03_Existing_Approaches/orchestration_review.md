# Multi-Agent Orchestration Strategies: Review

> Phase 3 deliverable. Labels: **[SRC: ID §]** = sourced · **[INT]** = our interpretation.
> Sources: Phase 3 corpus **A031–A035** (`01_Literature/Orchestration_Analysis/`), plus the sources already collected:
> - Phase 1: A007, A008, A011, A018, A020, A024, A025
> - Phase 2: A026, A027, A029, A030
>
> This review explains, compares and maps existing work. **It does not design our solution.**

## 0. Two questions every orchestrator answers
1. **Who decides?** One central orchestrator, a hierarchy of managers, or the peers themselves.
2. **How does it decide where each task goes?** Fixed rules, rules on the task text, or a decision made at run time, possibly taking cost into account.

The six strategies below answer one or both of these questions. In practice they are **combined**: for example, a centralized orchestrator can use adaptive, cost-aware routing.

---

## 1. Centralized orchestration
**In simple words:** one "boss" agent receives the task, decides who does what, collects the results and builds the answer. Nobody else gives orders.

**What existing solutions do:**
- **A031** describes the orchestration layer as a *control plane*. Its planning and policy units decide "who performs which task, in what sequence, under what rules"; its control unit manages concurrency and "dynamic resource allocation to balance throughput, cost, and determinism" [SRC: A031 §V].
- **EREBOTS 4.0** uses a strict **star**: "The orchestrator holds the only A2A client" [SRC: A027 §2.1].
- **Gradientsys** has a "centralized LLM Scheduler" over a tool registry [SRC: A033 §2].
- **A030**'s coordinator plans and dispatches four specialists [SRC: A030 §3].
- The MCP spec places orchestration in the **host** [SRC: A019 architecture].

**Advantages:**
- A single point of control for policy, consent, tracing and synthesis [SRC: A031 §V; A027 §2.2].
- Simple to reason about.
- Partial failures can be isolated: "A failing call removes one contribution" [SRC: A027 §2.1].

**Limitations:**
- The orchestrator is a **bottleneck and a single point of failure**.
- Coordination adds "communication overhead, message congestion, and performance bottlenecks" [SRC: A031 §IX].
- In a star, specialists cannot cooperate with each other directly [SRC: A027 §4].
- The orchestrator's context can grow with every result it collects (the context-bloat argument in A030 §6) [INT].

---

## 2. Hierarchical orchestration
**In simple words:** like a company with managers. A top orchestrator gives coarse tasks to sub-managers or domain agents, and they split those tasks further. Choices also happen coarse-to-fine: first pick the right *group*, then the right *member*.

**What existing solutions do:**
- **Agent hierarchies.** AgentMaster has orchestrator → domain agents, which "may internally manage sub-agents" [SRC: A026 §2.2.3]. AgentOrchestra (seen in the Phase 2 search, not in our corpus) adopts "hierarchical delegation with localized tool ownership" [INT: search snippet only].
- **Hierarchical *selection*.** MCP-Zero's "Hierarchical Semantic Routing" matches the server first, then the tool [SRC: A035 Abstract]. Hierarchical MCP gateways expose discovery meta-tools instead of the full list [SRC: A025 §3]. A032 notes that such server-first pipelines "can suppress fine-grained matches" [SRC: A032 §1].

**Advantages:**
- Scales to large tool or agent pools. Tokens per turn stayed at **9.1k → 12.6k** with hierarchical gateways, versus **8.3k → 233.3k** with flat ones [SRC: A025 Fig. 5].
- MCP-Zero reports a **98 % token reduction** on APIBank [SRC: A035].
- More robust to tool injection [SRC: A025 §5.2].

**Limitations:**
- **Extra steps and latency on small problems**: with no noisy tools, 30.1 s versus 20.8 s for flat [SRC: A025 §5.2].
- **Needs a capable model**: mean task success dropped 37.6 points with GPT-5.1 [SRC: A025 §5.2].
- A coarse first choice can **hide the right fine-grained option** [SRC: A032 §1].

---

## 3. Static task routing
**In simple words:** the path is decided in advance by the developer, either as a fixed workflow ("always A, then B, then C") or as fixed rules ("if the query contains X, send it to agent Y").

**What existing solutions do:**
- **Fixed workflows.** A007's Algorithm 1 ("the workflow used in this paper is fixed") [SRC: A007 p.7]; Jeong's LangGraph graph, where the orchestrator "calls appropriate agents in sequence" [SRC: A029 §IV.B.3].
- **Fixed rules.** A030's Hybrid uses a "**keyword-based** heuristic at zero LLM cost", sending simple queries to MCP and complex ones to A2A [SRC: A030 §3].
- A034 also classes earlier routers such as MasRouter as "static, determined once at the beginning of a task" [SRC: A034 §5.1].

**Advantages:**
- **Cheap and predictable.** The heuristic router costs no LLM call, and A030's Hybrid "tracks the winner" on its benchmark [SRC: A030 §3, §5].
- Easy to debug and reproduce.

**Limitations:**
- **Cannot adapt** to tasks it wasn't designed for, or to evolving state [SRC: A034 §5.1].
- Keyword rules assume the wording reveals the complexity. A030 does not report how often its rule is right [INT; LIM-3 in [limitations.md](limitations.md)].

---

## 4. Dynamic and adaptive routing
**In simple words:** the routing decision is made **at run time, for each task (or even each step)**, by looking at the task and the current situation. The deciding component can be an LLM prompt, a learned model, or a feedback loop.

**What existing solutions do:**

| Kind | Example | What is decided | Ref |
|------|---------|-----------------|-----|
| LLM prompt over capabilities | EREBOTS 4.0 | 0 / 1 / *k* agents per turn | A027 §2.1 |
| LLM ReAct planner | Gradientsys | which tools to run, in parallel or not; retry or replan | A033 §2–4 |
| Complexity assessment (method unspecified) | AgentMaster | single MCP client vs multi-agent | A026 §3.1 |
| **Trained (RL) state-dependent router** | OI-MAS | roles + model scale at each reasoning step | A034 §3 |
| Agent-initiated | MCP-Zero | the agent requests the tool it lacks, iteratively | A035 |

**Advantages:**
- Handles unseen or varied tasks.
- Measured gains are reported:
  - OI-MAS: up to **+12.88 % accuracy and −79.78 % cost** [SRC: A034 Abstract].
  - Gradientsys: 24.1 % vs 15.0 % accuracy at a lower cost [SRC: A033 Table 2].

**Limitations:**
- The router itself costs something (an extra LLM call, or training data) [INT; cf. A030 §6 "no delegation LLM call" as MCP's advantage].
- **Errors**: AgentMaster misclassifies [SRC: A026 §6].
- **Unmeasured**: EREBOTS' "routing … success rates are not yet measured" [SRC: A027 §4].
- Trained routers need labelled data and may not transfer (A034 tests out-of-distribution transfer only from MBPP to HumanEval) [SRC: A034 Table 2].

---

## 5. Capability-based agent selection
**In simple words:** each agent or tool publishes a description of what it can do, and the orchestrator picks the best match for the task, like reading CVs before hiring.

**What existing solutions do:**
- **Protocol support.** A2A Agent Cards with *skills* [SRC: A020 §8]; MCP `tools/list` descriptions [SRC: A019 tools].
- **LLM matching over Agent Card skills** [SRC: A027 §2.1].
- **Retrieval matching.** Tool-to-Agent Retrieval embeds tools *and* their parent agents in one space and reaches Recall@5 = 0.83 on LiveMCPBench, against 0.70 for MCP-Zero and 0.74 for ScaleMCP [SRC: A032 Table 1]. It answers "should the system select a specific tool or leverage an entire agent?" [SRC: A032 §1].

**Advantages:**
- Decoupled and extensible: new agents are found from their descriptions [SRC: A027 §2.1; A020 §8].

**Limitations:**
- **Descriptions are unverified and can be gamed.** Skill claims are self-asserted [SRC: A024 §6]. Selection depends on resolver order and metadata cues, giving 0–100 % wrong-provider execution [SRC: A008 Table 8]. Persuasive descriptions bias the choice [SRC: A017 §5.1.3].
- A2A skills are less precise than MCP schemas [SRC: A028 §4].
- **Measuring retrieval accuracy is not the same as measuring task outcome.** A032 does not execute the tasks [INT].

---

## 6. Cost-aware task delegation
**In simple words:** the orchestrator considers not only *who can* do the task but *what it will cost* (tokens, money, time), and prefers the cheaper option when quality allows.

**What existing solutions do:**
- **Cost in the learning objective.** OI-MAS trains its router with a reward of correctness minus a cost term, and uses confidence to avoid large models when they aren't needed [SRC: A034 §3.3].
- **Cost metadata for scheduling.** Gradientsys' registry stores "cost per 1k tokens" and "max parallel" for each agent [SRC: A033 §2].
- **Cost-motivated heuristics.** A030 sends simple queries to MCP because of its "zero overhead" and complex ones to A2A because of "context isolation"; it measured −39 % cost on complex queries [SRC: A030 §5–6].
- **Model cascades and routers.** FrugalGPT and RouteLLM match model size to difficulty [SRC: A018 §6.2.2, secondary].
- **Context-cost reduction** through tool retrieval [SRC: A035; A025; A011 p.9].

**Advantages:**
- Large measured savings: up to −79.78 % (A034), −39 % (A030), −98 % tokens (A035).

**Limitations:**
- Cost must be **known or estimated**. A2A agents are **opaque**, so their internal cost is hidden [SRC: A020 §1.2; INT].
- A030's cost logic lives in fixed keyword rules.
- A034's cost model covers **model calls**, not protocol overhead (discovery, task lifecycle, network) [INT].

---

## 7. Comparison table

| Strategy | Decision made… | Main advantage | Main limitation | Representative evidence |
|----------|---------------|----------------|-----------------|------------------------|
| Centralized | by one orchestrator | Control, policy, tracing | Bottleneck, overhead, star topology | A031, A027, A033, A030 |
| Hierarchical | level by level / coarse-to-fine | Scales to large pools; fewer tokens | Extra steps on small tasks; needs a strong model; coarse choice hides fine matches | A026, A035, A025, A032 |
| Static routing | before run time (workflow or rules) | Cheap, predictable, reproducible | No adaptation; rule accuracy unknown | A007, A029, A030 |
| Dynamic / adaptive | at run time (LLM, learned, feedback) | Handles variety; measured gains | Router cost and errors; often unmeasured; training needs | A027, A033, A034, A026, A035 |
| Capability-based selection | by matching descriptions | Extensible discovery | Unverified or gameable descriptions; retrieval ≠ outcome | A020, A027, A032, A024, A008 |
| Cost-aware delegation | with cost in the objective or rules | Large cost savings | Cost of opaque agents unknown; protocol overhead not modelled | A034, A033, A030, A018 |

## 8. Where existing solutions stand: what is already done and what is not

| Capability | Already done by | Not done (in the sources reviewed) |
|-----------|-----------------|-----------------------------------|
| Route between **direct MCP execution** and **A2A multi-agent delegation** | A030 (keyword heuristic, measured), A026 (method unspecified, not measured) | an **adaptive** or **cost-aware** policy for this choice, *measured* |
| Choose **how many** agents (0/1/*k*) | A027 (LLM, not measured), A026 (decomposition) | measured routing accuracy and cost |
| Rank **tools and agents together** | A032 (retrieval, MCP servers as "agents") | link that ranking to **execution outcome and cost**, with **A2A** agents |
| **Cost-aware adaptive** routing in MAS | A034 (roles × model scale, RL-trained), A033 (cost metadata) | routing over **execution modes across protocol boundaries** (MCP tool vs A2A agent vs multi-agent) |
| Controlled MCP vs A2A benchmark | A030 (1 model, 1 domain, localhost, 100 % success) | a full **A2A+MCP stack**; tasks where **success differs**; routing accuracy |

**Bottom line [INT]:** each *ingredient* of our original Configuration 3 already exists somewhere:
- adaptive routing (A034, A033, A027);
- cost-awareness (A034, A033);
- joint tool/agent selection (A032);
- MCP-vs-A2A routing (A030, A026).

What we have **not found** is their **combination, evaluated end-to-end**: a cost-aware adaptive policy that chooses, per task, between **direct MCP execution, single A2A delegation and multi-agent A2A coordination**, measured for **routing accuracy, success and cost** in a **standards-based A2A+MCP stack**, against static and heuristic routers. This is an **integration and evaluation gap**, not a new algorithmic paradigm, and it should be presented that way.
