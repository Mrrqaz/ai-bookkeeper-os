# Directive: ledger-reconciliation

Stage 3 of the close pipeline, "Ledger gets reconciled." This is the heart of the pipeline. I take
the extracted rows, give each one a chart-of-accounts category with a confidence score, post the
confident rows and park the uncertain ones, then reconcile the bank feed against the ledger and
against the rent roll's recurring expectations. During that reconcile pass I surface the month's
money problems. I find and name them; I do not route them and I do not hold them.

## Objective

Turn a pile of extracted, uncategorised rows into a posted ledger plus a short review queue, and
surface every mismatch between what the bank feed shows, what the ledger holds, and what the rent
roll expects.

## When I run

After `document-extraction` has read the sources and produced rows with vendor, amount, date, and
whatever property context it could attach. I run before `exception-staging` (which routes what I
surface) and before `month-end-pack` (which assembles what I post).

## Inputs

- Extracted transaction rows from `document-extraction`: vendor, amount, date, property if known.
- The bank feed for the period: every debit and credit that actually cleared.
- The rent roll: the recurring per-property, per-tenant rent expectations.
- The chart of accounts: income, direct property costs, overheads.
- The current ledger store, so I match against what is already posted.

## Step 1: Categorise with a confidence score

For each row I assign one chart-of-accounts group and a confidence percentage. Recurring rent is
matched deterministically against the rent roll: a known tenant, a known property, an expected
amount. That match uses no model and posts at 99%. Messy cost rows get a model-scored category and
a real confidence number that reflects how sure the categoriser actually is.

## Step 2: Auto-post at or above 75%, park below it

A categorised row auto-posts only at 75% confidence or above. Below 75% it parks in the review
queue instead of posting. This is the 2026-06-08 decision: confidence gates posting, category alone
does not. A low-confidence row is a question, not an entry. The 75% line is demo-tunable, not a
claimed production threshold.

The GBP 500 payment threshold is a separate axis from confidence. A payment can clear the
confidence line and still be over-threshold; I surface that during reconcile rather than letting it
pass as a clean post.

## Step 3: Reconcile feed vs ledger vs rent roll

I match three ways:

- Bank feed against the ledger: every cleared debit and credit should tie to a posted row. Extra
  feed lines, missing feed lines, and duplicates show up here.
- Ledger against the rent roll: every recurring rent the roll expects should have a matching
  credit. A gap is a missing receipt, not a zero.
- Stripe payouts against the bank feed: each payout is split into gross takings, the Stripe fee, and
  the net deposited; the gross posts to income, the fee to overheads, and the net must tie to a
  cleared bank deposit. A payout whose net does not match a deposit is surfaced. (Oakline's June
  fixture is collected by direct bank transfer, so this path is defined but not exercised this month.)
- Transfers, splits, and any non-GBP line get normalised so one economic event is not counted twice.

## Step 4: Surface the money problems

During the reconcile pass I surface (I find and name, I do not queue and I do not hold):

- Duplicates: the same payment appearing twice in the feed against one real invoice.
- Missing expected receipts: a rent the roll expects that never landed.
- Over-threshold payments: any single payment above GBP 500.

Each surfaced problem carries its figure, its counterparty, and the reason it was flagged, ready for
`exception-staging` to route.

## Boundary

- I surface the three money problems; `exception-staging` queues and routes them. I find, it routes.
- I post rows and park rows; when the owner later corrects a parked row, `learning-loop` turns that
  correction into a reusable rule. I do the posting and parking; I never learn or rewrite the
  categoriser.
- I do not hold payments (that is `payment-approval-gate`) and I do not answer owner questions from
  the ledger (that is `ledger-query`).
- The unknown-property park on the Screwfix row is `document-extraction`'s call; I only post that row
  once its property is resolved upstream.

## Intended integrations (stated, not wired)

- Workbench: the Google Sheet holding the posted rows and the review queue (a ledger DB or
  equivalent behind it).
- The bank feed: a bank CSV export or an open-banking feed for the period.
- Stripe: the payout API, read to reconcile gross-vs-fee-vs-net and match each payout to its bank
  deposit.
- QuickBooks: the accounting system of record. The reconciled ledger exports/syncs to QuickBooks for
  the accountant's review, never as a filed set of books. The Sheet is the working surface;
  QuickBooks is the review-and-record boundary, consistent with preparing the close and never filing.

None of this is live in this repo. The skill names the tool it would connect to and stops there.
