# MCP-A2A-Research

An academic research project on **adaptive orchestration in multi-agent systems that combine the Model Context Protocol (MCP) and the Agent2Agent (A2A) protocol**.

> **Research question:** To what extent does a cost-aware adaptive routing policy, which selects per task between direct MCP tool execution, single-agent A2A delegation and multi-agent A2A coordination, improve the success–cost trade-off compared with MCP-only, static and heuristic orchestration?

We compare four configurations under identical conditions:
1. **C1 – MCP only:** a single agent calls tools directly through MCP.
2. **C2 – Static A2A + MCP:** an orchestrator delegates tasks to specialist agents using fixed rules.
3. **C2-H – Keyword heuristic:** simple tasks go to MCP, complex ones to parallel specialists.
4. **C3 – Adaptive A2A + MCP (CAEM-Router):** a cost-aware router chooses, per task, direct MCP, one agent, or several agents.

**The paper is in [07_Paper/final_paper.md](07_Paper/final_paper.md)**, and its PDF version (ACM format) is in [07_Paper/pdf/](07_Paper/pdf/).

## Folder Organisation

| Folder | Purpose |
|--------|---------|
| `00_Project_Management/` | Overview, research questions, roadmap, progress tracker, decision log, master instructions |
| `01_Literature/` | Cited sources (`articles/`), analysis sheets per topic, `article_inventory.md`, `literature_matrix.xlsx`, `bibliography.bib` |
| `02_Protocol_Study/` | Study of MCP and A2A, architecture diagrams, `protocol_comparison.md` |
| `03_Existing_Approaches/` | Reviews of integration and orchestration work, limitations, research gaps, problem formulation |
| `04_Proposed_Approach/` | Architecture, routing algorithm, design decisions, diagrams |
| `05_Implementation/` | Python code: `common/` shared parts, one folder per configuration, tests, Kaggle job builder (`cloud/`) |
| `06_Experiments/` | Benchmark dataset, raw results (540 measured runs), calibration, analysis script, tables, figures |
| `07_Paper/` | Paper sections, assembled paper, references, figures, LaTeX/PDF build |

## Traceability Rules
- **[SRC]** marks a statement taken directly from a source, with its page or section.
- **[INT]** marks our interpretation.
- Sources, results and citations are never invented; every design and protocol deviation is in the [decision log](00_Project_Management/decision_log.md).

## Reproducing the results
- Analysis only: from `05_Implementation/`, run `.venv/Scripts/python ../06_Experiments/analysis/analyze.py`.
- Full benchmark: see [05_Implementation/README.md](05_Implementation/README.md).
