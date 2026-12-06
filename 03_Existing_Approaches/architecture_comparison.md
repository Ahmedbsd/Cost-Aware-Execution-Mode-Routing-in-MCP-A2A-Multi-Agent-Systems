# Architecture Comparison: Existing MCP + A2A Approaches

> Phase 2 deliverable 2. Every cell is sourced as **[ID §]**; **[INT]** = our reading; **[?]** = not reported.

| Dimension | **AgentMaster** [A026] | **EREBOTS 4.0** [A027] | **MCP × A2A** [A029] | **Hybrid benchmark** [A030] | *MCP-as-coordination* [A007, Ph.1] |
|-----------|-----------------------|------------------------|----------------------|-----------------------------|-----------------------------------|
| **Type** | Framework + pilot case study | Open-source framework (software paper) | Methodology + case study | Controlled benchmark | Experience report |
| **Domain** | Multimodal IR over FHWA data [§3–4] | Conversational assistants (profile, unit conversion) [§2] | Stock information [§IV.B] | Open-source project health [§3] | Domain-model generation [§3.1] |
| **Integration pattern (A028 terms)** | P1 [§2.2] | P1 [§2.1] | P1 [§III.D] | A2A arm uses the P1 topology **without MCP**; MCP arm is single-agent [§3, §6] | MCP *replaces* A2A between agents (no A2A in the MCP build) [§4.1] |
| **Topology** | Hierarchical: orchestrator → domain agents (+ sub-agents) and general agents [§2.2] | **Star**: only the orchestrator is an A2A client [§2.1] | Orchestrator → agents via a registry [§IV.B] | Coordinator → 4 specialists (parallel) [§3] | Collaboration agent → 3 agents [Alg. 1] |
| **A2A implementation** | Self-implemented (no SDK) [§1] | Official a2a-sdk 1.1.2, A2A v1.0, TCK-verified [§2.3] | Custom `A2AMessage` class + registry [§IV.B.1] | FastAPI, JSON-RPC, `agent.json` (pre-v1.0) [§3] | A2A SDK [§4.2] |
| **MCP implementation** | Self-implemented [§1] | Official mcp 1.29.1 [§2.3] | MCP modules with JSON tool descriptions [§IV.B.2] | MCP over stdio, 4 servers [§3] | MCP SDK [§4.1] |
| **How tasks are delegated** | Decompose into sub-questions → assign by capability [§2.2.1, Table 1] | LLM picks 0/1/*k* agents from Agent Card skills; concurrent A2A calls; synthesis or concatenation [§2.1] | Orchestrator calls agents **in sequence** [§IV.B.3] | Coordinator plans delegation, dispatches in parallel, synthesizes [§3] | Fixed loop: solution → syntactic → semantic supervisor, with retries [Alg. 1] |
| **How tools are accessed** | Agents → MCP clients → MCP servers [§3.2] | Specialist runs MCP discovery + a bounded tool loop [§2.1] | Agents → MCP tool modules [§IV.B.2] | MCP arm: the agent calls MCP tools; A2A arm: specialists call APIs directly [§3, §6] | Solution agent uses internal tools (ReAct) [§3.1] |
| **Orchestration mechanism** | **Complexity assessment**: simple → direct MCP client; complex → multi-agent [§3.1]; method [?] | **LLM routing prompt** over skills + recent turns, bounded by a max count [§2.1] | **Static** LangGraph workflow [§IV.B.3] | **Keyword heuristic** at zero LLM cost: simple → MCP, complex → A2A [§3] | **Fixed** workflow, "computing collaborations on the fly is outside the scope" [p.7] |
| **Can choose "direct tool" vs "delegate"?** | **Yes** (simple → MCP client) [§3.1] | Partly: "empty selection → direct response" by the orchestrator LLM, not a direct MCP tool call [§2.1; INT] | No [INT] | **Yes** (MCP vs A2A) [§3] | No [INT] |
| **Can choose the number of agents?** | Yes (decomposition) [Table 1] | **Yes** (0/1/*k*) [§2.1] | No (fixed sequence) [INT] | No (all 4 specialists in parallel?) [?] | No |
| **State / multi-turn** | State Management Layer (vector DB + cache) [§2.4] | A2A `input-required` + persisted task store; resume checks ownership [§2.1–2.2] | Context manager module [§III.D] | [?] not described | A2A task and context IDs kept for the whole workflow [§4.2] |
| **Security** | "lacks established security safeguards" [§6] | Keycloak OIDC, service tokens, pinned `user_id` [§2.2] | OAuth 2.0 layer (described) [§III.A] | Not addressed | Assessed from the spec (R7) |
| **LLM** | GPT-4o mini [§4] | Any OpenAI-compatible model [Table 1] | LangChain LLM [§IV.B] | Claude Sonnet 4 [§3] | qwen2.5-coder:32b [§4] |
| **Evaluation** | G-Eval 87.1 %, BERTScore F1 96.3 % (23 q.) [Table 2] | 567 stubbed tests; A2A TCK 97 req. [§2.3] | None | **450 runs**, latency, tokens, cost, LoC, bootstrap CI, Mann–Whitney, Cliff's δ [§3–5] | LoC, primitives, stages, R1–R7 [§5] |
| **Efficiency measured?** | No | No | No | **Yes** | Structural only |
| **Routing quality measured?** | No (misclassification noted) [§6] | No ("not yet measured") [§4] | n/a | No (router accuracy not reported) [INT] | n/a |
| **Code available** | Demo link [p.1] | Yes, MIT [Table 1] | Excerpts only | Yes, MIT [§Data] | Yes, OSF [ref 9] |

## Reading the table [INT]
- **Integration is always P1.** The differences lie in the **orchestration mechanism**, which ranges from static (A029, A007) to heuristic (A030), unspecified model-based (A026) and LLM skill-routing (A027).
- **Only A030 measures efficiency, and nobody measures routing quality.** These two empty rows are the most important result of this table for our project.
- **Choosing "direct MCP tool vs A2A delegation" exists in A026 and A030.** Choosing "how many agents" exists in A026 and A027. No approach **measures all three options** (direct tool / one agent / several agents) under one adaptive policy. A030 comes closest; it compares direct MCP against multi-agent A2A.
