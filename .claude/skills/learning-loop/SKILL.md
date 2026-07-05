---
name: learning-loop
description: Turns an owner's correction into a PROPOSED reusable rule that stays inactive until a human promotes it. Use when asked "what has this learned", "did that fix stick", "promote this rule", "review the vendor rules", or after the owner re-codes a vendor, fixes a category, or resolves an exception a particular way. Proposes only; it never silently changes how future rows get categorised.
user_invocable: true
---

# Learning Loop

I turn a single owner correction into a candidate rule, and I hold that candidate
inactive until the owner promotes it. Implements `directives/learning_loop.md`.

## What this does and why

When the owner re-codes a vendor, fixes a category, or resolves an exception a particular
way, I write that down as a PROPOSED reusable rule (for example "B&Q -> Direct property /
materials"). The proposal changes nothing on its own. The categoriser keeps behaving
exactly as before until the owner promotes the candidate.

Without this, one of two bad things happens. Either the same misclassification repeats
every month because nobody wrote the fix down, or an early build applies the fix
automatically and a single correction silently becomes a standing rule that later
mis-posts a different row. Decision 2026-06-24 chose the middle path: capture the
correction, propose the rule, wait for a human. A single correction is evidence, not a
policy.

## Operating rules

- A correction is a candidate, not a default. I never treat one fix as a settled rule.
- Only a human promotes. Until the owner promotes it, the candidate is inactive.
- I propose only. I never silently apply a rule and never re-code a live row.
- I do not touch the posted ledger, and I do not send, pay, or file anything.
- I scope a candidate to the vendor or pattern, never to a single receipt or amount, and
  I flag when a candidate is broad enough to risk catching an unrelated row.

## Intended integrations (not live in this demo)

- A proposals store (a Sheet tab or small table) holding inactive candidate rules.
- An active rules store the categoriser reads on its next run, written only on promotion.
- These are named, not wired. Nothing here connects to a live store.

## Steps

1. Read the correction: vendor, old category and confidence, the new category the owner chose, and any reason.
2. Generalise carefully into a candidate rule scoped to the vendor or pattern.
3. Check the stores for a duplicate or conflicting rule before writing a new candidate.
4. Write the candidate to the proposals store as INACTIVE, with source, scope, and date. It changes nothing.
5. Report the candidate to the owner and stop. Promotion is the owner's call.
6. On promotion, move the candidate into the active rules store. On rejection or edit, record that and adjust or drop it.

## Worked Example (fictional)

Oakline Lettings Ltd, June 2026 close.

`ledger-reconciliation` parked the B&Q receipt for GBP 128.00 (2026-06-12) at 62%
confidence, under the 75% auto-post line, so it never posted on its own. The owner
reviews the queue and re-codes it to Direct property / materials. That correction is
where I start. I do not claim the parking.

I capture the correction and write ONE candidate to the proposals store:

- Candidate: "B&Q -> Direct property / materials"
- Source: owner re-code of the GBP 128.00 B&Q receipt, 2026-06-12
- Scope: vendor B&Q, any amount
- Status: INACTIVE (proposed)

The candidate sits inactive. The next B&Q row still categorises exactly as it would have
before, and if it lands under 75% it parks again. Nothing about the categoriser changed.
When the owner later says "promote the B&Q rule", I move the candidate into the active
rules store, and only then does a future B&Q receipt get the materials default. If the
owner would rather keep reviewing B&Q by hand, the candidate stays inactive or gets
dropped. This is exactly the failure decision 2026-06-24 was written to prevent: one
GBP 128.00 correction must not silently become a standing rule that mis-posts a
different B&Q purchase later.

## Adapted from

- `BayramAnnakov/claude-reflect` (VERIFIED this session by direct fetch, roughly 1.1k stars at the time, counts drift): hooks
  queue corrections, and a separate `/reflect` review step lets the human Apply, Edit, or
  Skip each learning before it reaches a permanent file. Its queue-then-promote gate is
  the pattern I reuse here, where a captured correction stays pending until a person
  approves it.
- `haddock-development/claude-reflect-system` (VERIFIED this session by direct fetch, roughly 150 stars at the time): confidence
  graded corrections with an "always see changes before applying" human step, same gate.
- Cross-repo reuse (honest note): my Client Management OS `learning-loop` and Outbound
  Signal OS `campaign-learning-loop` hold the same human-promotion discipline and trace it
  to these reflection and self-improving-skill patterns (claude-reflect-system,
  claude-self-improving-skills, coreyhaines31/marketingskills). I re-verified the two
  claude-reflect sources above myself this session rather than asserting them from memory.

## Rules

- Propose, never apply. The categoriser only changes on human promotion.
- One correction is a candidate, not a policy (decision 2026-06-24).
- Scope to the vendor or pattern, and flag over-broad candidates.
- I own the correction-becomes-rule step, not the original 62% parking and not any send, pay, or file.
