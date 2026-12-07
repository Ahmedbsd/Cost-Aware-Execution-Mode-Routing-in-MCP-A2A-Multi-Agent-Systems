# Cost-Aware Execution-Mode Routing in MCP + A2A Multi-Agent Systems: An Empirical Comparison of Static, Heuristic and Adaptive Orchestration

**Authors:** Ahmed Amine BOUSSAOUDI, Atimad BEL CAID
**Supervisor:** Prof. Mohamed Amine CHADI
**Affiliation:** Faculty of Sciences Semlalia (FSSM), Cadi Ayyad University, Marrakech, Morocco
**Code and data:** https://github.com/Ahmedbsd/Cost-Aware-Execution-Mode-Routing-in-MCP-A2A-Multi-Agent-Systems
**Status:** manuscript draft; venue not yet chosen.

## Abstract

The Model Context Protocol (MCP) standardises how LLM agents call tools, and the Agent2Agent protocol (A2A) standardises how agents delegate tasks to one another. A system that combines them must decide, for each task, whether the orchestrator should call MCP tools directly, delegate the task to one A2A specialist, or coordinate several specialists. Neither protocol specifies this decision.

We study the decision empirically. We built a standards-based stack (MCP revision 2026-07-28, A2A v1.0.0, official SDKs) in which four A2A specialists use the same MCP tool servers that the orchestrator can call directly. On this stack we compared four orchestration policies:

- an MCP-only single agent;
- a static rule-based orchestrator;
- a keyword-complexity heuristic replicating prior work;
- CAEM-Router, a cost-aware adaptive router. It combines joint tool–skill retrieval, a fast path for simple tasks, an LLM task profile with a sub-goal dependency graph, and a calibrated success-minus-cost selection rule.

The benchmark is a synthetic retail domain with 45 test tasks in three complexity tiers. Ground truth is computed by code. We ran it three times per configuration with an open 14B model (qwen2.5:14b), for 540 runs in total.

The static orchestrator achieved the highest task success (56.3 %), followed by the heuristic (48.9 %), the adaptive router (44.4 %) and MCP-only (42.2 %). No pairwise difference in success was significant after Bonferroni correction. The adaptive router used the fewest tokens per task, but it was the most expensive per successful task in GPU time. Its logged decision scores show why: success estimates from a small calibration set could not offset a cost penalty favouring direct MCP execution, so it rarely coordinated agents where coordination helped. Contrary to earlier findings, direct MCP execution was not faster or cheaper on simple tasks; giving one agent all 16 tools mainly caused format failures. Complex tasks remained largely unsolved by every configuration.

We release the harness, data, raw traces and analysis to support replication with stronger models.

**Keywords:** Model Context Protocol; Agent2Agent; multi-agent systems; LLM agents; orchestration; routing; tool use; empirical evaluation

## 1. Introduction

Large language model (LLM) agents increasingly act through two kinds of interface: *tools*, which an agent calls to read data or perform actions, and *other agents*, to which it hands over part of a task. Two open protocols now standardise these interfaces. The Model Context Protocol (MCP) connects an AI application to external tools, data and prompts exposed by servers (Anthropic, 2024; Model Context Protocol Project, 2026). The Agent2Agent protocol (A2A) lets independent, opaque agents discover each other through Agent Cards and delegate stateful tasks to one another (Surapaneni et al., 2025; A2A Project, 2026a). The two protocols are described as complementary. The A2A specification itself sketches a layering in which an A2A server agent "might use MCP" to carry out the task it receives (A2A Project, 2026a), and this pattern has become the common reference model for integrations (Li & Xie, 2025).

Combining the protocols, however, creates a decision that neither specification addresses. When a task arrives, an orchestrator that is both an MCP host and an A2A client can (M1) call MCP tools itself, (M2) delegate the whole task to one specialist agent over A2A, or (M3) decompose the task and coordinate several specialists. Both specifications leave this selection policy to the host or client (Model Context Protocol Project, 2026; A2A Project, 2026a; Ehtesham et al., 2025). The choice is consequential. In the only controlled runtime comparison we found, direct MCP execution was about twice as fast as A2A delegation on simple queries (8.9 s vs 19.8 s), whereas a multi-agent A2A design used 3.1× fewer tokens and cost 39 % less on complex queries (Dobrovolskyi, 2026). Single-context designs also grow expensive as tools are added: tokens per turn rose from 8.3k to 233.3k in one gateway study (Zheng et al., 2026). Delegation, in turn, adds discovery, task-creation and state-tracking overhead (Predoaia et al., 2026; Dobrovolskyi, 2026).

Existing systems make this decision in one of three ways. Some fix it in advance as a workflow (Jeong, 2025; Predoaia et al., 2026). Some use keyword rules on the query text (Dobrovolskyi, 2026). Others use LLM-based or unspecified complexity assessment whose accuracy is not reported (Liao et al., 2025; Pacioni et al., 2026). Cost-aware adaptive routers do exist in the wider multi-agent literature, but they select roles, model sizes or collaboration structures among LLM agents that the router fully controls. They do not route across a protocol boundary between direct tool calls and opaque remote agents (Wang et al., 2026; Yue et al., 2025; Song et al., 2025). A recent benchmark explicitly names adaptive routing around the MCP/A2A crossover as future work (Dobrovolskyi, 2026).

This paper studies that decision empirically. We ask:

> **RQ.** To what extent does a cost-aware adaptive routing policy, which selects per task between direct MCP tool execution, single-agent A2A delegation and multi-agent A2A coordination, improve the success–cost trade-off compared with (a) an MCP-only single agent, (b) a static rule-based orchestrator and (c) a complexity-heuristic router, in a standards-based MCP + A2A system?

To answer it, we designed CAEM-Router (Cost-Aware Execution-Mode Router). It combines established ingredients: joint retrieval over tool descriptions and agent skills (Lumer et al., 2025), a cheap fast path for simple tasks, an LLM task profile with a sub-goal dependency graph, and a calibrated utility-minus-cost selection rule in the style of (Yue et al., 2025; Wang et al., 2026). We then compared it with three baselines on a purpose-built benchmark in a full MCP + A2A stack, in which the A2A specialists themselves use MCP tools.

**Contributions.** We do not claim that adaptive routing, MCP + A2A integration or joint tool/agent selection are new; each exists in prior work (Section 3). Our contributions are empirical and practical:

1. **A controlled comparison of four orchestration policies** in a standards-based stack (MCP revision 2026-07-28, A2A v1.0.0, official SDKs): MCP-only (C1), static rule-based A2A orchestration (C2), an A030-style keyword heuristic (C2-H) and the cost-aware adaptive router (C3). The comparison covers 540 measured runs and reports task success, latency, tokens, LLM calls, MCP calls and A2A calls under identical conditions.
2. **A benchmark in which execution modes can differ in success, not only in cost.** It contains 45 test and 15 calibration tasks over a synthetic retail domain, in three complexity tiers, including tasks whose wording hides their complexity. Ground truth is computed by code. This addresses a limitation of the earlier benchmark, in which every configuration succeeded on every task (Dobrovolskyi, 2026).
3. **A negative, diagnosable result for adaptive routing.** With an open 14-billion-parameter model, the cost-aware router did not outperform the static baseline: 44.4 % vs 56.3 % task success, a difference that is not significant after correction. The router's logged decision scores show why. A cost penalty calibrated on a small sample outweighed the small estimated success advantage of multi-agent coordination, so the router chose direct MCP execution for most multi-capability tasks.
4. **A reproducible artefact:** code, frozen data, task generator, raw JSONL traces, analysis script and the cloud-execution scripts used to run the benchmark on free GPU hardware.

The rest of the paper is organised as follows. Section 2 summarises the two protocols. Section 3 reviews related work on MCP + A2A integration and multi-agent routing. Section 4 states the problem, research questions and hypotheses. Section 5 describes CAEM-Router and the system architecture. Section 6 details the experimental methodology. Section 7 reports the results, Section 8 discusses them, Section 9 examines threats to validity, and Section 10 concludes.

## 2. Background: MCP and A2A

This section summarises only the protocol features that the study relies on. Detailed comparisons are available in the protocol surveys (Ehtesham et al., 2025; Yang et al., 2025) and in a comparative study of the two protocols for inter-agent coordination (Predoaia et al., 2026). Agent communication languages have a much longer history, from KQML (Finin et al., 1994; Mayfield et al., 1996) to the FIPA communicative acts (Foundation for Intelligent Physical Agents, 2002), but the present work concerns the two protocols now used for LLM agents.

### 2.1 Model Context Protocol (MCP)

MCP connects an AI application, the *host*, to *servers* that expose tools, resources and prompt templates, using JSON-RPC 2.0 messages (Model Context Protocol Project, 2026). It was introduced to replace one-off integrations with a single standard, so that a tool written once as a server can be used by any host (Anthropic, 2024; Hou et al., 2025). A client obtains tool descriptions (name, description, input schema) with `tools/list` and invokes a tool with `tools/call`. Tool execution errors are returned to the model as results flagged with `isError`, so that it can correct itself (Model Context Protocol Project, 2026).

