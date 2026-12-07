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
