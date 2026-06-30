"""
hubspot_sync.py — pull deal/contact updates from HubSpot, update the matching
prospect note in Vault 2 (stage + touchpoint), and move any prospect with no
activity in >14 days into Prospects/Dormant/.

Matching is by the canonical `hubspot_deal_id` field in the note frontmatter —
NOT by company name (names drift; ids don't). See Risk Register in the spec.

Usage:
    python hubspot_sync.py --mock      # runs against fixtures, no token
    python hubspot_sync.py             # live (needs HUBSPOT_PRIVATE_APP_TOKEN)
"""
import argparse
import shutil
from datetime import date, datetime

import common

DORMANCY_DAYS = 14
DEALS_ENDPOINT = "https://api.hubspot.com/crm/v3/objects/deals"


def fetch_live():
    import os
    import requests
    token = os.environ["HUBSPOT_PRIVATE_APP_TOKEN"]
    resp = requests.get(
        DEALS_ENDPOINT,
        params={"properties": "dealname,dealstage,hs_lastmodifieddate", "limit": 100},
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    resp.raise_for_status()
    # NOTE: live shape differs; map into the same dict shape as the fixture.
    out = []
    for d in resp.json().get("results", []):
        p = d["properties"]
        out.append({
            "deal_id": d["id"],
            "company": p.get("dealname", ""),
            "dealstage": p.get("dealstage", ""),
            "last_activity": (p.get("hs_lastmodifieddate") or "")[:10],
            "note": "",
        })
    return out


def fetch(mock):
    return common.load_fixture("hubspot_deals_sample.json") if mock else fetch_live()


def find_prospect_by_deal_id(deal_id):
    active_dir = common.VAULT2 / "Prospects/Active"
    if not active_dir.exists():
        return None
    for note in active_dir.glob("*.md"):
        meta, _ = common.load_note(note)
        if str(meta.get("hubspot_deal_id", "")).strip() == str(deal_id):
            return note
    return None


def days_since(iso_date):
    return (date.today() - datetime.strptime(iso_date, "%Y-%m-%d").date()).days


def run(mock):
    deals = fetch(mock)
    updated, moved = 0, 0
    dormant_dir = common.VAULT2 / "Prospects/Dormant"
    for d in deals:
        note = find_prospect_by_deal_id(d["deal_id"])
        if not note:
            print(f"  no match for deal {d['deal_id']} ({d['company']})")
            continue

        # Update stage + last touchpoint in frontmatter.
        common.update_frontmatter_field(note, "stage", d["dealstage"])
        common.update_frontmatter_field(note, "last_touchpoint", d["last_activity"])
        block = (
            f"### HubSpot update — {d['last_activity']}\n"
            f"- **Stage:** {d['dealstage']}\n"
            f"- **Note:** {d['note']}\n"
            f"- **Logged:** {date.today()} (auto)\n"
        )
        common.append_to_section(note, "Touchpoint Log", block)
        updated += 1

        # Dormancy check -> move to Dormant/.
        if days_since(d["last_activity"]) > DORMANCY_DAYS:
            dormant_dir.mkdir(parents=True, exist_ok=True)
            dest = dormant_dir / note.name
            shutil.move(str(note), str(dest))
            moved += 1
            print(f"  DORMANT  {note.name} ({days_since(d['last_activity'])}d) -> Dormant/")
        else:
            print(f"  updated  {note.name} -> {d['dealstage']}")
    print(f"hubspot_sync: {updated} updated, {moved} moved to dormant")
    return {"processed": len(deals), "updated": updated, "moved_dormant": moved}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true", help="use fixtures instead of live API")
    args = ap.parse_args()
    common.load_env()
    run(args.mock)
