# 05_Implementation — Code for the four configurations

> Experimental conditions: `../06_Experiments/experimental_design.md` (see its "as-run" amendment).
> Design: `../04_Proposed_Approach/`. Results go to `../06_Experiments/raw_results/` (append-only).

## Status
All configurations are built and tested: **27 offline tests pass**. The tests use a deterministic ScriptedLLM and live local MCP/A2A servers. The measured experiment is complete: 540 runs with qwen2.5:14b on Kaggle GPUs.

## Layout
```
05_Implementation/
├── common/                      shared by ALL configurations (identical conditions)
│   ├── config.py                paths, ports, frozen ExperimentSettings (temperature 0, seed 42, ...)
│   ├── domain.py                pure functions over the synthetic dataset (no policy logic)
│   ├── tools/servers.py         the 4 MCP servers (16 tools, neutral descriptions, fixed order)
│   ├── tools/launch.py          runs the servers over Streamable HTTP on localhost (MCP 2026-07-28)
│   ├── toolbox.py               MCP client: tools/list (discovery) + tools/call (counted)
│   ├── a2a_agents.py            4 A2A specialists + A2ADelegator (metric merging across A2A)
│   ├── llm.py                   OllamaLLM (experiments) + ScriptedLLM (tests only)
│   ├── agent.py                 the single ReAct tool loop (used by C1, C3-M1 and every specialist)
│   ├── prompts.py               shared system prompt + answer-format instruction
│   ├── trace.py                 per-run event trace and metric aggregation
│   ├── evaluator.py             programmatic success check against code-computed ground truth
│   └── runner.py                benchmark loop -> one JSONL line per run
├── config_1_mcp_only/c1.py                  C1: MCP-only
├── config_2_static_orchestration/c2.py      C2: static rule table (M2 / fixed sequential M3 pipeline)
├── config_2_static_orchestration/c2h.py     C2-H: keyword complexity heuristic (A030-style)
├── config_3_adaptive_orchestration/         C3: capability_index.py (BM25), estimator.py, c3.py (router), calibrate.py
├── cloud/                       Kaggle GPU job builder (build_kernel.py + kernel_template.py)
├── tests/                       pytest suite
├── requirements.txt / requirements.lock.txt / pytest.ini / .env.example
```

## Setup and tests
```bash
python -m venv .venv                       # Python 3.11
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m pytest -q      # no network, no model needed
```

## Running the benchmark (needs Ollama with `qwen2.5:14b`; settings in `.env`, see `.env.example`)
```bash
# 1. calibrate C3 on the CALIBRATION split only (writes 06_Experiments/evaluation/c3_calibration.json)
.venv/Scripts/python.exe -m config_3_adaptive_orchestration.calibrate
# 2. one repetition of each configuration (repeat with --label rep2, rep3)
.venv/Scripts/python.exe -m config_1_mcp_only.c1                  --split test --reps 1 --label rep1
.venv/Scripts/python.exe -m config_2_static_orchestration.c2      --split test --reps 1 --label rep1
.venv/Scripts/python.exe -m config_2_static_orchestration.c2h     --split test --reps 1 --label rep1
.venv/Scripts/python.exe -m config_3_adaptive_orchestration.c3    --split test --reps 1 --label rep1
```

## On Kaggle (how the reported runs were produced)
```bash
python cloud/build_kernel.py full <out_dir> --models qwen2.5:14b --reps 1 --slug <name> --user <kaggle-user>
kaggle kernels push -p <out_dir>
```
The job installs Ollama and the pinned Python 3.11 environment. It re-runs the tests and then the requested configurations and repetitions. Results are retrieved with `kaggle kernels output`.

## Key implementation choices
| Choice | Why |
|--------|-----|
| MCP over **Streamable HTTP**, not in-process | The SDK's in-process mode skips JSON-RPC, which would hide protocol overhead |
| Domain errors raised as MCP `ToolError` | The actionable message reaches the model (`isError: true`) |
| One ReAct loop for every agent | Identical agent paradigm in all configurations |
| Duplicate tool calls dropped, at most 8 calls per turn, cooperative time budget | Guards against degenerate model output; the same rule applies everywhere (D039, D041) |
| Specialists return their own trace in an A2A data part | Tokens and MCP calls made behind A2A are counted in the run totals |
| **C2**: keyword table → 1 match = M2; ≥ 2 or 0 = M3 sequential pipeline (Policy → Inventory → Sales → Finance) + synthesis | Static baseline |
| **C2-H**: ≥ 2 product ids or cue words → complex (parallel specialists + synthesis), else M1 with all tools | A030-style heuristic; A030's exact keyword list is unpublished, so this is an approximation |
| **C3**: BM25 joint index → fast path (M1) or LLM profile → feasibility → P̂ − λ·Ĉ (λ = 0.3) → DAG execution, one escalation | See `../07_Paper/sections/05_approach.md` |