The revision used in this study (2026-07-28) is **stateless**: there is no initialisation handshake, each request carries its protocol metadata, and capability discovery uses `server/discover`. Only clients send requests. When a server needs client input, it uses the Multi Round-Trip Request pattern (Model Context Protocol Project, 2026). The standard transports are stdio and Streamable HTTP (Model Context Protocol Project, 2026). The tool-learning literature that MCP standardises (tool selection, calling and response handling) is surveyed in (Qu et al., 2025; Xu et al., 2026). Its typical agent loop interleaves reasoning steps with tool calls, as in ReAct (Yao et al., 2023).

### 2.2 Agent2Agent protocol (A2A)

A2A lets independent agents discover one another and collaborate as peers, whatever framework built them (A2A Project, 2026a). It was announced in April 2025 (Surapaneni et al., 2025) and reached version 1.0.0 in 2026 (A2A Project, 2026a; A2A Project, 2026b). Three concepts matter here:

- **Agent Card.** A JSON self-description served at a well-known URL. It lists the agent's identity, supported interfaces and capabilities, and its *skills* (name, description, tags, examples) (A2A Project, 2026a).
- **Task.** A stateful unit of work with a server-generated identifier and a lifecycle. The lifecycle includes interrupted states such as `input-required`, which let a client continue the same task over several turns (A2A Project, 2026a).
- **Opacity.** A remote agent does not reveal its internal tools, memory, plans or model (A2A Project, 2026a).

A client delegates work with `SendMessage` (or its streaming variant). It receives results as messages or artifacts made of text and data parts, and can follow progress by polling, streaming or push notifications. The operations are defined independently of the transport binding (JSON-RPC 2.0, gRPC or HTTP+JSON) (A2A Project, 2026a).

### 2.3 Why the combination raises a routing problem

The two protocols are complementary rather than competing. MCP standardises the *agent–tool* edge, and A2A the *agent–agent* edge (Ehtesham et al., 2025; Li & Xie, 2025). The integration pattern observed in practice, called "A2A agent utilising MCP internally" by Li and Xie (Li & Xie, 2025), places an A2A orchestrator in front of specialists that each reach their tools through MCP (Liao et al., 2025; Pacioni et al., 2026; Jeong, 2025).

In such a system the same capability (for example, reading sales data) can be reached in two ways. The orchestrator can call the MCP tool directly, or it can ask an A2A specialist that owns the tool. The protocols leave the choice between these paths to the host or client (Model Context Protocol Project, 2026; A2A Project, 2026a). The paths differ systematically:

- Direct tool calls avoid discovery and delegation overhead, but accumulate every tool schema and result in one context (Dobrovolskyi, 2026; Zheng et al., 2026).
- Delegation isolates contexts and allows parallelism, but adds protocol stages and an opaque remote cost (Predoaia et al., 2026; Dobrovolskyi, 2026).

This is the decision our router makes.

## 3. Related Work

The literature reviewed here was gathered with a targeted search rather than a systematic one: arXiv and web searches, snowballing from reference lists, and a novelty check of works cited by the closest papers. Statements in this section report what the cited authors state or measured. Our own interpretations are marked as such.

### 3.1 Systems that integrate MCP and A2A

**AgentMaster** builds a hierarchical multi-agent framework in which agents talk A2A to each other and each agent is integrated with MCP. Both protocols are self-implemented rather than built on the official SDKs (Liao et al., 2025). A complexity assessment sends simple queries directly to an MCP client and complex ones to multi-agent coordination. The authors report misclassification of query complexity as a limitation but do not quantify it. Their evaluation measures semantic answer quality on 23 questions and reports no efficiency metrics (Liao et al., 2025).

**EREBOTS 4.0** uses the official SDKs in a star topology: only the orchestrator is an A2A client, and each specialist runs a bounded MCP tool loop (Pacioni et al., 2026). An LLM routing prompt over Agent Card skills chooses, per turn, to answer directly or to call one specialist or *k* specialists in parallel. The authors state that "routing and the decision to ask the user depend on the model, and their success rates are not yet measured" (Pacioni et al., 2026).

**Jeong's MCP × A2A framework** gives a five-layer reference architecture. Its case study uses a predefined workflow in which the orchestrator calls agents in sequence, and it contains no quantitative evaluation (Jeong, 2025). **Li and Xie** analyse the integration critically. They name three patterns (A2A agents using MCP internally; MCP tools exposed as A2A skills; A2A used for complex "tools") and observe that efficient delegation "requires a smart coordinating agent that can accurately judge task difficulty and agent abilities" (Li & Xie, 2025). **Predoaia et al.** compare MCP and A2A for inter-agent coordination. A2A required more coordination stages (six vs two) and about half as much code again (Predoaia et al., 2026).

The study closest to ours is **Dobrovolskyi's benchmark** (Dobrovolskyi, 2026). It builds the same application three times (MCP-only, A2A multi-agent and a hybrid) and runs 450 measured runs. A crossover appeared: MCP was faster on simple queries, multi-agent A2A was cheaper on complex ones, and the hybrid, routed by a zero-cost keyword heuristic, "tracks the winner" (Dobrovolskyi, 2026). The author lists its limitations: one model, one domain, localhost networking, and A2A specialists that call APIs directly rather than through MCP. In addition, every configuration reached 100 % success, so differences in answer quality could not be observed. The router's accuracy is not reported (Dobrovolskyi, 2026). Our study extends this design in four ways: a full A2A + MCP stack, a different model and domain, tasks on which modes can differ in success, and an adaptive cost-aware router added to the comparison.

### 3.2 Routing and orchestration in multi-agent systems

The orchestration literature describes a *control plane* that decides "who performs which task, in what sequence, under what rules" (Adimulam et al., 2026). We group the routing mechanisms relevant here as follows.

- **Static workflows and rules** are cheap and reproducible, but cannot adapt to tasks they were not designed for (Predoaia et al., 2026; Jeong, 2025; Dobrovolskyi, 2026; Wang et al., 2026).
- **LLM-based run-time routing** decides per task or per step. Examples are EREBOTS' skill-based prompt (Pacioni et al., 2026) and Gradientsys, a ReAct-style scheduler that dispatches tools in parallel using cost metadata and reports 24.1 % vs 15.0 % accuracy against a baseline at lower cost (Song et al., 2025).
- **Learned cost-aware routers** optimise quality minus cost. OI-MAS trains a confidence-aware policy over agent roles and model scales and reports up to +12.88 % accuracy and −79.78 % cost (Wang et al., 2026). MasRouter learns to choose a collaboration mode (e.g. chain, tree, debate), agent roles and an LLM per agent, maximising utility − λ·cost. It reports +1.8 to 8.2 % on MBPP and up to 52.07 % less overhead on HumanEval (Yue et al., 2025).
- **Capability-based selection** matches tasks to published descriptions. Tool-to-Agent Retrieval embeds tools and their parent agents in one space, reaching Recall@5 = 0.83 on LiveMCPBench against 0.70 for MCP-Zero (Lumer et al., 2025). MCP-Zero lets the agent actively request the tools it lacks and reports a 98 % token reduction on APIBank (Fei et al., 2025). Such descriptions are self-asserted and can be manipulated: wrong-provider execution ranged from 0 to 100 % depending on resolver order and metadata cues (Anbiaee et al., 2026), and persuasive descriptions bias tool choice (Hou et al., 2025; Lotfi et al., 2026).
- **Hierarchical orchestration** scales to large tool pools. Hierarchical MCP gateways kept tokens per turn between 9.1k and 12.6k where flat gateways grew from 8.3k to 233.3k. They added latency on small problems, however, and needed a capable model (Zheng et al., 2026). AgentOrchestra proposes a hierarchical planner over a new Tool-Environment-Agent protocol. Its authors note that multi-agent coordination "can introduce latency and switching overhead" and name "more adaptive routing and selective invocation policies" as future work (Zhang et al., 2025).

### 3.3 Positioning

*[Our interpretation.]* Every ingredient of our router exists in prior work:

- routing between direct MCP execution and multi-agent delegation (Liao et al., 2025; Dobrovolskyi, 2026);
- LLM choice of how many agents to involve (Pacioni et al., 2026);
- joint tool–agent retrieval (Lumer et al., 2025);
- utility − λ·cost selection of a collaboration mode (Yue et al., 2025; Wang et al., 2026).

What we did not find in the sources reviewed is the *combination evaluated end-to-end*: a cost-aware policy that chooses between direct MCP execution, single A2A delegation and multi-agent A2A coordination, compared with static and heuristic routers in a standards-based A2A + MCP stack, on tasks where the modes can differ in success. MasRouter and OI-MAS route among LLM agents whose models and internals they control. In our setting, A2A specialists are opaque by design (A2A Project, 2026a), so the router can neither choose nor observe how they work internally. We therefore present CAEM-Router as an *adaptation* of established cost-aware routing to a protocol-heterogeneous decision space, together with its evaluation, not as a new routing paradigm. The search was targeted rather than systematic (Section 9), so this positioning holds only for the sources we reviewed.

