# Roadmap

Rule: one phase at a time. A phase is complete only when its deliverables exist **and** the researcher approves it.

---

## Phase 0 — Project Setup
**Goal:** Organise the workspace and set the research framework.
- [x] Create the folder structure
- [x] Project overview, research questions, roadmap, progress tracker, decision log
- [x] Article inventory template and literature analysis template
- [x] Project README

**Deliverables:** `00_Project_Management/*`, `01_Literature/templates/*`, `README.md`

---

## Phase 1 — Study MCP and A2A Independently
**Goal:** Understand each protocol: purpose, architecture, message flow, strengths and limits. (Answers RQ1.)
- [x] Researcher provides articles and specification documents
- [x] Register each source in the article inventory (core corpus: 5 MCP + 5 A2A, D014)
- [x] Analyse each MCP source with the template → `01_Literature/MCP_Analysis/`
- [x] Analyse each A2A source with the template → `01_Literature/A2A_Analysis/`
- [x] Protocol summaries → `02_Protocol_Study/MCP/`, `02_Protocol_Study/A2A/`
- [x] Architecture diagrams → `02_Protocol_Study/architecture_diagrams/`
- [x] Side-by-side comparison → `02_Protocol_Study/protocol_comparison.md`
- [ ] **Researcher approval**

**Deliverables:** analysis sheets, protocol summaries, diagrams, `protocol_comparison.md`

---

## Phase 2 — Study Existing MCP + A2A Integrations
**Goal:** Find out how others combine the two protocols and where those integrations fall short. (Answers RQ2.)
- [ ] Analyse integration papers → `01_Literature/Integration_Analysis/`
- [ ] Synthesis → `03_Existing_Approaches/integration_review.md`
- [ ] Start `limitations.md`

---

## Phase 3 — Study Multi-Agent Orchestration Approaches
**Goal:** Review orchestration and routing strategies, especially adaptive ones. (Answers RQ3 and the start of RQ4.)
- [ ] Analyse orchestration papers → `01_Literature/Orchestration_Analysis/`
- [ ] Synthesis → `03_Existing_Approaches/orchestration_review.md`
- [ ] Finish `limitations.md`
- [ ] Identify research gaps → `research_gaps.md`
- [ ] **Novelty check** of the planned contribution
- [ ] Refine the research questions and hypotheses

---

## Phase 4 — Design the Adaptive Orchestration Mechanism
**Goal:** A justified, literature-grounded design. (Answers RQ4.)
- [ ] Overall architecture of the 3 configurations → `04_Proposed_Approach/architecture.md`
- [ ] Routing algorithm specification → `routing_algorithm.md`
- [ ] Design decisions, each traced to the literature → `design_decisions.md`
- [ ] Diagrams → `04_Proposed_Approach/diagrams/`
- [ ] Experimental methodology draft: benchmark tasks, metrics, success criteria

---

## Phase 5 — Implementation & Experiments
**Goal:** A fair, reproducible comparison. (Answers RQ5 and RQ6.)
- [ ] Common components: LLM client, MCP tools, logging, metrics → `05_Implementation/common/`
- [ ] Config 1 (MCP only)
- [ ] Config 2 (static A2A + MCP)
- [ ] Config 3 (adaptive A2A + MCP)
- [ ] Benchmark dataset → `06_Experiments/dataset/`
- [ ] Evaluation scripts → `06_Experiments/evaluation/`
- [ ] Run experiments; keep raw logs → `06_Experiments/raw_results/`
- [ ] Analysis and figures → `06_Experiments/analysis/`, `figures/`

---

## Phase 6 — Final Paper
**Goal:** An academic paper whose claims can all be traced to a source.
- [ ] Choose a citation style and keep `bibliography.bib` up to date
- [ ] Draft the sections → `07_Paper/sections/`
- [ ] Assemble → `07_Paper/final_paper.md`
- [ ] Final traceability check: every claim has a source
