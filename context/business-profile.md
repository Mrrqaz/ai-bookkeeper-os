# Business Profile (fictional)

The fictional business this system keeps the books for. Reused from the real Accounting AI demo's
fixture set for continuity, not invented for this repo. Everything here is fake.

## Oakline Lettings Ltd

A small UK residential lettings firm. It collects rent from tenants across a set of managed
properties, pays the contractors and suppliers that keep those properties running, and needs a
clean monthly close so the owner knows what came in, what went out, and what is still open.

| Field | Value |
|---|---|
| Name | Oakline Lettings Ltd |
| Type | Residential lettings (property management) |
| Units managed | 25 |
| Base currency | GBP |
| VAT registered | No |
| Period in the fixture | June 2026 |
| Approval threshold | GBP 500 (any single payment above this waits for the owner) |
| Owner | The operator, and the single approver for everything the system drafts |

The owner is not an accountant and does not want to become one. They want the month closed, the
odd problems surfaced, and anything risky held for a quick yes/no, not a system that quietly files
things on their behalf.

## Chart of accounts

Three groups, matching the demo fixture:

- **Income**: rent received, and any other money in (deposits held are not income).
- **Direct property costs**: the costs tied to a specific unit, repairs, maintenance,
  contractor work, materials.
- **Overheads**: costs that aren't tied to one unit, software, bank/payment fees, general admin.

Categorisation assigns each transaction to one of these, with a confidence score. The confidence
score, not the category itself, is what decides whether a row auto-posts or parks for review.

## Counterparties and tenants (the fixed cast)

The worked examples only ever use these. Do not invent new ones.

**Suppliers / contractors:**

- **J. Murphy Plumbing**: a plumber. Sent an invoice that matches an owner note; also the source
  of the duplicated GBP 240 payment in the reconcile pass.
- **Screwfix**: trade supplies. Source of the messy receipt whose property is unknown on intake.
- **B&Q**: DIY/materials. Source of the receipt that categorises at 62% confidence and parks for
  review, later corrected by the owner.
- **Apex Roofing**: roofing contractor. Sent a GBP 1,250 bill, above the GBP 500 threshold, held
  for approval.

**Tenants:**

- **Okafor, Patel, Adams** (Adams is "Liam", at 7 Willow Way): rent-paying tenants. One expected
  rent payment (GBP 1,075) is missing in the reconcile pass and triggers the gated chaser.

## The owner-facing surface

The owner sees a simple sheet and a short review queue. Underneath every clean-looking row is its
source link, its category, its confidence, its match status, its reason, and its next action. The
whole point of the system is that the simple surface never hides the working underneath it, which
is what `row-provenance` enforces.

## What this business is NOT

Not VAT-registered, so nothing in this repo files or computes a VAT return. Not a client-money
regulated setup for the purposes of this demo. The system never moves money, files anything, or
signs off the accounts, those are the owner's and their accountant's decisions. See the boundary
section in `CLAUDE.md`.
