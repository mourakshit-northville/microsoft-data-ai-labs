# Fabric IQ

Fabric IQ is the Microsoft Fabric intelligence layer for expressing business entities, relationships, properties, actions, and rules over trusted analytical, real-time, and operational data.

## Mental model

A practical way to think about Fabric IQ is in three connected layers:

1. **Unified data in OneLake** — governed analytical and operational data.
2. **Business intelligence** — Power BI semantic models and metrics that define measures and analytical meaning.
3. **Operational intelligence** — ontologies and business entities that make data understandable in the language of the business.

The important shift is from asking an agent to reason over tables and columns to giving it business concepts such as `Customer`, `Order`, `Asset`, `Shipment`, or `Claim`.

## Lab idea: from data to business entity

1. Start with a Lakehouse, Warehouse, or semantic model.
2. Identify a business entity and its key.
3. Map source fields to entity properties.
4. Define relationships to adjacent entities.
5. Add measures or current-state attributes.
6. Expose the resulting business context to an analytical or agent experience.
7. Test whether the agent can answer business questions without relying on raw schema knowledge.

## Architecture questions

- What is the canonical identity of each business entity?
- Which properties represent current state versus historical facts?
- Which relationships are deterministic and which are inferred?
- Which business actions should be callable by an agent?
- Which rules must remain outside generative reasoning?
- How are permissions inherited from the underlying Fabric estate?

## Upstream Microsoft references

- [Fabric IQ and Real-Time Intelligence assets](https://github.com/microsoft/Fabric-IQ-and-Real-Time-Intelligence-assets)
- [Microsoft Fabric samples](https://github.com/microsoft/fabric-samples)
- [Microsoft Fabric documentation](https://learn.microsoft.com/fabric/)
- [Microsoft IQ documentation](https://learn.microsoft.com/microsoft-iq/)

## Community demos: Fabric IQ monitoring and Copilot integration

Two curated **external, runnable demonstrations** are available in [Community Demos](community-demos/README.md). Their original source repositories remain with their author; this portfolio contains setup guides and a helper script to clone them locally without copying their files into this GitHub repository.

| Demo | Purpose | Guided setup |
| --- | --- | --- |
| [Fabric IQ Capacity Monitor](https://github.com/liamhowlett/fabric-iq-capacity-monitor) by Liam Howlett | Find an observed Fabric IQ query source in Power BI semantic-model logs, correlate query activity with Fabric capacity-operation events and understand coverage limits. This is an MIT-licensed, experimental proof of concept rather than a Microsoft product or a billing meter. | [Demo 1](community-demos/fabric-iq-capacity-monitor.md) |
| [One finance question, three Copilot surfaces](https://github.com/liamhowlett/fabric-iq-copilot-demo) by Liam Howlett | Explore synthetic finance data through Microsoft 365 Copilot, Copilot Cowork and GitHub Copilot / Power BI MCP, separating governed numerical facts from work-graph context. | [Demo 2](community-demos/fabric-iq-copilot-demo.md) |

**Get both demo repositories for local learning:**

```powershell
Set-Location 02-fabric-iq/community-demos
./Get-CommunityDemos.ps1
```

The local `_upstream/` copies are excluded from Git tracking; cloning does not deploy resources or imply tests were run.

### Microsoft Ignite 2026 and product documentation

- [Fabric IQ Ignite blog — slide's Microsoft short link](https://aka.ms/FabricIQ-Ignite26)
- [Fabric IQ integrations overview](https://learn.microsoft.com/en-us/fabric/iq/connectors/overview)
- [Microsoft Copilot in Power BI and Microsoft Fabric (preview)](https://learn.microsoft.com/en-us/fabric/iq/connectors/copilot-power-bi-fabric)
- [Transition from standalone Power BI Copilot](https://learn.microsoft.com/en-us/fabric/iq/connectors/copilot-power-bi-fabric#transition-from-standalone-power-bi-copilot)

**Attribution and scope:** These are community projects credited to Liam Howlett. They are not authored by Mou Rakshit or tested as part of these original labs. Consult upstream source and licensing, Microsoft preview availability, tenant security and operating costs before use.

## Workshop extension

A strong enterprise demo is to combine historical data in OneLake, live state from Real-Time Intelligence, a Power BI semantic model, and an ontology representing the same business entity. This makes it possible to compare how SQL, KQL, BI semantics, and agent reasoning each contribute a different layer of context.
