# Architecture

## Components

| Layer | Component | Purpose |
|---|---|---|
| Storage | SharePoint site *Communication site*, library `Documents/Contracts` | Original contracts (PDF, Word, scans) |
| | `Documents/Proposals`, `Documents/Templates` | Generated Word amendment proposals and the Word template |
| Data | Dataverse table **Contract Risk Assessment** (`cr2a8_contractriskassessment`) | One row per contract: extracted terms, points, score, level, approval |
| | Dataverse table **Agent Audit Log** | One row per agent tool call (written by a hook) |
| AI processing | Copilot Studio workflow **Process New Contract v2 Python** | Extract → Code (risk index) → Dataverse → alert |
| Agents | **Contract Analyzer** (GPT 6.1 Terra) | Main agent in Teams and M365 Copilot |
| | **Negotiation Advisor** (connected agent) | Counter-proposals in a Current / Target / Fallback / Argument structure |
| Channels | Microsoft Teams, Microsoft 365 Copilot | Where employees use the agent |

## Data model – Contract Risk Assessment

| Group | Columns |
|---|---|
| Identity | Contract ID, Contract Title, Vendor, Client, Language (EN/SK/DE), File Link |
| Commercial | Contract Amount, Currency (USD/EUR/GBP), Start Date, End Date, Duration Months |
| Renewal | Auto Renewal, Renewal Notice Days, Uncapped Price Increase |
| Risk terms | Liability Cap Pct, Termination For Convenience (NO / YES_NO_FEE / YES_WITH_FEE), Personal Data, Data Outside EU/US, One Sided Indemnity, Vendor Owns Outputs, Penalties (NONE / CREDITS_ONLY / BALANCED) |
| Scoring | Points Liability / Termination / Renewal / Data / Indemnity / IP / Penalties, Risk Score, Risk Level (HIGH / MEDIUM / LOW), Risk Rationale |
| Workflow | Processing Status, Approval Status (Pending / Not Required / Approved / Rejected), Approval Comment |

## Workflows

| Workflow | Trigger | What it does |
|---|---|---|
| Process New Contract v2 Python | SharePoint file created/modified in `Contracts` | Duplicate check → Extract (21 fields) → Code (risk index) → Dataverse row → email if score ≥ 60 |
| Process New Contract v1 Expressions | (disabled, kept for comparison) | Same pipeline with the risk index written as Power Fx/WDL expressions |
| High Risk Agent Review | Dataverse row added with Risk Level = HIGH | Agent node writes a review → email → **Human review** in Teams → approval written back |
| Weekly Expiring Contracts Report | Schedule, Monday 08:00 | Contracts ending in 180 days, with a *cancel-by* date and missed deadlines flagged |
| Create Redline Proposal | Called by the agent | Fills the Word template and saves `{ContractID}_Proposal.docx` to SharePoint |
| Contract Email Intake Polling | Schedule, hourly | Unread emails with "Contract" in the subject → PDF/DOCX attachments saved to SharePoint → confirmation email |
| Audit Hook PostTool | Agent hook (*Post tool use*) | Writes tool name, input, output, user, channel and conversation to the Agent Audit Log |

See [../workflows/README.md](../workflows/README.md) for the key expressions.

## Why this split

- **Deterministic where it matters.** The AI extracts facts. The score is computed by code, so it is reproducible and explainable point by point.
- **RAG for one contract, MCP for the portfolio.** Knowledge search is good for “what does contract X say”. Counting, ranking and totals use real queries through MCP.
- **Specialist agents.** Negotiation wording has its own agent with its own benchmarks and the company policy.
