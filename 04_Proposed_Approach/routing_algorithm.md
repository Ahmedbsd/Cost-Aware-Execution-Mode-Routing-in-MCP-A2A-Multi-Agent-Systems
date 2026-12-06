# CAEM-Router: Routing Decision Workflow and Algorithm

> Phase 4 deliverables 3 (workflow) and 4 (pseudocode). **Design only; not implemented.**
> Rationale: [design_decisions.md](design_decisions.md) (DDx). Diagram: [diagrams/routing_workflow.md](diagrams/routing_workflow.md)

## 1. Routing decision workflow (deliverable 3)

```
 STEP 0  (once, at start-up)   Build the Capability Index from MCP tools/list + A2A Agent Cards     [DD5]
                               Load the calibration table (cost & success estimates per mode)       [DD7]
 ─────────────────────────────────────────────────────────────────────────────────────────────────────
 STEP 1  Retrieve        → top-k tools and skills for the task; compute coverage and margin         [C-a, C-h]
 STEP 2  Fast-path test  → single capability, covered by orchestrator tools, clear margin?
                            YES → choose M1 directly (no LLM routing call)                          [DD8]
                            NO  → go to STEP 3
 STEP 3  Profile (LLM)   → sub-goals, dependency DAG, flags (multi-turn, clarification)             [DD9, C-b, C-d, C-f]
 STEP 4  Feasibility     → keep only the modes that can work: M1 / M2 / M3                          [DD10]
 STEP 5  Estimate        → for each feasible mode: Ĉ (tokens, latency, calls) and P̂(success)        [DD6, DD7, C-c, C-e]
 STEP 6  Select          → mode* = argmax  P̂ − λ·Ĉ   (tie → the cheaper mode)                       [DD6]
 STEP 7  Execute         → M1: MCP tool loop | M2: one A2A task | M3: DAG fan-out + synthesis       [DD4, DD12]
 STEP 8  Monitor         → failure or over-budget? → escalate once (M1→M2→M3), depth/timeout limits [DD11]
 STEP 9  Log & update    → log the decision + outcome; update the cost/success estimates (EMA)      [DD13, DD7]
```

## 2. Definitions

| Symbol | Meaning |
|--------|---------|
| `M = {M1, M2, M3}` | Direct MCP; single A2A delegation; multi-agent A2A coordination |
| `I` | Capability Index: entries `e` with `type ∈ {tool, skill}`, `owner(e)` (MCP server or A2A agent), embedding, text |
| `O_tools` | Tools the orchestrator can call directly (the same MCP servers, DD2) |
| `k, θ_margin, θ_cov` | Retrieval depth; fast-path margin threshold; coverage threshold |
| `λ` | Success–cost trade-off weight (swept in the experiments) |
| `B` | Per-task budgets: max tokens, max latency, max delegation depth = 1 escalation |
| `Ĉ(m, f)` | Normalized estimated cost of mode `m` given features `f` (see §4) |
| `P̂(m, f)` | Estimated success probability of mode `m` given features `f` (see §4) |

## 3. Pseudocode (deliverable 4)

