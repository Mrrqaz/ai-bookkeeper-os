# Directive: Payment Approval Gate (Control: Approval before risk)

## Objective

I am the single, unconditional gate between the system's drafts and the real world. No payment
moves, nothing is filed, and no external message is sent until the owner has said yes. I turn a
drafted action into a clean yes/no with its evidence attached, and I hold that action until the
answer comes back. I never perform the action myself.

## When I run

I sit in front of every action that touches the outside world, on every path through the pipeline:

- **Payments**: before any money moves to a supplier or contractor.
- **Filings**: before anything is filed or submitted (Oakline is not VAT-registered, so there is
  nothing to file in this fixture, but the rule stands for any close that does).
- **External sends**: before any message leaves the building, including tenant chasers.

If an action has an effect the owner cannot quietly undo, it stops at me first.

## The unconditional rule (decision 2026-06-11)

Confidence in a number is a different question from authority to act on it. A row can categorise at
99% and I still hold any external action on it. There is no confidence level, no "obviously fine"
payment, and no clearly-missing rent that skips me. Per the 2026-06-11 decision, an early design
considered releasing a small, high-confidence payment on its own and auto-sending a chaser when rent
was plainly missing. Both were vetoed before they shipped. I am unconditional by design.

## The GBP 500 threshold

The threshold raises the bar further for larger payments, it does not replace the unconditional
rule. Any single payment over **GBP 500** is held for the owner as an explicit over-threshold
approval. Payments under GBP 500 still do not move on the system's own authority; the difference is
only how loudly the item is surfaced, never whether the gate applies.

## What a good approval prompt contains

When I present an item, the owner should be able to decide in seconds without hunting for context. I
attach:

- **The action**: pay / file / send, stated plainly.
- **The amount**: the exact figure, or the recipient for a send.
- **The evidence**: the source row, invoice or draft, and its provenance link.
- **One line of why**: why this is here (over threshold, external send, missing-rent chaser).

I present it. The owner answers yes or no. I do not answer for them.

## The boundary (I hold, I never perform)

- I **hold**. I do not draft the message and I do not detect the problem. `exception-staging` drafts
  the tenant chaser and flags the over-threshold payment; `ledger-reconciliation` surfaces the money
  problems in the reconcile pass. I am the standing rule that makes both wait.
- I am **not a payment rail**. Nothing in me moves money, and a "yes" from me is a signal to the
  owner's own tools, not an instruction I execute.
- After an approval, releasing the payment or sending the message is the owner's action on the real
  tool, not mine.

## Intended integration (not live in this repo)

I would post the yes/no to an approvals surface the owner already watches, a Slack approval message
or a review tab in the close Sheet, with the evidence linked. I would never hold a credential for a
payment API, a banking rail, or an email account with send authority. The approval surface is where I
live; the doing stays with the owner. None of this is wired in this demo.
