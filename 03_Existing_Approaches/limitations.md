# Limitations of Existing MCP + A2A Approaches

> Phase 2 deliverable 3. **[SRC]** = stated by the authors · **[INT]** = identified by us (with the evidence used).
> Grouped by category, then summarised in a matrix.

## 1. Limitations table

| # | Category | Limitation | Approach(es) | Type | Evidence |
|---|----------|-----------|--------------|------|----------|
| LIM-1 | **Routing quality** | Complexity misclassification leads to "unnecessary decomposition or incomplete responses" | A026 | [SRC] | A026 §6 |
| LIM-2 | Routing quality | "routing and the decision to ask the user depend on the model, and their success rates are not yet measured" | A027 | [SRC] | A027 §4 |
| LIM-3 | Routing quality | Router accuracy (how often a query lands in the right tier) is not reported; the router is a keyword heuristic tied to 3 hand-labelled tiers | A030 | [INT] | A030 §3, Table 1 |
| LIM-4 | Routing transparency | The routing method is not described, so it is not reproducible | A026 | [INT] | A026 §3.1 |
| LIM-5 | **Static orchestration** | A fixed workflow; no runtime adaptation | A029, A007 | [SRC]/[INT] | A029 §IV.B.3; A007 p.7 |
| LIM-6 | **Evaluation scope** | No efficiency metrics (latency, tokens, cost) | A026, A027, A029 | [INT] | A026 §4; A027 §2.3; A029 |
| LIM-7 | Evaluation scope | No evaluation at all | A029, A028 | [INT] | — |
| LIM-8 | Evaluation scope | One LLM, one domain, localhost (crossover may shift with network latency); 5 runs per query | A030 | [SRC] | A030 §6 |
| LIM-9 | Evaluation scope | **All runs succeeded**, so success-rate differences between architectures cannot be observed | A030 | [INT] | A030 §4 |
| LIM-10 | Evaluation scope | Small test set (23 q.); LLM-as-a-judge bias | A026 | [SRC] | A026 §6 |
| LIM-11 | Evaluation scope | Model behaviour (routing) is stubbed in tests and not exercised | A027 | [SRC] | A027 §2.3 |
| LIM-12 | **Integration completeness** | The A2A arm uses direct APIs, not MCP, so A2A+MCP was not benchmarked as a stack | A030 | [SRC] | A030 §6 |
| LIM-13 | Integration completeness | The orchestrator's alternative to delegation is a direct LLM answer, not a direct MCP tool call | A027 | [INT] (to confirm in code) | A027 §2.1 |
| LIM-14 | **Protocol conformance** | Self-implemented or custom A2A/MCP, so conformance with the specs is unknown | A026, A029 | [SRC]/[INT] | A026 §1; A029 §IV.B.1 |
| LIM-15 | Protocol conformance | Uses pre-v1.0 A2A artefacts (`agent.json`, `tasks/send`) | A030, A028 | [INT] | checked against A020 §8.2, §9.4 |
| LIM-16 | **Topology** | Star only: specialists do not call each other or negotiate | A027 | [SRC] | A027 §2.1, §4 |
| LIM-17 | Topology | Concurrent specialists cannot see each other's updates within a turn; one queued clarification per fan-out | A027 | [SRC] | A027 §2.1, §4 |
| LIM-18 | **Security / governance** | No security safeguards | A026 | [SRC] | A026 §6 |
| LIM-19 | Security / governance | Consent flags are stored but not enforced; internal services are trusted to propagate identity | A027 | [SRC] | A027 §2.2, §4 |
| LIM-20 | Security / governance | Compounded A2A-discovery + MCP-execution risks; no integrated security framework | all (stated by A028) | [SRC] | A028 §6.1 |
| LIM-21 | **Semantics** | A2A skill descriptions are less precise than MCP `inputSchema`, so task-to-tool mapping errors occur | all P1/P2 designs (stated by A028) | [SRC] | A028 §3.2, §4 |
| LIM-22 | **Observability** | No cross-protocol tracing / super-task IDs | all (A007, A028) | [SRC] | A007 R5; A028 §6.1 |
| LIM-23 | **Reporting quality** | Factual slips about protocol dates; quantitative claims cited from unverified secondary sources | A026, A029 | [INT] | A026 §1; A029 §IV.C |

## 2. Matrix (● = applies)

| Category | A026 | A027 | A029 | A030 | A028 |
|----------|:----:|:----:|:----:|:----:|:----:|
| Routing quality not measured | ● | ● | – | ● | – |
| Static orchestration | – | – | ● | – | – |
| No efficiency metrics | ● | ● | ● | – | ● |
| Narrow evaluation (1 model / domain) | ● | – | ● | ● | – |
| A2A+MCP not benchmarked together | ● | ● | ● | ● | ● |
| Custom / non-conformant protocol | ● | – | ● | ◐ (old A2A) | – |
| Security not addressed | ● | ◐ | ◐ | ● | – (analysed) |

## 3. Summary [INT]
- The most frequent limitation is that **routing decisions are not evaluated** (A026, A027, A030).
- The second is that **efficiency is measured only by A030**, and A030's A2A arm does not include MCP.
- Consequently, **no source we examined measures an A2A+MCP stack's cost and success under adaptive routing.**
