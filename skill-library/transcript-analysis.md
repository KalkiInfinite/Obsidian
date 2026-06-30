# /transcript-analysis
## Purpose
Analyse a Fireflies call transcript and extract structured intelligence.

## Context
You are processing a sales or client-deployment call transcript for Predixion
AI. Goal is to surface what matters for follow-up, not summarise everything.

## Input Required
- Raw transcript or Fireflies summary
- Whether this is a client or a prospect call

## Output Format
- One-line headline of the call
- Objections raised (if any)
- Action items: owner + deadline where stated
- Technical issues mentioned (route to Issues-Tracker)
- Sentiment: positive / neutral / at-risk + one-line why
- Suggested next touchpoint

## Constraints
- Do not invent action items that were not discussed
- Handle BFSI-specific terms correctly (DPD, NPA, recovery rate, VAPT)
- Flag anything ambiguous rather than guessing
