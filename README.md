# Obsidian Intelligence System — Build Submission

A working implementation of the two-vault Obsidian intelligence system specified
in the Predixion AI tech assignment. It auto-files call transcripts, emails, and
CRM updates into per-client / per-prospect notes, flags dormant accounts, and
generates a daily brief.

## What's in this package
```
obsidian-intelligence-system/
├── README.md                     <- you are here
├── MAINTENANCE.md                <- 1-page maintenance guide (add client/prospect, troubleshoot)
├── predixion-obsidian-sync/      <- the 4 Python scripts + README + fixtures + .env.example
├── Vault1-ClientIntelligence/    <- Obsidian vault: 9 client notes, Dashboard, templates
├── Vault2-DemandGen/             <- Obsidian vault: prospect notes, Pipeline-Dashboard, templates
└── skill-library/                <- 6 reusable AI prompt templates (§8 of the spec)
```

## Run it in 30 seconds
```bash
cd predixion-obsidian-sync
python3 seed_vaults.py            # populate vault notes (run once)
python3 daily_brief.py --mock     # run the full pipeline end-to-end
```
No pip installs, no API keys needed for the mock run. Then open
`Vault1-ClientIntelligence/_Daily-Brief/<today>.md` to see the generated brief,
and any client `Overview.md` to see the auto-appended Call/Email logs.

## Design decision: mock mode
The spec's four integrations (Fireflies, Microsoft Graph/Outlook, HubSpot, Slack)
authenticate against **Predixion's own internal accounts** — credentials that
aren't available to a candidate. Rather than ship code that can't run, each
script is split into:
- `fetch_live()` — the real API call (written to spec, ready for keys), and
- a mock path that reads `fixtures/*.json`.

Everything *between* fetch and write — domain routing, client/prospect matching,
the `_Unmatched` fallback, dormancy detection, frontmatter updates, and brief
generation — is real and runs today. Going live is a one-line change per script
(drop `--mock`, fill `.env`). This mirrors how you'd actually de-risk an
integration: build and prove the logic against fixtures first, wire the live API
last.

## How this maps to the spec's acceptance criteria (§9.4)
| Criterion | Status |
|-----------|--------|
| Both vaults with the exact §4.1 / §5.1 folder structure | ✅ |
| 9 client notes + prospect notes populated | ✅ (via `seed_vaults.py`, editable) |
| Dataview dashboards (Dashboard.md, Pipeline-Dashboard.md) | ✅ |
| `fireflies_sync.py` routes transcripts to client/prospect notes | ✅ runs in mock |
| `outlook_sync.py` logs emails to client notes | ✅ runs in mock |
| `hubspot_sync.py` updates stages + flags dormancy | ✅ runs in mock |
| `daily_brief.py` runs all three + writes a formatted brief | ✅ runs in mock |
| Cron / Task Scheduler instructions | ✅ in scripts README |
| Slack webhook post | ✅ `--slack` flag (needs webhook) |
| Obsidian Git backup | ⚠️ documented (needs the real private repo) |
| Handoff / maintenance doc | ✅ MAINTENANCE.md |
| `.env.example`, skill library | ✅ |

## Plugins to enable in Obsidian (§4.3)
Dataview (JavaScript queries on), Templater (template folder = `_Templates/`),
Obsidian Git (auto-commit every 30 min to a private repo), QuickAdd
(`/new-client`, `/daily-brief`, `/open-issues`), Calendar (daily note folder =
`_Daily-Brief/`). These are configured inside the Obsidian app, not in code.

## Honest notes
- **Built and verified:** all folder structures, templates, the 4 scripts, the
  seed bootstrap, dashboards, skill library, and docs. The full pipeline runs
  end-to-end in mock mode and produces correct output.
- **Not verifiable without Predixion's accounts:** the live API calls and the
  Obsidian-Git/Slack hookups — these are written to spec but need real keys.
- **Sample data is illustrative.** The client/prospect details in `seed_vaults.py`
  are realistic placeholders, not real Predixion data — replace them with the
  real Week-1 population.
