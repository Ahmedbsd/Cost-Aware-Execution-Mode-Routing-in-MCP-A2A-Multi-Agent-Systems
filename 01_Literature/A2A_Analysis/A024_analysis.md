# Literature Analysis — [A024] A2ABREAK: Systematic Security Analysis of the A2A Protocol

> **Labels:** **[SRC]** = stated in the paper (section given) · **[INT]** = our interpretation · **[?]** = missing or unclear
> References are by section and table, because page markers were not recoverable from the text extraction.

## 1. Identification
| Field | Value |
|-------|-------|
| ID | A024 |
| Authors | Lotfi, A.; Rahman, M. M.; Karim, I.; Bertino, E. (Purdue University; UT Dallas) |
| Year / Venue | 2026 · **Accepted at the 42nd IEEE ACSAC '26** (per the PDF header) · arXiv 2609.10871v3 (cs.CR), 14 pp. |
| Peer-reviewed | Yes (accepted) |
| Spec analysed | **A2A v1.0.0**, the same version as our A020 (§3.1) |
| Date analysed | 2026-11-27 |

## 2. Research Objective
[SRC] "the first rigorous systematic security analysis of the A2A protocol": determine whether the normative rules of A2A "are sufficient to guarantee key security properties, or whether gaps permit attacks even under full compliance" (Abstract; §3.1).

## 3. Problem Addressed
[SRC] "the protocol's security has received no systematic analysis" (Abstract). The authors also observe that the spec "expresses critical security controls at the SHOULD or MAY level" and "leaves key mechanisms … entirely optional" (§1).

## 4. Methodology
[SRC] (§4)
- **Stage A, formalization:** a dual-pass, LLM-assisted extraction of the spec into **929 verified statements** (structural vs behavioural, with RFC 2119 strength kept).
- **Stage B, FSM construction:** six stage-specific FSMs, merged into a **unified FSM of 37 states and 76 transitions** (Abstract).
- **Stage C, analysis:** structural checks on the FSM, adversarial verification, then manual review by three authors.
- **Six interaction stages:** Discovery → Authentication → Initiation → Task Execution → Interruption → Termination (§2.1; Fig. 4).
- **Threat model:** a spec-compliant adversary who may act as client, server or intermediary. Under "full compliance", all MUST/SHOULD rules and all MAY safeguards (e.g. card signing) are enabled (§3.2).
- **LLMs used:** Claude Sonnet 4.6 and Claude Opus 4.6 (high reasoning). The cost per run was **$40.97** (§5 RQ5).
- **Formal confirmation** of three findings with Alloy and TLA+/TLC (§6).

## 5. Technologies & Protocols
A2A v1.0.0; FSMs; Alloy; TLA+; PSMBench (14 protocols) for validating FSM extraction; STRIDE classification.

## 6. Evaluation
| Aspect | Result | Ref |
|--------|--------|-----|
| Vulnerabilities | 17 candidates → 16 accepted by automated verification → **11 validated** by manual review | §5 RQ2 |
| Quality vs expert review | Precision 73.3 %, F1 84.6 % | Abstract |
| Zero-shot baseline (Claude Opus 4.6, spec only) | 9 candidates, **all rejected** | §5 RQ1 |
| FSM extraction on PSMBench | State F1 0.746 (with LLM judge); highest transition recall among the systems compared | §5 RQ2 |

## 7. Main Findings
| # | Finding | Type | Ref |
|---|---------|------|-----|
| F1 | **11 protocol-level vulnerabilities** in A2A v1.0.0, exploitable *under full compliance* | [SRC] | Table 2 |
| F2 | The list: (1) Unattested Skill Claims; (2) JWS Key Trust Model Gap; (3) Cross-Client Context Injection; (4) SSE Post-Revocation Leakage; (5) Artifact Chunk Integrity Gap; (6) Concurrent Access TOCTOU; (7) Unverified Webhook URL; (8) Auth Scope Amplification; (9) Multi-Hop Identity Loss; (10) **Circular Delegation Deadlock**; (11) **No Timeout from Interrupted States** | [SRC] | Table 2 |
| F3 | **Skill claims are self-asserted strings** (id, name, description, tags) with no attestation, yet "Client agents use these unverified claims to select downstream agents for task delegation" | [SRC] | §6 (3) |
| F4 | **No identity propagation across hops**: payloads "do not carry user or client identity"; there is no delegation-context token | [SRC] | §6 (2) |
| F5 | `contextId` can be abused for cross-client context injection | [SRC] | §6 (1) |
| F6 | Trust models differ: "MCP servers are subordinate tool providers under full host control; A2A remote agents are opaque, autonomous peers whose internal state is hidden by design" | [SRC] | §2.3 |
| F7 | An LLM without a formal model "produces plausible but incorrect findings" | [SRC] | §3.4; §5 RQ1 |
| F8 | Responsible disclosure was made to the A2A TSC, and work on spec fixes is ongoing | [SRC] | §1 |

## 8. Limitations
| # | Limitation | Source type | Ref |
|---|------------|-------------|-----|
| L1 | Protocol-level only: no analysis of implementations or the transport layer, and not exhaustive | [SRC] | §3.1 |
| L2 | The pipeline depends on LLMs; four candidates were false positives | [SRC] | §5 RQ2 |
| L3 | Some findings may be fixed in later spec versions (disclosure is ongoing) | [INT] | §1 |

## 9. Relevance to Our Project
- **RQs:** RQ1 (A2A limitations), RQ4.
- **Configurations:** C2, C3.
- [INT]
  1. **F3 directly affects routing design.** Any router that picks an agent from Agent Card skill descriptions is relying on *unverified* text. This is the A2A counterpart of MCP's text-based tool selection (A017 F5; A019 F3). In our controlled lab, all agents are trusted, so this is a **threat to external validity** to mention in the paper, not a variable in the experiment.
  2. **F2 (10) and (11)**, circular delegation and no timeout from interrupted states, are **robustness risks** for multi-agent coordination in C2 and C3. Our implementation should impose **delegation-depth limits and timeouts** and log them. These are engineering safeguards, recorded as a Phase 4 design decision.
  3. **F6** gives a clear statement of the trust-model difference, useful for the comparison table.
  4. **F4** (no multi-hop identity) means multi-agent coordination chains lose provenance. This is relevant if C3 coordinates several agents.
- **Relevance:** **High** (A2A limitations; design safeguards).

## 10. Potential Research Gaps
[INT] Security studies (A017, A024, A008) treat MCP and A2A **separately or side by side**. Combined MCP-behind-A2A chains, where an A2A agent calls MCP tools on behalf of a remote client, are not analysed here. That is outside our scope, but worth noting.

## 11. Relation to Other Sources
| Source | Relation | Details |
|--------|----------|---------|
| A020 | Analyses it | The same version, v1.0.0 |
| A008 | Complements | A008 does cross-protocol threat modelling; A024 goes deep on A2A only |
| A017 | Analogous | The MCP threat taxonomy. A024 cites Hou et al. as [33] |
| A005 | Cited | [9] |

## 12. Key Quotations
> "MCP servers are subordinate tool providers under full host control; A2A remote agents are opaque, autonomous peers whose internal state is hidden by design." (§2.3)

> "Client agents use these unverified claims to select downstream agents for task delegation." (§6)

## 13. Questions for the Researcher
None.
