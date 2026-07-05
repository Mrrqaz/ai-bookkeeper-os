# Ledger Fixture (fictional, seeded)

The fictional June 2026 close for Oakline Lettings Ltd. Every skill's worked example draws from
this one dataset so the numbers line up across the repo. All fake. The totals are internally
consistent: **rent received GBP 5,695.00, costs GBP 2,519.83, net GBP 3,175.17**, matching the
month-end pack the real demo produces.

## Income: rent received (5 rows, all high-confidence)

Recurring rent posts deterministically against the rent roll. None of these touch the model, they
match a known tenant, a known property, and an expected amount, so they post at 99% with no review.

| Date | Tenant | Property | Amount (GBP) | Conf % | Status |
|---|---|---|---|---|---|
| 2026-06-01 | Okafor | 12 Elm Court | 1,150.00 | 99 | posted |
| 2026-06-02 | Patel | 4 Birch Lane | 1,200.00 | 99 | posted |
| 2026-06-01 | (tenant) | 22 Oak Rise | 1,095.00 | 99 | posted |
| 2026-06-03 | (tenant) | 9 Cedar Close | 1,175.00 | 99 | posted |
| 2026-06-02 | (tenant) | 15 Ash Grove | 1,075.00 | 99 | posted |

Rent received total: **GBP 5,695.00**.

## Costs (into the P&L, GBP 2,519.83)

| Date | Counterparty | Property / type | Amount (GBP) | Category | Conf % | Status |
|---|---|---|---|---|---|---|
| 2026-06-07 | J. Murphy Plumbing | 12 Elm Court boiler | 240.00 | Direct property | 96 | posted (dedup: see incident 1) |
| 2026-06-09 | Screwfix | property unknown on intake | 46.83 | Direct property | 88 | posted after context (incident 5) |
| 2026-06-12 | B&Q | materials | 128.00 | Direct property | 62 | review → corrected (incident 4) |
| 2026-06-18 | Apex Roofing | roof repair | 1,250.00 | Direct property | 94 | held: over threshold (incident 3) |
| 2026-06-05 | (contractor) | gas safety certificate | 90.00 | Direct property | 97 | posted |
| 2026-06-20 | (contractor) | end-of-tenancy cleaning | 145.00 | Direct property | 95 | posted |
| 2026-06-22 | (contractor) | grounds / gardening | 200.00 | Direct property | 96 | posted |
| 2026-06-03 | (insurer) | landlord insurance | 320.00 | Overheads | 98 | posted |
| 2026-06-01 | (software) | accounting software | 45.00 | Overheads | 99 | posted |
| 2026-06-30 | (bank) | payment / bank fees | 55.00 | Overheads | 99 | posted |

Costs total: **GBP 2,519.83**. Net: **GBP 3,175.17**.

## The four incidents (plus one parking case)

These are what the worked examples are built around. Ownership of each is fixed in `CLAUDE.md`, so
two skills never claim the same one.

### Incident 1: Duplicate payment (J. Murphy Plumbing, GBP 240)

The bank feed shows the GBP 240 payment to J. Murphy Plumbing **twice** on 2026-06-07. Only one is
a real cost. `ledger-reconciliation` surfaces the duplicate during the reconcile pass;
`exception-staging` queues it for the owner as "you appear to have paid this invoice twice." Costs
count it once (GBP 240), not twice.

### Incident 2: Missing rent (Adams / "Liam", 7 Willow Way, GBP 1,075)

Adams (Liam) at 7 Willow Way pays GBP 1,075 every month. This June it never arrived.
`ledger-reconciliation` catches the gap by comparing the rent roll's recurring expectation against
what actually landed. `exception-staging` queues it and **drafts a tenant chaser message**, which
sits **unsent** behind `payment-approval-gate` until the owner approves. This GBP 1,075 is a missing
receipt, an open item, not part of the GBP 5,695 received.

### Incident 3: Over-threshold payment (Apex Roofing, GBP 1,250)

Apex Roofing billed GBP 1,250 for a roof repair, above Oakline's GBP 500 approval threshold.
`exception-staging` flags it into the review queue as over-threshold; `payment-approval-gate` is the
standing rule that holds any payment over GBP 500 (and every external send) for a human. The system
never releases the payment; it prepares the yes/no.

### Incident 4: Low-confidence category (B&Q, GBP 128, 62%)

The B&Q receipt categorises at 62% confidence, under the auto-post line, so `ledger-reconciliation`
parks it in the review queue instead of posting it. The owner corrects the category.
`learning-loop` turns that one correction into a proposed reusable vendor rule ("B&Q →
Direct property / materials") and waits for the owner to approve it before it changes how future
B&Q rows get categorised.

### Parking case 5: Unknown property (Screwfix, GBP 46.83)

The Screwfix receipt OCRs cleanly on amount and vendor, but which property it belongs to is unknown.
`document-extraction` extracts what it can and marks the property gap; the row **parks** (the
diagram's "stop or park here" branch) rather than posting to the wrong property.
`exception-staging` asks the owner which property; once answered, the row posts.

## The month-end pack (Stage 5 output)

What `month-end-pack` assembles from the reconciled ledger above:

- **P&L summary**: rent GBP 5,695.00, costs GBP 2,519.83, net GBP 3,175.17.
- **Per-property breakdown**: income and direct costs grouped by unit.
- **Open items**: missing Adams rent (GBP 1,075), Apex Roofing payment awaiting approval (GBP 1,250).
- **Actions taken**: duplicate payment caught, Screwfix property resolved, B&Q re-coded.
- **Approval checklist**: nothing filed, nothing paid, chaser held, all gated items listed for the owner.
- **Evidence**: every posted row links back to its source document via `row-provenance`.
