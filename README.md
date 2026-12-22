# AI Contract Review with Microsoft Copilot Studio

**An end-to-end contract review system built 100 % in Microsoft 365 and Copilot Studio.** It has no custom servers and no Azure resources. One Python function runs inside Copilot Studio.

Vendor contracts arrive by email or SharePoint. AI extracts the key terms, and a deterministic risk index scores each contract from 0 to 100. High-risk contracts get an AI review and a human approval in Teams. Employees can then ask about any contract, or the whole portfolio, in **Teams or Microsoft 365 Copilot**. The agent checks contracts against the company policy and drafts counter-proposals as a Word document. Every tool call the agent makes is written to an audit log.

![Process infographic](docs/process-infographic.png)

---

## What it does

| # | Step | How | Microsoft tools |
|---|------|-----|-----------------|
| 1 | **Intake** | Contract sent to the contracts mailbox (hourly polling) or uploaded | Outlook, SharePoint |
| 2 | **De-duplication** | Already scored files are skipped, so no AI cost is paid twice | Dataverse, Copilot Studio workflow |
| 3 | **AI extraction** | 21 structured fields from PDF or Word, in English, Slovak or German, including scanned PDFs | Copilot Studio *Extract* node |
| 4 | **Risk index** | 7 areas, 0–100 points, explainable and reproducible | Copilot Studio *Code* node (Python 3.12) |
| 5 | **Record & alert** | Result stored per contract; HIGH risk sends an email | Dataverse, Outlook |
| 6 | **AI review** | Autonomous agent writes a summary, top 3 risks and negotiation points | Copilot Studio agent in a workflow |
| 7 | **Human approval** | Legal approves or rejects in Teams; decision and comment are logged | *Human review* node, Teams, Dataverse |
| 8 | **Ask, check, negotiate** | Scorecard, policy compliance, portfolio analytics, counter-proposals, Word amendment document | Teams, M365 Copilot, MCP, connected agent, Word |
| 9 | **Renewal watch** | Weekly report of *cancel-by* deadlines, with missed deadlines flagged | Scheduled workflow, Outlook |
| ⚙ | **Governance** | Hook logs every agent tool call; read-only MCP; human in the loop | Hooks, Dataverse |

## Copilot Studio features used

- **Agent** with instructions, knowledge (SharePoint folder, Dataverse table, policy document) and a model choice
- **Skill**: `contract-scorecard`, a fixed answer format for one contract
- **Workflows** (new designer): SharePoint, Outlook, schedule and agent triggers; *Extract*, *Code*, *Agent*, *Human review*, *Condition* and *Loop* nodes; Dataverse, SharePoint, Outlook and Word connectors
- **Multi-agent**: *Contract Analyzer* hands negotiation questions over to the connected agent *Negotiation Advisor*
- **MCP**: Microsoft Dataverse MCP Server for exact SQL-style portfolio analytics, restricted to read-only tools
- **Tools from workflows**: `Create Redline Proposal` fills a Word template and saves it to SharePoint
- **Hooks**: a *Post tool use* hook writes every tool call to an `Agent Audit Log` table
- **Channels**: Microsoft Teams and Microsoft 365 Copilot
- **Monitoring**: activity history, credits per run

## Results

Tested on 56 synthetic vendor contracts (50 in English, plus Slovak, German and one scanned PDF):

| Metric | Result |
|---|---|
| Contract value, currency, start/end date, duration | **100 %** correct (39 / 39 checked against expected values) |
| Risk level vs. expert label | **92 %** agreement after threshold calibration (82 % with the first thresholds) |
| Portfolio question “How many contracts are HIGH risk?” | Exact result via MCP; totals grouped by currency |
| Languages | Answers in the user's language (EN / SK / DE tested) |

## Screenshots

| Agent in Teams – portfolio analytics via MCP | Same agent in Microsoft 365 Copilot |
|---|---|
| ![](screenshots/01-teams-portfolio-mcp.png) | ![](screenshots/02-m365-copilot.png) |
| **Contract scorecard (skill)** | **Company policy check** |
| ![](screenshots/03-scorecard.png) | ![](screenshots/04-policy-check.png) |
| **Human approval in Teams** | **Weekly renewal report** |
| ![](screenshots/07b-human-review-card.png) | ![](screenshots/08-weekly-report.png) |

More in [screenshots/](screenshots/).

## Repository structure

```
├── README.md
├── docs/
│   ├── process-infographic.png / .svg   end-to-end process and tools
│   ├── architecture.md                  components, data model, workflows
│   ├── risk-index.md                    scoring rules and calibration
│   ├── governance.md                    human approval, audit hook, least privilege
│   └── cost-and-lessons.md              real costs, Copilot Studio vs Azure, lessons learned
├── agents/
│   ├── contract-analyzer.md             instructions, tools, knowledge
│   ├── negotiation-advisor.md           connected agent
│   └── skills/contract-scorecard.md
├── workflows/README.md                  all 8 workflows with key expressions
├── src/risk_index.py                    the Python code used in the Code node
├── tests/test_risk_index.py             unit tests (pytest)
├── policy/Contract_Policy.docx          company rulebook POL-01 … POL-08 (agent knowledge)
├── templates/Redline_Proposal_Template.docx
├── sample-data/                         56 synthetic contracts + expected values (CSV)
├── screenshots/
└── solution/                            exported Power Platform solution (ZIP)
```

## Run the tests

```bash
pip install pytest
python -m pytest tests/
```

## Cost in one sentence

Processing a 2-page contract costs about **€0.15** in Copilot Studio credits, an AI review of a high-risk contract about **€0.20–0.30**, and a chat question **€0.15–0.50**. Bulk processing of thousands of documents is **much cheaper in Azure**. Details are in [docs/cost-and-lessons.md](docs/cost-and-lessons.md).

## Next steps

- Rebuild the bulk-processing pipeline in **Azure** (Document Intelligence + Azure OpenAI + Functions) and compare cost and accuracy
- Expose the risk index as an **MCP server** for other agents
- **Computer use**: verify vendors in public registers
- Evaluation set in the *Evaluate* tab for regression testing

## Disclaimer

All contracts, companies and people in `sample-data/` are fictitious. The agent does not give legal advice, and high-risk contracts always require a review by the legal department.

---

**Ing. Arnold Németh – smartsolutions** · [smartsolutions-ai.eu](https://smartsolutions-ai.eu) · [GitHub](https://github.com/arnienemeth)
