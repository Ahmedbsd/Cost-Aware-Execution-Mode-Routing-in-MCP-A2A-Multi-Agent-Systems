## 9. Threats to Validity and Limitations

### 9.1 Internal validity

- **Calibration and hyperparameters.** C3's behaviour depends on 30 calibration runs and on λ = 0.3, which was fixed a priori and not swept. Its poor result may reflect this calibration rather than the routing approach itself (Section 8.1). We report it as found and did not retune the router on test data.
- **Imbalanced calibration labels.** The calibration split contains no positive reorder label, whereas the test split does. This may have biased the success estimates.
- **Execution in separate jobs.** Runs were executed in four Kaggle jobs, and C3's repetitions 2–3 ran in a separate job from the other configurations' repetitions 2–3. All jobs used the same machine type, software snapshot, model and settings, and each run is independent. Latency could still be affected by differences between physical machines.
- **Duplicate job submission.** One job was accidentally submitted twice. Only the results of the planned (first) version were downloaded and analysed; no extra repetitions were used.
- **Guards common to all agents.** The duplicate-call guard and the 8-call cap change agent behaviour. They were introduced before measured runs and applied identically to all configurations, but they may interact differently with each configuration.
- **Tool-surface confound.** C1 exposes all 16 tools to one agent, whereas specialists see 4. Differences between C1 and the other configurations may therefore be due partly to tool count rather than to orchestration. The ablation that would isolate this (C1-R) was not run.

### 9.2 Construct validity

- **Cost.** Monetary execution cost could not be measured for a self-hosted model. Tokens and GPU time are proxies, and latency on a shared local GPU differs from latency on a hosted API.
- **Routing accuracy.** Routing quality is described through chosen modes and outcomes, not measured against an oracle (Section 6.7). Our evidence on H2 is therefore indirect.
- **Strict success criterion.** A ±1 % tolerance with exact keys may count a substantively correct but differently formatted answer as a failure. The format failures of C1 (Table 8) are partly of this kind, and they are reported separately.

### 9.3 External validity

- **One model, one domain, one machine type.** All conclusions are conditional on qwen2.5:14b, the synthetic retail domain and Tesla T4 GPUs. The near-zero complex-task success shows that this model is weak on the hardest tier, so a stronger model could change the ranking of the configurations.
- **Synthetic tasks designed by the authors.** Tasks are generated from templates whose ground truth is computed by code. This makes them reproducible, but they may not represent real workloads.
- **Localhost networking.** All servers ran on the same machine, which understates the network cost of A2A delegation. The same limitation applies to [@A030].
- **Small sample.** With 45 tasks and 3 repetitions, the study can detect only large differences in success. The lack of significant differences should not be read as evidence of equivalence.

### 9.4 Literature coverage

The literature search was targeted rather than systematic. A closer prior work may exist that we did not review, and our positioning (Section 3.3) is limited to the sources examined. Some bibliographic details of preprints could not be fully verified (noted in the reference list).
