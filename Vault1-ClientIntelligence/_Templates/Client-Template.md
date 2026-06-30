---
client: <% tp.file.title %>
products: []
status: Active
last_contact: <% tp.date.now("YYYY-MM-DD") %>
contact_name: [Primary contact name]
contact_email: [contact@example.com]
dormancy_threshold: 7
tags: [BFSI]
---

# <% tp.file.title %>

## Overview
[2-3 sentence description of the relationship, deployment scope, and commercial stage]

## Deployment Status
- Product: [VOIZ / KOLLECT / LEADX / AGENTX]
- Stage: [Live / UAT / Pilot]
- Key metric: [e.g., recovery rate on DPD 30-60 bucket]
- Last reported performance: [date + headline number]

## Open Issues
- [ ] [Issue description] — raised [date]

## Commercial
- Contract status: [Signed / Renewal due / Pending]
- Next milestone: [e.g., monthly review on June 20]

## Call Log
<!-- fireflies_sync.py appends here -->

## Email Log
<!-- outlook_sync.py appends here -->

## Next Action
- [ ] [What, by whom, by when]
