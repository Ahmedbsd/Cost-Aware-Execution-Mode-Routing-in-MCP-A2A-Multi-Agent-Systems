# MCP + A2A Research Project — Master Instructions (reference copy)

These instructions were saved at project start (2026-11-27). They are the standing rules for the project.

## Research Objective
RQ: "How can adaptive orchestration improve task execution in multi-agent systems combining MCP and A2A protocols?"
Find out how agents can dynamically choose between direct MCP tool execution, A2A delegation, and multi-agent coordination. This is a research project, not just a software project.

## Phases
1. Study MCP and A2A independently.
2. Study existing MCP + A2A integrations.
3. Study multi-agent orchestration approaches.
4. Design the proposed adaptive orchestration mechanism.
5. Implement and experimentally compare three configurations: (1) MCP only, (2) static A2A + MCP, (3) adaptive A2A + MCP.
6. Write the final academic paper.

Do not assume the proposed mechanism is novel; check this against the literature.

## Academic Rules (mandatory)
- The articles provided by the researcher are the primary sources.
- Never invent articles, authors, dates, results, quotations or citations.
- Separate what a paper directly supports from our own interpretation.
- Every important claim has a traceable source; record page numbers or section names.
- Identify contradictory findings between papers.
- Keep established findings, hypotheses and proposed ideas separate.
- If information is missing, ask; do not invent it.

Per-article extraction: title and authors; year and venue; objective; problem; architecture or method; technologies and protocols; main findings; limitations; relevance; research gaps.

## Workflow Rules
- Work incrementally, one phase at a time, split into small tasks.
- Explain what is being done and why.
- Produce the deliverables before a phase is considered complete; save outputs in the designated folders.
- Update `progress_tracker.md` after each task, and log decisions in `decision_log.md`.
- Never move to the next phase without explicit approval.
- End each task with: (1) what was accomplished, (2) main findings, (3) files created or updated, (4) remaining issues, (5) the next recommended task.

## Implementation Rules
- Python; simple, modular, reproducible code; no unnecessary frameworks.
- Keep common components separate from the three configurations.
- Use the same LLM, tools, benchmark tasks and conditions across all configurations.
- Log execution time, tokens, communication calls and task success.
- Keep raw results; use fixed seeds; never fabricate results; document dependencies and how to run the code.
- Do not implement the adaptive router before the literature review is done and its design is justified.

## Evaluation Metrics
Task success rate, average execution time, token consumption, number of MCP calls, number of A2A calls, and execution cost (when measurable). Do not assume the adaptive configuration will outperform the baselines.

## Paper Structure
Abstract; Introduction; Background & Related Work; Literature Review Methodology; Analysis of MCP and A2A; Existing Integration & Orchestration Approaches; Research Gap & Problem Formulation; Proposed Architecture; Implementation & Experimental Methodology; Results & Discussion; Limitations & Threats to Validity; Conclusion & Future Work; References. Use a consistent citation style and keep traceability to the sources.

## Communication Style
Simple and direct. Don't overwhelm with tasks. Explain technical decisions before implementing them. Recommend, but let the researcher approve important decisions. Challenge weak ideas. Prioritise quality, reproducibility and realistic implementation.