## 4. Problem Formulation, Research Questions and Hypotheses

### 4.1 Problem

Let an orchestrator receive a task *q* and have three execution modes available:

- **M1 – direct MCP execution:** the orchestrator runs a tool-calling loop over MCP tools.
- **M2 – single A2A delegation:** the whole task is sent to one specialist agent with `SendMessage`.
- **M3 – multi-agent A2A coordination:** the task is decomposed into sub-goals, the sub-goals are sent to several specialists (in parallel where they are independent), and their findings are synthesised.

A *routing policy* maps each task to one mode. Its quality is the trade-off between task success and execution cost (latency, tokens, number of calls). The problem we address is:

> *In standards-based multi-agent systems that combine MCP and A2A, there is no empirically validated way to decide, per task, between direct MCP execution, single A2A delegation and multi-agent A2A coordination that accounts for both success and cost. Existing systems fix the decision in advance, use keyword heuristics whose accuracy is unreported, or rely on LLM routing that has not been measured* (Predoaia et al., 2026; Jeong, 2025; Dobrovolskyi, 2026; Liao et al., 2025; Pacioni et al., 2026).

### 4.2 Research questions

The main question (RQ) is stated in Section 1. It is refined into four sub-questions:

- **SQ1 (replication).** Does the MCP/A2A cost crossover reported by Dobrovolskyi (Dobrovolskyi, 2026) replicate with a different model and domain, in a full A2A + MCP stack?
- **SQ2 (routing quality).** Which execution modes do the heuristic and adaptive policies choose, and how does the choice relate to task success?
- **SQ3 (routing overhead).** How much overhead does the routing decision itself add, especially on simple tasks?
- **SQ4 (task characteristics).** For which task tiers does each configuration succeed or fail?

### 4.3 Hypotheses

The hypotheses below were formulated before the experiments. None was assumed to be true.

| ID | Hypothesis | Basis |
|----|-----------|-------|
| H1 | Direct MCP has lower latency than A2A delegation on simple, single-capability tasks, and multi-agent A2A uses fewer tokens than MCP-only on complex, multi-capability tasks (replication) | (Dobrovolskyi, 2026; Zheng et al., 2026) |
| H2 | A keyword heuristic misroutes tasks whose wording hides their complexity more often than tasks whose wording reveals it | inferred from (Dobrovolskyi, 2026; Liao et al., 2025) |
| H3 | The cost-aware adaptive router achieves a better success–cost trade-off than the static and heuristic routers on a mixed workload (**main hypothesis**) | (Wang et al., 2026; Yue et al., 2025; Dobrovolskyi, 2026) |
| H4 | On simple tasks, the routing overhead of an LLM-assisted router makes it slower than direct MCP execution | (Dobrovolskyi, 2026) |
| H5 | On tasks needing several capabilities, configurations that coordinate several agents succeed more often than MCP-only | (Song et al., 2025; Wang et al., 2026) |
| H0 | No routing policy differs significantly from the best fixed configuration | null |

## 5. System Architecture and the CAEM-Router

### 5.1 Architecture

All configurations share one four-layer architecture (Figure 1). A single **orchestrator** is both an MCP host and an A2A client.

- **Specialists.** Four specialist agents (Sales, Inventory, Finance, Policy) are A2A v1.0 servers. Each publishes an Agent Card with one skill and runs a ReAct-style tool loop (Yao et al., 2023) over its own MCP server.
- **Tool servers.** The four MCP servers (sales, inventory, finance, knowledge) expose 16 tools in total. The *same* servers, with identical neutral descriptions in a fixed order, are reached by the orchestrator in M1 and by the specialists in M2/M3. Changing the execution mode therefore never changes the tools available. This follows the "A2A agent utilising MCP internally" pattern (Li & Xie, 2025) and avoids the description-order and wording effects reported in (Anbiaee et al., 2026; Hou et al., 2025).

```mermaid
flowchart TB
    T([Task]) --> R
    subgraph ORCH["Orchestrator (MCP host + A2A client)"]
        R["Routing policy<br/>C1: always M1 · C2: rule table · C2-H: keyword rule · C3: CAEM-Router"]
        X["Execution engine"]
        S["Synthesis (M3 only, LLM, no tools)"]
        R --> X --> S
    end
    subgraph A2A["A2A v1.0 specialists (opaque; Agent Card + ReAct loop)"]
        SA["SalesAgent"]; IA["InventoryAgent"]; FA["FinanceAgent"]; PA["PolicyAgent"]
    end
    subgraph MCP["MCP 2026-07-28 tool servers (Streamable HTTP, shared)"]
        S1[("sales · 4 tools")]; S2[("inventory · 4 tools")]; S3[("finance · 4 tools")]; S4[("knowledge · 4 tools")]
    end
    X -- "M1: tools/call" --> MCP
    X -- "M2: SendMessage (1 agent)" --> A2A
    X -- "M3: SendMessage (DAG levels, parallel within a level)" --> A2A
    SA --> S1
    IA --> S2
    FA --> S3
    PA --> S4
    S --> ANS([JSON answer])
    X --> ANS
```
*Figure 1. Implemented architecture. Every configuration uses the same LLM, specialists and MCP servers; only the routing policy differs.*

### 5.2 CAEM-Router

CAEM-Router (configuration C3) routes each task in up to six steps (Figure 2).

1. **Capability retrieval.** At start-up, a joint index is built from the MCP tool descriptions (`tools/list`) and the Agent Card skills, with each entry linked to the capability (server) that owns it, following the joint tool–agent indexing idea of (Lumer et al., 2025). The index is lexical (BM25 with a small synonym list written before any run) rather than dense, to keep the router deterministic and free of an additional model. For a task, the top-*k* entries (*k* = 8) are retrieved. A capability is kept when its best score reaches at least half of the top score, and the *margin* is the score gap between the first and second capability.
2. **Fast path.** If exactly one capability is retrieved and the margin is at least θ = 1.0, the router chooses M1 without any LLM routing call. This is a cascade in the spirit of the zero-cost heuristic of (Dobrovolskyi, 2026).
3. **Task profile (full path).** Otherwise, one LLM call returns a JSON list of sub-goals, each with a capability and its dependencies, forming a directed acyclic graph (DAG). Features are derived from it: number of capabilities, number of sub-goals, tools in scope, agents needed and DAG depth.
4. **Feasibility.** M1 is always feasible, because the orchestrator can reach every server. M2 is feasible only if the task needs one capability, and M3 only if it needs two or more.
5. **Cost-aware selection.** For each feasible mode *m*, the router computes the score
   $$\text{score}(m) = \hat P(\text{success}\mid m, f) - \lambda\,\hat C(m, f), \qquad \lambda = 0.3,$$
   and picks the highest. If scores are within δ = 0.02, it picks the cheaper mode. This is the established utility-minus-cost form (Yue et al., 2025; Wang et al., 2026), applied to execution modes.

6. **Execution and escalation.** M1 runs the tool loop over the needed servers only. M2 sends the task to the covering specialist. M3 executes the DAG level by level: specialists within a level are called in parallel, each receives the findings of earlier levels, and a final LLM call (without tools) synthesises the JSON answer. If the answer lacks the required keys, the router escalates once to another mode.

**Estimator.** The estimator is calibrated, not trained, so that every decision remains inspectable.

- *Predicted tokens and latency* follow simple parametric forms motivated by prior measurements. For M1, tokens grow with the number of tools in scope and quadratically with the number of sub-goals, reflecting one accumulating context (Dobrovolskyi, 2026; Zheng et al., 2026). For M2, they grow with a fixed delegation overhead (Predoaia et al., 2026). For M3, they grow with the number of agents plus synthesis, and latency with the DAG depth, the critical path.
- *Normalised cost:* Ĉ = tokens/tok_ref + μ·latency/lat_ref with μ = 1, where the reference values are the calibration means.
- *Success probability:* P̂(success | m, f) is the Laplace-smoothed calibration success rate of mode *m* in the task's capability bucket (1, 2, or ≥ 3 capabilities).
- *Fitting and online adaptation:* the coefficients are fitted by least squares on the calibration runs, in which every feasible mode was forced once per calibration task. During testing, only the cost predictions adapt, through an exponential moving average of observed-to-predicted cost (α = 0.2). Success estimates are not updated online, because ground truth is unknown at run time.

