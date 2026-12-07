## 7. Results

All numbers in this section come from the 540 measured runs (135 per configuration). All runs were valid: none was affected by quota or infrastructure failures, and all used the same settings fingerprint. Section 8 interprets these results; this section only reports them.

### 7.1 Task success

**Table 1.** Task success per configuration (*n* = 135 runs each; 45 per tier).

| Config | Success | 95 % Wilson CI | Simple | Medium | Complex | Hidden-complexity (18 runs) | Rep 1 / 2 / 3 (of 45) |
|---|---|---|---|---|---|---|---|
| C1 MCP-only | 57/135 = 42.2 % | [34.2, 50.7] | 33/45 | 24/45 | 0/45 | 5/18 | 21 / 17 / 19 |
| C2 static | **76/135 = 56.3 %** | [47.9, 64.4] | 45/45 | 27/45 | 4/45 | 6/18 | 27 / 27 / 22 |
| C2-H heuristic | 66/135 = 48.9 % | [40.6, 57.2] | 43/45 | 22/45 | 1/45 | 4/18 | 21 / 21 / 24 |
| C3 CAEM-Router | 60/135 = 44.4 % | [36.3, 52.9] | 45/45 | 15/45 | 0/45 | 6/18 | 19 / 21 / 20 |

![Figure 3. Task success by tier with 95 % Wilson intervals.](figures/fig1_success_by_tier.png)

*Figure 3. Task success by tier (95 % Wilson CI), qwen2.5:14b, 3 repetitions.*

**Overall.** The static orchestrator C2 had the highest success rate (56.3 %), followed by C2-H (48.9 %), C3 (44.4 %) and C1 (42.2 %). No pairwise difference was significant after Bonferroni correction. The largest differences were C2 vs C1 (+14.1 points; Fisher *p* = 0.028, adjusted *p* = 0.17) and C2 vs C3 (+11.9 points; *p* = 0.068, adjusted *p* = 0.41). The task-level analysis (Table 2) gives the same picture: the four configurations solved between 19 and 23 of the 45 tasks, and no exact McNemar test was significant (all adjusted *p* = 1.0).

**By tier.**

- *Simple tasks:* every configuration that can delegate reached 96–100 %. C1 reached 73 %.
- *Medium tasks:* rates ranged from 33 % (C3) to 60 % (C2).
- *Complex tasks:* almost all runs failed. C2 solved 4 of 45 runs, C2-H 1, and C1 and C3 none.

**Table 2.** Task-level outcomes (a task counts as solved if at least 2 of its 3 repetitions succeed).

| Config | Tasks solved (of 45) | Tasks with identical outcome in all 3 repetitions |
|---|---|---|
| C1 | 19 | 33 |
| C2 | 23 | 34 |
| C2-H | 21 | 36 |
| C3 | 20 | **43** |

Repeated runs of the same task at temperature 0 did not always agree. C3 was the most consistent configuration: 43 of 45 tasks had the same outcome in all three repetitions.

### 7.2 Execution time, tokens and protocol calls

**Table 3.** Mean resource use per task (95 % bootstrap CI of the mean in brackets).

| Config | Net latency (s) | Median latency (s) | Tokens | LLM calls | MCP `tools/call` | MCP `tools/list` | A2A `SendMessage` | A2A card fetches |
|---|---|---|---|---|---|---|---|---|
| C1 | 69.7 [58.5, 81.8] | 50.1 | 7,363 [6,421, 8,361] | 3.70 | 7.96 | 4.00 | 0.00 | 0.00 |
| C2 | 78.0 [66.1, 90.8] | 50.0 | 6,889 [5,875, 8,007] | 6.27 | 7.01 | 2.09 | 2.09 | 2.09 |
| C2-H | 88.4 [75.6, 101.7] | 64.3 | 7,592 [6,650, 8,607] | 6.44 | 9.04 | 2.91 | 1.49 | 1.49 |
| C3 | 87.4 [72.9, 103.8] | 69.5 | **6,251** [5,184, 7,462] | 5.36 | 7.09 | 6.61 | 0.71 | 4.00 |

![Figure 4. Net latency per task.](figures/fig2_latency.png)

*Figure 4. Distribution of net latency per task (log scale, n = 135 per configuration).*

![Figure 5. Resource use per task.](figures/fig3_resources.png)

