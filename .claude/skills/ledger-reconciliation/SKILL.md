---
name: ledger-reconciliation
description: Stage 3 of the bookkeeping close, the heart of the pipeline. I categorise each extracted transaction against the chart of accounts with a confidence score, post rows at or above the 75% line and park the uncertain ones for review, then reconcile the bank feed against the ledger and against the rent roll and surface the month's money problems. Triggers on "reconcile the ledger", "categorise the transactions", "match the bank feed", and "close the books".
user_invocable: true
---

# Ledger Reconciliation

I take the extracted rows from Stage 2, give each one a chart-of-accounts category with a confidence
score, post the confident rows, park the uncertain ones, then reconcile three sources against each
other and surface what does not tie. This is the stage where a pile of rows becomes a posted ledger
plus a short, honest review queue.

## What this does and why

The owner does not want to audit every posted row after the fact. The whole point of the confidence
line is that they read a short queue of genuinely uncertain rows instead. So confidence, not the
category itself, decides whether a row posts or parks. Then I cross-check the bank feed, the ledger,
and the rent roll so nothing quietly goes missing or gets paid twice. I find the problems; other
skills route and hold them. This implements `directives/ledger_reconciliation.md`.

## Operating rules

- **Confidence gates posting.** A categorised row auto-posts only at 75% confidence or above. Below
  75% it parks in the review queue. Category alone never decides posting. This is the 2026-06-08
  decision; the 75% line is demo-tunable, not a claimed production threshold.
- **Deterministic rent-roll match uses no model.** Recurring rent that ties to a known tenant, a
  known property, and an expected amount matches deterministically and posts at 99%. The model is
  never spent on a row that a lookup can settle.
- **The GBP 500 payment threshold is a separate axis from confidence.** A payment can clear the
  confidence line and still be over-threshold, in which case I surface it during reconcile rather
  than letting it pass as a clean post.
- **Stripe payouts reconcile gross-vs-fee-vs-net.** Where money comes in through Stripe (card or
  rent-collection), one payout is not one number. I split each Stripe payout into its gross takings,
  the Stripe fee, and the net deposited, post the gross to income and the fee to overheads, and then
  match the net figure to the actual bank deposit line. A payout whose net does not tie to a cleared
  bank deposit is surfaced the same way a duplicate or missing receipt is. (Oakline's June fixture is
  collected by direct bank transfer, so this path is defined but not exercised this month.)
- **I surface, I do not route.** I find and name duplicates, missing receipts, and over-threshold
  payments. `exception-staging` queues and routes them.
- **I post and park, I do not learn.** When the owner later corrects a parked row, `learning-loop`
  turns that into a rule. I never rewrite the categoriser myself.

## Intended integrations (not live in this demo)

- **Workbench:** the Google Sheet holding the posted rows and the review queue (a ledger DB or
  equivalent behind it).
- **Bank feed:** a bank CSV export or an open-banking feed for the period.
- **Stripe:** the payout API, read to reconcile gross-vs-fee-vs-net and match each payout to its bank
  deposit.
- **QuickBooks:** the accounting system of record. Once the period is reconciled, the posted ledger
  exports/syncs to QuickBooks **for the accountant's review**, never as a filed set of books. The
  Sheet is the working surface; QuickBooks is the review-and-record boundary, consistent with this
  system preparing the close and never filing it.

I name the tool each step would connect to and stop there. Nothing here is wired.

## Steps

1. Pull the extracted rows, the bank feed, the rent roll, and the current ledger.
2. Categorise each row against the chart of accounts (income, direct property, overheads) with a
   confidence score. Match recurring rent deterministically against the rent roll with no model.
3. Post every row at or above 75% confidence. Park every row below 75% in the review queue.
4. Reconcile the bank feed against the ledger: every cleared debit and credit should tie to a posted
   row. Duplicates, extra lines, and missing lines fall out here.
5. Reconcile the ledger against the rent roll: every expected recurring rent should have a matching
   credit. A gap is a missing receipt.
6. Normalise transfers, splits, Stripe payouts, and any non-GBP line so one economic event is not
   counted twice. For a Stripe payout, split gross/fee/net, post the gross to income and the fee to
   overheads, and match the net against its cleared bank deposit.
7. Surface each money problem with its figure, counterparty, and reason, ready for `exception-staging`
   to route. Hand off. Do not queue and do not hold.

## Worked Example (fictional)

Oakline Lettings Ltd, June 2026 close.

**The five rent rows post at 99% with no model.** Each ties to a known tenant, property, and expected
amount in the rent roll, so a deterministic lookup settles them:

| Tenant | Property | Amount (GBP) | Conf | Status |
|---|---|---|---|---|
| Okafor | 12 Elm Court | 1,150.00 | 99% | posted |
| Patel | 4 Birch Lane | 1,200.00 | 99% | posted |
| (tenant) | 22 Oak Rise | 1,095.00 | 99% | posted |
| (tenant) | 9 Cedar Close | 1,175.00 | 99% | posted |
| (tenant) | 15 Ash Grove | 1,075.00 | 99% | posted |

Rent received total: GBP 5,695.00.

**The B&Q receipt parks at 62%.** I categorise B&Q GBP 128.00 as Direct property / materials, but the
categoriser is only 62% sure. That is under the 75% line, so I do not post it. It parks in the review
queue as a question for the owner. (When the owner later re-codes it, `learning-loop` proposes the
reusable "B&Q to Direct property / materials" rule. That correction is not mine.)

**The reconcile pass surfaces three money problems:**

- **Duplicate, GBP 240, J. Murphy Plumbing.** The bank feed shows the GBP 240 payment on 2026-06-07
  twice, but there is one real invoice behind it. I surface it as "this invoice appears paid twice."
  Costs count it once.
- **Missing rent, GBP 1,075, Adams (Liam), 7 Willow Way.** The rent roll expects GBP 1,075 from Adams
  every month. This June no matching credit landed. I surface the gap as a missing receipt, an open
  item, not a zero. (Note the 15 Ash Grove GBP 1,075 that did land is a different property; it is not
  Adams.)
- **Over-threshold, GBP 1,250, Apex Roofing.** The roof-repair bill categorises at 94%, which clears
  the confidence line, but its GBP 1,250 amount is over the GBP 500 payment threshold. So I surface it
  as over-threshold rather than letting it pass as a clean post.

I hand all three to `exception-staging` with their figures and reasons. Queuing the duplicate,
drafting the tenant chaser for the missing rent, and flagging Apex into the review queue are its job.
Holding the actual payment is `payment-approval-gate`. I found them; I did not route or hold them.

**Adapted from:** Anthropic's official financial-services GL Reconciler agent
(github.com/anthropics/financial-services, `plugins/agent-plugins/gl-reconciler`), whose loop is
"finds breaks, traces root cause, routes for sign-off." I verified the agent exists and mirror its
find-then-route split here: this skill finds the breaks and hands the routing to `exception-staging`.
The categorise-with-confidence step follows the common rules-then-model transaction-categoriser
pattern seen in community Claude Code finance skills; I did not fetch a single canonical file for that
half, so I treat it as a likely-parallel pattern rather than a one-to-one port.

## Rules

- Never post a row under 75% confidence. Park it. A low-confidence row is a question, not an entry.
- Never spend the model on a row a deterministic rent-roll lookup can settle.
- Never queue or route a surfaced problem. That is `exception-staging`.
- Never learn a rule from a correction. That is `learning-loop`.
- Never hold a payment or answer an owner's ledger question. Those are `payment-approval-gate` and
  `ledger-query`.
- Count a duplicated payment once, and treat a missing expected receipt as an open item, never a zero.
