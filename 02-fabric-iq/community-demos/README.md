# Fabric IQ — Community demo collection

Two external, runnable reference demonstrations shared in the Microsoft Fabric IQ resources slide. This section provides a repeatable setup path and learning notes **without presenting another author's code as an original portfolio lab**.

| Demo | What it illustrates | Start here |
| --- | --- | --- |
| [Fabric IQ Capacity Monitor](fabric-iq-capacity-monitor.md) | Use Fabric workspace monitoring query-source metadata and capacity-operation events to investigate observed Fabric IQ semantic-model activity and compute. | [Liam Howlett's source](https://github.com/liamhowlett/fabric-iq-capacity-monitor) · [Guide](fabric-iq-capacity-monitor.md) |
| [One finance question, three Copilot surfaces](fabric-iq-copilot-demo.md) | A synthetic finance question across Microsoft 365 Copilot, Copilot Cowork and GitHub Copilot + Power BI MCP, separating governed numbers from work-graph narrative. | [Liam Howlett's source](https://github.com/liamhowlett/fabric-iq-copilot-demo) · [Guide](fabric-iq-copilot-demo.md) |

## Get both demos locally

From this directory in **PowerShell 7** (with Git installed):

```powershell
./Get-CommunityDemos.ps1
```

Or choose one:

```powershell
./Get-CommunityDemos.ps1 -Demo capacity
./Get-CommunityDemos.ps1 -Demo copilot
```

The script clones repositories into **`_upstream/`**, which is Git-ignored. It **does not deploy to Fabric, run scripts, copy source files into this GitHub repository, or overwrite existing local clones**. Follow the individual setup guides and the upstream documentation after cloning. Use `git -C _upstream/<name> pull --ff-only` to update a clone deliberately after reviewing upstream changes.

## Microsoft resources from the original presentation

- [Microsoft Ignite Fabric IQ overview (presentation short link)](https://aka.ms/FabricIQ-Ignite26) — short URL as shown on the slide; destination may change.
- [Fabric IQ integrations overview](https://learn.microsoft.com/en-us/fabric/iq/connectors/overview) — supported integration choices, permissions, licensing and billing.
- [Microsoft Copilot in Power BI and Microsoft Fabric (preview)](https://learn.microsoft.com/en-us/fabric/iq/connectors/copilot-power-bi-fabric) — integration, tenant settings, and requirements.
- [Transition away from standalone Power BI Copilot](https://learn.microsoft.com/en-us/fabric/iq/connectors/copilot-power-bi-fabric#transition-from-standalone-power-bi-copilot) — Microsoft lists January 15, 2027 for standalone Power BI Copilot/App Copilot retirement. Report-pane Copilot is a separate experience.

The Copilot and Fabric IQ surfaces evolve. Check the current Microsoft documentation and the original authors' prerequisites before presenting or deploying.

## Provenance and safe use

Both projects originate with **[Liam Howlett](https://github.com/liamhowlett)**. The Capacity Monitor repository includes an [MIT license](https://github.com/liamhowlett/fabric-iq-capacity-monitor/blob/main/LICENSE). The Copilot demo did not expose a license at the root when this reference was created, so **its files are not redistributed here**; link to its original repository and observe whatever terms the author supplies.

Any example data and described results are from their upstream demonstrations, **not measured or validated in this repository**. Don't use real client information or sensitive query logs in demo environments. Review tenant licensing, workspace permissions, monitoring costs and product-preview limitations before enabling services.
