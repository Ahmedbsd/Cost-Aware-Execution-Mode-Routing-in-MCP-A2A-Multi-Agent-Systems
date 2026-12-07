## Data and Code Availability

All artefacts are publicly available at <https://github.com/Ahmedbsd/Cost-Aware-Execution-Mode-Routing-in-MCP-A2A-Multi-Agent-Systems>. The table gives paths relative to the repository root.

| Artefact | Location |
|----------|----------|
| Implementation (MCP servers, A2A specialists, agent loop, configurations C1/C2/C2-H/C3, tests) | `05_Implementation/` |
| Pinned dependencies | `05_Implementation/requirements.txt`, `requirements.lock.txt` |
| Data generator, frozen data, task generator, tasks | `06_Experiments/dataset/` |
| Raw run records (one JSONL line per run, with full event traces) | `06_Experiments/raw_results/{C1,C2,C2-H,C3}/` |
| C3 calibration runs and fitted estimator | `06_Experiments/raw_results/_calibration/`, `06_Experiments/evaluation/c3_calibration.json` |
| Model-selection runs | `06_Experiments/raw_results/_smoke/C1/*select*`, `06_Experiments/evaluation/kaggle_select/` |
| Per-job logs and installed-package lists | `06_Experiments/evaluation/kaggle_*/` |
| Analysis script, tables, figures | `06_Experiments/analysis/analyze.py`, `analysis/tables/`, `06_Experiments/figures/` |
| Cloud execution scripts (Kaggle job builder) | `05_Implementation/cloud/` |
| Decision log (all design and protocol deviations) | `00_Project_Management/decision_log.md` |

**Reproducing the analysis.** Run the script `06_Experiments/analysis/analyze.py` with the project's Python environment. It reads only the raw records and regenerates every table and figure in Section 7. The bootstrap uses seed 42.

**Re-running the benchmark** needs one GPU with at least 15 GB of memory and Ollama with `qwen2.5:14b`. Set `EXPERIMENT_PROVIDER=ollama`, `EXPERIMENT_MODEL_ID=qwen2.5:14b` and `TASK_TIMEOUT_S=300`, then:

1. run the module `config_3_adaptive_orchestration.calibrate` once;
2. for each repetition *N*, run each configuration module with the options `--split test --reps 1 --label repN`.

The configuration modules are `config_1_mcp_only.c1`, `config_2_static_orchestration.c2`, `config_2_static_orchestration.c2h` and `config_3_adaptive_orchestration.c3`. Because LLM outputs are not bit-for-bit deterministic even at temperature 0, re-runs should reproduce the aggregate results, not every individual run.

## Acknowledgments

This research was carried out at the Faculty of Sciences Semlalia, Cadi Ayyad University (Marrakech, Morocco), under the supervision of Prof. Mohamed Amine CHADI.
