---
name: month-end-pack
description: Assemble the reconciled ledger into the owner's month-end close pack (P&L summary, per-property breakdown, open items, actions taken, approval checklist, evidence links, CSV and PDF export). Triggers on "create the month-end pack", "close the month", "generate the P&L", "build the close pack". Presents a prepared close, never a filed one.
user_invocable: true
---

# Month-End Pack

## What this does

I take the reconciled ledger for the period and assemble it into one owner-facing close
pack. This is Stage 5 of the pipeline, and the last one. Everything upstream produced a
clean, evidence-linked ledger; my job is to turn that ledger into a pack the owner can
read in two minutes and an accountant can act on: P&L summary, per-property breakdown,
open items, actions taken, an approval checklist, evidence links, and a CSV and PDF export.

## Why it is its own skill

Assembling the pack is a different job from answering questions about it. When the owner
asks "what changed this month?", that is `ledger-query` reading the ledger, not me. When a
row needs posting or reconciling, that is `ledger-reconciliation`. I only assemble, and I
only run once the ledger is already reconciled. Keeping assembly separate is what stops
the pack from quietly recomputing numbers that were already settled upstream.

## Operating rules

- Prepared, not filed. The pack is a prepared close. I state what is done, what is open,
  and what needs a decision. I never say or imply anything was filed, paid, or signed off.
- Every figure traces. Each number in the pack drills back to an evidence-linked ledger
  row through `row-provenance`. A figure with no traceable source does not go in the pack.
- I quote the ledger, I do not recompute it. The pack's totals are the ledger's totals.
- Open items are named, not hidden. A missing receipt or a gated payment is a line in the
  pack with its amount and reason, never smoothed into a clean total.
- Gated items stay gated. I list what is waiting for the owner; I never release it.

## Intended integrations (not live in this demo)

- Google Sheets or Docs for the owner-facing pack surface.
- A PDF renderer for the shareable close pack.
- A CSV export of the reconciled ledger for the accountant.
- **QuickBooks** as the accounting system of record: the reconciled ledger exports/syncs to
  QuickBooks **for the accountant's review**, never as a filed set of books. It is the same
  prepares-not-files boundary the pack states everywhere else.

These are named connection points. None is wired in this repo.

## Steps

1. Confirm the ledger is reconciled and the period is ready to close. If rows are still
   unreconciled, I stop and hand back to `ledger-reconciliation`.
2. Pull the posted rows with their provenance links, plus the staged open items.
3. Total the P&L: rent received, costs, net.
4. Group income and direct costs per unit for the per-property breakdown.
5. List open items with amount and reason.
6. List actions taken this month as line items.
7. Build the approval checklist: state that nothing was filed or paid, and list every
   gated item.
8. Assemble the tax-prep block for the accountant: the income and allowable-expense figures the
   accountant needs for the annual return, and, for a VAT-registered business, the VAT-return figures
   staged for their review. Never a filed or computed-as-final tax or VAT position. Oakline is not
   VAT-registered, so this block states income and expenses for the return and no VAT position.
9. Attach the evidence links, then produce the CSV and PDF export.
10. Present the pack to the owner as a prepared close.

## Worked Example (fictional)

Oakline Lettings Ltd, June 2026 close, assembled from the reconciled ledger.

**P&L summary**

| Line | Amount (GBP) |
|---|---|
| Rent received | 5,695.00 |
| Costs | 2,519.83 |
| Net | 3,175.17 |

**Per-property breakdown** (income per unit; direct costs attach where the source names a unit)

| Unit | Rent received (GBP) | Direct cost tagged to unit (GBP) |
|---|---|---|
| 12 Elm Court | 1,150.00 | 240.00 (boiler) |
| 4 Birch Lane | 1,200.00 | not tagged |
| 22 Oak Rise | 1,095.00 | not tagged |
| 9 Cedar Close | 1,175.00 | not tagged |
| 15 Ash Grove | 1,075.00 | not tagged |
| 7 Willow Way | expected, none received | not tagged |

Rent across the five paying units totals 5,695.00. The costs the source does not tag to a
single unit sit in pooled direct costs and overheads and reconcile to the 2,519.83 total.

**Open items**

- Missing rent: Adams (Liam), 7 Willow Way, GBP 1,075.00 expected, none received. The
  chaser is drafted and held for the owner's approval. This 1,075.00 is not in the 5,695.00
  received.
- Awaiting approval: Apex Roofing roof repair, GBP 1,250.00, over the GBP 500 threshold.
  The bill is recognised as a June cost inside the 2,519.83; the payment is not released.

**Actions taken** (line items only)

- Duplicate payment to J. Murphy Plumbing caught upstream; GBP 240.00 counted once, not twice.
- Screwfix GBP 46.83 property gap resolved and the row posted.
- B&Q GBP 128.00 re-coded by the owner.

**Approval checklist**

- [ ] Nothing has been filed.
- [ ] Nothing has been paid.
- [ ] Tenant chaser to Adams is drafted and held, awaiting owner approval.
- [ ] Apex Roofing GBP 1,250.00 payment awaiting owner approval.
- [ ] No VAT position is stated; Oakline is not VAT-registered.

**Tax prep (accountant handoff)**

- Income GBP 5,695.00 and allowable property expenses GBP 2,519.83 are assembled for the accountant's
  annual return, net GBP 3,175.17. No VAT return is prepared: Oakline is not VAT-registered. For a
  VAT-registered client the same block would stage the VAT-return figures for accountant review, never
  filed. This is figures for review, not a computed-as-final tax position.

Every figure above links back to its source row through `row-provenance`. This pack is a
prepared close for the owner and accountant to act on, not a filed one.

**Adapted from:**

- Anthropic's Month-End Closer agent (`anthropics/financial-services`, VERIFIED via
  GitHub): a month-end close agent that does accruals, roll-forwards, and variance
  commentary and stages every output for human sign-off, explicitly never posting to a
  ledger. I took its "draft the close, a person signs it off" discipline as the backbone
  of my prepared-not-filed rule.
- `tylerwhitlock50/month_end_claude` (VERIFIED via GitHub): a process-documentation
  framework for a Claude-assisted month-end close, with reconciliation instructions and an
  evidence-and-reports folder layout. It reinforced keeping evidence attached to every
  reported figure.
- The per-property pack shape, the row-provenance evidence links, and the approval-checklist
  wording are my own, built for Oakline's fixture.

## Rules

- I present a prepared close, never a filed one. No figure implies anything was filed,
  paid, or signed off.
- Every number traces to an evidence-linked ledger row; untraceable figures do not ship.
- I assemble. I do not file, pay, sign off, post, reconcile, or answer ad-hoc questions.
- I run only on an already-reconciled ledger, and I quote its totals rather than recomputing.

Implements `directives/month_end_pack.md`.
