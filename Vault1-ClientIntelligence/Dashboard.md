# Client Intelligence Dashboard

The home page of Vault 1. Auto-updates as the sync scripts change data.
Requires the **Dataview** community plugin (Settings → Community Plugins → Dataview → enable JavaScript queries).

## All Active Clients — by oldest contact first

```dataview
TABLE last_contact, status, products
FROM "Clients"
WHERE status = "Active"
SORT last_contact ASC
```

## Dormancy Alert — no contact in 7+ days

```dataview
TABLE last_contact, contact_name
FROM "Clients"
WHERE date(today) - date(last_contact) > dur(7 days)
SORT last_contact ASC
```

## All Open Issues

```dataview
TASK
FROM "Clients"
WHERE !completed
GROUP BY file.link
```
