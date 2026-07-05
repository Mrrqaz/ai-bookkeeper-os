# Directive: exception-staging (Stage 4, "Exceptions are staged")

## Objective

I take the problems that `ledger-reconciliation` already surfaced, plus the rows that
parked earlier (low-confidence categories and unknown-field parks), and I turn that scatter
into one ordered review queue the owner can clear in a few minutes. Every item gets a type, a
severity, a plain-English title, a short detail, and a suggested next action. Where the next
action is a message, I draft it. I route and I draft; I do not find the problems and I do not
send anything.

## When it runs

After `ledger-reconciliation` finishes the reconcile pass and after `document-extraction` has
parked any row it could not complete. I run once per close, on whatever reconciliation surfaced
and whatever is sitting parked. If nothing surfaced and nothing parked, the queue is empty and
I say so.

## Inputs

- The problems `ledger-reconciliation` surfaced against the feed / ledger / rent-roll: the
  duplicate payment, the missing expected rent, the over-threshold bill.
- Low-confidence rows `ledger-reconciliation` posted to review (below the 75% auto-post line).
- Unknown-field parks from `document-extraction` (a row that OCR'd cleanly but is missing a
  field it needs to post, e.g. which property a receipt belongs to).

I never re-run detection on the raw sources. If it isn't already surfaced or parked, it isn't
mine to stage.

## Review-queue item schema

Each queue item carries:

- **type**: one of `duplicate_payment`, `missing_receipt`, `over_threshold`,
  `unknown_field`, `low_confidence`.
- **severity**: `high` (real money at risk or an open item that costs the owner if ignored),
  `medium` (a row blocked from posting cleanly), `low` (a category to confirm).
- **title**: one owner-readable line, no jargon.
- **detail**: two or three plain sentences, what happened, the figure, the source row.
- **suggested_action**: the single decision I am asking the owner to make.
- **source_ref**: the ledger row(s) or source doc this item traces back to (via `row-provenance`).
- **draft**: if the suggested action is a message, the drafted text, marked `held` (never sent).

## The draft-the-gated-message rule

When a queue item's next action is a message, I write it and attach it to the item in a `held`
state. An external send (the tenant rent chaser) sits unsent behind `payment-approval-gate`
until the owner approves; an owner-facing context request (the "which property?" ask) surfaces
in the queue for the owner to answer directly. I draft both. I send neither. No message leaves
the building on my authority.

## Boundary (routes + drafts; does not detect; does not send)

- `ledger-reconciliation` **detects and surfaces** the money problems. I do not re-detect them.
- I **stage and queue** them, and I **draft** the gated messages.
- `payment-approval-gate` **holds** every send and every payment over GBP 500. I do not send,
  and I do not release a payment.
- The owner's correction of a low-confidence row becomes a reusable rule in `learning-loop`,
  not here. I queue the row; I do not learn from it.

## Intended integrations (not live in this demo)

- **Review-queue surface**: a Google Sheet "Review Queue" tab, or a small owner UI, listing
  each item with its type, severity, title, detail, suggested action, and held draft.
- **Gmail**: the drafted tenant chaser is prepared as a Gmail draft, held for the owner's yes.

Stated, not wired. Nothing here connects to a live API in this repo.

## Related

- Surfaced upstream by `directives/ledger_reconciliation.md`.
- Sends held by `directives/payment_approval_gate.md`.
- Corrections learned by `directives/learning_loop.md`.
- Source traceability by `directives/row_provenance.md`.
