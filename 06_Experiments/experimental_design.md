# Experimental Design (Phase 5, frozen before any measured run)

> **Status:** v1.0, 2026-11-30. Any change after measured runs begin must be logged in `00_Project_Management/decision_log.md` and applied to **all** configurations (master rule: identical conditions).
> **Links:**
> - Refined RQ and hypotheses: `03_Existing_Approaches/problem_formulation.md`
> - Approved design: `04_Proposed_Approach/` (D023/D024)

## 1. Configurations

| ID | Name | Routing | Execution modes | Built in milestone |
|----|------|---------|-----------------|--------------------|
| **C1** | MCP-only | none | M1 (one agent, all 16 tools) | **M1 (this milestone)** |
| C1-R | MCP-only + tool retrieval *(ablation, DD4)* | none | M1 (top-k retrieved tools) | with C3 (needs the capability index) |
| **C2** | Static A2A + MCP | fixed rule table (task category → agents) | M2 / M3 (predefined) | M2 |
| C2-H | Keyword heuristic *(A030 replication)* | keyword rule | M1 / M3 | M3 |
| **C3** | Adaptive A2A + MCP (CAEM-Router) | `04_Proposed_Approach/routing_algorithm.md` | M1 / M2 / M3 | M3 |
| C3-LLM | Zero-shot LLM router *(ablation)* | one LLM prompt | M1 / M2 / M3 | M3 |
| Oracle | evaluation reference | best mode per task, computed after the fact from the M1/M2/M3 runs | — | analysis |

The three configurations requested (C1, C2, C3) are the core. C1-R, C2-H, C3-LLM and the Oracle were approved in D024.

## 2. Common environment (identical for every configuration)

### 2.1 Domain and data
- **Domain:** a **synthetic retail company** ("NorthStar Retail"). It was chosen to differ from A030's domain (open-source project health), as SQ1 requires a replication in a different domain.
- **Data:** generated **deterministically** (seed 42) by `06_Experiments/dataset/generate_data.py`:
  - 20 products, 3 regions, 6 months (2026-01 … 2026-06);
  - 2 warehouses, 5 suppliers;
  - unit costs, FX rates;
  - 6 policy documents.
- **The data is synthetic and declared as such.** It is fixed, offline and versioned, so every run sees identical tool outputs. This avoids the live-API drift in A030 (whose APIs were "queried live during each run").

### 2.2 Common tools: 4 MCP servers, 16 tools (`05_Implementation/common/tools/`)

| MCP server (port) | Tools | Capability |
|-------------------|-------|-----------|
| `sales` (8101) | `list_products`, `get_sales`, `top_products`, `sales_by_region` | sales figures |
| `inventory` (8102) | `get_stock`, `get_reorder_level`, `list_low_stock`, `get_supplier` | stock and suppliers |
| `finance` (8103) | `get_unit_cost`, `convert_currency`, `compute_margin`, `get_department_budget` | costs, FX, margins |
| `knowledge` (8104) | `search_policies`, `get_policy`, `list_policies`, `get_glossary_term` | company rules (text) |

- **Transport:** MCP **Streamable HTTP on localhost**, protocol **2026-07-28** (MCP SDK 2.3.0). A real JSON-RPC exchange is used, not in-process dispatch.
- **Shared servers:** every configuration (and later every A2A specialist) talks to the **same** servers [DD2, DD3].
- **Tool descriptions:** neutral, identical, and in a deterministic order [DD3; A008 Table 8].

### 2.3 Common agents (C2/C3; specified now, built in milestone M2)
There are four A2A specialists, one per capability: `SalesAgent`, `InventoryAgent`, `FinanceAgent`, `PolicyAgent`.
- Each one is an A2A v1 server (a2a-sdk 1.3.1) with an Agent Card.
- Each runs the **same ReAct tool loop** as C1, restricted to its own MCP server [DD2].
- The agent paradigm is identical everywhere: an iterative function-calling loop of at most 12 steps [D016].

### 2.4 LLM and model settings

| Setting | Value | Note |
|---------|-------|------|
| Provider | Google Gemini API (`google-genai` 3.6.1) | ⚠ **Pending the researcher's decision** (key and model; see §8) |
| Model | **exact model ID pinned in `config/experiment.yaml`**, never an alias | Recorded in every log line |
| Temperature | 0.0 | |
| Seed | 42 (passed to the API) | Fixed seeds cannot guarantee identical LLM outputs, which is why we use repetitions |
| Thinking | **disabled / minimum budget**, if the model allows | Thinking tokens are logged separately if they are present |
| Max output tokens | 2048 | |
| Same model for | the orchestrator, specialists, router profile and synthesis | Master rule |

### 2.5 Benchmark task dataset (`06_Experiments/dataset/tasks/`)
- **Generator:** `generate_tasks.py` (seed 42) instantiates templates with random parameters. **Ground truth is computed by code** from the data and the policy rules, never by an LLM.

| Tier | Definition (follows A030) | Test tasks | Calibration tasks |
|------|---------------------------|-----------|-------------------|
| Simple | 1 capability, 1–2 tool calls | 15 | 5 |
| Medium | 2 capabilities with a dependency | 15 | 5 |
| Complex | 3–4 capabilities, ≥ 2 entities, parallel branches + a policy rule | 15 | 5 |
| **Total** | | **45** | **15** (used only to tune C3; never in the reported results) |

