---
name: row-provenance
description: The provenance substrate that keeps the owner-facing sheet trustworthy. Every ledger row carries its source, category, confidence, match status, reason, and next action, and drills back to the actual receipt, invoice, or bank-feed line behind the number. Invoke when someone says "show me the source", "why is this row here", "drill into this transaction", or "prove this number". Maintains provenance only; it does not categorise, queue, or answer questions.
user_invocable: true
---

# row-provenance

## What this is and why it exists

I keep the simple owner-facing sheet honest. Under every clean-looking row sits its source, its
category, its confidence, its match status, its reason, and its next action, and any row opens back
to the actual document that justifies the number. I am how the system **proves** a number instead of
just asserting one. A number with no traceable source is a bug, not a row. The whole point of the
system is that the simple surface never hides the working underneath it, and holding that is my one
job.

## Operating rules

- I run on **every row write**, underneath the whole flow, not as a stage a transaction visits.
- Every row carries six fields plus a stable row id: **source, category, confidence, match status,
  reason, next action**.
- **source** is a pointer to real evidence (a receipt, invoice, or specific feed line), never free
  text.
- A **posted** row must resolve to a stored source document, or it does not post.
- I record category and confidence; I never set them. `ledger-reconciliation` does.
- I hold the reason, status, and next action; I never route them. `exception-staging` does.
- I am the evidence a question is answered from; I never answer it. `ledger-query` does.
- If a drill-back link is missing or broken, I surface it as a provenance bug. I never invent a
  plausible-looking source to fill the gap.

## Intended integrations (not live in this demo)

- **Evidence store**: the source field points into a store that maps a row id to a stored document,
  a Google Drive file or an object-store key (S3/GCS) addressed by a stable content id, so the
  drill-back survives re-runs.
- **Bank feed**: a posted feed row resolves to the imported CSV / open-banking transaction id.
- Nothing here is wired. The contract is: a row id in, the exact document that justifies the number
  out.

## Steps

1. On any row write, confirm the six fields and the row id are present. If the source pointer is
   empty on a row that wants to post, block the post until the link exists.
2. Resolve **source** to an evidence-store id (Drive file, object key, or feed transaction id), not
   a description.
3. Keep the fields current as other skills re-code, hold, park, or post the row, so the metadata
   always reflects the row's live state.
4. On a drill request ("show me the source", "prove this number"), take the row id, look up the
   evidence store, and return the stored document alongside the six fields.
5. If the link resolves to nothing, report a provenance bug on that row id. Do not fabricate.

## Worked Example (fictional)

The owner points at one posted cost on the June sheet for Oakline Lettings Ltd and asks, *"drill into
this transaction, prove this GBP 240."*

The row on the sheet reads simply: `2026-06-07 · J. Murphy Plumbing · GBP 240.00`. I open its
provenance record:

- **source** → the J. Murphy Plumbing invoice for the 12 Elm Court boiler job (evidence-store id),
  plus the single retained bank-feed line. The feed showed this GBP 240 payment **twice** on
  2026-06-07; only one is a real cost.
- **category** → Direct property costs (set by `ledger-reconciliation`, carried by me).
- **confidence** → 96%.
- **match status** → posted, duplicate-resolved (counted once, not twice; the duplicate was
  surfaced by `ledger-reconciliation`, recorded here).
- **reason** → "invoice matches the owner's note; the second identical 2026-06-07 feed line was
  dropped as a duplicate."
- **next action** → nothing; it posted above the auto-post line.

The drill-back: `row_id → evidence store → the Murphy invoice`. The GBP 240 on the sheet opens
straight to the plumber's invoice that justifies it, and the owner can see the duplicate was caught,
not paid twice. Every other row in the fixture, the 99% rent lines, the parked Screwfix receipt, the
held Apex Roofing bill, carries the same six fields and the same drill-back. The Murphy row is just
the one I walk through.

**Adapted from:** [audit-flow](https://github.com/ArunJRK/audit-flow) (ArunJRK, MIT, ~13 stars),
a VERIFIED Claude Code skill for system-flow tracing. It records every traced step in SQLite with a
**source reference** (file location) and links findings back to the exact step via `tuple_refs`,
so any observation resolves to where it came from. I adapt that one mechanic, *every step keeps a
source reference and any finding drills back to it*, into *every ledger row keeps a source link and
drills back to its source document*. A secondary discipline, "a claim must cite its exact source",
mirrors [claude-audit](https://github.com/itsmesherry/claude-audit) (itsmesherry, ~9 stars), which
requires every finding to carry a `file:line + snippet`, though that one is an npm package that uses
Claude, not a Claude Code skill. Neither tool is a ledger tool; the provenance-as-substrate idea is
what carries over.

## Rules

- Implements `directives/row_provenance.md`.
- I maintain provenance. I do not categorise (`ledger-reconciliation`), queue (`exception-staging`),
  or answer questions (`ledger-query`). Those three read from and write through me.
- Every posted row resolves to a stored source document. No source, no post.
- A missing or broken link is a reported bug, never a fabricated source.
- The metadata is the row's live state, not a snapshot; it stays current on every write.
