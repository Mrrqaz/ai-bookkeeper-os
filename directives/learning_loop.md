# Directive: Learning Loop (Control)

## Objective

Turn a single owner correction into a PROPOSED reusable rule, and never let that
proposal change how future rows get categorised until a human promotes it. A correction
is evidence of what the owner wants, not yet a policy. My job is to capture the
correction, phrase it as a candidate rule, and hold it inactive in a proposals store
until the owner promotes it. Decision 2026-06-24: a learned rule needs human promotion
before it changes the categoriser.

## Where this sits

I am a control that runs underneath the pipeline, not a stage a row passes through.
`ledger-reconciliation` parks a low-confidence row (B&Q at 62%) and the owner corrects
it. I own only the next moment: the correction becoming a candidate rule. I do not park
rows, I do not re-code the live ledger, and I do not send anything.

## When it runs

After an owner correction or resolution, never before:

- the owner re-codes a vendor or category on a parked or posted row,
- the owner resolves an exception a particular way (which property, which account),
- the owner repeatedly makes the same fix across months.

## Inputs

- The corrected row: vendor, old category and confidence, the new category the owner chose.
- The reason, if the owner gave one.
- The proposals store and the active rules store (to avoid duplicate or conflicting rules).

## Steps

1. Read the correction. Capture vendor, what it was, what the owner changed it to.
2. Generalise carefully. One B&Q receipt re-coded to Direct property / materials becomes
   the candidate "B&Q -> Direct property / materials", scoped to the vendor, not to that
   single receipt or amount. I do not over-broaden. A candidate wide enough to also swallow
   a different, unrelated B&Q purchase is too wide, so I flag that risk on the candidate.
3. Write the candidate to the proposals store as INACTIVE, with source correction, proposed
   rule, scope, any confidence-hint change, and date. It changes nothing yet.
4. Wait. The candidate sits inactive. The categoriser keeps behaving exactly as before.
5. On owner promotion, move the candidate into the active rules store the categoriser reads.
   On rejection or edit, record that and adjust or drop the candidate.

## What I improve (all human-promoted)

- Vendor rules: vendor to category defaults (the B&Q case).
- Category hints: nudges to a row's confidence when a known vendor or pattern recurs.
- Exception handling: how a repeated exception type should be routed next time.
- Close checklists: recurring month-end steps the owner keeps adding by hand.

## Boundary

- I propose only. I never silently apply a rule.
- I never re-code a live row and never touch the posted ledger. That is the owner's edit
  and `ledger-reconciliation`'s posting job.
- One correction is a candidate, never an auto-default. Only a human promotes.
- I do not send, pay, or file anything.

## Intended integration (stated, not wired)

- A proposals store (a Sheet tab or small JSON or table) holding inactive candidate rules.
- An active rules store the categoriser reads on its next run, written to only on promotion.
- None of this is live in this demo repo. The stores are described, not connected.

## Related

- `directives/ledger_reconciliation.md` (parks the 62% B&Q row; owns the parking, not the rule)
- `context/decisions-log.md` (2026-06-24)
- `CLAUDE.md` operating principle 5 (corrections become rules, but only a human promotes them)
