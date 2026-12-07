## 4. Problem Formulation, Research Questions and Hypotheses

### 4.1 Problem

Let an orchestrator receive a task *q* and have three execution modes available:

- **M1 – direct MCP execution:** the orchestrator runs a tool-calling loop over MCP tools.
- **M2 – single A2A delegation:** the whole task is sent to one specialist agent with `SendMessage`.
- **M3 – multi-agent A2A coordination:** the task is decomposed into sub-goals, the sub-goals are sent to several specialists (in parallel where they are independent), and their findings are synthesised.

A *routing policy* maps each task to one mode. Its quality is the trade-off between task success and execution cost (latency, tokens, number of calls). The problem we address is:

> *In standards-based multi-agent systems that combine MCP and A2A, there is no empirically validated way to decide, per task, between direct MCP execution, single A2A delegation and multi-agent A2A coordination that accounts for both success and cost. Existing systems fix the decision in advance, use keyword heuristics whose accuracy is unreported, or rely on LLM routing that has not been measured* [@A007; @A029; @A030; @A026; @A027].

### 4.2 Research questions

The main question (RQ) is stated in Section 1. It is refined into four sub-questions:

- **SQ1 (replication).** Does the MCP/A2A cost crossover reported by Dobrovolskyi [@A030] replicate with a different model and domain, in a full A2A + MCP stack?
- **SQ2 (routing quality).** Which execution modes do the heuristic and adaptive policies choose, and how does the choice relate to task success?
- **SQ3 (routing overhead).** How much overhead does the routing decision itself add, especially on simple tasks?
- **SQ4 (task characteristics).** For which task tiers does each configuration succeed or fail?

### 4.3 Hypotheses

The hypotheses below were formulated before the experiments. None was assumed to be true.

| ID | Hypothesis | Basis |
|----|-----------|-------|
| H1 | Direct MCP has lower latency than A2A delegation on simple, single-capability tasks, and multi-agent A2A uses fewer tokens than MCP-only on complex, multi-capability tasks (replication) | [@A030; @A025] |
| H2 | A keyword heuristic misroutes tasks whose wording hides their complexity more often than tasks whose wording reveals it | inferred from [@A030; @A026] |
| H3 | The cost-aware adaptive router achieves a better success–cost trade-off than the static and heuristic routers on a mixed workload (**main hypothesis**) | [@A034; @A036; @A030] |
| H4 | On simple tasks, the routing overhead of an LLM-assisted router makes it slower than direct MCP execution | [@A030] |
| H5 | On tasks needing several capabilities, configurations that coordinate several agents succeed more often than MCP-only | [@A033; @A034] |
| H0 | No routing policy differs significantly from the best fixed configuration | null |
