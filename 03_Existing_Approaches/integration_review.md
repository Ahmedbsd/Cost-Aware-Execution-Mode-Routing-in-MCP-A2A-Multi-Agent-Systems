# Integration Literature Review: Existing MCP + A2A Approaches

> Phase 2 deliverable 1. Labels: **[SRC: ID, loc.]** = sourced · **[INT]** = our interpretation.
> Companion files: [architecture_comparison.md](architecture_comparison.md) · [limitations.md](limitations.md) · [research_gaps.md](research_gaps.md)
> Analysis sheets: `01_Literature/Integration_Analysis/A026–A030_analysis.md`

## 1. Review method (transparent, not systematic)
- **Search (2026-11-27):** web and arXiv search for "MCP A2A integration / multi-agent framework / orchestrator"; snowballing from the references of A007 (Phase 1); and the PDFs the researcher had already collected (A026, A027).
- **Inclusion:** the work (a) uses *both* MCP and A2A in one architecture, or analyses their combination, and (b) is available in full text.
- **Excluded or not accessible:** Tupe & Thube 2025 (IEEE SOSE, demo; paywalled, abstract only); Jeong's JIIS 31(3) paper (not retrieved). Surveys that only mention the combination (e.g. Adimulam et al. 2026, arXiv 2601.13671) are kept for Phase 3 (orchestration).
- **Corpus kept lean, per the researcher's preference:** 5 sources, plus A007 from Phase 1 as context.
- **Limitation of this review [INT]:** this is a targeted, not exhaustive, search. Other integrations may exist (e.g. industry frameworks such as Google ADK, which Jeong mentions). Results should be read as "*in the sources we examined*".

| ID | Approach | Type | Venue | Evaluation |
|----|----------|------|-------|-----------|
| A026 | AgentMaster (Liao et al. 2025) | Framework + case study | EMNLP 2025 Demos | Semantic quality (G-Eval, BERTScore), 23 questions |
| A027 | EREBOTS 4.0 (Pacioni et al. 2026) | Open-source framework | arXiv | Conformance (A2A TCK), 567 stubbed tests |
| A029 | MCP × A2A framework (Jeong 2025) | Methodology + case study | arXiv | None |
| A030 | MCP vs A2A vs Hybrid benchmark (Dobrovolskyi 2026) | Controlled benchmark | arXiv (journal template, [?]) | 450 runs: latency, tokens, cost, statistics |
| A028 | Glue-code to protocols (Li & Xie 2025) | Critical analysis | arXiv | None |
| *A007* | *MCP vs A2A for coordination (Predoaia et al. 2026), from Phase 1* | *Experience report* | *arXiv* | *LoC, primitives, requirements* |

## 2. Common reference model
All the implemented approaches follow the layering defined by the A2A spec itself: "An A2A Client agent might request an A2A Server agent to perform a complex task. The Server agent, in turn, might use MCP …" [SRC: A020 App. B]. Li & Xie call this **Pattern P1, "A2A Agent Utilizing MCP Internally (Primary Pattern)"** and add two alternatives: **P2**, MCP tools exposed as A2A skills, and **P3**, A2A used for complex "tools" [SRC: A028 §4].

[INT] Every implemented approach we examined (A026, A027, A029) uses **P1**: an orchestrator talks A2A to specialists, and each specialist talks MCP to its tools. A030's A2A arm uses the P1 topology **without MCP inside the specialists** [SRC: A030 §6].

## 3. The approaches, one by one

