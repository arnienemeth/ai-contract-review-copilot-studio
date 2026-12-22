# Cost and lessons learned

## Real costs (pay-as-you-go, 1 Copilot credit = $0.01)

| Operation | Credits | ≈ EUR |
|---|---|---|
| AI extraction of a 2-page contract (*Extract* node, ~8 credits/page) | 15–17 | 0.15 |
| Workflow actions (Dataverse, SharePoint, Outlook, Code) | < 1 | < 0.01 |
| Autonomous AI review of a HIGH-risk contract (Agent node) | 20–28 | 0.20–0.28 |
| Chat question in Teams / M365 Copilot / test pane | 15–50 | 0.15–0.50 |
| Weekly report, audit hook, email polling | < 1 per run | ~0 |

The whole build cost **about €31**: development, around 60 test runs and one accidental re-processing of 50 contracts. **Test-pane conversations are billed too.**

## Copilot Studio vs Azure

| | Copilot Studio | Azure (Document Intelligence + OpenAI + Functions) |
|---|---|---|
| Time to a working solution | days | weeks |
| Users reach it in | Teams, M365 Copilot, Outlook (built in) | must be built |
| Approvals, schedules, connectors | built in | must be built |
| Bulk processing of thousands of documents | expensive (per page) | **~40× cheaper** |
| Best for | the agent people talk to, M365 integration, governance | heavy document pipelines |

**Recommended architecture for a company:** Copilot Studio as the front end (agent, Teams, approvals, policy, audit) and Azure for bulk extraction, with the two connected through Dataverse or MCP.

## Lessons learned

1. **Resubmitting a run re-runs the AI.** Duplicate checks before extraction pay for themselves.
2. **Deterministic scoring beats asking the model for a risk level.** It is reproducible and explainable.
3. **RAG is not analytics.** Use MCP or real queries for counts, totals and rankings.
4. **Workflows in the new designer:** expressions use Logic Apps syntax. Internal node names (`connector-…`, `agentExtract-…`) appear in expressions, and *Code view* is the fastest way to find the right path.
5. **Dataverse text columns** default to 100 characters. Size them, or truncate with `take()`, before logging tool output.
6. **Inline email images count as attachments.** Filter by `isInline` and file extension before saving.
7. The **“When a new email arrives” trigger** did not register in the trial tenant. An hourly *Get emails* poll was reliable.
8. **Hooks** only list compatible workflows, so keep all outputs of *Respond to the agent* (pass `result` through unchanged).
