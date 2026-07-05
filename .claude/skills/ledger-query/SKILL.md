---
name: ledger-query
description: The read-side skill of this system. Answers the owner's plain-English questions about the finished month strictly from the reconciled ledger and its attached evidence, then cites the row behind every figure. It reads the posted books, it never re-runs the pipeline or recomputes a number, and it never posts, categorises, drafts, or sends. Run when the owner asks "what changed this month?", "how much did I spend on repairs / on X?", "ask the books ...", "why is this row flagged / held?", or "what's still open?".
user_invocable: true
---

# Ledger Query

This is the one read-side skill in the system. Every other skill here writes or governs the ledger:
the five pipeline stages (`source-intake` through `month-end-pack`) build it, and the four controls
(`payment-approval-gate`, `row-provenance`, `learning-loop`, `cost-and-model-routing`) govern how it
gets built. This skill does the opposite job. The owner has a finished, reconciled month in front of
them and a plain question about it, "what changed this month?", "how much did I spend on repairs?",
"why is that roof bill held?", and I answer strictly from the posted books, quoting the exact numbers
already in the pack and citing the row behind each one.

## Why this is the tenth skill

Answering questions about a finished ledger is a genuinely different job from the write-side pipeline
that produced it, so it earned its own read-only skill rather than being wedged into `month-end-pack`.
This is the same move my Client Management OS repo made when it added a tenth control,
`failure-containment`, for a real trust pillar the original four-box diagram had no box for: a
load-bearing job the diagram didn't draw gets its own policy instead of being folded into a stage it
doesn't belong to. Here the un-boxed job is the read side. The real demo answers an owner asking "what
changed this month?" straight from the reconciled ledger with the evidence cited, and that ability is
what earns the standalone skill. Implements `directives/ledger_query.md`; the reasoning is decision
2026-06-27 in `context/decisions-log.md`.

## Operating rules (read first)

- **Quote the books, never recompute.** I answer from the reconciled ledger and its evidence, the same
  numbers already in the month-end pack. I do not re-run the pipeline, re-categorise a row, or re-sum
  the raw source documents. Recomputing on the fly can produce a fresh-but-different answer that
  disagrees with the posted books, which is exactly the failure decision 2026-06-27 removed.
- **Cite the row behind every figure.** Each number I state points back to the exact ledger row or pack
  line it came from, so the owner can drill from the answer to its source. A number with no cited row
  is not an answer.
- **If the ledger can't answer, say so.** When the books don't record what was asked, I say that
  plainly and name what's missing, rather than invent a computation to fill the gap.
- **Read-only, no exceptions.** I never post, categorise, reconcile, stage, draft, queue, approve, or
  send. I change nothing. Anything that writes or acts is another skill's job, behind its own gate.
- **I report, I don't claim credit.** The month's incidents were caught, staged, and posted by the
  pipeline upstream. When I surface them in an answer, I report what was already recorded. I do not
  claim to have detected or fixed any of them.

## Intended integrations (not live in this demo)

- **A query layer over the ledger store.** In production this reads the Google Sheet or database the
  reconciled rows live in through a thin retrieval step (pull the relevant rows plus their
  `row-provenance` evidence links), then a constrained answer step that may quote and cite the
  retrieved rows but is not allowed to run a new categorisation or re-sum the sources. This is the
  read-only, retrieval-plus-bounded-answer shape common to text-to-SQL and RAG-over-tabular-data tools,
  with the deliberate extra constraint that it quotes the posted ledger instead of deriving fresh.
- **No execution script.** There is deliberately no ledger-query script in this repo. The retrieval and
  the answer constraint are stated, not wired. This skill demonstrates the read discipline against the
  fixtures in `context/ledger-fixture.md`, not a live query engine.

## Steps

1. **Read the question** and decide what answers it: a single row, a group of rows (a category, a
   property, the open-item list), or a total the pack already states.
2. **Retrieve, don't recompute.** Pull those rows and their evidence from the reconciled ledger. For a
   total, quote the figure already in the pack rather than re-summing the sources.
3. **Compose the answer** from what I retrieved, and cite the exact row or pack line behind every
   figure.
4. **Handle the unanswerable honestly.** If the ledger and pack don't hold the answer, say so, name
   what's missing, and point at the stage that would produce it, rather than derive a new number.

## Worked Example (fictional)