```text
# ───────────────────────────── initialization (once) ─────────────────────────────
procedure INITIALIZE(mcp_servers, a2a_agent_urls, calibration_table):
    I ← ∅
    for s in mcp_servers:                                  # MCP discovery (A019)
        for t in s.tools_list():                           # deterministic order (DD3)
            I.add(entry(type=tool, text=t.name+t.description, owner=s))
    for url in a2a_agent_urls:                             # A2A discovery (A020 §8)
        card ← fetch(url + "/.well-known/agent-card.json")
        for k in card.skills:
            I.add(entry(type=skill, text=k.name+k.description+k.tags, owner=card.name))
    I.embed_all()                                          # joint index, reused from A032 (DD5)
    EST ← CostSuccessEstimator(calibration_table)          # calibrated, not trained (DD7)
    return I, EST

# ───────────────────────────── per-task routing ─────────────────────────────────
procedure ROUTE_AND_EXECUTE(task, I, EST, λ, B):
    log ← new DecisionRecord(task.id)

    # STEP 1: capability retrieval (C-a, C-h)
    hits     ← I.top_k(task.text, k)                       # BM25 + dense, as in A032
    caps     ← CLUSTER_BY_CAPABILITY(hits)                 # groups of hits that serve the same need
    owners   ← { owner(e) : e ∈ hits }
    margin   ← hits[1].score − hits[2].score
    f        ← features(n_caps = |caps|, n_owners = |owners|, margin,
                        orch_coverage = COVERAGE(caps, O_tools))

    # STEP 2: cascade fast path (DD8): no LLM routing call
    if f.n_caps = 1 and f.orch_coverage ≥ θ_cov and f.margin ≥ θ_margin:
        mode ← M1;  log.path ← "fast"
    else:
        # STEP 3: LLM task profile (DD9): structure, not keywords
        P ← LLM_PROFILE(task.text, caps)                   # returns {subgoals[], dag, needs_multiturn, needs_clarif}
        f ← f ∪ features(n_sub = |P.subgoals|, n_parallel = WIDTH(P.dag),
                         depth = LONGEST_PATH(P.dag), multiturn = P.needs_multiturn)

        # STEP 4: feasibility filter (DD10)
        F ← ∅
        if COVERAGE(P.subgoals, O_tools) = 1:                       F.add(M1)
        if ∃ agent a: COVERS(a, P.subgoals):                        F.add(M2)
        if |ASSIGN_SUBGOALS_TO_AGENTS(P.subgoals)| ≥ 2:              F.add(M3)
        if F = ∅:  F ← {M3_with_orchestrator_fallback}                # degenerate case, logged

        # STEP 5–6: cost-aware scoring (DD6)
        for m in F:
            log.score[m] ← EST.p_success(m, f) − λ · EST.cost(m, f)
        mode ← argmax_{m ∈ F} log.score[m]
        if TIE(log.score, δ):  mode ← argmin_{m ∈ tied} EST.cost(m, f)   # risk-averse tie-break
        log.path ← "full"

    log.features, log.chosen ← f, mode

    # STEP 7–8: execute with monitoring and bounded escalation (DD11)
    result ← EXECUTE(mode, task, P, B)
    if (result.failed or result.over_budget) and log.escalations < 1:
        next ← NEXT_FEASIBLE(mode, order = [M1, M2, M3])
        if next ≠ none:
            log.escalations ← log.escalations + 1
            result ← EXECUTE(next, task, P, B)

    # STEP 9: log and update estimates (DD7, DD13)
    log.outcome ← result.success, result.tokens, result.latency,
                  result.mcp_calls, result.a2a_calls          # counted as defined in D015
    EST.update(log.chosen, f, observed = result)              # exponential moving average
    LOGGER.write(log)
    return result.answer

# ───────────────────────────── execution modes ──────────────────────────────────
procedure EXECUTE(mode, task, P, B):
    case mode of
      M1:  tools ← I.tools_for(task)                          # only the retrieved subset (DD4)
           return REACT_LOOP(llm, task, tools, max_steps = B.steps, timeout = B.time)   # MCP tools/call
      M2:  a ← BEST_COVERING_AGENT(P.subgoals)
           return A2A_SEND(a, task, timeout = B.time)         # SendMessage; handles input-required
      M3:  plan ← TOPOLOGICAL_LEVELS(P.dag)
           partials ← ∅
           for level in plan:                                 # sequential across levels
               parallel for g in level:                       # concurrent within a level (DD12)
                   a ← BEST_COVERING_AGENT({g})
                   partials[g] ← A2A_SEND(a, g + context(partials), timeout = B.time)
           return SYNTHESIZE(llm, task, partials)
```

## 4. Cost and success estimator (calibrated, interpretable)

Each mode gets a **simple parametric form**. The shapes are motivated by the literature; the coefficients come from calibration runs and are updated online.

| Mode | Estimated tokens `tok̂` | Estimated latency `lat̂` | Shape justified by |
|------|------------------------|--------------------------|--------------------|
| M1 | `a₁ + b₁·n_tools_retrieved + c₁·n_sub²` (one context that keeps growing) | `d₁·n_sub` (sequential tool steps) | A030 §5–6 (context accumulation in a single window); A025 Fig. 5 (schema tokens) |
| M2 | `a₂ + b₂·n_sub` (delegation overhead + an isolated specialist context) | `e₂ + d₂·n_sub` (fixed A2A overhead) | A030 §6 (discovery and delegation overhead); A007 Table 1 (more stages) |
| M3 | `a₃·n_agents + b₃·n_sub + s₃` (per-agent overhead + synthesis) | `e₃ + d₃·depth(DAG)` (critical path, parallel width is free) | A030 §5 (distributed contexts); A033 / A027 (parallel dispatch) |

- **Normalized cost:** `Ĉ(m) = tok̂(m)/tok_ref + μ · lat̂(m)/lat_ref`, where `μ` weights latency against tokens (fixed for the experiment).
- **Estimated success:** `P̂(m | f)` is the calibration success rate of mode `m` in the bucket of `(n_caps, n_sub)`, with Laplace smoothing. It is set to 0 if `m ∉ F`.
- **Online update:** after each task, the bucket's success rate and the coefficients are refreshed with an EMA (`α` fixed). This is the "adaptive" part. Calibration tasks are **disjoint** from the test tasks (EL4).

*Why not train a router?* A034 and A036 need labelled training sets. A calibrated parametric model is cheaper and reproducible, and every decision can be explained, which is needed to measure routing accuracy (DD7, DD13).

## 5. Hyperparameters (to fix in the experimental methodology)
`k` (retrieval depth), `θ_margin`, `θ_cov`, `λ` (**swept**: e.g. a small grid to draw a success–cost curve), `μ`, `δ` (tie threshold), `α` (EMA), budgets `B`.
All are set **before** testing, on the calibration set only.

## 6. Worked micro-examples (illustrative, not results)
| Task (illustrative) | Path | Likely decision | Why |
|---------------------|------|-----------------|-----|
| "Get the download count of package X" | fast | M1 | 1 capability, the orchestrator's tool covers it, clear margin |
| "Compare security issues and popularity of X and Y, then recommend one" | full | M3 | 4 sub-goals, 2 parallel branches; M1's cost grows quadratically with n_sub |
| "Analyse the attached dataset and produce a report" (wording looks simple) | full | M2 | The profile reveals 3 dependent sub-goals in one agent's skill set; a keyword rule would route it to M1 (H2) |
