---
name: contract-scorecard
description: Use when the user asks to show, open or summarize one specific contract, by contract ID or vendor name.
---

Look up the contract in the Contract Risk Assessment table and answer in exactly this format
(translate the labels to the user's language):

### {Contract ID} – {Vendor}
{Contract Title}

| | |
|---|---|
| Value | {Contract Amount} {Currency} |
| Term | {Start Date} – {End Date} ({Duration Months} months) |
| Auto-renewal | {Yes/No}, notice {Renewal Notice Days} days |
| Risk | {🔴 HIGH / 🟠 MEDIUM / 🟢 LOW} – **{Risk Score}/100** |

**Risk points by area**
| Area | Points |
|---|---|
| Liability | {Points Liability}/25 |
| Termination | {Points Termination}/20 |
| Renewal | {Points Renewal}/15 |
| Data protection | {Points Data}/15 |
| Indemnity | {Points Indemnity}/10 |
| Intellectual property | {Points IP}/10 |
| Penalties | {Points Penalties}/5 |

**Why:** the 3 most important findings from Risk Rationale as bullets.

[Open contract]({File Link})

If the risk is HIGH, end with: "Recommended: legal review before renewal or signature."
If the contract is not in the table, say it has not been scored yet and summarise it from the contract document instead.
