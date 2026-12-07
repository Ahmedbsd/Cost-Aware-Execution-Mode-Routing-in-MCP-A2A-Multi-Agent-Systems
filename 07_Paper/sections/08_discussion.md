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

- **Calibration size matters more than estimator form.** A utility-minus-cost rule is only as good as its success estimates. Learned routers in the literature are trained on far larger labelled sets [@A036; @A034]. Our calibration budget (30 runs) was too small to estimate success differences of the size that mattered.
- **λ was not tuned.** We fixed λ = 0.3 before testing and did not sweep it (Section 6.7). Since the decisive margin between M1 and M3 scores was often 0.2–0.6 (Table 7), a smaller λ would plausibly have selected M3 more often. Whether that would raise C3's success to C2's level is an open, testable question.

### 8.2 Replication of the MCP/A2A crossover (SQ1, H1)

**H1 was not supported; the pattern reported by Dobrovolskyi [@A030] did not replicate here.**

| Tier | Dobrovolskyi's finding [@A030] | Our finding |
|---|---|---|
| Simple | MCP-only faster than A2A | MCP-only (C1) not faster than single delegation (C2); 2.5× *more* tokens |
| Complex | Multi-agent A2A cheaper than MCP-only | Multi-agent orchestration (C2) used 1.8× *more* tokens and more time than MCP-only, while being the only configuration that solved any complex tasks |

We see three plausible reasons, none tested in isolation.

1. **Tool-surface confound.** Our C1 agent receives all 16 tool schemas on every call, whereas each specialist sees only its 4 tools. On simple tasks, this schema overhead dominates, which is consistent with the token growth with tool count reported in [@A025]. The planned ablation with retrieved tools (C1-R) would have isolated this effect, but it was dropped (Section 6.7).
2. **Less work, not more efficiency.** On complex tasks, C1 made fewer LLM calls (3.56 on average, against 8.3–10.9 for the delegating configurations), and every one of its runs failed: 28 with wrong values, 8 without a JSON answer and 9 with errors (Table 8). Its lower token count therefore reflects less work done rather than efficiency.
3. **Differences between the two setups.**
   - *Specialists:* ours use MCP internally, whereas [@A030]'s call APIs directly.
   - *Hardware:* we ran on a local GPU rather than a hosted API.
   - *Domain:* ours differs from [@A030]'s.

The crossover therefore appears to depend on the model, the tool surface and the task outcome, and should not be treated as a general property of the protocols.

### 8.3 Routing overhead (SQ3, H4)

**H4 was supported descriptively.** On simple tasks, C3 was the slowest configuration (median 17.6 s vs 9.0–11.7 s), even though more than half of its simple runs (24 of 45) took the fast path with no routing LLM call. The overhead here is not the LLM profile alone. C3 rebuilt its capability index for every task, which meant 4 Agent Card fetches and about 4 `tools/list` calls per task (6.61 discovery calls on average), and escalated in 14 runs. This agrees with the observation in [@A030] that MCP's advantage lies in avoiding discovery and delegation overhead. It also suggests a simple engineering improvement: cache the index across tasks.

### 8.4 Heuristic routing and hidden complexity (SQ2, H2)

The keyword heuristic C2-H was miscalibrated in both directions.

- It sent 21 of 45 simple runs to multi-agent coordination, because of cue words. These runs succeeded, but at a higher cost.
- It sent 24 of 45 medium runs to MCP-only execution.

On hidden-complexity tasks, C2-H routed one-third of the runs to M1, where it solved 4 of 6 runs, and the rest to M3, where it solved none. Because these tasks were few (6 tasks, 18 runs) and no oracle was computed, we cannot quantify routing accuracy. We therefore do not claim support for H2. What the data do show is that keyword cues and task difficulty were only loosely aligned. This echoes the unquantified misclassification reported for AgentMaster [@A026] and the absence of reported router accuracy in [@A030].

### 8.5 Multi-agent coordination and task difficulty (SQ4, H5)

**Simple tasks.** Delegation helped. Every configuration able to delegate reached 96–100 %, against 73 % for MCP-only. All 12 of C1's simple-task failures were format failures (11 without a final JSON answer, 1 error), never wrong values. Our interpretation is that facing all 16 tool schemas made this model lose track of the required output format, whereas a specialist with four tools did not. This is consistent with the tool-count effects reported in [@A025].

**Medium tasks.** Coordination helped only when it was actually used. C2 (always M3) reached 60 %, while C3 (almost always M1) reached 33 %.

**Complex tasks.** These were essentially unsolved by every configuration (at most 4 of 45 runs). **H5 is therefore only weakly and non-significantly supported.**

For complex tasks, the limiting factor appears to be the model's ability to chain three or four capabilities and apply a written policy, rather than the orchestration policy. A stronger model would be needed to test H5 properly. With such a model, the success differences between modes could also be larger. Dobrovolskyi, in contrast, observed no success differences at all [@A030].

### 8.6 Practical implications

For practitioners building MCP + A2A systems with mid-sized open models, our results suggest the following. They are conditional on our single model and domain.

1. **Start with a simple, explicit delegation policy.** A fixed rule that delegates single-capability tasks to one specialist and multi-capability tasks to a pipeline of specialists was the most accurate and the cheapest per success.
2. **Avoid exposing every tool to one agent.** The configuration that gave one agent all 16 tools (C1) produced all of the format failures on simple tasks and 8 of the 9 model aborts. This association is suggestive rather than causal, since the C1-R ablation was not run.
3. **Calibrate an adaptive router on enough data first.** Before relying on such a router, calibrate it on enough tasks to estimate success differences between modes, tune its cost weight on held-out data, and cache its discovery results.
