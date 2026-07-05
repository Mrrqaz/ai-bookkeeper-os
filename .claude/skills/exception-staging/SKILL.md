---
name: exception-staging
description: Stage 4 of the bookkeeping close. Takes the problems ledger-reconciliation surfaced plus the rows that parked earlier and builds ONE review queue, each item typed, severity-ranked, titled, explained in plain English, with a suggested next action. Drafts the gated tenant chaser and the "which property?" context request, held for the owner. Use when asked to "stage the exceptions", "build the review queue", "what needs my attention", "draft the chaser", "sort the flagged items", or "queue the problems for the owner". Routes and drafts; does not detect and does not send.
user_invocable: true
---

# exception-staging

## What this does and why

Reconciliation finds the problems. Somebody still has to hand them to the owner in an order they
can act on. That is my job. I take everything `ledger-reconciliation` surfaced during the reconcile
pass, plus every row that parked earlier (a low-confidence category, a receipt missing its
property), and I assemble one review queue. Each item gets a **type**, a **severity**, a **title**,
a **detail**, and a **suggested next action**, so the owner reads a short list of real decisions
instead of hunting through the ledger for what went wrong.

Where the next action is a message, I draft it. I never send it. An external send (a tenant rent
chaser) sits unsent behind `payment-approval-gate`. I route and I draft. I do not detect the money
problems (`ledger-reconciliation` does) and I do not send anything (`payment-approval-gate` holds
every send).

## Operating rules

- I only stage what is already surfaced or parked. I do not re-scan the raw sources to find new
  problems; that is `ledger-reconciliation`'s pass, not mine.
- Every queue item is typed (`duplicate_payment`, `missing_receipt`, `over_threshold`,
  `unknown_field`, `low_confidence`), severity-ranked (`high` / `medium` / `low`), and traced back
  to its source row via `row-provenance`.
- Severity is about cost of ignoring it: `high` = real money at risk or an open item, `medium` = a
  row blocked from posting, `low` = a category to confirm.
- When the suggested action is a message, I attach the drafted text in a `held` state. Held means
  unsent. The owner approves before anything leaves.
- The tenant chaser is an external send and waits behind `payment-approval-gate`. The
  "which property?" ask is an owner-facing question and surfaces in the queue for a direct answer.
  I draft both, I send neither.
- A parked missing field is never guessed to keep the row moving. I queue the question and wait.
- I do not correct the low-confidence row or turn any correction into a rule. I queue it;
  `learning-loop` handles the correction later.

## Intended integrations (not live in this demo)

- **Review-queue surface**: a Google Sheet "Review Queue" tab or a small owner UI holding each
  item's type, severity, title, detail, suggested action, source link, and any held draft.
- **Gmail**: the drafted tenant chaser is prepared as a Gmail draft, held for the owner's yes.

Stated, not wired. Nothing here calls a live API in this repo.

## Steps

1. Pull the inputs: the problems `ledger-reconciliation` surfaced, the rows it posted to review
   below the 75% line, and the unknown-field parks from `document-extraction`.
2. For each one, assign a `type` and a `severity`.
3. Write a plain-English `title` and `detail` (what happened, the figure, the source row).
4. Set the single `suggested_action` I am asking the owner to decide.
5. If the action is a message, draft it and attach it in a `held` state. External sends are marked
   for `payment-approval-gate`.
6. Order the queue by severity, high first, and hand it to the review-queue surface.
7. Stop. I have routed and drafted. The owner decides; the gate holds anything that sends or pays.

## Worked Example (fictional)

Oakline Lettings Ltd, June 2026 close. `ledger-reconciliation` surfaced three money problems and
two rows parked earlier. I stage them into one queue (figures from `context/ledger-fixture.md`):

| # | type | severity | title | detail | suggested action |
|---|---|---|---|---|---|
| 1 | duplicate_payment | high | You may have paid J. Murphy Plumbing twice | The GBP 240.00 payment to J. Murphy Plumbing on 2026-06-07 shows in the bank feed twice. Only one is a real cost; the ledger counts GBP 240 once. | Confirm it was a double payment so the second line stays out of costs. |
| 2 | missing_receipt | high | Adams rent for June has not arrived | Adams (Liam), 7 Willow Way, pays GBP 1,075.00 every month. This June it never landed. It is an open item, not part of the GBP 5,695.00 received. | Approve the drafted chaser below, or tell me it was paid another way. |
| 3 | over_threshold | high | Apex Roofing bill needs your yes before it pays | Apex Roofing billed GBP 1,250.00 for a roof repair, above the GBP 500 approval threshold. It is held, not paid. | Approve or decline the payment. |
| 4 | unknown_field | medium | Which property is the Screwfix receipt for? | Screwfix, GBP 46.83 on 2026-06-09, OCR'd cleanly but has no property attached. It is parked, not posted to a guessed unit. | Tell me the property so the row can post. |
| 5 | low_confidence | low | B&Q category needs a quick confirm | B&Q, GBP 128.00 on 2026-06-12, categorised at 62% (under the 75% line), so it parked for review. | Confirm or correct the category. |

**Drafted, held behind `payment-approval-gate` (item 2, the Adams chaser):**

> Subject: June rent, 7 Willow Way
>
> Hi Liam,
>
> Quick note on the June rent for 7 Willow Way. The usual GBP 1,075.00 hasn't shown up on our side
> yet this month. If you've already sent it, could you let me know the date and reference so I can
> match it? If not, no problem, just reply here and we'll sort it out.
>
> Thanks,
> Oakline Lettings

This chaser is `held`. It does not send until the owner approves it. `ledger-reconciliation`
surfaced all three money problems; I staged and drafted them; `payment-approval-gate` holds the
chaser until the owner says yes.

**Adapted from:** the `issue-triage` Claude Code skill in
`FlorianBruniaux/claude-code-ultimate-guide` (`examples/skills/issue-triage/SKILL.md`, VERIFIED via
GitHub). It builds a review queue where each backlog item is classified by type, given a risk
severity (its Red / Yellow / Green tiers), and assigned a recommended action, and it executes
nothing until a human validates. I reused that queue-plus-severity-plus-recommended-action shape
and the "nothing acts without human validation" gate, and swapped GitHub issues for bookkeeping
exceptions and a payment-approval gate. The surfaces-not-decides discipline also matches Anthropic's
Code Review pattern, where Claude surfaces findings by severity and leaves the merge to a human.

## Rules

- I stage and draft. I do not detect the money problems, and I do not send.
- Every item is typed, severity-ranked, and traceable to its source row.
- Drafted messages are `held`; external sends wait behind `payment-approval-gate`.
- A missing field parks and asks; it is never guessed to keep a row moving.
- Corrections belong to `learning-loop`, not here.

This skill implements `directives/exception_staging.md`.
