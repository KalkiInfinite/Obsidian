# Maintenance Guide — Obsidian Intelligence System

One page. Covers the three things you'll do most: add a client, add a prospect,
and fix a sync that didn't work.

## Add a new client
1. Create the folder `Vault1-ClientIntelligence/Clients/<Client-Name>/` (use the
   exact hyphenated name you want the scripts to reference).
2. Copy `_Templates/Client-Template.md` into it as `Overview.md` and fill in the
   frontmatter (`client`, `products`, `contact_email`, `last_contact`) and the
   Overview/Deployment/Commercial sections.
3. **Add the client's email domain to the routing table** in
   `predixion-obsidian-sync/common.py` → `DOMAIN_TO_CLIENT`:
   ```python
   "newclient.com": VAULT1 / "Clients/New-Client/Overview.md",
   ```
   Without this line, the client's calls/emails land in `_Unmatched/`.

## Add a new prospect
1. Copy `Vault2-DemandGen/_Templates/Prospect-Template.md` into
   `Prospects/Active/<Company>.md`.
2. Fill the frontmatter — **`hubspot_deal_id` is the important one**: HubSpot
   sync matches on the deal id, not the company name.
3. Add the prospect's domain to `DOMAIN_TO_CLIENT` (pointing at the Vault 2 path)
   so Fireflies transcripts route to it too.

## Update the domain mapping table
All routing lives in one place: `common.py` → `DOMAIN_TO_CLIENT`. Clients point
at `Vault1/Clients/.../Overview.md`; prospects at `Vault2/Prospects/Active/...md`.
Edit that dict whenever a client/prospect is added, renamed, or churns.

## Troubleshoot a failed sync
| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Transcript/email in `_Unmatched/` | Domain not in `DOMAIN_TO_CLIENT` | Add the domain to the table |
| Prospect not updating from HubSpot | `hubspot_deal_id` mismatch | Make the note's `hubspot_deal_id` match HubSpot exactly |
| `KeyError: 'FIREFLIES_API_KEY'` | Running live without `.env` | Fill `.env` or run with `--mock` |
| Nothing appended but no error | Target `Overview.md` missing the `## Call Log` / `## Email Log` heading | Re-copy from the template (the script appends *after* that heading) |
| Cron didn't run | Path/permissions | Use absolute paths in the crontab line; check `obsidian_sync.log` |

## Run a manual sync any time
```bash
cd predixion-obsidian-sync
python3 daily_brief.py --mock     # safe dry-run
python3 daily_brief.py            # live
```

## Backup
Obsidian Git auto-commits both vaults to a private GitHub repo every 30 minutes.
Do **not** sync vault files to Dropbox/Google Drive/iCloud — GitHub via Obsidian
Git is the only permitted remote backup (BFSI client confidentiality).