```mermaid
flowchart LR
    Q([Task]) --> RET["1 Retrieve top-k tools & skills<br/>(joint BM25 index)"]
    RET --> FP{"2 One capability<br/>and margin ≥ θ?"}
    FP -- yes --> M1F["M1 (fast path, no routing LLM call)"]
    FP -- no --> PR["3 LLM task profile<br/>sub-goals + dependency DAG"]
    PR --> FE["4 Feasible modes<br/>M1 always; M2 if 1 capability; M3 if ≥ 2"]
    FE --> SC["5 score = P̂ − λ·Ĉ<br/>(tie → cheaper)"]
    SC --> EX["6 Execute M1 / M2 / M3"]
    M1F --> EX
    EX --> OK{"Required JSON keys present?"}
    OK -- no, once --> ESC["Escalate to the other mode"]
    OK -- yes --> A([Answer])
    ESC --> A
```
*Figure 2. CAEM-Router decision workflow (configuration C3).*

### 5.3 Baseline policies

- **C1 – MCP-only.** The orchestrator always uses M1 with all 16 tools. This is the single-agent design of (Dobrovolskyi, 2026).
- **C2 – static rule-based orchestration.** A keyword rule table, written from the specialists' skill descriptions, maps the question to the specialists it mentions. One match leads to M2. Two or more matches (or none) lead to M3, executed as a fixed *sequential* pipeline (Policy → Inventory → Sales → Finance) followed by synthesis. C2 never uses M1 and never adapts. It corresponds to the fixed workflows of (Predoaia et al., 2026; Jeong, 2025).
- **C2-H – keyword complexity heuristic.** A replication of the hybrid router of (Dobrovolskyi, 2026). A question is classified as complex if it names at least two products or contains cue words (e.g. *compare*, *total*, *policy*). Simple questions go to M1 with all tools; complex ones go to the matched specialists in *parallel*, followed by synthesis. The heuristic makes no LLM call.

All four policies use the same agent loop code, LLM, settings, tools and specialists. They differ only in how a task is routed and executed.

## 6. Experimental Methodology

### 6.1 Benchmark domain and tasks

**Domain and data.** We use a synthetic retail company, *NorthStar Retail*. It was deliberately chosen to differ from the open-source project-health domain of (Dobrovolskyi, 2026), as SQ1 requires. The data is generated deterministically (seed 42) and frozen. It contains 20 products, 360 monthly sales rows (6 months × 3 regions), 40 stock rows across 2 warehouses, 5 suppliers, unit costs, exchange rates, department budgets, 6 policy documents (e.g. a reorder policy and a supplier-payment policy) and a glossary. Because the data is offline and versioned, every run sees identical tool outputs. This avoids the live-API drift in (Dobrovolskyi, 2026).

**Tasks.** A template-based generator (seed 42) instantiates 45 test tasks and 15 disjoint calibration tasks in three tiers:

- **Simple** (15 test / 5 calibration): one capability, one or two tool calls. Example: "What is the unit cost in USD of product P07?"
- **Medium** (15 / 5): two capabilities with a dependency, e.g. a margin that needs revenue, units and unit cost.
- **Complex** (15 / 5): three or four capabilities, at least two entities and a policy rule. Example: "For products P10 and P01: which of them must be reordered under the reorder policy, and what is the total cost in EUR of the purchase orders for those products, following the supplier payment policy?"

Six test tasks are marked *hidden-complexity*: they are medium or complex, but their wording sounds simple (e.g. "Should we restock P07? If yes, how many units?"). They serve H2.

Every task states the JSON keys the answer must contain. **Ground truth is computed by code** from the data and the policy rules, never by an LLM, and a unit test checks that it is reproducible. Label balance was corrected once, before any run, after the first generator version produced no positive reorder labels.

**Evaluation.** A run succeeds if the last JSON object in the final answer contains every required key and each value matches the ground truth. The matching rules are: numbers within ±1 % relative tolerance (or 0.01 absolute); booleans exactly; strings case-insensitively; lists as sets; nested objects recursively. Runs that end in an error or a timeout count as failures.

### 6.2 Configurations and fairness controls

The four configurations (C1, C2, C2-H, C3) are described in Section 5. The following were identical across configurations:

- the LLM and its settings;
- the 16 MCP tools, with the same descriptions and order;
- the four specialists;
- the ReAct agent implementation, with at most 12 steps per agent;
- the task set;
- the per-task time limit.

Two guards were added after smoke tests with small models, before any measured run, and apply to every agent in every configuration. First, duplicate tool calls within one turn are dropped, and at most 8 calls per turn are executed: a 3-billion-parameter model had emitted about 100 identical calls in a single turn. Second, a cooperative time budget is checked before each LLM call.

The C2 rule table was adjusted once, on the *calibration* split only, to route margin questions to the Sales specialist, which they require. The test split was never used to tune any configuration.

### 6.3 Model, hardware and software

- **Model.** All LLM calls (orchestrator, specialists, C3 task profile and synthesis) use **qwen2.5:14b**, served by Ollama 0.40.19 with temperature 0, seed 42, a maximum of 1,024 output tokens and an 8,192-token context window.
- **Model selection.** The model was chosen by a rule fixed before any result was seen: C1 was run once on the 15 *calibration* tasks with each candidate, and the model with more successes would be chosen (ties to the smaller model). qwen2.5:14b solved 8/15 and qwen2.5:7b 6/15.
- **Hardware.** Kaggle notebook sessions with 2 × NVIDIA Tesla T4 (15 GB each), Python 3.11.
- **Software.** MCP SDK 2.3.0 (protocol revision 2026-07-28, Streamable HTTP on localhost) and a2a-sdk 1.3.1 (A2A v1.0.0, JSON-RPC binding). The MCP servers, A2A specialists, orchestrator and Ollama all ran on the same machine.
- **Time limit.** The net task time limit was 300 s, identical for all configurations.
- **Tests.** The 31 offline tests of the harness, which use a deterministic scripted LLM, passed on the Kaggle machine before every measured job.

### 6.4 Procedure

1. **C3 calibration.** On the 15 calibration tasks, each feasible mode was forced once per task: M1 on all tasks, M2 on single-capability tasks and M3 on multi-capability tasks. This gave 30 runs, which were used to fit the estimator (Section 5.2).
2. **Measured runs.** Each configuration ran the 45 test tasks in 3 repetitions, giving 135 runs per configuration and **540 runs** in total.
   - Within a repetition, the configurations ran one after another, with the order rotated between repetitions.
   - Because Kaggle limits sessions to 12 hours and two concurrent GPU jobs, the runs were split into four jobs on the same machine type: (i) calibration plus repetition 1 of all configurations; (ii) and (iii) repetitions 2 and 3 of C1, C2 and C2-H; (iv) repetitions 2 and 3 of C3, using the calibration file from job (i).
   - Every run is an independent task execution, so this split changes only when a run was executed, not its conditions.
3. **Logging.** Each run writes one JSONL record containing the task, configuration, repetition, model, settings fingerprint, software versions, all metrics, the final answer, the evaluation detail, and a full event trace of every LLM, MCP and A2A call (and every routing decision and escalation).

### 6.5 Metrics

Metric definitions were fixed before implementation:

- **Task success:** as defined in Section 6.1.
- **Latency:** net time from task submission to final answer, including routing. Wall-clock time is also recorded.
- **Tokens:** input and output tokens summed over *all* LLM calls of the run (orchestrator, specialists, profile and synthesis), using the counts reported by Ollama.
- **LLM calls.**
- **MCP calls:** `tools/call` requests. Discovery (`tools/list`) is counted separately.
- **A2A calls:** `SendMessage` requests. Agent Card fetches are counted separately.
- **Execution cost.** The model is self-hosted, so no official per-token price exists, and we do not invent one. We report cost as resource use instead: tokens, and GPU-seconds per successful task.

### 6.6 Statistical analysis

- **Success rates:** Wilson 95 % confidence intervals and pairwise Fisher exact tests.
- **Continuous metrics:** means with 95 % bootstrap confidence intervals (10,000 resamples, seed 42), pairwise Mann–Whitney U tests and Cliff's δ as effect size.
- **Multiple comparisons:** Bonferroni correction over the six configuration pairs. This follows the plan of (Dobrovolskyi, 2026).
- **Task-level view.** Repetitions of the same task at temperature 0 are not independent samples, so we also report a task-level analysis: a task counts as solved if at least 2 of its 3 repetitions succeed, and configurations are compared with exact McNemar tests.
- **Reproducibility of the analysis:** all statistics are produced by one script from the raw JSONL files.

### 6.7 Deviations from the original plan

The experimental design was frozen before implementation. The following changes were made **before any measured run** and are reported for transparency:

