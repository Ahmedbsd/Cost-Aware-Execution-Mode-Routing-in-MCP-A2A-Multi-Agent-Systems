## 2. Background: MCP and A2A

This section summarises only the protocol features that the study relies on. Detailed comparisons are available in the protocol surveys [@A005; @A022] and in a comparative study of the two protocols for inter-agent coordination [@A007]. Agent communication languages have a much longer history, from KQML [@A001; @A002] to the FIPA communicative acts [@A003], but the present work concerns the two protocols now used for LLM agents.

### 2.1 Model Context Protocol (MCP)

MCP connects an AI application, the *host*, to *servers* that expose tools, resources and prompt templates, using JSON-RPC 2.0 messages [@A019]. It was introduced to replace one-off integrations with a single standard, so that a tool written once as a server can be used by any host [@A023; @A017]. A client obtains tool descriptions (name, description, input schema) with `tools/list` and invokes a tool with `tools/call`. Tool execution errors are returned to the model as results flagged with `isError`, so that it can correct itself [@A019].

The revision used in this study (2026-07-28) is **stateless**: there is no initialisation handshake, each request carries its protocol metadata, and capability discovery uses `server/discover`. Only clients send requests. When a server needs client input, it uses the Multi Round-Trip Request pattern [@A019]. The standard transports are stdio and Streamable HTTP [@A019]. The tool-learning literature that MCP standardises (tool selection, calling and response handling) is surveyed in [@A011; @A018]. Its typical agent loop interleaves reasoning steps with tool calls, as in ReAct [@A012].

### 2.2 Agent2Agent protocol (A2A)

A2A lets independent agents discover one another and collaborate as peers, whatever framework built them [@A020]. It was announced in April 2025 [@A021] and reached version 1.0.0 in 2026 [@A020; @A006]. Three concepts matter here:

- **Agent Card.** A JSON self-description served at a well-known URL. It lists the agent's identity, supported interfaces and capabilities, and its *skills* (name, description, tags, examples) [@A020].
- **Task.** A stateful unit of work with a server-generated identifier and a lifecycle. The lifecycle includes interrupted states such as `input-required`, which let a client continue the same task over several turns [@A020].
- **Opacity.** A remote agent does not reveal its internal tools, memory, plans or model [@A020].

A client delegates work with `SendMessage` (or its streaming variant). It receives results as messages or artifacts made of text and data parts, and can follow progress by polling, streaming or push notifications. The operations are defined independently of the transport binding (JSON-RPC 2.0, gRPC or HTTP+JSON) [@A020].

### 2.3 Why the combination raises a routing problem

The two protocols are complementary rather than competing. MCP standardises the *agent–tool* edge, and A2A the *agent–agent* edge [@A005; @A028]. The integration pattern observed in practice, called "A2A agent utilising MCP internally" by Li and Xie [@A028], places an A2A orchestrator in front of specialists that each reach their tools through MCP [@A026; @A027; @A029].

In such a system the same capability (for example, reading sales data) can be reached in two ways. The orchestrator can call the MCP tool directly, or it can ask an A2A specialist that owns the tool. The protocols leave the choice between these paths to the host or client [@A019; @A020]. The paths differ systematically:

- Direct tool calls avoid discovery and delegation overhead, but accumulate every tool schema and result in one context [@A030; @A025].
- Delegation isolates contexts and allows parallelism, but adds protocol stages and an opaque remote cost [@A007; @A030].

This is the decision our router makes.
