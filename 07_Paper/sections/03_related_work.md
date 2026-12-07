## 3. Related Work

The literature reviewed here was gathered with a targeted search rather than a systematic one: arXiv and web searches, snowballing from reference lists, and a novelty check of works cited by the closest papers. Statements in this section report what the cited authors state or measured. Our own interpretations are marked as such.

### 3.1 Systems that integrate MCP and A2A

**AgentMaster** builds a hierarchical multi-agent framework in which agents talk A2A to each other and each agent is integrated with MCP. Both protocols are self-implemented rather than built on the official SDKs [@A026]. A complexity assessment sends simple queries directly to an MCP client and complex ones to multi-agent coordination. The authors report misclassification of query complexity as a limitation but do not quantify it. Their evaluation measures semantic answer quality on 23 questions and reports no efficiency metrics [@A026].

**EREBOTS 4.0** uses the official SDKs in a star topology: only the orchestrator is an A2A client, and each specialist runs a bounded MCP tool loop [@A027]. An LLM routing prompt over Agent Card skills chooses, per turn, to answer directly or to call one specialist or *k* specialists in parallel. The authors state that "routing and the decision to ask the user depend on the model, and their success rates are not yet measured" [@A027].

**Jeong's MCP × A2A framework** gives a five-layer reference architecture. Its case study uses a predefined workflow in which the orchestrator calls agents in sequence, and it contains no quantitative evaluation [@A029]. **Li and Xie** analyse the integration critically. They name three patterns (A2A agents using MCP internally; MCP tools exposed as A2A skills; A2A used for complex "tools") and observe that efficient delegation "requires a smart coordinating agent that can accurately judge task difficulty and agent abilities" [@A028]. **Predoaia et al.** compare MCP and A2A for inter-agent coordination. A2A required more coordination stages (six vs two) and about half as much code again [@A007].

The study closest to ours is **Dobrovolskyi's benchmark** [@A030]. It builds the same application three times (MCP-only, A2A multi-agent and a hybrid) and runs 450 measured runs. A crossover appeared: MCP was faster on simple queries, multi-agent A2A was cheaper on complex ones, and the hybrid, routed by a zero-cost keyword heuristic, "tracks the winner" [@A030]. The author lists its limitations: one model, one domain, localhost networking, and A2A specialists that call APIs directly rather than through MCP. In addition, every configuration reached 100 % success, so differences in answer quality could not be observed. The router's accuracy is not reported [@A030]. Our study extends this design in four ways: a full A2A + MCP stack, a different model and domain, tasks on which modes can differ in success, and an adaptive cost-aware router added to the comparison.

### 3.2 Routing and orchestration in multi-agent systems

The orchestration literature describes a *control plane* that decides "who performs which task, in what sequence, under what rules" [@A031]. We group the routing mechanisms relevant here as follows.

- **Static workflows and rules** are cheap and reproducible, but cannot adapt to tasks they were not designed for [@A007; @A029; @A030; @A034].
- **LLM-based run-time routing** decides per task or per step. Examples are EREBOTS' skill-based prompt [@A027] and Gradientsys, a ReAct-style scheduler that dispatches tools in parallel using cost metadata and reports 24.1 % vs 15.0 % accuracy against a baseline at lower cost [@A033].
- **Learned cost-aware routers** optimise quality minus cost. OI-MAS trains a confidence-aware policy over agent roles and model scales and reports up to +12.88 % accuracy and −79.78 % cost [@A034]. MasRouter learns to choose a collaboration mode (e.g. chain, tree, debate), agent roles and an LLM per agent, maximising utility − λ·cost. It reports +1.8 to 8.2 % on MBPP and up to 52.07 % less overhead on HumanEval [@A036].
- **Capability-based selection** matches tasks to published descriptions. Tool-to-Agent Retrieval embeds tools and their parent agents in one space, reaching Recall@5 = 0.83 on LiveMCPBench against 0.70 for MCP-Zero [@A032]. MCP-Zero lets the agent actively request the tools it lacks and reports a 98 % token reduction on APIBank [@A035]. Such descriptions are self-asserted and can be manipulated: wrong-provider execution ranged from 0 to 100 % depending on resolver order and metadata cues [@A008], and persuasive descriptions bias tool choice [@A017; @A024].
- **Hierarchical orchestration** scales to large tool pools. Hierarchical MCP gateways kept tokens per turn between 9.1k and 12.6k where flat gateways grew from 8.3k to 233.3k. They added latency on small problems, however, and needed a capable model [@A025]. AgentOrchestra proposes a hierarchical planner over a new Tool-Environment-Agent protocol. Its authors note that multi-agent coordination "can introduce latency and switching overhead" and name "more adaptive routing and selective invocation policies" as future work [@A037].

### 3.3 Positioning

*[Our interpretation.]* Every ingredient of our router exists in prior work:

- routing between direct MCP execution and multi-agent delegation [@A026; @A030];
- LLM choice of how many agents to involve [@A027];
- joint tool–agent retrieval [@A032];
- utility − λ·cost selection of a collaboration mode [@A036; @A034].

What we did not find in the sources reviewed is the *combination evaluated end-to-end*: a cost-aware policy that chooses between direct MCP execution, single A2A delegation and multi-agent A2A coordination, compared with static and heuristic routers in a standards-based A2A + MCP stack, on tasks where the modes can differ in success. MasRouter and OI-MAS route among LLM agents whose models and internals they control. In our setting, A2A specialists are opaque by design [@A020], so the router can neither choose nor observe how they work internally. We therefore present CAEM-Router as an *adaptation* of established cost-aware routing to a protocol-heterogeneous decision space, together with its evaluation, not as a new routing paradigm. The search was targeted rather than systematic (Section 9), so this positioning holds only for the sources we reviewed.