*Figure 5. Mean tokens, LLM calls, MCP tool calls and A2A delegations per task (95 % bootstrap CI).*

- **Latency.** No pairwise difference in latency was significant after correction (all |Cliff's δ| ≤ 0.14).
- **Tokens.** C3 used the fewest tokens per task. Its difference from C1 (δ = +0.24, adjusted *p* = 0.004) and from C2-H (δ = +0.22, adjusted *p* = 0.013) was significant; its difference from C2 was not.
- **MCP tool calls.** The number of MCP tool calls did not differ significantly between configurations (7.0–9.0 per task).
- **A2A delegations.** These differed by design (all pairwise tests significant): 2.09 per task for C2, 1.49 for C2-H, 0.71 for C3 and none for C1.
- **C3 discovery overhead.** C3 also performed the most discovery calls (6.61 `tools/list` and 4 Agent Card fetches per task), because it rebuilds its capability index for every task.

**Execution cost.** No monetary price applies to a self-hosted model (Section 6.5). Table 4 therefore reports resource use per *successful* task.

**Table 4.** Resource cost per successful task.

| Config | Tokens per successful task | GPU-seconds per successful task | Total GPU time (h, 135 runs) |
|---|---|---|---|
| C1 | 17,440 | 165 | 2.61 |
| C2 | **12,236** | **139** | 2.93 |
| C2-H | 15,530 | 181 | 3.32 |
| C3 | 14,065 | 197 | 3.28 |

C2 was the cheapest configuration per successful task, on both tokens and GPU time.

### 7.3 Per-tier efficiency (H1, H4)

**Table 5.** Per-tier means.

| Tier | Config | Success | Mean latency (s) | Median latency (s) | Tokens | LLM calls | A2A calls |
|---|---|---|---|---|---|---|---|
| simple | C1 | 73.3 % | 26.3 | 10.4 | 4,246 | 2.89 | 0.00 |
| simple | C2 | 100.0 % | 16.7 | 9.0 | 1,684 | 2.29 | 1.00 |
| simple | C2-H | 95.6 % | 19.8 | 11.7 | 3,011 | 2.96 | 0.47 |
| simple | C3 | 100.0 % | 36.5 | 17.6 | 2,371 | 3.09 | 0.20 |
| medium | C1 | 53.3 % | 82.4 | 51.9 | 10,163 | 4.67 | 0.00 |
| medium | C2 | 60.0 % | 58.3 | 49.6 | 5,477 | 6.27 | 2.20 |
| medium | C2-H | 48.9 % | 76.1 | 56.6 | 7,969 | 5.49 | 0.93 |
| medium | C3 | 33.3 % | 65.3 | 43.4 | 5,392 | 4.69 | 0.24 |
| complex | C1 | 0.0 % | 100.5 | 82.2 | 7,681 | 3.56 | 0.00 |
| complex | C2 | 8.9 % | 159.0 | 157.4 | 13,504 | 10.24 | 3.07 |
| complex | C2-H | 2.2 % | 169.3 | 165.4 | 11,797 | 10.87 | 3.07 |
| complex | C3 | 0.0 % | 160.4 | 117.9 | 10,990 | 8.31 | 1.69 |

**Simple tier: C1 (direct MCP) vs C2 (single delegation).**

- C1 was *not* faster: mean 26.3 s vs 16.7 s, median 10.4 s vs 9.0 s (Mann–Whitney *p* = 0.40).
- C1 used 2.5× *more* tokens (4,246 vs 1,684; δ = +0.96, *p* < 0.001).
- C1 was less accurate (73 % vs 100 %).

**Complex tier: C1 vs C2.**

- C1 used *fewer* tokens (7,681 vs 13,504; δ = −0.57, *p* < 0.001).
- C1 was faster (100.5 s vs 159.0 s; δ = −0.53, *p* < 0.001).
- C1 succeeded on no complex task, against 4 of 45 runs for C2.

**C3 on simple tasks.** C3 was the slowest configuration, with a mean of 36.5 s and a median of 17.6 s (against 9.0–11.7 s for the other configurations). This is despite C3 taking the fast path, with no routing LLM call, for 24 of its 45 simple runs.

### 7.4 Routing behaviour (SQ2, H2)

**Table 6.** Execution mode chosen per run and successes, by configuration and tier.

| Config | Simple | Medium | Complex |
|---|---|---|---|
| C2 | M2: 45 (45 ✓) | M3: 45 (27 ✓) | M3: 45 (4 ✓) |
| C2-H | M1: 24 (22 ✓) · M3: 21 (21 ✓) | M1: 24 (13 ✓) · M3: 21 (9 ✓) | M3: 45 (1 ✓) |
| C3 | M1: 36 (36 ✓) · M2: 9 (9 ✓) | M1: 45 (15 ✓) | M1: 37 (0 ✓) · M3: 8 (0 ✓) |

![Figure 6. C3 chosen execution mode and successes per tier.](figures/fig4_c3_routing.png)

*Figure 6. Execution modes chosen by CAEM-Router (C3) and their successes, per tier.*

- **C2-H.** The keyword heuristic classified 21 of the 45 simple runs as complex, because of cue words; all 21 succeeded under M3. It classified 24 of the 45 medium runs as simple.
- **C3 paths.** C3 took the fast path in 33 runs (24 simple, 9 medium) and the full path (with an LLM task profile) in 102. It escalated 14 times.
- **C3 mode choice.** On the full path, C3 chose M1 for every medium run and for 37 of 45 complex runs. It chose M3 only 8 times.

**Hidden-complexity tasks (H2).** These are 6 tasks × 3 repetitions = 18 runs per configuration.

- C2 routed all 18 runs to M3 and solved 6.
- C2-H routed 6 runs to M1 (4 solved) and 12 to M3 (0 solved).
- C3 routed all 18 runs to M1 and solved 6.

**Why C3 preferred M1.** Table 7 summarises the router's logged scores. The calibration success estimates were based on 4–6 runs per bucket and differed only slightly between modes:

- 2-capability bucket: M1 1/5 vs M3 1/4;
- ≥ 3 capabilities: M1 2/6 vs M3 3/6.

M3's predicted cost, by contrast, was much higher. In calibration, forced M3 runs averaged 154 s, against 98 s for M1. With λ = 0.3, the cost term therefore outweighed M3's small estimated success advantage. M1's mean score exceeded M3's in every tier and capability bucket. The few M3 choices were made for individual tasks whose profiled features (number of sub-goals, DAG depth), together with the online cost correction, gave M3 the higher score.

**Table 7.** Mean C3 routing scores (P̂ − λ·Ĉ) on the full path.

| Tier | Capabilities (profile) | Runs | Chose M1 | Mean score M1 | Mean score M3 |
|---|---|---|---|---|---|
| medium | 2 | 21 | 21 | −0.109 | −0.697 |
| medium | 3 | 9 | 9 | −0.027 | −0.197 |
| medium | 4 | 6 | 6 | −0.047 | −0.915 |
| complex | 2 | 17 | 11 | −0.478 | −0.904 |
| complex | 3 | 21 | 19 | −0.498 | −1.074 |
| complex | 4 | 7 | 7 | −0.718 | −1.149 |

### 7.5 Failure reasons and errors

**Table 8.** Failed runs by reason. *Wrong value*: a JSON answer was produced but at least one value was wrong. *No JSON*: no parsable JSON with the required keys. *Error*: a timeout or a model abort.

| Config | Tier | Wrong value | No JSON | Error |
|---|---|---|---|---|
| C1 | simple | 0 | 11 | 1 |
| C1 | medium | 10 | 10 | 1 |
| C1 | complex | 28 | 8 | 9 |
| C2 | medium | 18 | 0 | 0 |
| C2 | complex | 40 | 0 | 1 |
| C2-H | simple | 0 | 2 | 0 |
| C2-H | medium | 19 | 4 | 0 |
| C2-H | complex | 44 | 0 | 0 |
| C3 | medium | 29 | 0 | 1 |
| C3 | complex | 40 | 0 | 5 |

**Where the failures came from:**

- Almost all failures under the multi-agent configurations, and under C3, were wrong values: the answer had the correct format, but the computation was wrong.
- C1's failures on simple tasks were all format failures (no final JSON answer), never wrong values.

**Errors.** The 18 runs that ended in an error were:

- 9 timeouts above 300 s net: 3 for C1, 1 for C2 and 5 for C3.
- 9 model aborts, raised by Ollama ("token repeat limit") when the model entered a repetition loop: 8 for C1, the configuration that gives one agent all 16 tools, and 1 for C3.