### 3.1 AgentMaster [A026]
- **Architecture:** a hierarchical "Multi-Agent Center" with an orchestrator agent, domain agents (SQL, IR, image) and general agents, plus a State Management Layer (vector DB + cache) [SRC: A026 §2].
- **How MCP and A2A interact:** "All agents communicate through the A2A protocol … each agent is integrated with the MCP protocol"; each retrieval agent "exposes an MCP server endpoint" [SRC: §2.2, §3.3]. Both protocols are **self-implemented**, not built on the SDKs [SRC: §1].
- **Delegation:** the orchestrator decomposes complex queries into sub-questions and assigns them by capability (2–8 sub-questions per query, Table 1) [SRC: §2.2.1, §4.2].
- **Tool access:** via MCP clients to MCP servers that wrap retrieval logic [SRC: §3.2].
- **Orchestration mechanism:** a **complexity assessment** sends **simple queries directly to an MCP client** and **complex queries to multi-agent coordination** [SRC: §3.1]. How it works is not described [?].
- **Advantages:** modular, multimodal, deployed on AWS; high semantic scores [SRC: §4].
- **Limitations:** misclassification of complexity, small evaluation, no efficiency metrics or baseline, no security safeguards [SRC: §6; INT].

### 3.2 EREBOTS 4.0 [A027]
- **Architecture:** a conversation service, an orchestrator, specialists and MCP servers; agents are listed by URL in `agents.yaml`; **star topology** (only the orchestrator is an A2A client) [SRC: A027 §2.1].
- **How MCP and A2A interact:** an A2A layer for orchestrator → specialist; each `BaseSpecialist` does MCP discovery and a bounded tool loop. "Its A2A skills say what it can be asked for, and its MCP tool schemas say what it can execute" [SRC: §2.1]. It uses the **official SDKs** (a2a-sdk 1.1.2 / A2A v1.0; mcp 1.29.1) [SRC: §2.3].
- **Delegation:** **LLM routing prompt** over Agent Card skills plus recent turns. It selects 0 agents (direct answer), 1 (relayed stream) or *k* (concurrent fan-out with synthesis), bounded by a maximum [SRC: §2.1].
- **Tool access:** MCP, inside specialists only [SRC: §2.1].
- **Orchestration mechanism:** LLM-based, per turn and adaptive in *how many* agents it uses. `input-required` resumes bypass routing [SRC: §2.1].
- **Advantages:** spec conformance (97 TCK requirements, 0 failures); identity, consent storage, traces; partial-failure tolerance [SRC: §2.2–2.3].
- **Limitations:** "routing and the decision to ask the user depend on the model, and their success rates are not yet measured"; no specialist-to-specialist calls; consent not enforced [SRC: §4].

### 3.3 MCP × A2A Framework [A029]
- **Architecture:** five layers (UI, agent management, core protocol, tool integration, security) [SRC: A029 §III.A].
- **How MCP and A2A interact:** each agent has an A2A communication module and an MCP tool module [SRC: §III.D].
- **Delegation:** an orchestrator "calls appropriate agents in sequence" [SRC: §IV.B.3].
- **Tool access:** MCP modules (stock data, scraper, financial data, analysis engine) [SRC: §IV.B.2].
- **Orchestration mechanism:** a **predefined LangGraph state workflow**, i.e. static [SRC: §IV.B.3; INT].
- **Advantages:** a clear layered reference architecture; enterprise use cases [SRC: §III, §IV.A].
- **Limitations:** no evaluation; custom A2A message class; one domain; unverified secondary statistics [SRC: §V.B; INT].

### 3.4 MCP vs A2A vs Hybrid benchmark [A030]
- **Architecture:** three equivalent builds of one application: **MCP-only** (a single agent with 4 MCP servers), **A2A** (a coordinator with 4 FastAPI specialists), and **Hybrid** [SRC: A030 §3].
- **How MCP and A2A interact:** only in the Hybrid, *as alternative routes*. The A2A specialists "use direct API calls internally" rather than MCP [SRC: §6].
- **Delegation:** the A2A coordinator "discovers agents, plans a delegation, dispatches them in parallel, and synthesizes" [SRC: §3].
- **Tool access:** MCP over stdio (Architecture A); direct APIs (Architecture B).
- **Orchestration mechanism:** a **keyword-based complexity heuristic** ("zero LLM cost") routes simple queries to MCP and complex ones to A2A [SRC: §3].
- **Advantages:** the only controlled, statistically analysed runtime comparison among the sources reviewed. A **crossover** appears: MCP is faster on simple queries (8.9 s vs 19.8 s) and A2A is cheaper on complex ones (3.1× fewer tokens, −39 % cost); the Hybrid "tracks the winner" [SRC: §5].
- **Limitations:** one model, one domain, localhost; the router is a heuristic and its accuracy is not reported; 100 % success means quality differences cannot be observed [SRC: §6; INT].

