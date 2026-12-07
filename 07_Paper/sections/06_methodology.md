## 6. Experimental Methodology

### 6.1 Benchmark domain and tasks

**Domain and data.** We use a synthetic retail company, *NorthStar Retail*. It was deliberately chosen to differ from the open-source project-health domain of [@A030], as SQ1 requires. The data is generated deterministically (seed 42) and frozen. It contains 20 products, 360 monthly sales rows (6 months × 3 regions), 40 stock rows across 2 warehouses, 5 suppliers, unit costs, exchange rates, department budgets, 6 policy documents (e.g. a reorder policy and a supplier-payment policy) and a glossary. Because the data is offline and versioned, every run sees identical tool outputs. This avoids the live-API drift in [@A030].

**Tasks.** A template-based generator (seed 42) instantiates 45 test tasks and 15 disjoint calibration tasks in three tiers:

- **Simple** (15 test / 5 calibration): one capability, one or two tool calls. Example: "What is the unit cost in USD of product P07?"
- **Medium** (15 / 5): two capabilities with a dependency, e.g. a margin that needs revenue, units and unit cost.
- **Complex** (15 / 5): three or four capabilities, at least two entities and a policy rule. Example: "For products P10 and P01: which of them must be reordered under the reorder policy, and what is the total cost in EUR of the purchase orders for those products, following the supplier payment policy?"

Six test tasks are marked *hidden-complexity*: they are medium or complex, but their wording sounds simple (e.g. "Should we restock P07? If yes, how many units?"). They serve H2.

Every task states the JSON keys the answer must contain. **Ground truth is computed by code** from the data and the policy rules, never by an LLM, and a unit test checks that it is reproducible. Label balance was corrected once, before any run, after the first generator version produced no positive reorder labels.

**Evaluation.** A run succeeds if the last JSON object in the final answer contains every required key and each value matches the ground truth. The matching rules are: numbers within ±1 % relative tolerance (or 0.01 absolute); booleans exactly; strings case-insensitively; lists as sets; nested objects recursively. Runs that end in an error or a timeout count as failures.

### 6.2 Configurations and fairness controls

The four configurations (C1, C2, C2-H, C3) are described in Section 5. The following were identical across configurations:

- the LLM and its settings;
- the 16 MCP tools, with the same descriptions and order;
- the four specialists;
- the ReAct agent implementation, with at most 12 steps per agent;
- the task set;
- the per-task time limit.

Two guards were added after smoke tests with small models, before any measured run, and apply to every agent in every configuration. First, duplicate tool calls within one turn are dropped, and at most 8 calls per turn are executed: a 3-billion-parameter model had emitted about 100 identical calls in a single turn. Second, a cooperative time budget is checked before each LLM call.

The C2 rule table was adjusted once, on the *calibration* split only, to route margin questions to the Sales specialist, which they require. The test split was never used to tune any configuration.

### 6.3 Model, hardware and software

- **Model.** All LLM calls (orchestrator, specialists, C3 task profile and synthesis) use **qwen2.5:14b**, served by Ollama 0.40.19 with temperature 0, seed 42, a maximum of 1,024 output tokens and an 8,192-token context window.
- **Model selection.** The model was chosen by a rule fixed before any result was seen: C1 was run once on the 15 *calibration* tasks with each candidate, and the model with more successes would be chosen (ties to the smaller model). qwen2.5:14b solved 8/15 and qwen2.5:7b 6/15.
- **Hardware.** Kaggle notebook sessions with 2 × NVIDIA Tesla T4 (15 GB each), Python 3.11.
- **Software.** MCP SDK 2.3.0 (protocol revision 2026-07-28, Streamable HTTP on localhost) and a2a-sdk 1.3.1 (A2A v1.0.0, JSON-RPC binding). The MCP servers, A2A specialists, orchestrator and Ollama all ran on the same machine.
- **Time limit.** The net task time limit was 300 s, identical for all configurations.
- **Tests.** The 31 offline tests of the harness, which use a deterministic scripted LLM, passed on the Kaggle machine before every measured job.

