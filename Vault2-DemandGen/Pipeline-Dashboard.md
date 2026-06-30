# BD Pipeline Dashboard

The home page of Vault 2. One-glance view of the entire BD pipeline.
Requires the **Dataview** plugin.

## Full Pipeline — by stage

```dataview
TABLE stage, last_touchpoint, product_fit, contact_name
FROM "Prospects/Active"
SORT stage ASC, last_touchpoint ASC
```

## Dormancy Alert — no touchpoint in 14+ days

```dataview
TABLE last_touchpoint, stage, contact_name
FROM "Prospects/Active"
WHERE date(today) - date(last_touchpoint) > dur(14 days)
SORT last_touchpoint ASC
```

## Prospects by Product Fit — KOLLECT

```dataview
TABLE company, stage, last_touchpoint
FROM "Prospects/Active"
WHERE contains(product_fit, "KOLLECT")
SORT last_touchpoint DESC
```
