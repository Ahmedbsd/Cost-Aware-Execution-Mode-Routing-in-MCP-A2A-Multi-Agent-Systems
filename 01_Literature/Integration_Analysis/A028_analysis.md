# Literature Analysis — [A028] From Glue-Code to Protocols: A Critical Analysis of A2A and MCP Integration for Scalable Agent Systems

> **Labels:** **[SRC]** = stated in the paper (section given) · **[INT]** = our interpretation · **[?]** = missing or unclear

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A028 |
| Authors | Li, Q.; Xie, Y. (Kennesaw State University) |
| Year / Venue | 2025 · arXiv 2505.03864 (6 May 2025), 16 pp. |
| Peer-reviewed | [?] |
| Type | Critical analysis / position paper. **No implementation and no evaluation** |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] To critically evaluate "the practical effects, architectural trade-offs, and specific risks at the intersection of horizontal (A2A) and vertical (MCP) integration" (§1).

## 3. Problem Addressed
[SRC] Integration "is not automatic" and "introduces unique, emergent challenges" (§1).

## 4. Content
- **Benefits taxonomy, each with a critical evaluation (§3):** interoperability, specialization and delegation, parallelism, scalability, fault tolerance, resource efficiency, ecosystem effects.
- **Three architectural patterns (§4):**
  1. **P1, an A2A agent using MCP internally** ("Primary Pattern"). The client sees only the A2A skill description, not the MCP tools underneath.
  2. **P2, MCP tools exposed as A2A skills in the Agent Card.** This creates a **semantic mismatch**, because "A2A's skill format is less detailed than MCP's tool format (inputSchema)".
  3. **P3, A2A used for complex "tools"**, which bypasses MCP's consistency.
- **Orchestration layer:** "Regardless of the pattern, effective integration usually needs an orchestration layer … matching tasks to agents and their MCP abilities … handling errors across protocols" (§4).
- **Risks at the intersection (§6.1):** compounded security (A2A discovery → insecure MCP tools; malicious instructions propagating via A2A into MCP actions); the **semantic interoperability gap** (A2A task → MCP parameters); cross-protocol debugging and observability; orchestration complexity; governance.
- **Future directions (§6.2):** semantic negotiation and ontologies; integrated security; cross-protocol observability; robust multi-agent planning for MCP-using agents; formal verification; trust and reputation; governance.

## 5. Technologies & Protocols
A2A and MCP **as described in 2025** (`tasks/send`, `agent.json`, the `submitted` state, HTTP+SSE, sampling, roots). Several of these have since changed (A019, A020).

## 6. Evaluation
None.

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | Integration patterns P1 (primary), P2 and P3 | [SRC] | §4 |
| F2 | **Delegation "depends heavily on the main agent's ability to accurately match high-level A2A tasks to specific MCP tool abilities"**; vague skill descriptions cause errors | [SRC] | §3.2 |
| F3 | **Resource efficiency through delegation "requires a smart coordinating agent that can accurately judge task difficulty and agent abilities (including both A2A skills and MCP tool access)" — "a tricky planning problem"** | [SRC] | §3.3 |
| F4 | "Sending large amounts of raw data from MCP over A2A can be slow" | [SRC] | §3.2 |
| F5 | Cross-protocol observability tools "don't exist yet" (2025) | [SRC] | §6.1 (3) |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | Argument only: no implementation or measurement | [INT] | — |
| L2 | Protocol details are out of date compared with A019 and A020 | [INT], checked | §2 |
| L3 | A broad scope (economics, workforce) dilutes the technical depth | [INT] | §5 |

## 9. Relevance to Our Project
- **RQs:** RQ2, RQ4.
- [INT] **F3 is a qualitative statement of our routing problem**: judging task difficulty against A2A skills *and* MCP tools. It supports the *relevance* of the problem, not the novelty of a solution. Patterns P1 and P2 give us vocabulary: our C2/C3 follow **P1**.
- **Relevance:** **Medium–High** (conceptual).

## 10. Potential Research Gaps
[SRC] Semantic mapping from A2A tasks to MCP tools; cross-protocol observability; integrated security; multi-agent planning for MCP-using agents (§6.2).

## 11. Relation to Other Sources
Cited by A007 ([35]). Consistent with A008's cross-protocol risk point (F6 there) and with A024's identity-loss finding.

## 12. Key Quotation
> "This requires a smart coordinating agent that can accurately judge task difficulty and agent abilities (including both A2A skills and MCP tool access) to delegate efficiently – a tricky planning problem." (§3.3)
