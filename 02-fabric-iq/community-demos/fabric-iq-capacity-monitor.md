# Demo 1 — Fabric IQ Capacity Monitor

**Source / author:** [Fabric IQ Capacity Monitor — Liam Howlett](https://github.com/liamhowlett/fabric-iq-capacity-monitor)  
**Status:** external community proof of concept; [MIT-licensed source](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/LICENSE), **not** an official Microsoft monitoring or billing product.

## What you can demonstrate

1. Ask Fabric IQ a question against a Power BI semantic model that has workspace monitoring enabled.
2. Inspect `SemanticModelLogs` and `ApplicationContext.Sources[].Operation` for an observed `fabricaihub_mcp_server` source prefix.
3. Distinguish identified Fabric IQ query statements from statements that do not carry that observed identifier.
4. Correlate query `OperationId` values with deduplicated `FabricCapacityOperationEvents` and view recorded CU-seconds.
5. Discuss gaps: absent source metadata, missing matches, source-workspace coverage, refresh latency, and known limitations.

The identifier reflects one observed query route; it is **not a universal marker** for every AI request. A missing match is unknown, **not zero usage**. The reference report is an imported snapshot and should not be described as a real-time billing meter.

## Preparation

- PowerShell 7.4+, Git and Azure CLI.
- An **existing, running Fabric capacity** and a separate test workspace.
- Required capacity-administrator and workspace-creation permissions; approval to configure monitoring and capacity-operation event feeds.
- Review Microsoft's [workspace monitoring overview](https://learn.microsoft.com/en-us/fabric/fundamentals/workspace-monitoring-overview), the upstream [installation guide](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/docs/installation.rst), and the [limitations](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/docs/limitations.rst).
- Avoid collecting real client data, identities or query text without appropriate permission.

## Run the source demo locally

From `02-fabric-iq/community-demos`:

```powershell
./Get-CommunityDemos.ps1 -Demo capacity
Set-Location ./_upstream/fabric-iq-capacity-monitor
Copy-Item ./config.example.json ./config.local.json
```

Edit **`config.local.json`** with your own **test** tenant, capacity, workspace and monitoring configuration. Then authenticate and review the intended deployment:

```powershell
az login --tenant YOUR_TEST_TENANT_ID
./Deploy.ps1 -Config ./config.local.json -WhatIf
```

Only after reading the plan and approving the resource/cost implications, use the upstream installation guide to deploy. For test activity and validation, see the original [Test.ps1 and testing documentation](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/docs/testing.rst).

### Reuse individual pieces instead

You can inspect and adapt the upstream [KQL monitoring template](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/src/kql/observability.template.kql) without deploying the full report. It organizes query classification, capacity-operation preparation, and request-level correlation.

## Suggested workshop discussion

- Explain the difference between **prompt counts**, **semantic query statement counts**, and **capacity compute**.
- Show why multiple source entries or query statements must not double-count capacity events.
- Discuss case-insensitive prefix matching, scope restrictions and unmatched records.
- Explain why one identified route cannot represent all AI workloads, Microsoft 365 Copilot credits, or Databricks charges.
- Compare the reference's methodology to Microsoft's official [Fabric IQ integrations and licensing documentation](https://learn.microsoft.com/en-us/fabric/iq/connectors/overview).

**Attribution:** All upstream solution code, report assets and demo results belong to the original project and author. This file is a navigation and learning guide; no local installation or successful test is claimed.
