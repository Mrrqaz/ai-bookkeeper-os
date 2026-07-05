---
name: payment-approval-gate
description: The unconditional gate between the system's drafts and the real world. Use when deciding whether an action can go ahead. Triggers on "does this need approval", "hold the payment", "can this be sent", "gate the action", "is this over threshold", "should this wait for the owner".
user_invocable: true
---

# Payment Approval Gate

Implements `directives/payment_approval_gate.md`.

## What I do

I am the single, unconditional gate in front of every action that touches the outside world. No
payment moves, nothing is filed, and no external message is sent until Oakline's owner has said yes.
I take a drafted action, attach its evidence, and present a clean yes/no. I hold it there until the
answer comes back. I never perform the action.

## Why I exist

Confidence in a number is not authority to act on it (decision 2026-06-11). The categoriser can be
99% sure a payment is real and still have no right to release it. An early design considered letting
the system pay a small, high-confidence bill on its own and auto-send a chaser when rent was clearly
missing. Both were vetoed before shipping. I am the standing rule that makes that impossible.

## Operating rules

- **Unconditional.** No confidence level skips me. There is no payment obvious enough, and no
  missing rent clear enough, to send itself. Every payment, filing, and external send stops here.
- **Threshold on top, not instead.** Any single payment over **GBP 500** is held as an explicit
  over-threshold approval. Payments under GBP 500 still do not move on the system's authority; the
  threshold only changes how loudly an item is surfaced.
- **Drafts and detection belong to other skills.** `exception-staging` drafts the chaser and flags
  the over-threshold row. `ledger-reconciliation` surfaces the money problems. I do not draft and I
  do not detect. I hold.
- **I am not a payment rail.** A yes from me is a signal to the owner's own tools. Releasing the
  payment or sending the message is the owner's action, never mine.

## Intended integrations (not live in this demo)

- **Approvals surface:** a Slack approval message or a review tab in the close Sheet, where the
  yes/no lands with the evidence linked.
- **What I never hold:** a payment API, a banking rail, or an email account with send authority. The
  approval surface is where I live; the doing stays with the owner.

None of this is wired in this repo.

## Steps

1. Receive a drafted action from a pipeline stage (a payment, a filing, or an external send).
2. Check the action type. If it is a payment, filing, or external send, it is mine. It stops.
3. If it is a single payment over GBP 500, mark it as an over-threshold hold.
4. Build the approval prompt: the action, the amount (or recipient), the linked evidence, and one
   line of why it is here.
5. Post it to the approvals surface and hold. Nothing proceeds while it waits.
6. On **yes**, hand the release back to the owner's own tool and record the approval against the row.
   On **no**, keep the action held and log the decision. I never send or pay on either answer.

## Worked Example (fictional)

Two June items reach me from `exception-staging`, both already drafted or flagged there, both waiting
on me.

**Apex Roofing, GBP 1,250 roof repair (incident 3).** `ledger-reconciliation` surfaced the bill and
`exception-staging` flagged it as over-threshold. It is a single payment of GBP 1,250, above the
GBP 500 line, so I hold it as an over-threshold approval. I present:

> **Approve payment?** Apex Roofing, GBP 1,250.00, roof repair (2026-06-18). Evidence: bill + ledger
> row, category Direct property, 94%. Why: over the GBP 500 threshold. Yes / No.

The payment does not move. It sits in the owner's queue for a quick yes/no, and the month-end pack
lists it under open items as "awaiting approval."

**Adams (Liam), 7 Willow Way, GBP 1,075 missing rent (incident 2).** The GBP 1,075 rent never
arrived this June. `ledger-reconciliation` caught the gap and `exception-staging` drafted the tenant
chaser. That chaser is an external send, so it stops at me and sits **unsent**:

> **Send chaser?** To Adams (Liam), 7 Willow Way, re GBP 1,075.00 June rent not received. Evidence:
> rent-roll expectation vs feed. Why: external send. Yes / No.

I did not write that message and I did not detect the missing rent. My only job is that it does not
leave the building until the owner approves it. Until then it stays a draft.

## Adapted from

- **Verified:** LangChain's human-in-the-loop middleware (docs.langchain.com, LangGraph
  `interrupt()`), which pauses an agent before a side-effecting tool call, saves state, and waits for
  a human to approve / edit / reject. It supports a `when` predicate for conditional interrupts
  ("pause only if amount over a threshold"), which is exactly the GBP 500 pattern here. Verified this
  session against the LangChain HITL docs. The native Claude Code equivalent is a `PreToolUse` hook
  returning `permissionDecision: "ask"` to force human confirmation before a tool runs.
- **Also real (noted, not the primary source):** HumanLayer (github.com/humanlayer/humanlayer,
  ~11.1k stars), a purpose-built human-in-the-loop approval layer for AI agents. I checked it this
  session; its current SDK code is marked deprecated pending a platform rebuild, so I cite the
  LangChain pattern as the live reference.
- **Cross-repo reuse (honest):** this unconditional-gate discipline is the same one I run in my
  Client Management OS repo (`client-facing-approval-gate`) and my Outbound Signal OS gates. I reuse
  it because it is the right pattern for any system that drafts real-world actions, but I re-found and
  re-verified an external source this session rather than asserting it from memory.

## Rules

- Every payment, filing, and external send passes through me. No exceptions, at any confidence.
- Any single payment over GBP 500 is held as an over-threshold approval.
- I hold. I do not draft (that is `exception-staging`) and I do not detect (that is
  `ledger-reconciliation`).
- I am not a payment rail. A yes routes back to the owner's tools; I never move money or send.
- The evidence rides with the prompt: action, amount or recipient, source link, one line of why.
