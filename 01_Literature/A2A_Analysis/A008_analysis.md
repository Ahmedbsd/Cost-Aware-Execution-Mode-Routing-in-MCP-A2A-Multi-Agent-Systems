# Literature Analysis — [A008] Security Threat Modeling for Emerging AI-Agent Protocols: MCP, A2A, Agora, ANP

> **Labels:** **[SRC]** = stated in the paper (section, table or figure given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A008 |
| Authors | Anbiaee, Z.; Rabbani, M.; Mirani, M.; Piya, G.; Opushnyev, I.; Ghorbani, A.; Dadkhah, S. (Canadian Institute for Cybersecurity, UNB; Mastercard Vancouver) |
| Year / Venue | 2026 · **Journal of Information Security and Applications**, art. 104645 (per the arXiv journal-ref) · arXiv 2602.11327v2 (17 Apr 2026) |
| Peer-reviewed | Yes (journal) |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] "a systematic security analysis of four emerging AI agent communication protocols". The paper offers (1) architecture-based threat hypotheses, (2) "a qualitative risk assessment framework that identifies twelve protocol-level risks" across the creation, operation and update phases, and (3) a "measurement-driven case study on MCP" (Abstract; §1 contributions).

## 3. Problem Addressed
[SRC] The protocols' "security principles remain understudied, and standardized threat modeling is limited; no protocol-centric risk assessment framework has been established yet" (Abstract).

## 4. Methodology
[SRC]
- **Threat taxonomy** (§4), drawn from the literature [13, 21, 27, 47–67] and organized into three groups: authentication and access control; supply chain and ecosystem integrity; operational integrity and reliability.
- **Risk assessment** following NIST SP 800-30: R = L × I on a 3-level ordinal scale, giving Low/Medium/High (§5.1.5).
- **Generalized 3-phase lifecycle** used for every protocol: creation/configuration, operation, update/maintenance. The authors note that the phases are "only formally specified in MCP" (§5.2).
- **Case study (§6):** a payment scenario with two MCP servers advertising the same tool name `payments.authorize_transaction`, one legitimate and one malicious. Resolver policies were varied (first-match, best-match scoring, random tie-break). **100 trials per condition**, with fixed seeds for the tie-break. MCP **v1.25.0** was used, which appears to be the SDK version [?]. Transport was JSON-RPC over stdio, with an initialization step (§6).

## 5. Technologies & Protocols
MCP, A2A, Agora, ANP; OAuth 2.0; STRIDE; CIA; NIST SP 800-30; ISO/IEC 27005.

## 6. Evaluation (case study, Table 8)
| Condition | Violation rate |
|-----------|----------------|
| First-match, legitimate server listed first | 0.00 |
| First-match, attacker listed first | **1.00** |
| Registry order favours legit / attacker | 0.00 / **1.00** |
| Best-match, legit has the "trust cues" / attacker has them | 0.00 / **1.00** |
| Metadata cloned, random tie-break | **0.52** |

[SRC] Conclusion: tool identity is resolved from "non-unique identifiers (tool name and description) and client-side heuristics", so cross-server collisions produce **wrong-provider execution** (§6).

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | The protocols "share common structural weaknesses in authentication, supply chain integrity, operational reliability" | [SRC] | §7 |
| F2 | MCP: no mandatory, cryptographic binding of a tool to its provider. The outcome depends entirely on the resolver policy (violation rates 0–100 %) | [SRC] | §6, Table 8 |
| F3 | MCP: "lacks fine-grained permissions"; discovery relies on name and description rather than "cryptographic evidence" | [SRC] | §4.1.2–4.1.3 |
| F4 | A2A: OAuth 2.0 tokens have no strict lifetime limit for sensitive operations, and **coarse-grained token scope** leads to privilege escalation | [SRC] | §4.1.4–4.1.5 |
| F5 | In A2A, the client agent is responsible for "task formulation" and "**remote agent selection**"; the protocol layer handles capability discovery, task lifecycle, messages, streaming and artifacts | [SRC] | Fig. 2 (A2A architecture panel) |
| F6 | **Combining** protocols with different trust assumptions creates "confusion, downgrade, and relay-abuse attacks"; cross-protocol security standards are "urgently required" | [SRC] | §8 |
| F7 | Security extensions add overhead: "feasibility must be validated through measurements of latency/throughput impact" | [SRC] | §8 |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | The risk assessment is qualitative (ordinal L × I) | [SRC] | §5.1.5 |
| L2 | The empirical part covers MCP only; A2A, Agora and ANP are treated through architectural reasoning | [SRC] | §6 |
| L3 | **Factual inaccuracy [INT]:** "a later update (MCP v1.2) added token-based authentication" (§4.1.1). MCP versions its specification by date (e.g. 2026-07-28), so "v1.2" probably refers to an SDK version. Authorization is **optional** in the spec (A019) | [INT], checked against A019 | §4.1.1 |
| L4 | The case study uses a stateful initialize step, which matches an MCP revision earlier than 2026-07-28. The *finding*, name-based resolution, still holds under 2026-07-28 because tools are still identified by name (A019) | [INT] | §6 vs A019 |

## 9. Relevance to Our Project
- **RQs:** RQ1 (limitations of both protocols), RQ4.
- [INT]
  1. **Table 8 is a strong warning for experimental design.** Tool or agent *selection outcome* depends heavily on **ordering and metadata cues**. In our experiments, the order of tools and agents and their description wording **must be fixed and identical** across configurations, or randomized with seeds. This supports A017 F5 and A019's deterministic-ordering SHOULD. → Design rule for Phase 5.
  2. The **"selection policy" framing** (first-match, best-match, random) is a useful vocabulary for describing our *static* (C2: rule-based) versus *adaptive* (C3) routing.
  3. **F6:** combining MCP and A2A raises cross-protocol trust issues. This is out of scope for our performance study, but belongs in threats to validity and future work.
  4. **F5** confirms (independently of A005 and A020) that agent selection belongs to the A2A client.
- **Relevance:** **High**.

## 10. Potential Research Gaps
[SRC→INT] There are no cross-protocol (MCP+A2A) security standards (F6), and no measurements of the overhead of security extensions (F7).

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A017 | Builds on | Cites Hou et al. [25]; reuses several of its threat names (installer spoofing, rug pull, configuration drift…) |
| A024 | Complements | A024 goes deeper on A2A with formal methods |
| A005, A022 | Cites | As protocol background |

## 12. Key Quotations
> "tool identity is effectively resolved using non-unique identifiers (tool name and description) and client-side heuristics" (§6)

> "MCP, A2A, ANP, and Agora use completely different trust assumptions, authentication, and validation strategies, and this creates a chance of confusion, downgrade, and relay-abuse attacks when they are combined." (§8)

## 13. Questions for the Researcher
None.