### 6.4 Procedure

1. **C3 calibration.** On the 15 calibration tasks, each feasible mode was forced once per task: M1 on all tasks, M2 on single-capability tasks and M3 on multi-capability tasks. This gave 30 runs, which were used to fit the estimator (Section 5.2).
2. **Measured runs.** Each configuration ran the 45 test tasks in 3 repetitions, giving 135 runs per configuration and **540 runs** in total.
   - Within a repetition, the configurations ran one after another, with the order rotated between repetitions.
   - Because Kaggle limits sessions to 12 hours and two concurrent GPU jobs, the runs were split into four jobs on the same machine type: (i) calibration plus repetition 1 of all configurations; (ii) and (iii) repetitions 2 and 3 of C1, C2 and C2-H; (iv) repetitions 2 and 3 of C3, using the calibration file from job (i).
   - Every run is an independent task execution, so this split changes only when a run was executed, not its conditions.
3. **Logging.** Each run writes one JSONL record containing the task, configuration, repetition, model, settings fingerprint, software versions, all metrics, the final answer, the evaluation detail, and a full event trace of every LLM, MCP and A2A call (and every routing decision and escalation).

### 6.5 Metrics

Metric definitions were fixed before implementation:

- **Task success:** as defined in Section 6.1.
- **Latency:** net time from task submission to final answer, including routing. Wall-clock time is also recorded.
- **Tokens:** input and output tokens summed over *all* LLM calls of the run (orchestrator, specialists, profile and synthesis), using the counts reported by Ollama.
- **LLM calls.**
- **MCP calls:** `tools/call` requests. Discovery (`tools/list`) is counted separately.
- **A2A calls:** `SendMessage` requests. Agent Card fetches are counted separately.
- **Execution cost.** The model is self-hosted, so no official per-token price exists, and we do not invent one. We report cost as resource use instead: tokens, and GPU-seconds per successful task.

### 6.6 Statistical analysis

- **Success rates:** Wilson 95 % confidence intervals and pairwise Fisher exact tests.
- **Continuous metrics:** means with 95 % bootstrap confidence intervals (10,000 resamples, seed 42), pairwise Mann–Whitney U tests and Cliff's δ as effect size.
- **Multiple comparisons:** Bonferroni correction over the six configuration pairs. This follows the plan of [@A030].
- **Task-level view.** Repetitions of the same task at temperature 0 are not independent samples, so we also report a task-level analysis: a task counts as solved if at least 2 of its 3 repetitions succeed, and configurations are compared with exact McNemar tests.
- **Reproducibility of the analysis:** all statistics are produced by one script from the raw JSONL files.

### 6.7 Deviations from the original plan

The experimental design was frozen before implementation. The following changes were made **before any measured run** and are reported for transparency:

1. **Model and hardware.** The planned hosted model (a free-tier Gemini model) became infeasible because of its daily request quota. A 3–4B local model on a CPU-only laptop could not complete the medium and complex tasks. We therefore used qwen2.5:14b on free Kaggle GPUs.
2. **Repetitions and timeout.** Repetitions were reduced from 5 to 3, and the time limit was changed from 180 s to 300 s (net) to suit local inference.
3. **Dropped ablations.** The two planned ablations, MCP-only with retrieved tools (C1-R) and a zero-shot LLM router (C3-LLM), were dropped to save compute.
4. **Not computed.** Two planned analyses were not carried out for lack of compute: routing accuracy against an oracle, which would require running every mode on every test task, and a sweep of the trade-off weight λ. SQ2 is therefore answered descriptively, through the chosen modes and their outcomes, rather than as an accuracy against an oracle.
5. **Retrieval.** The C3 capability index is lexical (BM25), whereas the design allowed dense embeddings.
