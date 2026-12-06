<!--
SOURCE SNAPSHOT (web page, archived for traceability)
Title: Announcing the Agent2Agent Protocol (A2A)
Publisher: Google Developers Blog
Authors: Rao Surapaneni, Miku Jha, Michael Vakoc, Todd Segal
Date: April 9, 2025
URL: https://developers.googleblog.com/en/a2a-a-new-era-of-agent-interoperability/
Retrieved: 2026-11-27 (via Firecrawl, main content). The long "Feedback from our A2A partners" section of marketing quotes is omitted; only the section heading is kept.
NOTE: This is the original 2025 launch announcement. The protocol has since changed (it is now at spec v1.0.0 under the Linux Foundation; see A020). Do not use it for current technical details.
-->

# Announcing the Agent2Agent Protocol (A2A)

APRIL 9, 2025, by Rao Surapaneni (VP and GM, Business Application Platform), Miku Jha (Director, AI/ML Partner Engineering, Google Cloud), Michael Vakoc (Product Manager, Google Cloud), Todd Segal (Principal Engineer, Business Application Platform)

## A new era of Agent Interoperability

AI agents offer a unique opportunity to help people be more productive by autonomously handling many daily recurring or complex tasks. Today, enterprises are increasingly building and deploying autonomous agents to help scale, automate and enhance processes throughout the workplace–from ordering new laptops, to aiding customer service representatives, to assisting in supply chain planning.

To maximize the benefits from agentic AI, it is critical for these agents to be able to collaborate in a dynamic, multi-agent ecosystem across siloed data systems and applications. Enabling agents to interoperate with each other, even if they were built by different vendors or in a different framework, will increase autonomy and multiply productivity gains, while lowering long-term costs.

**Today, we're launching a new, open protocol called Agent2Agent (A2A), with support and contributions from more than 50 technology partners** like Atlassian, Box, Cohere, Intuit, Langchain, MongoDB, PayPal, Salesforce, SAP, ServiceNow, UKG and Workday; and leading service providers including Accenture, BCG, Capgemini, Cognizant, Deloitte, HCLTech, Infosys, KPMG, McKinsey, PwC, TCS, and Wipro. The A2A protocol will allow AI agents to communicate with each other, securely exchange information, and coordinate actions on top of various enterprise platforms or applications. We believe the A2A framework will add significant value for customers, whose AI agents will now be able to work across their entire enterprise application estates.

This collaborative effort signifies a shared vision of a future when AI agents, regardless of their underlying technologies, can seamlessly collaborate to automate complex enterprise workflows and drive unprecedented levels of efficiency and innovation.

A2A is an open protocol that complements Anthropic's Model Context Protocol (MCP), which provides helpful tools and context to agents. Drawing on Google's internal expertise in scaling agentic systems, we designed the A2A protocol to address the challenges we identified in deploying large-scale, multi-agent systems for our customers. A2A empowers developers to build agents capable of connecting with any other agent built using the protocol and offers users the flexibility to combine agents from various providers. Critically, businesses benefit from a standardized method for managing their agents across diverse platforms and cloud environments. We believe this universal interoperability is essential for fully realizing the potential of collaborative AI agents.

## A2A design principles

A2A is an open protocol that provides a standard way for agents to collaborate with each other, regardless of the underlying framework or vendor. While designing the protocol with our partners, we adhered to five key principles:

- **Embrace agentic capabilities**: A2A focuses on enabling agents to collaborate in their natural, unstructured modalities, even when they don't share memory, tools and context. We are enabling true multi-agent scenarios without limiting an agent to a "tool."
- **Build on existing standards:** The protocol is built on top of existing, popular standards including HTTP, SSE, JSON-RPC, which means it's easier to integrate with existing IT stacks businesses already use daily.
- **Secure by default**: A2A is designed to support enterprise-grade authentication and authorization, with parity to OpenAPI's authentication schemes at launch.
- **Support for long-running tasks:** We designed A2A to be flexible and support scenarios where it excels at completing everything from quick tasks to deep research that may take hours and or even days when humans are in the loop. Throughout this process, A2A can provide real-time feedback, notifications, and state updates to its users.
- **Modality agnostic:** The agentic world isn't limited to just text, which is why we've designed A2A to support various modalities, including audio and video streaming.

## How A2A works

*[Figure: flow chart of data between the remote agent and the client agent: secure collaboration, task and state management, user experience negotiation, capability discovery.]*

A2A facilitates communication between a "client" agent and a "remote" agent. A client agent is responsible for formulating and communicating tasks, while the remote agent is responsible for acting on those tasks in an attempt to provide the correct information or take the correct action. This interaction involves several key capabilities:

- **Capability discovery:** Agents can advertise their capabilities using an "Agent Card" in JSON format, allowing the client agent to identify the best agent that can perform a task and leverage A2A to communicate with the remote agent.
- **Task management:** The communication between a client and remote agent is oriented towards task completion, in which agents work to fulfill end-user requests. This "task" object is defined by the protocol and has a lifecycle. It can be completed immediately or, for long-running tasks, each of the agents can communicate to stay in sync with each other on the latest status of completing a task. The output of a task is known as an "artifact."
- **Collaboration:** Agents can send each other messages to communicate context, replies, artifacts, or user instructions.
- **User experience negotiation:** Each message includes "parts," which is a fully formed piece of content, like a generated image. Each part has a specified content type, allowing client and remote agents to negotiate the correct format needed and explicitly include negotiations of the user's UI capabilities–e.g., iframes, video, web forms, and more.

See the full details of how the protocol works in our [draft specification](https://github.com/google/A2A).

## A real-world example: candidate sourcing

Hiring a software engineer can be significantly simplified with A2A collaboration. Within a unified interface like Agentspace, a user (e.g., a hiring manager) can task their agent to find candidates matching a job listing, location, and skill set. The agent then interacts with other specialized agents to source potential candidates. The user receives these suggestions and can then direct their agent to schedule further interviews, streamlining the candidate sourcing process. After the interview process completes, another agent can be engaged to facilitate background checks. This is just one example of how AI agents need to collaborate across systems to source a qualified job candidate.

## The future of agent interoperability

A2A has the potential to unlock a new era of agent interoperability, fostering innovation and creating more powerful and versatile agentic systems. We believe that this protocol will pave the way for a future where agents can seamlessly collaborate to solve complex problems and enhance our lives.

We're committed to building the protocol in collaboration with our partners and the community in the open. We're releasing the protocol as open source and setting up clear pathways for contribution.

Review the full specification draft, try out code samples, and see example scenarios on the A2A website and learn how you can contribute.

We are working with partners to launch a production-ready version of the protocol later this year.

## Feedback from our A2A partners

*[Section omitted in this snapshot: endorsement quotes from about 45 technology and services partners. These are marketing statements with no technical content.]*
