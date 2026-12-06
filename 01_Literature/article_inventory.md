# Article Inventory (live)

See [templates/article_inventory_template.md](templates/article_inventory_template.md) for the column guide and rules.

- **A001–A010:** agent-to-agent communication list, in the researcher's order.
- **A011–A018:** agent-to-tools communication list, in the researcher's order.
- **A019–A027:** sources added on 2026-11-27 at the researcher's request ("add other important articles").

Bibliographic fields come from the source itself (title page, arXiv header, page metadata). Anything not confirmed there is marked **[?]**.
Last update: 2026-11-27.

## ★ Phase 1 core corpus: 5 A2A + 5 MCP (decision D014, researcher's request)
| Side | ID | Source | Why selected | Analysis |
|------|----|--------|--------------|----------|
| A2A | **A020** (+ A006 docs as companion) | A2A Specification v1.0.0 | Authoritative mechanics | [A020](A2A_Analysis/A020_analysis.md) |
| A2A | **A007** | Predoaia et al. 2026, MCP vs A2A comparative study | The only empirical MCP-vs-A2A implementation comparison | [A007](A2A_Analysis/A007_analysis.md) |
| A2A | **A005** | Ehtesham et al. 2025, protocol survey | Structured comparison of MCP, ACP, A2A, ANP | [A005](A2A_Analysis/A005_analysis.md) |
| A2A | **A024** | Lotfi et al. 2026, A2ABREAK (ACSAC '26) | Peer-reviewed analysis of A2A v1.0.0 limitations | [A024](A2A_Analysis/A024_analysis.md) |
| A2A | **A008** | Anbiaee et al. 2026, threat modelling (JISA) | Peer-reviewed cross-protocol limitations + measured experiment | [A008](A2A_Analysis/A008_analysis.md) |
| MCP | **A019** | MCP Specification 2026-07-28 | Authoritative mechanics | [A019](MCP_Analysis/A019_analysis.md) |
| MCP | **A017** | Hou et al. 2025, MCP landscape and security | Architecture, lifecycle, threat taxonomy | [A017](MCP_Analysis/A017_analysis.md) |
| MCP | **A025** | Zheng et al. 2026, GatewayBench | Measured cost of the tool surface at scale | [A025](MCP_Analysis/A025_analysis.md) |
| MCP | **A011** | Qu et al. 2024, tool-learning survey (Front. Comput. Sci.) | Conceptual foundation of agent-to-tool interaction | [A011](MCP_Analysis/A011_analysis.md) |
| MCP | **A018** | Xu et al. 2026, single-tool to multi-tool orchestration | Bridge from tool use to orchestration and routing | [A018](MCP_Analysis/A018_analysis.md) |

## ★ Phase 2 corpus: MCP + A2A integrations (5 sources)
| ID | Source | Venue | File | Analysis |
|----|--------|-------|------|----------|
| **A026** | Liao et al. 2025, AgentMaster | EMNLP 2025 Demos, pp. 52–72 | `articles/A026_AgentMaster_A2A_MCP.pdf` | [A026](Integration_Analysis/A026_analysis.md) |
| **A027** | Pacioni et al. 2026, EREBOTS 4.0 | arXiv 2610.36221 | `articles/A027_EREBOTS4_A2A_MCP.pdf` | [A027](Integration_Analysis/A027_analysis.md) |
| **A028** | Li & Xie 2025, From Glue-Code to Protocols | arXiv 2505.03864 | `articles/A028_Li_Xie_Glue_Code_to_Protocols.pdf` | [A028](Integration_Analysis/A028_analysis.md) |
| **A029** | Jeong 2025, MCP × A2A Framework | arXiv 2506.01804 | `articles/A029_Jeong_MCP_x_A2A_Framework.pdf` | [A029](Integration_Analysis/A029_analysis.md) |
| **A030** | Dobrovolskyi 2026, Empirical Comparison of Agent Communication Protocols | arXiv 2603.22823 (journal template; acceptance [?]) | `articles/A030_Dobrovolskyi_Empirical_Comparison_Protocols.pdf` | [A030](Integration_Analysis/A030_analysis.md) |

## ★ Phase 3 corpus: orchestration and routing strategies (5 sources)
| ID | Source | Venue | Analysis |
|----|--------|-------|----------|
| **A031** | Adimulam et al. 2026, Orchestration of MAS | arXiv 2601.13671 | [A031](Orchestration_Analysis/A031_analysis.md) |
| **A032** | Lumer et al. 2025, Tool-to-Agent Retrieval | arXiv 2511.01854 | [A032](Orchestration_Analysis/A032_analysis.md) |
| **A033** | Song et al. 2025, Gradientsys | arXiv 2507.06520 | [A033](Orchestration_Analysis/A033_analysis.md) |
| **A034** | Wang et al. 2026, OI-MAS Confidence-Aware Routing | arXiv 2601.04861 | [A034](Orchestration_Analysis/A034_analysis.md) |
| **A035** | Fei et al. 2025, MCP-Zero | arXiv 2506.01056 | [A035](Orchestration_Analysis/A035_analysis.md) |

## ★ Phase 4 novelty check (D021, done 2026-11-30)
| ID | Source | Venue | Analysis |
|----|--------|-------|----------|
| **A036** | Yue et al. 2025, MasRouter | arXiv 2502.11133 | [A036/A037](Orchestration_Analysis/A036_A037_novelty_check.md) |
| **A037** | Zhang et al. 2025/26, AgentOrchestra (TEA) | arXiv 2506.12508 | [A036/A037](Orchestration_Analysis/A036_A037_novelty_check.md) |

**Identified but not used:**
- Tupe & Thube 2025, IEEE SOSE (paywalled).
- Jeong, JIIS 31(3) (not retrieved).

**Leads for Phase 3:**
- Adimulam et al. 2026 (arXiv 2601.13671), orchestration survey.
- Leads already noted in A018: 2511.01854, 2507.06520, 2601.04861, 2506.01056.

**All other registered sources are now in *Reserve*.** They are not used in Phase 1 but stay available: A001–A004 and A009–A010 (history, ACP, governance, ANP), A012–A016 (ReAct, Toolformer, Gorilla, ToolLLM, Li), A021–A023 (launch posts, Yang survey). A026 and A027 are for Phase 2.

## A. Agent-to-Agent Communication (researcher's list)
| ID | Title | Authors | Year | Venue / Type | Peer-rev. | Topic | File | Analysis | Phase | Status |
|----|-------|---------|------|--------------|-----------|-------|------|----------|-------|--------|
| A001 | KQML as an Agent Communication Language | Finin, T.; Fritzson, R.; McKay, D.; McEntire, R. | 1994 | Proc. 3rd Int. Conf. on Information and Knowledge Management (CIKM'94), ACM Press (as stated in the PDF) | Yes | Historical ACL | `articles/A001_KQML_as_ACL.pdf` | — | 1 | To read |
| A002 | Evaluation of KQML as an Agent Communication Language | Mayfield, J.; Labrou, Y.; Finin, T. | 1996 | Intelligent Agents II (ATAL'95 workshop), LNAI, Springer (as stated in the PDF) | Yes | Historical ACL | `articles/A002_Evaluation_of_KQML.pdf` | — | 1 | To read |
| A003 | FIPA Communicative Act Library Specification | FIPA TC Communication | 2002 | FIPA standard SC00037J, status "Standard" dated 2002/12/03 | Standards body | Historical ACL | `articles/A003_FIPA_Communicative_Act_Library.pdf` (copy from the Internet Archive, since fipa.org blocks automated downloads) | — | 1 | To read |
| A005 | A Survey of Agent Interoperability Protocols: MCP, ACP, A2A, and ANP | Ehtesham, A. et al. (full list to extract from the PDF) | 2025 | arXiv 2505.02279v2 | [?] | MCP, ACP, A2A, ANP | `articles/A005_Survey_Agent_Interoperability_Protocols.pdf` | — | 1 | To read |
| A006 | Overview – A2A Protocol | A2A Project (Linux Foundation) | 2026 (v1.0.0 docs) | Official documentation: `index`, *What is A2A?*, *Key Concepts*, *Life of a Task*, *A2A and MCP*, *Agent Discovery*, *Streaming & Async*, *Enterprise-Ready* | No (official docs) | A2A | `articles/A006_A2A_Overview_Docs/` (8 pages + SOURCE.txt) | — | 1 | To read |
| A007 | A Comparative Study of MCP and A2A for Inter-Agent Coordination in LLM-Based Systems | Predoaia, I.; Vu, T. M.; Barmpis, K.; Kolovos, D.; García-Domínguez, A. | 2026 | arXiv 2607.23884v1 (cs.MA) | [?] | MCP vs A2A | `articles/A007_Comparative_Study_MCP_A2A.pdf` | — | 1 | To read |
| A008 | Security Threat Modeling for Emerging AI-Agent Protocols: A Comparative Analysis of MCP, A2A, Agora, and ANP | Anbiaee, Z.; Rabbani, M.; Mirani, M.; Piya, G.; Opushnyev, I.; Ghorbani, A.; Dadkhah, S. | 2026 | J. of Information Security and Applications, art. 104645 (per the arXiv journal-ref); arXiv 2602.11327v2 | Yes (journal) | MCP, A2A, Agora, ANP security | `articles/A008_Security_Threat_Modeling_Agent_Protocols.pdf` | — | 1 | To read |

## B. Agent-to-Tools Communication (researcher's list)
| ID | Title | Authors | Year | Venue / Type | Peer-rev. | Topic | File | Analysis | Phase | Status |
|----|-------|---------|------|--------------|-----------|-------|------|----------|-------|--------|
| A011 | Tool Learning with Large Language Models: A Survey | Qu, C.; Dai, S.; Wei, X.; Cai, H.; Wang, S.; Yin, D.; Xu, J.; Wen, J.-R. | 2024 | Frontiers of Computer Science (review article, per the PDF header); arXiv 2405.17935v3 | Yes [to confirm] | Tool learning | `articles/A011_Tool_Learning_LLM_Survey.pdf` | — | 1 | To read |
| A012 | ReAct: Synergizing Reasoning and Acting in Language Models | Yao, S.; Zhao, J.; Yu, D.; Du, N.; Shafran, I.; Narasimhan, K.; Cao, Y. | 2023 | ICLR 2023; arXiv 2210.03629v3 | Yes | Reasoning + acting | `articles/A012_ReAct.pdf` | — | 1 | To read |
| A017 | Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions | Hou, X.; Zhao, Y.; Wang, S.; Wang, H. | 2025 | arXiv 2503.23278v3 (cs.CR) | Unknown | MCP | `articles/A017_MCP_Landscape_Security.pdf` | [A017](MCP_Analysis/A017_analysis.md) | 1 | **Analysed** |
| A018 | The Evolution of Tool Use in LLM Agents: From Single-Tool Call to Multi-Tool Orchestration | Xu, H.; Li, C.; Ma, X.; Ou, X.; Zhang, Z.; et al. (16 authors) | 2026 | arXiv 2603.22862v2 (cs.SE) | [?] | Tool use → orchestration | `articles/A018_Evolution_Tool_Use_LLM_Agents.pdf` | — | 1 (+3) | To read |

## C. Added sources (2026-11-27)
| ID | Title | Authors | Year | Venue / Type | Peer-rev. | Topic | File | Why added | Phase | Status |
|----|-------|---------|------|--------------|-----------|-------|------|-----------|-------|--------|
| A019 | Model Context Protocol Specification, revision 2026-07-28 | MCP project (modelcontextprotocol) | 2026 | Official specification (GitHub `docs/specification/2026-07-28/`, pinned commit in SOURCE.txt) | No (normative spec) | MCP | `articles/A019_MCP_Specification_2026-07-28/` | **Primary reference** for the MCP architecture and message flow; settles A017's gaps (L3, L5) | 1, 5 | To read |
| A020 | Agent2Agent (A2A) Protocol Specification, v1.0.0 | A2A Project (Linux Foundation) | 2026 | Official specification (GitHub tag v1.0.0, pinned commit in SOURCE.txt) | No (normative spec) | A2A | `articles/A020_A2A_Specification_v1.0.0/specification.md` | **Primary reference** for the A2A architecture and message flow | 1, 5 | To read |
| A021 | Announcing the Agent2Agent Protocol (A2A) | Surapaneni, R.; Jha, M.; Vakoc, M.; Segal, T. | 2025 | Google Developers Blog (9 Apr 2025) | No | A2A (origin) | `articles/A021_Google_Announcing_A2A_Blog.md` | Original A2A launch: design goals and motivation | 1 | To read |
| A022 | A Survey of AI Agent Protocols | Yang, Y.; Chai, H.; Song, Y.; Qi, S.; Wen, M.; Li, N.; Liao, J.; Hu, H.; Lin, J.; Chang, G.; Liu, W.; Wen, Y.; Yu, Y.; Zhang, W. | 2025 | arXiv 2504.16736v3 | [?] | Protocol taxonomy | `articles/A022_Survey_AI_Agent_Protocols.pdf` | Widely cited taxonomy of agent protocols; cross-checks A005 | 1 | To read |
| A023 | Introducing the Model Context Protocol | Anthropic | 2024 | Anthropic news (25 Nov 2024) | No | MCP (origin) | `articles/A023_Anthropic_Introducing_MCP_Blog.md` | Original MCP launch: motivation | 1 | To read |
| A024 | A2ABREAK: Systematic Security Analysis of the A2A Protocol | Lotfi, A.; Rahman, M. M.; Karim, I.; Bertino, E. | 2026 | Accepted at ACSAC '26 (per the PDF); arXiv 2609.10871v3 | Yes (accepted) | A2A security | `articles/A024_A2ABREAK_Security_Analysis_A2A.pdf` | A2A limitations from a formal model of the spec (37 states, 11 vulnerabilities) | 1 | To read |
| A025 | GatewayBench: Unified Capability and Security Evaluation Platform for MCP Gateways | Zheng, Y.; Chen, Z.; Li, H.; Li, B. | 2026 | arXiv 2610.23449v1 ("Preprint") | [?] | MCP tool surface | `articles/A025_GatewayBench_MCP_Gateways.pdf` | Measures how a growing tool count hurts agents (relevant to A017 gap G2 and to our tool setup) | 1 (secondary), 3–5 | To read |
| A026 | AgentMaster: A Multi-Agent Conversational Framework Using A2A and MCP Protocols for Multimodal Information Retrieval and Analysis | Liao, C. C.; Liao, D.; Gadiraju, S. S.; [? full list to verify] | 2025 | EMNLP 2025 System Demonstrations (file `2025.emnlp-demos.5`) | Yes | A2A + MCP integration | `articles/A026_AgentMaster_A2A_MCP.pdf` | Combines A2A and MCP and mentions "dynamic routing", so it matters for the **novelty check** | **2** | To read later |
| A027 | EREBOTS 4.0: A framework for conversational assistants with A2A agents and MCP tools | Pacioni, E.; Calvaresi, D.; Coman, A. C.; Jaggi, I.; Crocetti, V.; Manzo, G.; Schumacher, M. | 2026 | arXiv 2610.36221v1 (cs.MA) | [?] | A2A + MCP integration | `articles/A027_EREBOTS4_A2A_MCP.pdf` | Its orchestrator "selects one or more specialist agents per turn" over A2A, close to Config 2/3, so it matters for the **novelty check** | **2** | To read later |

## Not registered as sources
The researcher's own study notes and one-page summaries in `../STUDY/` are secondary material and are not cited (D007, proposed).
