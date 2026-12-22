# Governance

An agent that reads contracts and drafts legal wording has to be controllable. This project uses five mechanisms.

## 1. Human in the loop
Every HIGH-risk contract gets an AI review, and then a **Human review** card in Teams with *Approved* (Yes/No) and a comment. The workflow waits for the decision and writes **Approval Status** and **Approval Comment** to Dataverse. The AI prepares the decision, and a person makes it.

## 2. Audit log through a hook
A Copilot Studio **hook** on the *Post tool use* event calls the workflow `Audit Hook PostTool` after every tool call. Each call becomes a row in the **Agent Audit Log** table:

| Column | Source |
|---|---|
| Tool Name | `toolName`, e.g. `read_query_2` (MCP) |
| Tool Input | `parameters`, e.g. the SQL query the agent sent |
| Tool Output | `result` (first 3,900 characters) |
| Outcome | timestamp and channel (`msteams`, …) |
| User | display name of the person who asked |
| Conversation ID | links rows from one conversation |

The hook uses *Failure mode = Continue*, so a logging error never blocks the user. Its *Respond to the agent* step passes the original result through unchanged.

> Example from Teams: the question “How many contracts are HIGH risk?” produced two audit rows. The first was `SELECT COUNT(...)` and the second `SELECT cr2a8_contractid, ...`. The log shows how the agent reasoned.

## 3. Least privilege for MCP
The Microsoft Dataverse MCP Server offers create, update and delete tools for tables and records. Only **Read query, Search and Describe** are enabled. Authentication is the *end user's account*, so the agent can see only what the user can see.

## 4. Company policy as knowledge
`policy/Contract_Policy.docx` defines eight rules (POL-01 to POL-08), each with a *Required*, *Minimum acceptable* and *Unacceptable* level, plus an approval matrix. The agent quotes rule IDs and names the required approver.

## 5. Scope limits in instructions
- Answer only from contracts and the tables, and say clearly when something is not there
- Never add up different currencies
- Not legal advice: high-risk contracts are always referred to the legal department
