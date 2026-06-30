"""
seed_vaults.py — one-time bootstrap that populates both vaults with the
9 client Overview.md files and the active prospect files.

In production the intern fills these in by hand during Week 1 (per the spec).
This script just gives a structured, editable starting point with the exact
sections the sync scripts expect (## Call Log, ## Email Log, ## Touchpoint Log).

Run:  python seed_vaults.py
"""
from pathlib import Path
from common import VAULT1, VAULT2

CLIENTS = [
    {"folder": "Muthoot-Finance", "name": "Muthoot Finance", "domain": "muthootfin.com",
     "products": "[KOLLECT]", "contact": "Rahul Sharma", "email": "rahul.sharma@muthootfin.com",
     "last_contact": "2026-06-24", "stage": "Live",
     "overview": "Anchor KOLLECT deployment. Live across the DPD 30-60 collections book; monthly performance reviews with the collections team."},
    {"folder": "SMFG-India-Credit", "name": "SMFG India Credit", "domain": "smfgindiacredit.com",
     "products": "[KOLLECT]", "contact": "Anita Rao", "email": "anita.rao@smfgindiacredit.com",
     "last_contact": "2026-06-24", "stage": "Live",
     "overview": "KOLLECT deployment with an active compliance/VAPT workstream. Security review ongoing."},
    {"folder": "Snapmint", "name": "Snapmint", "domain": "snapmint.com",
     "products": "[KOLLECT]", "contact": "Priya Nair", "email": "priya.nair@snapmint.com",
     "last_contact": "2026-06-24", "stage": "Live",
     "overview": "KOLLECT live on early-delinquency buckets. Regular DPD bucket strategy reviews."},
    {"folder": "Escorts-Kubota", "name": "Escorts Kubota", "domain": "escortskubota.com",
     "products": "[VOIZ]", "contact": "[Primary contact]", "email": "contact@escortskubota.com",
     "last_contact": "2026-06-15", "stage": "UAT",
     "overview": "VOIZ deployment in UAT for customer support automation."},
    {"folder": "OneCard-FPL", "name": "OneCard / FPL", "domain": "fpl.com",
     "products": "[KOLLECT]", "contact": "[Primary contact]", "email": "contact@fpl.com",
     "last_contact": "2026-06-12", "stage": "Pilot",
     "overview": "KOLLECT pilot on credit-card collections."},
    {"folder": "upGrad-UGSOT", "name": "upGrad UGSOT", "domain": "ugsot.com",
     "products": "[VOIZ]", "contact": "[Primary contact]", "email": "contact@ugsot.com",
     "last_contact": "2026-06-10", "stage": "Live",
     "overview": "VOIZ deployment for admissions/support. Open issue on fee-waiver query handling."},
    {"folder": "Aspire-Finance", "name": "Aspire Finance", "domain": "aspirefinance.in",
     "products": "[KOLLECT]", "contact": "[Primary contact]", "email": "contact@aspirefinance.in",
     "last_contact": "2026-05-29", "stage": "Live",
     "overview": "KOLLECT deployment. Last contact ageing — watch for dormancy."},
    {"folder": "Seeds-Fincap", "name": "Seeds Fincap", "domain": "seedsfincap.com",
     "products": "[KOLLECT]", "contact": "[Primary contact]", "email": "contact@seedsfincap.com",
     "last_contact": "2026-06-14", "stage": "Pilot",
     "overview": "KOLLECT pilot with a microfinance collections book."},
    {"folder": "Svasti-MF", "name": "Svasti MF", "domain": "svastimf.com",
     "products": "[KOLLECT]", "contact": "[Primary contact]", "email": "contact@svastimf.com",
     "last_contact": "2026-06-16", "stage": "UAT",
     "overview": "KOLLECT in UAT for microfinance field-collections support."},
]

PROSPECTS = [
    {"file": "mPokket", "company": "mPokket", "domain": "mpokket.com", "contact": "Deepak Menon",
     "email": "deepak@mpokket.com", "fit": "[KOLLECT]", "stage": "Engaged",
     "last_touch": "2026-06-20", "deal_id": "hs_deal_101",
     "context": "Digital lender to young/underserved borrowers. Strong fit for KOLLECT on early-delinquency book."},
    {"file": "Lighthouse-Learning", "company": "Lighthouse Learning", "domain": "lighthouselearning.in",
     "contact": "[Name]", "email": "ceo@lighthouselearning.in", "fit": "[VOIZ]", "stage": "Qualified",
     "last_touch": "2026-06-18", "deal_id": "hs_deal_102",
     "context": "Education group. VOIZ fit for admissions and parent support lines."},
    {"file": "RapidLoans", "company": "RapidLoans", "domain": "rapidloans.in", "contact": "[Name]",
     "email": "ops@rapidloans.in", "fit": "[KOLLECT]", "stage": "Engaged",
     "last_touch": "2026-05-20", "deal_id": "hs_deal_103",
     "context": "Digital NBFC. Proposal sent, has gone quiet — dormancy candidate."},
    {"file": "EnglishYaari", "company": "EnglishYaari", "domain": "englishyaari.com", "contact": "[Name]",
     "email": "founder@englishyaari.com", "fit": "[VOIZ]", "stage": "Cold",
     "last_touch": "2026-05-25", "deal_id": "hs_deal_104",
     "context": "Edtech for spoken English. Early outreach, no reply yet."},
]

CLIENT_TMPL = """---
client: {name}
products: {products}
status: Active
last_contact: {last_contact}
contact_name: {contact}
contact_email: {email}
dormancy_threshold: 7
tags: [BFSI]
---

# {name}

## Overview
{overview}

## Deployment Status
- Product: {products}
- Stage: {stage}
- Key metric: [e.g., recovery rate on DPD 30-60 bucket]
- Last reported performance: [date + headline number]

## Open Issues
- [ ] [Issue description] — raised [date]

## Commercial
- Contract status: [Signed / Renewal due / Pending]
- Next milestone: [e.g., monthly review]

## Call Log
<!-- fireflies_sync.py appends here -->

## Email Log
<!-- outlook_sync.py appends here -->

## Next Action
- [ ] [What, by whom, by when]
"""

PROSPECT_TMPL = """---
company: {company}
contact_name: {contact}
contact_email: {email}
segment: BFSI
product_fit: {fit}
stage: {stage}
last_touchpoint: {last_touch}
last_touchpoint_channel: Email
hubspot_deal_id: {deal_id}
dormancy_threshold: 14
tags: [BFSI, active-prospect]
---

# {company}

## Company Context
{context}

## Conversation Stage
Current stage: {stage}
Stage history: Cold -> {stage}

## Touchpoint Log
<!-- fireflies_sync.py and hubspot_sync.py append here -->

## Proposal / Commercial
- Proposal sent: [date / not yet]
- Pricing discussed: [yes/no]
- Key objections: [list]

## Next Action
- [ ] [What, by whom, by when]
"""


def main():
    for c in CLIENTS:
        path = VAULT1 / "Clients" / c["folder"] / "Overview.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(CLIENT_TMPL.format(**c), encoding="utf-8")
        print(f"client  -> {path.relative_to(VAULT1.parent)}")

    for p in PROSPECTS:
        path = VAULT2 / "Prospects/Active" / f"{p['file']}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(PROSPECT_TMPL.format(**p), encoding="utf-8")
        print(f"prospect-> {path.relative_to(VAULT2.parent)}")


if __name__ == "__main__":
    main()
