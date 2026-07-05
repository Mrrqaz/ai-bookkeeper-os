# Decisions Log (fictional, seeded)

Six fictional decisions showing how the skills below actually get used and corrected in practice.
Dates are illustrative, not real Autoage history.

## 2026-06-08: Auto-post line at 75%, below it parks not posts

**What happened:** the first cut posted every categorised row regardless of confidence, then let
the owner fix wrong ones after the fact. The owner spent the close hunting for quietly-miscategorised
rows that had already posted, which is exactly the work the system was meant to remove.

**Fix:** a categorised row auto-posts only at 75% confidence or above. Below that it parks in the
review queue (B&Q at 62% is the fixture's example). The owner reviews a short queue of genuinely
uncertain rows instead of auditing everything after the fact.

**Rule extracted:** confidence gates posting, category alone does not. A low-confidence row is a
question, not an entry. Encoded in `directives/ledger_reconciliation.md` and
`executions/categorize_transaction.py`. The 75% number is demo-tunable, not a claimed production
threshold.

## 2026-06-11: No payment moves, no filing, no external send, at any confidence

**What happened:** an early design considered letting the system release a small, high-confidence,
already-approved-looking payment on its own, and auto-send a tenant chaser when rent was clearly
missing. It got vetoed before it shipped.

**Fix:** no payment moves, nothing is filed, and no message leaves the building without the owner's
explicit yes, no matter how confident the system is. `payment-approval-gate` is unconditional. The
GBP 500 threshold raises the bar further for larger payments, but even under it, the system drafts
and holds, it does not send.

**Rule extracted:** confidence in a number is a different question from authority to act on it.
Encoded in `directives/payment_approval_gate.md`.

## 2026-06-15: The system prepares the close, a human files it

**What happened:** it would have been easy to have `month-end-pack` present the P&L as "done" and
imply the VAT position was settled, since all the numbers were right there. Oakline isn't even
VAT-registered, but the instinct to over-claim finality was the real problem.

**Fix:** the pack is explicitly a *prepared* close, not a filed one. It lists what was done, what is
still open, and what needs the owner's or accountant's decision. It never states or implies that
anything has been filed, paid, or signed off. Bookkeeping gets the numbers clean; accounting sign-off
is a person's call.

**Rule extracted:** name the boundary in the output, don't just hold it internally. Encoded in
`directives/month_end_pack.md` and the boundary section of `CLAUDE.md`.

## 2026-06-19: Missing property parks the row, it never guesses

**What happened:** the Screwfix receipt OCR'd cleanly on vendor and amount but had no property
attached. An early version assigned it to the most-recently-touched property to keep the row moving.
That put a real cost against the wrong unit, which is worse than a parked row, because it looks
correct.

**Fix:** a missing property parks the row (the diagram's "stop or park here" branch) and
`exception-staging` asks the owner which unit. A confidently-wrong allocation is a worse failure
than an honestly-parked one.

**Rule extracted:** when the evidence is missing, park and ask, never guess to keep momentum.
Encoded in `directives/document_extraction.md` and `directives/exception_staging.md`.

## 2026-06-24: A learned rule needs human promotion before it changes the categoriser

**What happened:** after the owner re-coded B&Q, an early build immediately applied "B&Q →
Direct property / materials" to all future B&Q rows automatically. One correction became a silent
standing rule, and a second, different B&Q purchase later got mis-posted by that too-broad rule.

**Fix:** `learning-loop` turns a correction into a *proposed* rule and waits for the owner to promote
it. Until promoted, the categoriser behaves exactly as before. A single correction is evidence, not
a policy.

**Rule extracted:** the system proposes rules, a human promotes them, the same discipline as the
learning loops in my Client Management OS and Outbound Signal OS repos. Encoded in
`directives/learning_loop.md`.

## 2026-06-27: "What changed?" is answered from the ledger, never recomputed

**What happened:** when the owner asked "what changed this month?", an early version re-derived the
answer from the raw source docs on the fly, and occasionally gave a number that disagreed with the
posted ledger, because it recategorised as it went.

**Fix:** `ledger-query` answers strictly from the reconciled ledger and its attached evidence, the
same numbers already in the pack. It reads, it does not re-run the pipeline. If the ledger can't
answer, it says so rather than recomputing a fresh-but-different answer.

**Rule extracted:** the read side quotes the books, it doesn't recompute them, that's why
`ledger-query` is its own read-only skill and not folded into `month-end-pack`. Encoded in
`directives/ledger_query.md` and noted as the tenth-skill rationale in `CLAUDE.md`.
