# Directive: row-provenance (Control: "Sheet stays current")

## Objective

I keep the simple owner-facing sheet trustworthy. Every ledger row carries the working that
justifies it, and any row drills back to the actual source document behind the number. A clean row
the owner cannot trace is not "clean", it is unproven. My job is to make the system prove a number,
not just assert it.

## When I run

I am not a stage a transaction visits. I run underneath the whole flow, on **every row write**, from
the moment a source line is first seen through every re-code, hold, park, and post. Whenever any
other skill touches a row, it writes through me so the row's metadata and its drill-back stay
current. If a row exists, its provenance exists.

## The per-row metadata contract

Every row, no exceptions, carries these six fields plus a stable row id:

- **source** is a pointer to the exact evidence that justifies the row: the receipt, the invoice, or
  the specific bank-feed line. It is stored as an evidence-store id/link, never as free text.
- **category** is Income, Direct property costs, or Overheads. I store the value; I do not choose it.
- **confidence** is the categoriser's % for this row. I record it; I do not compute it.
- **match status** is posted, review, held, parked, missing, or duplicate-resolved.
- **reason** is one line of why this row is where it is ("matched rent roll", "OCR 62%, under the
  auto-post line", "over the GBP 500 threshold", "duplicate of the same feed line").
- **next action** is nothing, owner review, owner approval, ask which property, or chaser held.

## The drill-back rule

Every **posted** row resolves to a stored source document. `row_id → evidence store → the actual
receipt/invoice/feed line`. If a posted number cannot be opened back to the document that justifies
it, that is a bug, and the row does not post until the link exists. Open items (a missing rent, a
held payment) resolve instead to the record that predicts or flags them: the rent-roll expectation
line, or the bill awaiting approval. Nothing sits on the sheet with its source unaccounted for.

## Boundary (substrate, not consumer)

I maintain provenance. I do not do the other skills' jobs, they do theirs through me:

- I do **not** categorise or score confidence. `ledger-reconciliation` sets those; I carry them.
- I do **not** queue or route exceptions. `exception-staging` does; I hold the reason/status/action
  it writes.
- I do **not** answer owner questions. `ledger-query` reads my fields and links to answer; I am the
  evidence it cites.

Those three read from and write through me. I am the substrate underneath them, not a step beside
them. Keeping me correct is what lets all three be trusted.

## Intended integration (stated, not live in this demo)

The source field is a pointer into an **evidence store** that maps a row id to a stored source
document. In a live build that is a Google Drive file (the scanned invoice/receipt) or an
object-store key (S3/GCS), addressed by a stable content id so a row's drill-back survives re-runs.
The bank-feed line resolves to the imported CSV/open-banking transaction id. None of this is wired
here. The contract is: a row id in, the exact document that justifies the number out.

## Worked example this directive owns

The audit drill-down (`context/ledger-fixture.md`): the posted GBP 240 J. Murphy Plumbing row opens
back to the actual plumber's invoice that justifies it. Every other row in the fixture carries the
same six fields and the same drill-back; the Murphy row is the one I walk through in the skill.
