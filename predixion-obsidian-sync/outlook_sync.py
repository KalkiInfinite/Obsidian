"""
outlook_sync.py — pull the last 24h of Outlook mail via Microsoft Graph, match
each message to a client by sender/recipient domain, and append a summary to
that client's "## Email Log".

Usage:
    python outlook_sync.py --mock      # runs against fixtures, no credentials
    python outlook_sync.py             # live (needs OUTLOOK_* env vars)
"""
import argparse
from datetime import date

import common

GRAPH_ME_MESSAGES = "https://graph.microsoft.com/v1.0/me/messages"


def fetch_live():
    """Client-credentials OAuth flow against Microsoft Graph."""
    import os
    import requests
    tenant = os.environ["OUTLOOK_TENANT_ID"]
    token_resp = requests.post(
        f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
        data={
            "client_id": os.environ["OUTLOOK_CLIENT_ID"],
            "client_secret": os.environ["OUTLOOK_CLIENT_SECRET"],
            "scope": "https://graph.microsoft.com/.default",
            "grant_type": "client_credentials",
        },
        timeout=30,
    )
    token_resp.raise_for_status()
    token = token_resp.json()["access_token"]
    user = os.environ["OUTLOOK_USER_EMAIL"]
    resp = requests.get(
        f"https://graph.microsoft.com/v1.0/users/{user}/messages",
        params={
            "$select": "subject,from,toRecipients,receivedDateTime,bodyPreview",
            "$top": 50,
            "$orderby": "receivedDateTime desc",
        },
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["value"]


def fetch(mock):
    return common.load_fixture("outlook_sample.json") if mock else fetch_live()


def message_domains(msg):
    """All non-predixion domains involved in the message (sender + recipients)."""
    addrs = [msg["from"]["emailAddress"]["address"]]
    addrs += [r["emailAddress"]["address"] for r in msg.get("toRecipients", [])]
    domains = {a.split("@")[-1].lower() for a in addrs}
    domains.discard("predixion.ai")
    return domains


def format_block(msg):
    sender = msg["from"]["emailAddress"]
    when = msg["receivedDateTime"][:16].replace("T", " ")
    preview = msg["bodyPreview"][:200]
    return (
        f"### Email — {when}\n"
        f"- **From:** {sender['name']} <{sender['address']}>\n"
        f"- **Subject:** {msg['subject']}\n"
        f"- **Preview:** {preview}\n"
        f"- **Logged:** {date.today()} (auto)\n"
    )


def run(mock):
    messages = fetch(mock)
    logged, skipped = 0, 0
    for msg in messages:
        target = None
        for domain in message_domains(msg):
            target = common.route_domain(domain)
            if target:
                break
        # Email Log only exists on client notes (Vault 1) per the spec.
        is_client = target and "Clients" in str(target) and target.exists()
        if is_client:
            common.append_to_section(target, "Email Log", format_block(msg))
            common.update_frontmatter_field(target, "last_contact", str(date.today()))
            logged += 1
            print(f"  logged   '{msg['subject'][:40]}' -> {target.name}")
        else:
            skipped += 1
            print(f"  skipped  '{msg['subject'][:40]}' (no client match)")
    print(f"outlook_sync: {logged} logged, {skipped} skipped")
    return {"processed": len(messages), "logged": logged, "skipped": skipped}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true", help="use fixtures instead of live API")
    args = ap.parse_args()
    common.load_env()
    run(args.mock)