### 3.5 Critical analysis of the integration [A028]
- Not an implementation. It contributes the **P1/P2/P3 patterns** and a list of intersection risks: compounded security, the **semantic gap** between A2A tasks and MCP parameters, cross-protocol debugging, orchestration complexity, governance [SRC: A028 §4, §6.1].
- Key claim for us: efficient delegation "requires a smart coordinating agent that can accurately judge task difficulty and agent abilities (including both A2A skills and MCP tool access)… a tricky planning problem" [SRC: §3.3].

## 4. Cross-cutting synthesis

### 4.1 Orchestration families observed
| Family | Approaches | Decision basis |
|--------|-----------|----------------|
| **Static workflow** | A029 (LangGraph graph); A007 (fixed Algorithm 1, from Phase 1) | Predefined by the developer |
| **Heuristic complexity routing** | A030 Hybrid (keywords) | Rules on the query text |
| **Model-based complexity routing** | A026 (assessment module, mechanism unspecified) | [?] |
| **LLM skill-based routing (0/1/*k* agents)** | A027 | LLM prompt over Agent Card skills |

### 4.2 Established findings (with evidence)
1. **P1 layering is the de facto integration pattern** [SRC: A020 App. B; A028 §4; A026; A027; A029].
2. **Routing between direct tool execution and multi-agent delegation already exists in prior work.** It is complexity-based in A026 and A030, and the choice of agent count is LLM-based in A027 [SRC: A026 §3.1; A030 §3; A027 §2.1]. → **The *idea* of our Configuration 3 is not new.**
3. **A complexity-dependent cost crossover between MCP and A2A has been measured once** (single model, single domain) [SRC: A030 §5]. It agrees with the token growth in single contexts seen in A025 (Phase 1).
4. **A2A-based builds need about 2× more code** than MCP-only builds [SRC: A007 Table 1 (+51 %); A030 §5 (2.2×)].
5. **Routing quality is a recognised weak point**: AgentMaster misclassifies [SRC: A026 §6]; EREBOTS has not measured routing success [SRC: A027 §4]; A030 does not report router accuracy [INT].

### 4.3 Contradictions and tensions
- **What does "MCP-only" cost?** A007 found MCP simpler for coordination, while A030 found it *more expensive in tokens* on complex tasks. These do not contradict each other: A007 measured implementation complexity, A030 runtime cost [INT].
- **Where should the decision sit?** A026 and A030 decide *before* delegation (classify, then route). A027 lets the orchestrator's LLM choose agents each turn. **None compares these strategies with each other** [INT].
- **Feature claims vs evidence:** A026's Table 3 rates MCP-only coordination as "Static / Low failure tolerance" without measurement. A030's measured data show MCP-only is *better* on simple tasks [SRC: A026 Table 3; A030 §5]. The qualitative ratings should not be generalised [INT].

## 5. Implications for our project [INT]
- Our planned C1/C2/C3 comparison **overlaps strongly with A030**, and C3's routing idea overlaps with A026 and A030. A contribution must be built on the **documented gaps** (see [research_gaps.md](research_gaps.md)), not on the idea of routing itself.
- **The final decision on repositioning belongs to Phase 3/4**, after the orchestration review (and after the Tool-to-Agent Retrieval / Gradientsys leads from A018 have been checked).
