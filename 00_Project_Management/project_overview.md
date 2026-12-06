# Project Overview

## Title (working)
Adaptive Orchestration in Multi-Agent Systems Combining MCP and A2A

## Context
- **Model Context Protocol (MCP):** a protocol that lets an LLM agent connect to external tools, data and resources.
- **Agent2Agent (A2A):** a protocol that lets agents find each other, talk to each other and hand tasks to each other.

The two protocols do different jobs. MCP handles agent-to-tool communication and A2A handles agent-to-agent communication. A system that uses both has to decide, for each task, whether to:
1. run a tool directly through MCP,
2. delegate the task to another agent through A2A, or
3. coordinate several agents.

## Initial Research Question
> How can adaptive orchestration improve task execution in multi-agent systems combining MCP and A2A protocols?

See [research_questions.md](research_questions.md) for sub-questions and hypotheses.

## Objective
Find out whether an orchestrator that **chooses its routing at run time** (MCP vs. A2A vs. multi-agent coordination) works better than (a) a single agent using only MCP and (b) a multi-agent system with **fixed routing rules**.

"Better" will be measured by task success rate, execution time, token consumption, the number of MCP and A2A calls, and cost where we can measure it.

## Scope
**In scope**
- Analysis of the MCP and A2A specifications and of the literature on them.
- A review of existing MCP + A2A integrations and of multi-agent orchestration approaches.
- Design of an adaptive routing mechanism, justified by the literature.
- A Python implementation of three configurations and a controlled experimental comparison.
- An academic paper.

**Out of scope (unless decided otherwise)**
- Building a production-grade framework.
- Changing the MCP or A2A protocols themselves.
- Large-scale distributed deployment.

## Experimental Configurations
| # | Name | Agents | Routing | Protocols |
|---|------|--------|---------|-----------|
| 1 | MCP Only | 1 | None (direct tool use) | MCP |
| 2 | Static A2A + MCP | Orchestrator + specialists | Predefined rules | A2A + MCP |
| 3 | Adaptive A2A + MCP | Orchestrator + specialists | Dynamic (designed after the literature review) | A2A + MCP |

All three configurations must use the same LLM, tools, benchmark tasks and evaluation conditions.

## Phases
| Phase | Name | Main folder |
|-------|------|-------------|
| 0 | Project setup | `00_Project_Management/` |
| 1 | Study MCP and A2A independently | `01_Literature/`, `02_Protocol_Study/` |
| 2 | Study existing MCP + A2A integrations | `01_Literature/Integration_Analysis/`, `03_Existing_Approaches/` |
| 3 | Study multi-agent orchestration approaches | `01_Literature/Orchestration_Analysis/`, `03_Existing_Approaches/` |
| 4 | Design the adaptive orchestration mechanism | `04_Proposed_Approach/` |
| 5 | Implement and compare the 3 configurations | `05_Implementation/`, `06_Experiments/` |
| 6 | Write the final paper | `07_Paper/` |

## Ground Rules (summary)
- The articles provided by the researcher are the primary sources. No articles, authors, results or citations are ever invented.
- Every important claim is traceable to a source, with a page or section where possible.
- Established findings, hypotheses and our own proposals are always labelled separately.
- We do not assume our mechanism is novel, or that it will win, until the literature and experiments show it.
- We work one phase at a time, and moving to a new phase needs explicit approval.
- No adaptive router is implemented before its design is justified by the literature review.

Full instructions: [master_instructions.md](master_instructions.md)
