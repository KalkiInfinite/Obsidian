# Predixion Obsidian Sync

Automation scripts for the Obsidian Intelligence System. They pull data from
Fireflies, Outlook (Microsoft Graph), and HubSpot once a day, file it into the
two Obsidian vaults, flag dormant accounts, and generate a Daily Brief.

## Files
| File | What it does |
|------|--------------|
| `common.py` | Shared helpers: vault paths, the `DOMAIN_TO_CLIENT` routing table, frontmatter read/write, section-append, fixtures + `.env` loader |
| `seed_vaults.py` | One-time bootstrap that creates the 9 client + 4 prospect notes from seed data |
| `fireflies_sync.py` | Pulls transcripts → files under `## Call Log` / `## Touchpoint Log`, bumps `last_contact` |
| `outlook_sync.py` | Pulls emails → files under `## Email Log` on client notes |
| `hubspot_sync.py` | Updates prospect stage + touchpoint, moves >14-day-quiet prospects to `Prospects/Dormant/` |
| `daily_brief.py` | Master orchestrator: runs all three, writes the Daily Brief, optional Slack post |
| `fixtures/` | Sample JSON used by `--mock` mode |

## Quick start (mock mode — no credentials needed)
```bash
cd predixion-obsidian-sync
python3 seed_vaults.py          # create the vault notes (run once)
python3 daily_brief.py --mock   # run the full pipeline against sample data
```
This works on a stock Python 3.10+ with **no pip installs** — `common.py`
falls back to a built-in frontmatter parser if `python-frontmatter` is absent.

You can also run any script on its own:
```bash
python3 fireflies_sync.py --mock
python3 outlook_sync.py --mock
python3 hubspot_sync.py --mock
python3 daily_brief.py --mock --slack   # also POST to Slack (needs SLACK_WEBHOOK_URL)
```

## Going live
1. `pip install -r requirements.txt`
2. `cp .env.example .env` and fill in the real keys (see `.env.example` for the list).
3. Drop the `--mock` flag. Each script's `fetch_live()` is the only function that
   talks to the real API — that's the single seam between mock and production.
4. Point `VAULT1_PATH` / `VAULT2_PATH` in `.env` at the real Obsidian vaults on
   Vaibhav's machine.

### Why mock mode exists
The four integrations (Fireflies, Microsoft Graph, HubSpot, Slack) all use
**Predixion's own internal accounts** — credentials a candidate can't obtain.
So every script is split into `fetch_live()` (the real API call) and a mock
path that reads `fixtures/*.json`. The routing, matching, dormancy, frontmatter
updates, and Daily Brief generation — i.e. all the actual logic — run and are
fully demonstrable today. Swapping in real keys is a one-line change per script.

## Scheduling (daily 7 AM)
**Mac (cron):**
```
crontab -e
0 7 * * * /usr/bin/python3 /path/to/predixion-obsidian-sync/daily_brief.py >> /path/to/logs/obsidian_sync.log 2>&1
```
**Windows (Task Scheduler):** Create Basic Task → Daily 7:00 AM → Start a
program → `python.exe` → argument `C:\path\to\daily_brief.py`. Uncheck
"Start task only if computer is on AC power" if on a laptop.

See `../MAINTENANCE.md` for adding clients/prospects and troubleshooting.
