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
