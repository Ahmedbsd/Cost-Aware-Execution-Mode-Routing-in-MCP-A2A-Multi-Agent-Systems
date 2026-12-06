# Research Questions

> ## ⚑ Phase 3 update (2026-11-27): refined RQ PROPOSED, pending approval (D019)
> **Refined RQ:** *To what extent does a cost-aware adaptive routing policy, one that selects per task between direct MCP tool execution, single-agent A2A delegation and multi-agent A2A coordination, improve the success–cost trade-off compared with (a) an MCP-only single agent, (b) a static rule-based orchestrator and (c) a complexity-heuristic router, in a standards-based MCP+A2A system?*
> Sub-questions SQ1–SQ4, hypotheses H0–H5 and the expected contributions C1–C5 are in [../03_Existing_Approaches/problem_formulation.md](../03_Existing_Approaches/problem_formulation.md).
> **Why it changed:** A030 already compares MCP-only, A2A and a heuristic hybrid, and A026/A027 already route. See [../03_Existing_Approaches/research_gaps.md](../03_Existing_Approaches/research_gaps.md).
> The Phase 0 draft below is kept for traceability.

> Status: **DRAFT (Phase 0)**. These questions will be refined after the literature review (Phases 1–3). Every change is logged in [decision_log.md](decision_log.md).

## Main Research Question (RQ)
> How can adaptive orchestration improve task execution in multi-agent systems combining MCP and A2A protocols?

## Sub-Questions (draft)

| ID | Question | Answered in phase | Status |
|----|----------|-------------------|--------|
| RQ1 | What are the roles, capabilities and limitations of MCP and A2A, taken separately? | 1 | Open |
| RQ2 | How do existing works combine MCP and A2A, and what are the limitations of these integrations? | 2 | Open |
| RQ3 | What orchestration and routing strategies exist in multi-agent LLM systems, and which of them adapt at run time? | 3 | Open |
| RQ4 | Which task characteristics (e.g. complexity, number of required tools, domain, need for specialised reasoning) should drive the choice between direct MCP execution, A2A delegation and multi-agent coordination? | 3–4 | Open |
| RQ5 | How does an adaptive configuration compare to an MCP-only and a static A2A + MCP configuration in success rate, execution time, token consumption, number of MCP and A2A calls, and cost? | 5 | Open |
| RQ6 | In which types of task does adaptive orchestration help, make no difference, or hurt? | 5 | Open |

## Hypotheses (draft, NOT assumed to be true)

The literature and experiments may confirm or reject any of these. Rejecting one is a valid result.

| ID | Hypothesis | Type |
|----|------------|------|
| H1 | On simple single-tool tasks, MCP-only execution costs less (time and tokens) than any A2A-based configuration, because delegation adds communication overhead. | Hypothesis, to test |
| H2 | On complex multi-domain tasks, A2A-based configurations reach a higher success rate than MCP-only. | Hypothesis, to test |
| H3 | Adaptive routing can approach the efficiency of MCP-only on simple tasks and the success rate of multi-agent configurations on complex tasks. | Hypothesis, to test |
| H4 | The adaptive router's own decision step adds overhead, which may cancel out its benefits on some task types. | Hypothesis, to test |

## Candidate Contributions (to be checked against the literature, NOT claimed as novel)
- C1: A structured review of MCP + A2A integration and orchestration approaches.
- C2: An adaptive routing mechanism for MCP/A2A systems (novelty **unverified**).
- C3: A reproducible experimental comparison of three orchestration configurations.
- C4: An open benchmark of tasks and an evaluation setup.

## Open Points to Clarify
- Exact definition of "task success" for each benchmark task.
- Which LLM(s) are available, and the budget for them.
- Target venue or format for the paper (conference, journal, thesis report?).