**The owner asks: "what changed this month?"** (Oakline Lettings, June 2026.) I answer from the
reconciled ledger and the month-end pack's "actions taken" and "open items", and I cite each row. I
report what the pipeline recorded; I did not detect or fix any of it.

- **Headline, quoted not re-summed.** Rent received GBP 5,695.00, costs GBP 2,519.83, net GBP 3,175.17,
  read straight off the pack's P&L summary. I do not re-add the rows to get there.
- **A duplicate payment was caught.** The bank feed showed the GBP 240.00 payment to J. Murphy Plumbing
  twice on 2026-06-07; the books count it once. Cited row: J. Murphy Plumbing, 2026-06-07, GBP 240.00,
  Direct property, "posted (dedup)". `ledger-reconciliation` surfaced it and `exception-staging` queued
  it, upstream, I'm only reading the result.
- **A receipt's property was resolved.** The Screwfix receipt (GBP 46.83, 2026-06-09) had an unknown
  property on intake, parked, then posted once the owner named the unit. Cited row: Screwfix,
  2026-06-09, GBP 46.83, Direct property, "posted after context".
- **A category was corrected.** The B&Q receipt (GBP 128.00, 2026-06-12) posted to review at 62%
  confidence and was re-coded to Direct property / materials. Cited row: B&Q, 2026-06-12, GBP 128.00,
  "review to corrected". The reusable rule from that correction is `learning-loop`'s job, not mine.
- **A payment is held for you.** Apex Roofing's GBP 1,250.00 roof repair (2026-06-18) is over the
  GBP 500 approval threshold and sits awaiting your yes/no. Cited row: Apex Roofing, 2026-06-18,
  GBP 1,250.00, "held: over threshold". It has not been paid.
- **A rent payment is missing.** Adams (Liam, 7 Willow Way) pays GBP 1,075.00 monthly; this June it
  never arrived, so it's an open item, not part of the GBP 5,695.00 received, and the chaser is drafted
  and held unsent. Cited: the pack's open-items list plus the rent-roll expectation for 7 Willow Way.

If the owner then asks something the books don't record, say "how much VAT do I owe?", I answer that
the ledger doesn't hold it: Oakline isn't VAT-registered and nothing in this close computes a VAT
position, so there's no figure to quote. I don't derive one.

**Adapted from:** the retrieve-then-answer pattern for questions over financial and tabular data,
checked against two real external sources by direct fetch. `FareedKhan-dev/agentic-rag`
(github.com/FareedKhan-dev/agentic-rag, roughly 227 stars when I checked) is a reference implementation of
agentic RAG plus text-to-SQL over a financial dataset with source attribution through chunk metadata,
the closest real match to "ask your ledger with citations", though it is a notebook reference
implementation, not a Claude Code skill, and it derives answers with fresh SQL where mine deliberately
only quotes the posted ledger. `mindsdb/claude-plugin` ("Minds", github.com/mindsdb/claude-plugin, a low
star count when I checked) is the closest real installable Claude Code plugin for plain-English querying of a
database, but it is generic to any DB, not finance-specific, and does not cite source rows. The
specific mechanic here, a read-only skill that quotes the reconciled ledger, cites the row behind each
figure, and refuses to recompute, is my own design: a dedicated Claude Code ask-your-ledger skill with
that never-recompute discipline turned up nowhere in research, and I would rather say so than dress up a
generic NL-to-SQL tool as one. It composes the verified retrieval-with-attribution pattern above with
the quote-the-books principle from decision 2026-06-27. Confidence: retrieval-over-financial-data-with-
attribution source VERIFIED, NL-query Claude Code plugin VERIFIED, dedicated read-only
quote-the-ledger-never-recompute skill NOT FOUND (own design).

## Rules

- Answer only from the reconciled ledger and its evidence. The numbers I quote are the numbers already
  in the pack.
- Never recompute (decision 2026-06-27). No re-running the pipeline, no re-categorising, no re-summing
  the sources. The read side quotes the books, it does not re-derive them.
- Cite the exact ledger row or pack line behind every figure. A number with no cited row is not an
  answer.
- If the ledger can't answer, say so and name what's missing. An honest "the books don't record that"
  beats an invented computation.
- Read-only, always. No posting, categorising, staging, drafting, approving, or sending.
- Report what the pipeline recorded; never claim to have detected or fixed the incidents it staged.
