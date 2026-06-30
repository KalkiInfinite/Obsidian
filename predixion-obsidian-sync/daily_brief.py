"""
daily_brief.py — master orchestrator.

Runs all three sync scripts in sequence, scans both vaults for dormancy and
open issues, writes a Daily Brief note into Vault1/_Daily-Brief/YYYY-MM-DD.md,
and (optionally) posts it to Slack.

Usage:
    python daily_brief.py --mock            # full dry run against fixtures
    python daily_brief.py                    # live
    python daily_brief.py --mock --slack     # also POST to Slack webhook
"""
import argparse
import os
from datetime import date, datetime

import common
import fireflies_sync
import outlook_sync
import hubspot_sync


def scan_client_dormancy():
    alerts = []
    clients_dir = common.VAULT1 / "Clients"
    for overview in clients_dir.glob("*/Overview.md"):
        meta, _ = common.load_note(overview)
        last = str(meta.get("last_contact", "")).strip()
        threshold = int(str(meta.get("dormancy_threshold", 7)).strip() or 7)
        if not last:
            continue
        try:
            gap = (date.today() - datetime.strptime(last, "%Y-%m-%d").date()).days
        except ValueError:
            continue
        if gap > threshold:
            alerts.append(f"- {meta.get('client', overview.parent.name)} — last contact: {last} ({gap} days ago)")
    return alerts


def scan_prospect_dormancy():
    alerts = []
    dormant_dir = common.VAULT2 / "Prospects/Dormant"
    if dormant_dir.exists():
        for note in dormant_dir.glob("*.md"):
            meta, _ = common.load_note(note)
            last = str(meta.get("last_touchpoint", "")).strip()
            alerts.append(f"- {meta.get('company', note.stem)} — last touchpoint: {last}")
    return alerts


def build_brief(ff, ol, hs):
    today = date.today()
    nice = today.strftime("%A, %d %B %Y")
    client_alerts = scan_client_dormancy() or ["- None"]
    prospect_alerts = scan_prospect_dormancy() or ["- None"]
    return f"""# Daily Brief — {nice}

## Sync Summary
- Fireflies: {ff['routed']} transcripts routed, {ff['unmatched']} unmatched
- Outlook: {ol['logged']} emails logged, {ol['skipped']} skipped
- HubSpot: {hs['updated']} deals updated, {hs['moved_dormant']} prospect(s) moved to Dormant

## Dormancy Alerts — Clients (7+ days no contact)
{chr(10).join(client_alerts)}

## Dormancy Alerts — Prospects (14+ days no touchpoint)
{chr(10).join(prospect_alerts)}

---
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Predixion Obsidian Sync v1.0
"""


def post_to_slack(brief_text):
    import requests
    webhook = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook:
        print("  SLACK_WEBHOOK_URL not set — skipping Slack post")
        return
    truncated = brief_text[:3000] + "..." if len(brief_text) > 3000 else brief_text
    payload = {"blocks": [
        {"type": "header", "text": {"type": "plain_text", "text": f"Morning Brief — {date.today()}"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": truncated}},
    ]}
    r = requests.post(webhook, json=payload, timeout=30)
    if r.status_code != 200:
        print(f"  Slack post failed: {r.status_code} {r.text}")
    else:
        print("  posted to Slack")


def run(mock, slack):
    print("== fireflies =="); ff = fireflies_sync.run(mock)
    print("== outlook ==");   ol = outlook_sync.run(mock)
    print("== hubspot ==");   hs = hubspot_sync.run(mock)

    brief = build_brief(ff, ol, hs)
    out_dir = common.VAULT1 / "_Daily-Brief"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{date.today()}.md"
    out_path.write_text(brief, encoding="utf-8")
    print(f"\nDaily Brief written -> {out_path}")

    if slack:
        post_to_slack(brief)
    return out_path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true", help="use fixtures instead of live APIs")
    ap.add_argument("--slack", action="store_true", help="also POST the brief to Slack")
    args = ap.parse_args()
    common.load_env()
    run(args.mock, args.slack)
