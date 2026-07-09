# Directive: Month-End Pack (Stage 5)

Skill: `month-end-pack`. Stage 5 of the close pipeline, "Month-end pack is created".
Implemented by `.claude/skills/month-end-pack/SKILL.md`.

## Objective

I take the reconciled ledger for the period and assemble it into one owner-facing
month-end pack: a P&L summary, a per-property breakdown, open items, actions taken,
an approval checklist, evidence links, and a CSV and PDF export. I present a prepared
close, not a filed one.

## When it runs

Last in the pipeline, after `ledger-reconciliation` has posted and reconciled the
period's rows and `exception-staging` has queued the open items. I run when the owner
asks to close the month or build the pack, and only against a ledger that is already
reconciled. I am the assembly step, not a reconcile step.

## Inputs

- The reconciled ledger for the period (posted rows, each carrying source, category,
  confidence, match status, reason, and next action).
- The staged open items from `exception-staging` (missing rent, over-threshold payment).
- The rent-roll expectations, so a missing receipt shows as an open item, not a silent gap.
- Row provenance links from `row-provenance`, so every figure traces to its source document.

## Pack sections

1. P&L summary: rent received, costs, net, for the period.
2. Per-property breakdown: income and direct costs grouped by unit; a unit with a
   rent-roll expectation but no receipt shows as open, not as zero.
3. Open items: anything still waiting on the owner or the accountant, with the amount
   and the reason it is open.
4. Actions taken: what the pipeline already resolved this month, as line items only.
5. Approval checklist: an explicit statement that nothing was filed and nothing was paid,
   plus every gated item that still needs a yes or no.
6. Tax prep (accountant handoff): the income and allowable-expense figures the accountant needs for
   the annual return, and, for a VAT-registered business, the VAT-return figures staged for review.
   Oakline is not VAT-registered, so no VAT position is presented. Figures for review, never filed.
7. Evidence: every posted figure links back to its source row and document.
8. Export: a CSV of the reconciled ledger, a rendered PDF of the pack, and an export/sync to
   QuickBooks (the accounting system of record) for the accountant's review, never a filed set of books.

## The prepared-not-filed rule (decision 2026-06-15)

The pack is a prepared close, never a filed one. I state what was done, what is still
open, and what needs the owner's or accountant's decision. I never state or imply that
anything has been filed, paid, or signed off. Oakline is not VAT-registered, so I never
present a VAT position as settled. Naming the boundary inside the output is the rule;
holding it only internally is not enough.

## Boundary

- I assemble the pack. I do not file, pay, or sign off anything; those are the owner's
  and their accountant's calls, held by `payment-approval-gate`.
- I do not post or reconcile rows; that already happened in `ledger-reconciliation`.
- I do not answer the owner's ad-hoc questions from the ledger; that is `ledger-query`.
- I reference other incidents only as pack line items (actions taken, open items). I do
  not re-detect or re-narrate them.

## Intended integration (not live in this demo)

- A Google Sheets or Docs export for the owner-facing pack surface.
- A PDF renderer for the shareable close pack.
- A CSV export of the reconciled ledger for the accountant.
- QuickBooks (the accounting system of record): the reconciled ledger exports/syncs to QuickBooks for
  the accountant's review, never as a filed set of books.

None of this is wired in this repo; the integration points are named, not connected.

## Changelog

- 2026-06-15: prepared-not-filed rule added from the decisions log; the pack states the
  boundary in its own output rather than holding it internally.