- **Hidden-complexity subset (for H2):** ≥ 5 medium or complex test tasks whose **wording sounds simple** (e.g. "Should we restock P07?").
- **Answer format:** every task states the required JSON keys (e.g. `{"margin_pct": …}`), and the agent must end with that JSON object.

### 2.6 Repetitions
- Each task is run **5 times per configuration** (as in A030), giving 45 × 5 = **225 runs per configuration**.
- Configuration order is interleaved per repetition to spread out temporal API effects.
- *If the budget is limited, 3 repetitions is the fallback. This must be decided before any measured run.*

## 3. Metrics (per run, logged; definitions from D015)

| Metric | Definition |
|--------|-----------|
| **Task success** | 1 if every expected key is present and matches the ground truth (numbers within **±1 %** relative tolerance, strings case-insensitive exact, booleans exact); else 0. Checked programmatically (`common/evaluator.py`) |
| **Execution time** | Wall-clock time from task submission to final answer (s), including routing |
| **Tokens** | Sum over **all** LLM calls of the run (orchestrator, specialists, router, synthesis): input, output and thinking reported separately and as a total |
| **MCP calls** | The number of `tools/call` requests. **Discovery** (`server/discover`, `tools/list`) is counted separately |
| **A2A calls** | The number of `SendMessage` / `SendStreamingMessage` requests. Agent Card fetches, `GetTask` polls and `input-required` follow-ups are counted separately |
| **LLM calls** | The number of model invocations |
| **Execution cost (USD)** | Computed **after the fact**: tokens × the official price per token of the pinned model. The price table is filled in from the provider's pricing page on the analysis date and cited; **no price is invented** |
| C3 only | Chosen mode, scores of every mode, fast or full path, escalations |
| Routing accuracy (C2-H, C3, C3-LLM) | Share of tasks where the chosen mode is the Oracle mode (analysis) |

## 4. Statistical analysis (as in A030)
- Means with **95 % bootstrap CIs** (10,000 resamples) per configuration × tier.
- Pairwise **Mann–Whitney U** with **Bonferroni** correction; effect size **Cliff's δ**.
- Success rates: proportions with Wilson CIs, and **Fisher's exact test**.
- **λ sweep** for C3, giving a success–cost curve.

## 5. Logging and reproducibility
- **One JSONL line per run** in `06_Experiments/raw_results/<config>/<run_id>.jsonl`. Each line contains:
  - the task ID, tier, repetition and seed;
  - the configuration ID and a hash of the config file;
  - the model ID and SDK versions;
  - timestamps;
  - every metric;
  - the final answer and the evaluation detail;
  - the full **event trace**: each LLM call (with token usage) and each MCP/A2A call (with duration).
- **Raw results are never edited.** Analysis reads them and writes to `06_Experiments/analysis/`.
- **Pinned dependencies** in `05_Implementation/requirements.txt`; Python 3.11.7.
- **Secrets:** the API key is read from `05_Implementation/.env` (not committed); `.env.example` is provided.
- **Tests:** `pytest` using a deterministic **ScriptedLLM** (no network), so the infrastructure is verified independently of the model.

## 6. Fairness controls (D016)
1. The same tools, descriptions, order, data, LLM, settings, task set and step limit in every configuration.
2. Tool-surface confound: report tools per agent and schema tokens; the C1-R ablation.
3. The same ReAct agent loop code is used by C1 and by every specialist.
4. Delegation depth ≤ 1 escalation; per-task timeout 180 s (for every configuration).

## 7. Threats to validity (recorded up front)
| Threat | Handling |
|--------|---------|
| One LLM and one domain | Stated; the conclusions are conditional (A025 F1, A030 L1) |
| Synthetic data | Declared; chosen for reproducibility |
| Localhost networking | Understates A2A latency; stated (A030 §6) |
| LLM non-determinism | 5 repetitions; temperature 0; seed |
| Author-designed tasks | Generated by templates with fixed seeds; ground truth by code; templates published |

## 8. Open decision (blocking measured runs, not development)
**Which LLM API key and model?** In the previous attempt, the tool environment denied reuse of the key stored in the separate `PROJECT/.env`.
- The researcher must put a key in `05_Implementation/.env` (see `.env.example`) and choose the model ID.
- Until then, all development and testing use the deterministic ScriptedLLM, and **no measured results are produced**.

---
## Amendment (2026-12-04): as-run conditions
The measured runs deviated from v1.0 as follows. Each change was made **before** any measured run and applied to all configurations; see `00_Project_Management/decision_log.md` D033-R, D037-R, D039, D041, D042-R–D047.
- **LLM:** qwen2.5:14b via Ollama 0.40.19 on Kaggle (2× Tesla T4), temperature 0, seed 42, max 1,024 output tokens, num_ctx 8,192. It was chosen by a pre-declared rule on the calibration split (D043/D045). Gemini was abandoned because of its free-tier daily quota (D037).
- **Repetitions:** 3, not 5. **Net task timeout:** 300 s, not 180 s.
- **Configurations:** C1, C2, C2-H and C3. C1-R and C3-LLM were dropped (D033-R).
- **Agent guards:** duplicate tool calls within a turn are dropped, at most 8 calls are kept per turn, and a cooperative time budget applies (D039, D041).
- **C3 index:** lexical BM25 only (D038).
- **Not done:** oracle routing accuracy and the λ sweep (compute). Cost is reported as tokens and GPU time, because a self-hosted model has no official price.
- **Execution:** 4 Kaggle jobs (D045–D047); 540 valid runs.
