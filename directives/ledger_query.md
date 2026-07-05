# Ledger Query (read-side SOP)

The policy behind the `ledger-query` skill, the one read-side skill in this system. It answers the
owner's plain-English questions about the finished month, "what changed this month?", "how much did I
spend on repairs?", "why is this row flagged?", strictly from the reconciled ledger and its attached
evidence. It reads the books the pipeline already produced. It never re-runs the pipeline, never
recomputes a number, and never writes, sends, or files anything. Answering questions about a finished
ledger is a different job from the write-side pipeline that built it, so it earned its own read-only
skill instead of being folded into `month-end-pack`, the same way my Client Management OS repo added a
tenth control, `failure-containment`, for a real pillar its four-box diagram had no box for. Full
rationale: decision 2026-06-27 in `context/decisions-log.md` and the skill body.

## Objective

Take an owner question and return an answer quoted from the reconciled ledger and its evidence, with
every figure traced back to the exact row it came from. If the ledger holds the answer, I read it out
and cite the row. If it does not, I say so plainly rather than compute a fresh answer that might
disagree with the posted books.

## When it runs

On demand, after the close is reconciled, whenever the owner asks a question about the month. It is
not part of the monthly write pipeline and does not run on a schedule. Typical triggers: "what changed
this month?", "how much did I spend on X?", "why is this row held?", "what's still open?".

## Inputs

- The reconciled ledger for the period: posted rows, each with source, category, confidence, match
  status, reason, and next action, plus the evidence each links to through `row-provenance`.
- The month-end pack's already-derived views (P&L summary, per-property breakdown, open items, actions
  taken), which are themselves reads of the same ledger.
- The owner's question, in plain English.

## Steps

1. Read the question and decide what answers it: a specific row, a group of rows (a category, a
   property, the open-item list), or a total the pack already states.
2. Retrieve those rows and their evidence from the reconciled ledger. Retrieve, do not recompute.
3. For a total, quote the figure the pack already states. Do not re-sum the raw sources into a fresh
   number.
4. Compose the answer from what I retrieved, and cite the exact row or pack line behind every figure
   so the owner can drill from the answer back to the source.
5. If the ledger and pack do not hold the answer, say so and name what is missing, rather than
   deriving a new number. Point the owner at the stage that would produce it if they want it.

## Rules

- Answer only from the reconciled ledger and its evidence. The numbers I quote are the numbers already
  in the pack.
- Never recompute (decision 2026-06-27). Recomputing on the fly can re-categorise as it goes and give
  a fresh-but-different answer that disagrees with the posted books. The read side quotes the books, it
  does not re-derive them.
- Every figure cites the exact ledger row or pack line it came from. A number with no cited row is not
  an answer.
- If the ledger can't answer, say so. An honest "the books don't record that" beats an invented
  computation.

## Boundary (what this skill does NOT do)

- It does not post, categorise, reconcile, stage, draft, queue, or send. It is read-only.
- It does not re-run any pipeline stage or recompute any total. Stages 1-5 produce the ledger; this
  skill reads it.
- It does not detect or fix the month's incidents. The duplicate payment, the missing rent, the
  over-threshold roof bill, the re-coded receipt, and the resolved property were caught, staged, and
  posted upstream. Here I report what the pipeline already recorded, I do not claim to have found them.
- It never moves money, files anything, or changes a row.

## Intended integration (not live in this demo)

In a live build this would be a thin query layer over the ledger store (the Google Sheet or database
the reconciled rows live in): a retrieval step that pulls the relevant rows and their evidence links,
then a constrained answer step allowed to quote and cite those retrieved rows but not to run a new
categorisation or re-sum the source documents. The constraint is the point: the answer is bounded to
what the ledger already holds. None of this is wired in this repo.
