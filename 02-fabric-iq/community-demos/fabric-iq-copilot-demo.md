# Demo 2 — One finance question, three Copilot surfaces

**Source / author:** [Fabric IQ + Microsoft 365 Copilot demo — Liam Howlett](https://github.com/liamhowlett/fabric-iq-copilot-demo)  
**Demo narrative:** a synthetic finance question such as *"How did Q1 land?"* passed across **Microsoft 365 Copilot (BizChat), Copilot Cowork and GitHub Copilot with Power BI MCP**.

This is a guided pointer to an **external** demonstration, not an assertion that this repository authored or reproduced its model, data, scripts or outcomes.

## Architecture: two kinds of grounding

- **Power BI semantic model / Fabric IQ:** source of governed numerical results and calculations.
- **Work IQ / Microsoft 365 work graph:** organizational context from permitted conversations, documents and meetings; explains the qualitative reasons behind the figures.
- **Three user surfaces:** a leader asks a question in Microsoft 365 Copilot; an analyst explores it in Cowork; an engineer uses GitHub Copilot and Power BI MCP to add a governed, repeatable metric.

The upstream project illustrates how a missing metric can be formalized into the semantic model instead of leaving conflicting manual definitions in circulation. The upstream data is synthetic; no client deployment is implied.

## Prerequisites and caveats

The full demonstration needs more than a Power BI report:

- Microsoft 365 Copilot licensed/provisioned with appropriate **Work IQ** access and permissioned M365 source content.
- Access to **Copilot Cowork** where supported.
- GitHub Copilot and the **remote and local Power BI MCP servers**, plus Power BI Desktop and a workspace.
- Test accounts / seeded Microsoft 365 meetings, chats and documents if you want the complete work-graph story.
- Permission to use the content and a tenant configured with the relevant previews.

The **embedded Microsoft Copilot in Power BI and Fabric** preview has different eligibility from this **full cross-surface demonstration**. Do not infer that a basic Copilot user has Cowork, work-graph grounding or GitHub Copilot. Check Microsoft's [integration overview](https://learn.microsoft.com/en-us/fabric/iq/connectors/overview) and [Power BI/Fabric Copilot preview documentation](https://learn.microsoft.com/en-us/fabric/iq/connectors/copilot-power-bi-fabric).

## Try the upstream demo

From `02-fabric-iq/community-demos`:

```powershell
./Get-CommunityDemos.ps1 -Demo copilot
Set-Location ./_upstream/fabric-iq-copilot-demo
```

1. Follow the upstream [README and prerequisites](https://github.com/liamhowlett/fabric-iq-copilot-demo/blob/main/README.md).
2. In Power BI Desktop, open the **Finance State of the Nation** `.pbit` template from the upstream `model/` folder.
3. Set `csvFilePath` to the local upstream `data/` folder, refresh, and validate the **FY2026 Q1** filter and results described in the source README.
4. Publish the semantic model and report to a permitted workspace; retain the model ID for the MCP portion.
5. To stage the *complete* storyline, use the upstream `seed-content/` guide and synthetic artifacts in your approved test tenant, then allow indexing before demoing.
6. Follow the upstream [DEMO-SCRIPT.md](https://github.com/liamhowlett/fabric-iq-copilot-demo/blob/main/DEMO-SCRIPT.md) for the three scenes. The source describes an approximately 20-minute run of the full narrative.
7. Validate numerical answers independently against the semantic model before discussing why the work-graph context matters.

You can also run a smaller, less demanding lab: publish the **synthetic model/report**, upload the **three synthetic documents**, and demonstrate the permitted Power BI and Microsoft 365 Copilot paths without staging every conversation.

## Discussion prompts for a workshop

- How do you ensure the **same governed metric** is used when the question moves between conversational surfaces?
- Which parts are numeric **facts** from the semantic model versus narrative **context** from M365?
- How should an engineer validate a new measure before making it generally available?
- What permissions, licensing, indexes and product-preview limitations could prevent a demo?
- What changes when standalone Power BI Copilot is retired in favor of Microsoft's integrated Copilot experience? [Microsoft's current transition schedule](https://learn.microsoft.com/en-us/fabric/iq/connectors/copilot-power-bi-fabric#transition-from-standalone-power-bi-copilot).

## Ownership and licensing note

The original repository showed no root LICENSE file when this guide was written. **Do not vendor or redistribute its source assets here without confirming rights with the author.** Clone from the original owner for local evaluation and follow upstream instructions. Demo data, scripts, prepared documents, report screenshots and outcomes are attributed to Liam Howlett and collaborators credited in that project.
