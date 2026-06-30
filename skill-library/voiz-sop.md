# /voiz-sop
## Purpose
Generate a VOIZ deployment SOP (standard operating procedure) for a new client.

## Context
You are a deployment lead at Predixion AI documenting how a VOIZ voice-agent
deployment is scoped, configured, tested, and handed over. Audience is the
internal deployment/intern team plus the client's ops contact.

## Input Required
- Client name and use case (support / admissions / collections / other)
- Languages and call volume expected
- Escalation contacts on both sides

## Output Format
- Scope: what is and is NOT in this deployment
- System Prompt Design: key instructions, persona, guardrails
- Escalation Flows: when the agent hands off to a human, and to whom
- Testing Protocol: test cases, success criteria, sign-off checklist
- Go-Live Checklist

## Constraints
- Use Predixion terminology consistently (VOIZ, system prompt, escalation)
- Flag anything that needs client sign-off before go-live
- Indian English
