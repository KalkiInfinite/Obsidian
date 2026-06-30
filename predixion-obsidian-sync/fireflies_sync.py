"""
fireflies_sync.py — pull the last 24h of Fireflies transcripts and file each
one under the matching client/prospect note's "## Call Log" (or "## Touchpoint
Log" for prospects), then bump last_contact / last_touchpoint in frontmatter.

Usage:
    python fireflies_sync.py --mock      # runs against fixtures, no API key
    python fireflies_sync.py             # live (needs FIREFLIES_API_KEY)
"""
import argparse
from datetime import date

import common

GRAPHQL_ENDPOINT = "https://api.fireflies.ai/graphql"
QUERY = """
query {
  transcripts(limit: 20, skip: 0) {
    id title date duration
    participants { email name }
    summary { overview action_items }
    transcript_url
  }
}
"""


def fetch_live():
    import os
    import requests
    token = os.environ["FIREFLIES_API_KEY"]
    resp = requests.post(
        GRAPHQL_ENDPOINT,
        json={"query": QUERY},
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["data"]["transcripts"]


def fetch(mock):
    return common.load_fixture("fireflies_sample.json") if mock else fetch_live()


def pick_client_domain(participants):
    """Return the first participant domain that is NOT predixion.ai."""
    for p in participants:
        domain = p["email"].split("@")[-1].lower()
        if domain != "predixion.ai":
            return domain, p
    return None, None


def format_block(t):
    actions = t["summary"].get("action_items") or []
    action_lines = "\n".join(f"  - {a}" for a in actions) or "  - (none)"
    names = ", ".join(p["name"] for p in t["participants"])
    return (
        f"### Call — {t['date']}\n"
        f"- **Participants:** {names}\n"
        f"- **Duration:** {t['duration']} minutes\n"
        f"- **Summary:** {t['summary']['overview']}\n"
        f"- **Action items:**\n{action_lines}\n"
        f"- **Full transcript:** {t['transcript_url']}\n"
        f"- **Logged:** {date.today()} (auto)\n"
    )


def run(mock):
    transcripts = fetch(mock)
    routed, unmatched = 0, 0
    for t in transcripts:
        domain, _ = pick_client_domain(t["participants"])
        target = common.route_domain(domain) if domain else None
        block = format_block(t)

        if target and target.exists():
            # Prospect notes use "Touchpoint Log"; client notes use "Call Log".
            is_prospect = "Vault2" in str(target) or "Prospects" in str(target)
            section = "Touchpoint Log" if is_prospect else "Call Log"
            common.append_to_section(target, section, block)
            field = "last_touchpoint" if is_prospect else "last_contact"
            common.update_frontmatter_field(target, field, t["date"])
            routed += 1
            print(f"  routed  {t['id']} -> {target.name} ({domain})")
        else:
            common.UNMATCHED_DIR.mkdir(parents=True, exist_ok=True)
            out = common.UNMATCHED_DIR / f"{t['id']}.md"
            out.write_text(f"# Unmatched transcript {t['id']}\n\n{block}", encoding="utf-8")
            unmatched += 1
            print(f"  UNMATCHED {t['id']} ({domain}) -> _Unmatched/")
    print(f"fireflies_sync: {routed} routed, {unmatched} unmatched")
    return {"processed": len(transcripts), "routed": routed, "unmatched": unmatched}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true", help="use fixtures instead of live API")
    args = ap.parse_args()
    common.load_env()
    run(args.mock)
