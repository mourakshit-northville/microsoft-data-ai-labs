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

## Community reference: Fabric IQ capacity monitoring

- **[Fabric IQ Capacity Monitor](https://github.com/liamhowlett/fabric-iq-capacity-monitor)** — experimental, community-maintained reference implementation by **Liam Howlett** ([MIT-licensed source](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/LICENSE)); not an official Microsoft tool or a production billing solution.
- **What it demonstrates:** identifying Fabric IQ-originated semantic-model queries in Fabric workspace monitoring's `SemanticModelLogs` by inspecting `ApplicationContext.Sources[].Operation` for the observed `fabricaihub_mcp_server` prefix, then correlating query operations with `FabricCapacityOperationEvents` to estimate *recorded* capacity consumption (CU-seconds). The repository also includes KQL, deployment scripts, a semantic model, and a Power BI reporting example.
- **Best place to start:** [discovery queries and methodology](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/README.rst), [reusable KQL template](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/src/kql/observability.template.kql), and [installation prerequisites](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/docs/installation.rst).
- **Interpretation and safety:** observed query-source metadata is not a universal identifier for all AI usage; matched compute is a lower bound for configured/monitored workspaces. Missing telemetry does not mean zero consumption. Evaluate tenant permissions, monitoring costs, identity/query-log sensitivity and the project's stated limitations before deploying into a test workspace.

This is an **external learning reference**, not code authored or maintained in this portfolio. Use the original repository for the latest version, issues, and author attribution.

## Workshop extension

A strong enterprise demo is to combine historical data in OneLake, live state from Real-Time Intelligence, a Power BI semantic model, and an ontology representing the same business entity. This makes it possible to compare how SQL, KQL, BI semantics, and agent reasoning each contribute a different layer of context.