1. **Model and hardware.** The planned hosted model (a free-tier Gemini model) became infeasible because of its daily request quota. A 3–4B local model on a CPU-only laptop could not complete the medium and complex tasks. We therefore used qwen2.5:14b on free Kaggle GPUs.
2. **Repetitions and timeout.** Repetitions were reduced from 5 to 3, and the time limit was changed from 180 s to 300 s (net) to suit local inference.
3. **Dropped ablations.** The two planned ablations, MCP-only with retrieved tools (C1-R) and a zero-shot LLM router (C3-LLM), were dropped to save compute.
4. **Not computed.** Two planned analyses were not carried out for lack of compute: routing accuracy against an oracle, which would require running every mode on every test task, and a sweep of the trade-off weight λ. SQ2 is therefore answered descriptively, through the chosen modes and their outcomes, rather than as an accuracy against an oracle.
5. **Retrieval.** The C3 capability index is lexical (BM25), whereas the design allowed dense embeddings.

## 7. Results

All numbers in this section come from the 540 measured runs (135 per configuration). All runs were valid: none was affected by quota or infrastructure failures, and all used the same settings fingerprint. Section 8 interprets these results; this section only reports them.

### 7.1 Task success

**Table 1.** Task success per configuration (*n* = 135 runs each; 45 per tier).

| Config | Success | 95 % Wilson CI | Simple | Medium | Complex | Hidden-complexity (18 runs) | Rep 1 / 2 / 3 (of 45) |
|---|---|---|---|---|---|---|---|
| C1 MCP-only | 57/135 = 42.2 % | [34.2, 50.7] | 33/45 | 24/45 | 0/45 | 5/18 | 21 / 17 / 19 |
| C2 static | **76/135 = 56.3 %** | [47.9, 64.4] | 45/45 | 27/45 | 4/45 | 6/18 | 27 / 27 / 22 |
| C2-H heuristic | 66/135 = 48.9 % | [40.6, 57.2] | 43/45 | 22/45 | 1/45 | 4/18 | 21 / 21 / 24 |
| C3 CAEM-Router | 60/135 = 44.4 % | [36.3, 52.9] | 45/45 | 15/45 | 0/45 | 6/18 | 19 / 21 / 20 |

![Figure 3. Task success by tier with 95 % Wilson intervals.](figures/fig1_success_by_tier.png)

*Figure 3. Task success by tier (95 % Wilson CI), qwen2.5:14b, 3 repetitions.*

**Overall.** The static orchestrator C2 had the highest success rate (56.3 %), followed by C2-H (48.9 %), C3 (44.4 %) and C1 (42.2 %). No pairwise difference was significant after Bonferroni correction. The largest differences were C2 vs C1 (+14.1 points; Fisher *p* = 0.028, adjusted *p* = 0.17) and C2 vs C3 (+11.9 points; *p* = 0.068, adjusted *p* = 0.41). The task-level analysis (Table 2) gives the same picture: the four configurations solved between 19 and 23 of the 45 tasks, and no exact McNemar test was significant (all adjusted *p* = 1.0).

**By tier.**

- *Simple tasks:* every configuration that can delegate reached 96–100 %. C1 reached 73 %.
- *Medium tasks:* rates ranged from 33 % (C3) to 60 % (C2).
- *Complex tasks:* almost all runs failed. C2 solved 4 of 45 runs, C2-H 1, and C1 and C3 none.

**Table 2.** Task-level outcomes (a task counts as solved if at least 2 of its 3 repetitions succeed).

| Config | Tasks solved (of 45) | Tasks with identical outcome in all 3 repetitions |
|---|---|---|
| C1 | 19 | 33 |
| C2 | 23 | 34 |
| C2-H | 21 | 36 |
| C3 | 20 | **43** |

Repeated runs of the same task at temperature 0 did not always agree. C3 was the most consistent configuration: 43 of 45 tasks had the same outcome in all three repetitions.

### 7.2 Execution time, tokens and protocol calls

**Table 3.** Mean resource use per task (95 % bootstrap CI of the mean in brackets).

| Config | Net latency (s) | Median latency (s) | Tokens | LLM calls | MCP `tools/call` | MCP `tools/list` | A2A `SendMessage` | A2A card fetches |
|---|---|---|---|---|---|---|---|---|
| C1 | 69.7 [58.5, 81.8] | 50.1 | 7,363 [6,421, 8,361] | 3.70 | 7.96 | 4.00 | 0.00 | 0.00 |
| C2 | 78.0 [66.1, 90.8] | 50.0 | 6,889 [5,875, 8,007] | 6.27 | 7.01 | 2.09 | 2.09 | 2.09 |
| C2-H | 88.4 [75.6, 101.7] | 64.3 | 7,592 [6,650, 8,607] | 6.44 | 9.04 | 2.91 | 1.49 | 1.49 |
| C3 | 87.4 [72.9, 103.8] | 69.5 | **6,251** [5,184, 7,462] | 5.36 | 7.09 | 6.61 | 0.71 | 4.00 |

![Figure 4. Net latency per task.](figures/fig2_latency.png)

*Figure 4. Distribution of net latency per task (log scale, n = 135 per configuration).*

![Figure 5. Resource use per task.](figures/fig3_resources.png)

*Figure 5. Mean tokens, LLM calls, MCP tool calls and A2A delegations per task (95 % bootstrap CI).*

