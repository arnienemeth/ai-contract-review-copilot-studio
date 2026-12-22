# Workflows and key expressions

Expressions use Logic Apps (WDL) syntax, entered through ⚡ → `</>` in the new Copilot Studio designer. Node IDs such as `agentExtract-…` or `connector-…` are generated per workflow. Copy yours from *Code view*.

## 1. Process New Contract v2 Python
`SharePoint (file created/modified in /Shared Documents/Contracts)` → **Check Duplicate** (Dataverse list rows) → **Condition** → **Extract** (21 fields) → **Code** (risk index) → **Add a new row** → **Condition (score ≥ 60)** → **Send email**

Duplicate filter (the file path header is base64):
```
@concat('cr2a8_contractfilelink eq ''https://<tenant>.sharepoint.com', replace(replace(base64ToString(triggerOutputs()?['headers/x-ms-file-path-encoded']),' ','%20'),'''',''''''), '''')
```
Skip when found: `@greater(length(outputs('Check_Duplicate')?['body/value']),0)`

Code node input: `extract = @body('<Extract node>')?['structuredOutput']`. The code is in [`src/risk_index.py`](../src/risk_index.py).

Dataverse mapping from the Code node:
```
@outputs('<Code node>')?['body/output/risk_score']
@outputs('<Code node>')?['body/output/risk_level_code']
@outputs('<Code node>')?['body/output/approval_status_code']
```
Choice mapping, for example Language: `@if(equals(<language>,'SK'),1,if(equals(<language>,'DE'),2,0))`

## 2. Process New Contract v1 Expressions (disabled)
The same risk index written as one expression, kept to compare low-code with code:
```
@json(concat('{"liability":',string(if(less(float(coalesce(<cap>,999)),25),25,if(lessOrEquals(float(coalesce(<cap>,999)),75),12,0))), ...))
```

## 3. High Risk Agent Review
Trigger: Dataverse row **added**, filter `cr2a8_risklevel eq 0` → **Agent** (Contract Analyzer, briefing prompt) → email → **Human review** (Teams; inputs *Approved* Yes/No and *Comment*) → **Update a row**:
```
Approval Status:  @if(contains(createArray('true','yes','áno'),toLower(string(coalesce(body('Human_review')?['Approved'],body('Human_review')?['boolean'],'')))),2,3)
Approval Comment: @coalesce(body('Human_review')?['Comment'],body('Human_review')?['text'],'')
```

## 4. Weekly Expiring Contracts Report
Schedule (Monday 08:00) → list rows:
```
@concat('cr2a8_enddate ge ', formatDateTime(utcNow(),'yyyy-MM-dd'), ' and cr2a8_enddate le ', formatDateTime(addDays(utcNow(),180),'yyyy-MM-dd'))
```
**Select** column *Cancel by*:
```
@if(equals(item()?['cr2a8_automaticrenewal'],true), concat(formatDateTime(addDays(item()?['cr2a8_enddate'],mul(-1,int(coalesce(item()?['cr2a8_renewalnoticeperiod'],0)))),'yyyy-MM-dd'), if(less(ticks(addDays(item()?['cr2a8_enddate'],mul(-1,int(coalesce(item()?['cr2a8_renewalnoticeperiod'],0))))),ticks(utcNow())),' ⚠ MISSED','')), 'n/a')
```
→ **Create HTML table** → styled email.

## 5. Create Redline Proposal (agent tool)
Agent trigger with the inputs ContractID, Vendor, RiskScore and ProposalText → **Word Online: Populate a Microsoft Word template** (`/Templates/Redline_Proposal_Template.docx`, content controls ContractID, Vendor, ProposalDate, RiskScore, ProposalText) → **SharePoint: Create file** `/Shared Documents/Proposals/{ContractID}_Proposal.docx`.

## 6. Contract Email Intake Polling
Hourly → **Get emails (V3)** (Inbox, unread, with attachments, subject filter `Contract`) → loop over emails → loop over `@item()?['attachments']` → condition
```
@and(not(equals(item()?['isInline'], true)), or(endsWith(toLower(item()?['name']), '.pdf'), endsWith(toLower(item()?['name']), '.docx')))
```
→ **Create file** in Contracts → **Mark as read** → **Send email** to `@item()?['from']`.

## 7. Audit Hook PostTool (agent hook, Post tool use)
```
Tool Name:       @take(coalesce(triggerBody()?['toolName'],''),99)
Tool Input:      @take(string(triggerBody()?['parameters']),3900)
Tool Output:     @take(string(triggerBody()?['result']),3900)
Outcome:         @take(concat(triggerBody()?['timestamp'], ' | ', coalesce(json(string(triggerBody()?['metadata']))?['channel'], '')),99)
User:            @take(coalesce(json(string(triggerBody()?['metadata']))?['userDisplayName'], json(string(triggerBody()?['metadata']))?['userId'], 'autonomous'),99)
Conversation ID: @take(coalesce(json(string(triggerBody()?['metadata']))?['conversationId'],''),390)
```
Respond to the agent: `modifiedResult = result` (unchanged), `additionalContext` empty, `suppressOutput = false`.