- **Latency.** No pairwise difference in latency was significant after correction (all |Cliff's δ| ≤ 0.14).
- **Tokens.** C3 used the fewest tokens per task. Its difference from C1 (δ = +0.24, adjusted *p* = 0.004) and from C2-H (δ = +0.22, adjusted *p* = 0.013) was significant; its difference from C2 was not.
- **MCP tool calls.** The number of MCP tool calls did not differ significantly between configurations (7.0–9.0 per task).
- **A2A delegations.** These differed by design (all pairwise tests significant): 2.09 per task for C2, 1.49 for C2-H, 0.71 for C3 and none for C1.
- **C3 discovery overhead.** C3 also performed the most discovery calls (6.61 `tools/list` and 4 Agent Card fetches per task), because it rebuilds its capability index for every task.

**Execution cost.** No monetary price applies to a self-hosted model (Section 6.5). Table 4 therefore reports resource use per *successful* task.

**Table 4.** Resource cost per successful task.

| Config | Tokens per successful task | GPU-seconds per successful task | Total GPU time (h, 135 runs) |
|---|---|---|---|
| C1 | 17,440 | 165 | 2.61 |
| C2 | **12,236** | **139** | 2.93 |
| C2-H | 15,530 | 181 | 3.32 |
| C3 | 14,065 | 197 | 3.28 |

C2 was the cheapest configuration per successful task, on both tokens and GPU time.

### 7.3 Per-tier efficiency (H1, H4)

**Table 5.** Per-tier means.

| Tier | Config | Success | Mean latency (s) | Median latency (s) | Tokens | LLM calls | A2A calls |
|---|---|---|---|---|---|---|---|
| simple | C1 | 73.3 % | 26.3 | 10.4 | 4,246 | 2.89 | 0.00 |
| simple | C2 | 100.0 % | 16.7 | 9.0 | 1,684 | 2.29 | 1.00 |
| simple | C2-H | 95.6 % | 19.8 | 11.7 | 3,011 | 2.96 | 0.47 |
| simple | C3 | 100.0 % | 36.5 | 17.6 | 2,371 | 3.09 | 0.20 |
| medium | C1 | 53.3 % | 82.4 | 51.9 | 10,163 | 4.67 | 0.00 |
| medium | C2 | 60.0 % | 58.3 | 49.6 | 5,477 | 6.27 | 2.20 |
| medium | C2-H | 48.9 % | 76.1 | 56.6 | 7,969 | 5.49 | 0.93 |
| medium | C3 | 33.3 % | 65.3 | 43.4 | 5,392 | 4.69 | 0.24 |
| complex | C1 | 0.0 % | 100.5 | 82.2 | 7,681 | 3.56 | 0.00 |
| complex | C2 | 8.9 % | 159.0 | 157.4 | 13,504 | 10.24 | 3.07 |
| complex | C2-H | 2.2 % | 169.3 | 165.4 | 11,797 | 10.87 | 3.07 |
| complex | C3 | 0.0 % | 160.4 | 117.9 | 10,990 | 8.31 | 1.69 |

**Simple tier: C1 (direct MCP) vs C2 (single delegation).**

- C1 was *not* faster: mean 26.3 s vs 16.7 s, median 10.4 s vs 9.0 s (Mann–Whitney *p* = 0.40).
- C1 used 2.5× *more* tokens (4,246 vs 1,684; δ = +0.96, *p* < 0.001).
- C1 was less accurate (73 % vs 100 %).

**Complex tier: C1 vs C2.**

- C1 used *fewer* tokens (7,681 vs 13,504; δ = −0.57, *p* < 0.001).
- C1 was faster (100.5 s vs 159.0 s; δ = −0.53, *p* < 0.001).
- C1 succeeded on no complex task, against 4 of 45 runs for C2.

**C3 on simple tasks.** C3 was the slowest configuration, with a mean of 36.5 s and a median of 17.6 s (against 9.0–11.7 s for the other configurations). This is despite C3 taking the fast path, with no routing LLM call, for 24 of its 45 simple runs.

### 7.4 Routing behaviour (SQ2, H2)

**Table 6.** Execution mode chosen per run and successes, by configuration and tier.

| Config | Simple | Medium | Complex |
|---|---|---|---|
| C2 | M2: 45 (45 ✓) | M3: 45 (27 ✓) | M3: 45 (4 ✓) |
| C2-H | M1: 24 (22 ✓) · M3: 21 (21 ✓) | M1: 24 (13 ✓) · M3: 21 (9 ✓) | M3: 45 (1 ✓) |
| C3 | M1: 36 (36 ✓) · M2: 9 (9 ✓) | M1: 45 (15 ✓) | M1: 37 (0 ✓) · M3: 8 (0 ✓) |

![Figure 6. C3 chosen execution mode and successes per tier.](figures/fig4_c3_routing.png)

*Figure 6. Execution modes chosen by CAEM-Router (C3) and their successes, per tier.*

- **C2-H.** The keyword heuristic classified 21 of the 45 simple runs as complex, because of cue words; all 21 succeeded under M3. It classified 24 of the 45 medium runs as simple.
- **C3 paths.** C3 took the fast path in 33 runs (24 simple, 9 medium) and the full path (with an LLM task profile) in 102. It escalated 14 times.
- **C3 mode choice.** On the full path, C3 chose M1 for every medium run and for 37 of 45 complex runs. It chose M3 only 8 times.

**Hidden-complexity tasks (H2).** These are 6 tasks × 3 repetitions = 18 runs per configuration.

- C2 routed all 18 runs to M3 and solved 6.
- C2-H routed 6 runs to M1 (4 solved) and 12 to M3 (0 solved).
- C3 routed all 18 runs to M1 and solved 6.

**Why C3 preferred M1.** Table 7 summarises the router's logged scores. The calibration success estimates were based on 4–6 runs per bucket and differed only slightly between modes:

- 2-capability bucket: M1 1/5 vs M3 1/4;
- ≥ 3 capabilities: M1 2/6 vs M3 3/6.

M3's predicted cost, by contrast, was much higher. In calibration, forced M3 runs averaged 154 s, against 98 s for M1. With λ = 0.3, the cost term therefore outweighed M3's small estimated success advantage. M1's mean score exceeded M3's in every tier and capability bucket. The few M3 choices were made for individual tasks whose profiled features (number of sub-goals, DAG depth), together with the online cost correction, gave M3 the higher score.

**Table 7.** Mean C3 routing scores (P̂ − λ·Ĉ) on the full path.

| Tier | Capabilities (profile) | Runs | Chose M1 | Mean score M1 | Mean score M3 |
|---|---|---|---|---|---|
| medium | 2 | 21 | 21 | −0.109 | −0.697 |
| medium | 3 | 9 | 9 | −0.027 | −0.197 |
| medium | 4 | 6 | 6 | −0.047 | −0.915 |
| complex | 2 | 17 | 11 | −0.478 | −0.904 |
| complex | 3 | 21 | 19 | −0.498 | −1.074 |
| complex | 4 | 7 | 7 | −0.718 | −1.149 |

### 7.5 Failure reasons and errors

**Table 8.** Failed runs by reason. *Wrong value*: a JSON answer was produced but at least one value was wrong. *No JSON*: no parsable JSON with the required keys. *Error*: a timeout or a model abort.

| Config | Tier | Wrong value | No JSON | Error |
|---|---|---|---|---|
| C1 | simple | 0 | 11 | 1 |
| C1 | medium | 10 | 10 | 1 |
| C1 | complex | 28 | 8 | 9 |
| C2 | medium | 18 | 0 | 0 |
| C2 | complex | 40 | 0 | 1 |
| C2-H | simple | 0 | 2 | 0 |
| C2-H | medium | 19 | 4 | 0 |
| C2-H | complex | 44 | 0 | 0 |
| C3 | medium | 29 | 0 | 1 |
| C3 | complex | 40 | 0 | 5 |

**Where the failures came from:**

- Almost all failures under the multi-agent configurations, and under C3, were wrong values: the answer had the correct format, but the computation was wrong.
- C1's failures on simple tasks were all format failures (no final JSON answer), never wrong values.

**Errors.** The 18 runs that ended in an error were:

- 9 timeouts above 300 s net: 3 for C1, 1 for C2 and 5 for C3.
- 9 model aborts, raised by Ollama ("token repeat limit") when the model entered a repetition loop: 8 for C1, the configuration that gives one agent all 16 tools, and 1 for C3.

## 8. Discussion

This section interprets the results in Section 7. Statements about prior work are attributed to their sources; everything else is our interpretation of our own measurements.

### 8.1 Answering the research question

**RQ / H3 (main hypothesis): not supported.** In this setting, the cost-aware adaptive router did not improve the success–cost trade-off.

- *Success.* C3's success rate (44.4 %) was lower than that of the static orchestrator C2 (56.3 %) and close to MCP-only C1 (42.2 %).
- *Cost per success.* C2 was also cheaper per successful task, on both tokens and GPU time (Table 4).
- *Where C3 did better.* C3 used the fewest tokens per task, significantly fewer than C1 and C2-H. It was also the most repeatable configuration.
- *Statistics.* No success difference survived correction, so the null hypothesis H0 cannot be rejected. With 45 tasks and 3 repetitions, only large effects were detectable.

The honest summary is therefore that **adaptivity, as implemented and calibrated here, did not pay off**, and that a simple fixed policy that always delegates was at least as good.

**Why the router underperformed.** The logged decision scores (Table 7) give a concrete mechanism. They show the failure is a matter of calibration, not of the architecture.

1. The success estimates came from only 4–6 calibration runs per bucket. They barely separated M1 from M3: 1/5 vs 1/4 for two capabilities, 2/6 vs 3/6 for three or more.
2. The cost estimates came from the same runs and strongly separated the modes, because forced M3 runs were slow (154 s on average) and token-heavy.
3. With λ = 0.3, the cost term dominated the noisy success term, so the router systematically chose the cheapest mode (M1) for multi-capability tasks.

On the test set, however, M1 solved 15 of 45 medium runs under C3. C2, which always used M3 on these tasks, solved 27 of 45 medium runs (Table 6). The router thus traded success for cost on exactly the tasks where coordination helped.

Two lessons follow, which we offer as interpretation rather than as tested claims.

- **Calibration size matters more than estimator form.** A utility-minus-cost rule is only as good as its success estimates. Learned routers in the literature are trained on far larger labelled sets (Yue et al., 2025; Wang et al., 2026). Our calibration budget (30 runs) was too small to estimate success differences of the size that mattered.
- **λ was not tuned.** We fixed λ = 0.3 before testing and did not sweep it (Section 6.7). Since the decisive margin between M1 and M3 scores was often 0.2–0.6 (Table 7), a smaller λ would plausibly have selected M3 more often. Whether that would raise C3's success to C2's level is an open, testable question.

### 8.2 Replication of the MCP/A2A crossover (SQ1, H1)

**H1 was not supported; the pattern reported by Dobrovolskyi (Dobrovolskyi, 2026) did not replicate here.**

| Tier | Dobrovolskyi's finding (Dobrovolskyi, 2026) | Our finding |
|---|---|---|
| Simple | MCP-only faster than A2A | MCP-only (C1) not faster than single delegation (C2); 2.5× *more* tokens |
| Complex | Multi-agent A2A cheaper than MCP-only | Multi-agent orchestration (C2) used 1.8× *more* tokens and more time than MCP-only, while being the only configuration that solved any complex tasks |

We see three plausible reasons, none tested in isolation.

1. **Tool-surface confound.** Our C1 agent receives all 16 tool schemas on every call, whereas each specialist sees only its 4 tools. On simple tasks, this schema overhead dominates, which is consistent with the token growth with tool count reported in (Zheng et al., 2026). The planned ablation with retrieved tools (C1-R) would have isolated this effect, but it was dropped (Section 6.7).
2. **Less work, not more efficiency.** On complex tasks, C1 made fewer LLM calls (3.56 on average, against 8.3–10.9 for the delegating configurations), and every one of its runs failed: 28 with wrong values, 8 without a JSON answer and 9 with errors (Table 8). Its lower token count therefore reflects less work done rather than efficiency.
3. **Differences between the two setups.**
   - *Specialists:* ours use MCP internally, whereas (Dobrovolskyi, 2026)'s call APIs directly.
   - *Hardware:* we ran on a local GPU rather than a hosted API.
   - *Domain:* ours differs from (Dobrovolskyi, 2026)'s.

The crossover therefore appears to depend on the model, the tool surface and the task outcome, and should not be treated as a general property of the protocols.

### 8.3 Routing overhead (SQ3, H4)

**H4 was supported descriptively.** On simple tasks, C3 was the slowest configuration (median 17.6 s vs 9.0–11.7 s), even though more than half of its simple runs (24 of 45) took the fast path with no routing LLM call. The overhead here is not the LLM profile alone. C3 rebuilt its capability index for every task, which meant 4 Agent Card fetches and about 4 `tools/list` calls per task (6.61 discovery calls on average), and escalated in 14 runs. This agrees with the observation in (Dobrovolskyi, 2026) that MCP's advantage lies in avoiding discovery and delegation overhead. It also suggests a simple engineering improvement: cache the index across tasks.

### 8.4 Heuristic routing and hidden complexity (SQ2, H2)

The keyword heuristic C2-H was miscalibrated in both directions.

- It sent 21 of 45 simple runs to multi-agent coordination, because of cue words. These runs succeeded, but at a higher cost.
- It sent 24 of 45 medium runs to MCP-only execution.

On hidden-complexity tasks, C2-H routed one-third of the runs to M1, where it solved 4 of 6 runs, and the rest to M3, where it solved none. Because these tasks were few (6 tasks, 18 runs) and no oracle was computed, we cannot quantify routing accuracy. We therefore do not claim support for H2. What the data do show is that keyword cues and task difficulty were only loosely aligned. This echoes the unquantified misclassification reported for AgentMaster (Liao et al., 2025) and the absence of reported router accuracy in (Dobrovolskyi, 2026).

### 8.5 Multi-agent coordination and task difficulty (SQ4, H5)

**Simple tasks.** Delegation helped. Every configuration able to delegate reached 96–100 %, against 73 % for MCP-only. All 12 of C1's simple-task failures were format failures (11 without a final JSON answer, 1 error), never wrong values. Our interpretation is that facing all 16 tool schemas made this model lose track of the required output format, whereas a specialist with four tools did not. This is consistent with the tool-count effects reported in (Zheng et al., 2026).

**Medium tasks.** Coordination helped only when it was actually used. C2 (always M3) reached 60 %, while C3 (almost always M1) reached 33 %.

**Complex tasks.** These were essentially unsolved by every configuration (at most 4 of 45 runs). **H5 is therefore only weakly and non-significantly supported.**

For complex tasks, the limiting factor appears to be the model's ability to chain three or four capabilities and apply a written policy, rather than the orchestration policy. A stronger model would be needed to test H5 properly. With such a model, the success differences between modes could also be larger. Dobrovolskyi, in contrast, observed no success differences at all (Dobrovolskyi, 2026).

### 8.6 Practical implications

For practitioners building MCP + A2A systems with mid-sized open models, our results suggest the following. They are conditional on our single model and domain.

1. **Start with a simple, explicit delegation policy.** A fixed rule that delegates single-capability tasks to one specialist and multi-capability tasks to a pipeline of specialists was the most accurate and the cheapest per success.
2. **Avoid exposing every tool to one agent.** The configuration that gave one agent all 16 tools (C1) produced all of the format failures on simple tasks and 8 of the 9 model aborts. This association is suggestive rather than causal, since the C1-R ablation was not run.
3. **Calibrate an adaptive router on enough data first.** Before relying on such a router, calibrate it on enough tasks to estimate success differences between modes, tune its cost weight on held-out data, and cache its discovery results.

## 9. Threats to Validity and Limitations

### 9.1 Internal validity

- **Calibration and hyperparameters.** C3's behaviour depends on 30 calibration runs and on λ = 0.3, which was fixed a priori and not swept. Its poor result may reflect this calibration rather than the routing approach itself (Section 8.1). We report it as found and did not retune the router on test data.
- **Imbalanced calibration labels.** The calibration split contains no positive reorder label, whereas the test split does. This may have biased the success estimates.
- **Execution in separate jobs.** Runs were executed in four Kaggle jobs, and C3's repetitions 2–3 ran in a separate job from the other configurations' repetitions 2–3. All jobs used the same machine type, software snapshot, model and settings, and each run is independent. Latency could still be affected by differences between physical machines.
- **Duplicate job submission.** One job was accidentally submitted twice. Only the results of the planned (first) version were downloaded and analysed; no extra repetitions were used.
- **Guards common to all agents.** The duplicate-call guard and the 8-call cap change agent behaviour. They were introduced before measured runs and applied identically to all configurations, but they may interact differently with each configuration.
- **Tool-surface confound.** C1 exposes all 16 tools to one agent, whereas specialists see 4. Differences between C1 and the other configurations may therefore be due partly to tool count rather than to orchestration. The ablation that would isolate this (C1-R) was not run.

### 9.2 Construct validity

- **Cost.** Monetary execution cost could not be measured for a self-hosted model. Tokens and GPU time are proxies, and latency on a shared local GPU differs from latency on a hosted API.
- **Routing accuracy.** Routing quality is described through chosen modes and outcomes, not measured against an oracle (Section 6.7). Our evidence on H2 is therefore indirect.
- **Strict success criterion.** A ±1 % tolerance with exact keys may count a substantively correct but differently formatted answer as a failure. The format failures of C1 (Table 8) are partly of this kind, and they are reported separately.

### 9.3 External validity

- **One model, one domain, one machine type.** All conclusions are conditional on qwen2.5:14b, the synthetic retail domain and Tesla T4 GPUs. The near-zero complex-task success shows that this model is weak on the hardest tier, so a stronger model could change the ranking of the configurations.
- **Synthetic tasks designed by the authors.** Tasks are generated from templates whose ground truth is computed by code. This makes them reproducible, but they may not represent real workloads.
- **Localhost networking.** All servers ran on the same machine, which understates the network cost of A2A delegation. The same limitation applies to (Dobrovolskyi, 2026).
- **Small sample.** With 45 tasks and 3 repetitions, the study can detect only large differences in success. The lack of significant differences should not be read as evidence of equivalence.

### 9.4 Literature coverage

The literature search was targeted rather than systematic. A closer prior work may exist that we did not review, and our positioning (Section 3.3) is limited to the sources examined. Some bibliographic details of preprints could not be fully verified (noted in the reference list).

## 10. Conclusion and Future Work

When MCP and A2A are combined, an orchestrator must decide for every task whether to call tools directly, delegate to one agent, or coordinate several agents, and neither protocol specifies how. We built a standards-based MCP + A2A system and compared four policies for this decision on a benchmark in which execution modes can differ in success: MCP-only, a static rule-based orchestrator, a keyword-complexity heuristic and a cost-aware adaptive router (CAEM-Router). The comparison used 540 runs with an open 14B model.

Within the limits stated in Section 9, the main findings are:

1. **The adaptive router did not beat the static baseline.** CAEM-Router used the fewest tokens per task and was the most repeatable configuration. However, its success rate (44.4 %) was below that of the static orchestrator (56.3 %), and it was more expensive per successful task. No success difference was significant after correction. The logged decision scores trace the shortfall to the calibration. Success estimates drawn from a few calibration runs could not offset a cost penalty that strongly favoured direct MCP execution, so the router avoided multi-agent coordination exactly where coordination helped.
2. **The MCP/A2A crossover reported in earlier work did not replicate.** In our full A2A + MCP stack, direct MCP execution was neither faster nor cheaper on simple tasks. It used fewer tokens on complex tasks only because it failed them with less work.
3. **Narrow tool surfaces helped this model.** Every configuration that could delegate single-capability tasks to a four-tool specialist reached 96–100 % on simple tasks, against 73 % for one agent holding all 16 tools.
4. **Complex multi-capability tasks remained largely unsolved** by every configuration. With this model, the limiting factor was the model's ability to chain capabilities, not the orchestration policy.

**Future work** follows directly from these limitations:

- calibrate the router on a larger, label-balanced set and sweep λ;
- compute oracle routing accuracy by running every mode on every task;
- add the planned ablations (MCP-only with retrieved tools; a zero-shot LLM router);
- cache discovery results across tasks;
- repeat the study with stronger models, real network deployment and a second domain.

The released harness (code, data, task generator, raw traces and analysis) is intended to make these extensions straightforward.

## Data and Code Availability

All artefacts are publicly available at <https://github.com/Ahmedbsd/Cost-Aware-Execution-Mode-Routing-in-MCP-A2A-Multi-Agent-Systems>. The table gives paths relative to the repository root.

| Artefact | Location |
|----------|----------|
| Implementation (MCP servers, A2A specialists, agent loop, configurations C1/C2/C2-H/C3, tests) | `05_Implementation/` |
| Pinned dependencies | `05_Implementation/requirements.txt`, `requirements.lock.txt` |
| Data generator, frozen data, task generator, tasks | `06_Experiments/dataset/` |
| Raw run records (one JSONL line per run, with full event traces) | `06_Experiments/raw_results/{C1,C2,C2-H,C3}/` |
| C3 calibration runs and fitted estimator | `06_Experiments/raw_results/_calibration/`, `06_Experiments/evaluation/c3_calibration.json` |
| Model-selection runs | `06_Experiments/raw_results/_smoke/C1/*select*`, `06_Experiments/evaluation/kaggle_select/` |
| Per-job logs and installed-package lists | `06_Experiments/evaluation/kaggle_*/` |
| Analysis script, tables, figures | `06_Experiments/analysis/analyze.py`, `analysis/tables/`, `06_Experiments/figures/` |
| Cloud execution scripts (Kaggle job builder) | `05_Implementation/cloud/` |
| Decision log (all design and protocol deviations) | `00_Project_Management/decision_log.md` |

**Reproducing the analysis.** Run the script `06_Experiments/analysis/analyze.py` with the project's Python environment. It reads only the raw records and regenerates every table and figure in Section 7. The bootstrap uses seed 42.

**Re-running the benchmark** needs one GPU with at least 15 GB of memory and Ollama with `qwen2.5:14b`. Set `EXPERIMENT_PROVIDER=ollama`, `EXPERIMENT_MODEL_ID=qwen2.5:14b` and `TASK_TIMEOUT_S=300`, then:

1. run the module `config_3_adaptive_orchestration.calibrate` once;
2. for each repetition *N*, run each configuration module with the options `--split test --reps 1 --label repN`.

The configuration modules are `config_1_mcp_only.c1`, `config_2_static_orchestration.c2`, `config_2_static_orchestration.c2h` and `config_3_adaptive_orchestration.c3`. Because LLM outputs are not bit-for-bit deterministic even at temperature 0, re-runs should reproduce the aggregate results, not every individual run.

## Acknowledgments

This research was carried out at the Faculty of Sciences Semlalia, Cadi Ayyad University (Marrakech, Morocco), under the supervision of Prof. Mohamed Amine CHADI.

## References

- A2A Project (2026a). Agent2Agent (A2A) Protocol Specification, Version 1.0.0. https://a2a-protocol.org/v1.0.0/specification/. [GitHub a2aproject/A2A tag v1.0.0, commit 1736957; accessed 2026-11-27]
- A2A Project (2026b). Agent2Agent (A2A) Protocol Documentation: Overview and Topics (v1.0.0). https://a2a-protocol.org/v1.0.0/. [GitHub a2aproject/A2A tag v1.0.0; accessed 2026-11-27]
- Adimulam, A., Gupta, R., & Kumar, S. (2026). The Orchestration of Multi-Agent Systems: Architectures, Protocols, and Enterprise Adoption. arXiv:2601.13671.
- Anbiaee, Z., Rabbani, M., Mirani, M., Piya, G., Opushnyev, I., Ghorbani, A., & Dadkhah, S. (2026). Security Threat Modeling for Emerging AI-Agent Protocols: A Comparative Analysis of MCP, A2A, Agora, and ANP. *Journal of Information Security and Applications*, 104645. https://doi.org/10.1016/j.jisa.2026.104645 [arXiv:2602.11327v2]
- Anthropic (2024). Introducing the Model Context Protocol. https://www.anthropic.com/news/model-context-protocol.
- Dobrovolskyi, I. V. (2026). Empirical Comparison of Agent Communication Protocols for Task Orchestration. arXiv:2603.22823. [Journal template of Radio Electronics, Computer Science, Control; acceptance not confirmed. Code: github.com/IvanDobrovolsky/mcp-vs-a2a-bench]
- Ehtesham, A., Singh, A., Gupta, G. K., & Kumar, S. (2025). A Survey of Agent Interoperability Protocols: Model Context Protocol (MCP), Agent Communication Protocol (ACP), Agent-to-Agent Protocol (A2A), and Agent Network Protocol (ANP). arXiv:2505.02279.
- Fei, X., Zheng, X., & Feng, H. (2025). MCP-Zero: Active Tool Discovery for Autonomous LLM Agents. arXiv:2506.01056.
- Finin, T., Fritzson, R., McKay, D., & McEntire, R. (1994). KQML as an Agent Communication Language. In *Proceedings of the Third International Conference on Information and Knowledge Management (CIKM '94)*. https://doi.org/10.1145/191246.191322
- Foundation for Intelligent Physical Agents (2002). FIPA Communicative Act Library Specification. FIPA TC Communication, Standard SC00037J. http://www.fipa.org/specs/fipa00037/SC00037J.pdf [Status date 2002/12/03]
- Hou, X., Zhao, Y., Wang, S., & Wang, H. (2025). Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions. arXiv:2503.23278. [Version 3, October 2025]
- Jeong, C. (2025). A Study on the MCP x A2A Framework for Enhancing Interoperability of LLM-based Autonomous Agents. arXiv:2506.01804.
- Li, Q., & Xie, Y. (2025). From Glue-Code to Protocols: A Critical Analysis of A2A and MCP Integration for Scalable Agent Systems. arXiv:2505.03864.
- Liao, C. C., Liao, D., & Gadiraju, S. S. (2025). AgentMaster: A Multi-Agent Conversational Framework Using A2A and MCP Protocols for Multimodal Information Retrieval and Analysis. In *Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing: System Demonstrations*, pp. 52–72. [arXiv:2507.21105]
- Lotfi, A., Rahman, M. M., Karim, I., & Bertino, E. (2026). A2ABREAK: Systematic Security Analysis of the A2A Protocol. In *42nd IEEE Annual Computer Security Applications Conference (ACSAC '26)*. [Accepted; arXiv:2609.10871v3]
- Lumer, E., Nizar, F., Gulati, A., Basavaraju, P. H., & Subbiah, V. K. (2025). Tool-to-Agent Retrieval: Bridging Tools and Agents for Scalable LLM Multi-Agent Systems. arXiv:2511.01854.
- Mayfield, J., Labrou, Y., & Finin, T. (1996). Evaluation of KQML as an Agent Communication Language. In Wooldridge, M., Müller, J. P., Tambe, M. (Eds.), *Intelligent Agents II: Agent Theories, Architectures, and Languages (ATAL '95)*, pp. 347–360. Springer. https://doi.org/10.1007/3540608052_77
- Model Context Protocol Project (2026). Model Context Protocol Specification (Revision 2026-07-28). https://modelcontextprotocol.io/specification/2026-07-28. [GitHub modelcontextprotocol/modelcontextprotocol, commit bd5bc16; accessed 2026-11-27]
- Pacioni, E., Calvaresi, D., Coman, A. C., Jaggi, I., Crocetti, V., Manzo, G., & Schumacher, M. (2026). EREBOTS 4.0: A framework for conversational assistants with A2A agents and MCP tools. arXiv:2610.36221.
- Predoaia, I., Vu, T. M., Barmpis, K., Kolovos, D., & García-Domínguez, A. (2026). A Comparative Study of MCP and A2A for Inter-Agent Coordination in LLM-Based Systems. arXiv:2607.23884.
- Qu, C., Dai, S., Wei, X., Cai, H., Wang, S., Yin, D., Xu, J., & Wen, J. R. (2025). Tool Learning with Large Language Models: A Survey. *Frontiers of Computer Science*, 198343. https://doi.org/10.1007/s11704-024-40678-2
- Song, X., Wang, Z., Wu, S., Shi, T., & Ai, L. (2025). Gradientsys: A Multi-Agent LLM Scheduler with ReAct Orchestration. arXiv:2507.06520.
- Surapaneni, R., Jha, M., Vakoc, M., & Segal, T. (2025). Announcing the Agent2Agent Protocol (A2A). Google Developers Blog. https://developers.googleblog.com/en/a2a-a-new-era-of-agent-interoperability/
- Wang, J., Zhao, S., Liu, J., Wang, H., Li, W., Qin, B., & Liu, T. (2026). Orchestrating Intelligence: Confidence-Aware Routing for Efficient Multi-Agent Collaboration across Multi-Scale Models. arXiv:2601.04861.
- Xu, H., Li, C., Ma, X., Ou, X., Zhang, Z. et al. (2026). The Evolution of Tool Use in LLM Agents: From Single-Tool Call to Multi-Tool Orchestration. arXiv:2603.22862.
- Yang, Y., Chai, H., Song, Y., Qi, S., Wen, M., Li, N., Liao, J., Hu, H., Lin, J., Chang, G., Liu, W., Wen, Y., Yu, Y., & Zhang, W. (2025). A Survey of AI Agent Protocols. arXiv:2504.16736.
- Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. In *International Conference on Learning Representations (ICLR)*. [arXiv:2210.03629v3]
- Yue, Y., Zhang, G., Liu, B., Wan, G., Wang, K., Cheng, D., & Qi, Y. (2025). MasRouter: Learning to Route LLMs for Multi-Agent Systems. arXiv:2502.11133.
- Zhang, W., Zeng, L., Xiao, Y., Li, Y., Cui, C., Zhao, Y., Hu, R., Liu, Y., Zhou, Y., & An, B. (2025). AgentOrchestra: Orchestrating Multi-Agent Intelligence with the Tool-Environment-Agent (TEA) Protocol. arXiv:2506.12508. [Version 6, May 2026]
- Zheng, Y., Chen, Z., Li, H., & Li, B. (2026). GatewayBench: Unified Capability and Security Evaluation Platform for MCP Gateways. arXiv:2610.23449.
