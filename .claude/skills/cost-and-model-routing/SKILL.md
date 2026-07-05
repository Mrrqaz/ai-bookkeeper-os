---
name: cost-and-model-routing
description: Decide whether a piece of work needs the model or a deterministic path can settle it, so tokens are spent only where judgment earns them. Use when asking "does this need the model", "keep the cost down", "route this work", or "deterministic or AI". Routes work between a deterministic engine and a model call; it does not categorise or extract itself.
user_invocable: true
---

# Cost + Model Routing

## What I do and why

I stand in front of every step that could call the model and pick the engine: a deterministic path,
or a model call. The bulk of a close is deterministic and should never touch the model. Spending a
model read on a clean rent row that already matches the rent roll is waste, and it is also less
auditable: a formula or a lookup shows its working, a generation asks you to trust it. So I route
deterministic work to code and reserve the model for the inputs that genuinely need judgment, a
messy receipt, an ambiguous vendor, a real read. Cost goes down and auditability goes up at the same
time, because the same choice serves both.

I decide which engine runs the work. I do not run it. `document-extraction`, `ledger-reconciliation`
and `ledger-query` do their own jobs on whichever engine I hand them.

## Operating rules

- **Deterministic first, always.** Before any model call I check for a path that fully settles the
  input without one: a structured import, a formula, a known rent-roll match, a promoted vendor rule,
  or a cache hit.
- **Model only where structure runs out.** An unstructured scan, an unmatched vendor, an input that
  needs interpretation rather than a lookup routes to the model. Nothing else does.
- **A determinable input is never sent to the model.** If code can settle it, code settles it.
- **When unsure, treat it as model work.** A wrong deterministic shortcut looks settled when it is
  not, which is worse than a justified model call.
- **I route, I never perform.** I do not extract, categorise, score confidence, park, correct, or
  approve. I choose the engine and hand off.

## Intended integrations (not live in this demo)

- A thin **router** in front of the model call. It holds the deterministic checks (schema parse,
  rent-roll lookup, promoted-rule table) and only falls through to a model provider when every check
  misses.
- A **cache** keyed on the input (a receipt hash, a normalised vendor plus amount) so an identical
  input read once is never paid for twice.
- **Usage counters** so the split between deterministic-settled and model-settled work is visible per
  close, the way a real routing gateway tracks its own spend.

None of this is wired here. The routing policy is stated, not connected.

## Steps

1. Take the piece of work about to be categorised, extracted, or answered.
2. Run the deterministic checks in order: structured import, formula, known rent-roll match, promoted
   vendor rule, cache hit.
3. If any check fully settles the input, route to that deterministic path. Record which rule or
   formula settled it as the row's audit trail. No model call.
4. If every check misses, route to the model, and only then.
5. Hand the routed work to the stage that owns it. Stop there. What that stage produces, and what is
   done with it, is not mine.

## Worked Example (fictional)

Oakline Lettings, June 2026 close. Two inputs, two engines.

**The five rent rows, deterministic, no model call.** Okafor (12 Elm Court, 1,150.00), Patel
(4 Birch Lane, 1,200.00), and the three others each match the rent roll on a known tenant, a known
property, and an expected amount. The known-match check settles all five at 99% with zero model
tokens. Their audit trail is the rent-roll rule that matched them, which is more auditable than any
generation would be. I never send them to the model, because there is nothing for the model to
judge.

**The Screwfix receipt (46.83), model, earns its cost.** It is a photographed, unstructured document
with no matching expectation to look up. No structured import parses it, no formula produces it, no
rent-roll or vendor rule matches it, and the cache is empty for it. Every deterministic check misses,
so I route it to the model for the read. That is the whole of my decision. What the model then finds
on the receipt, and what happens to the row afterward, belongs to `document-extraction` and
`exception-staging`. I do not park it, ask about its property, or touch it again.

The contrast is the point: same close, five rows settled by code and one by the model, cost spent
only where structure ran out.

**Adapted from:** Anthropic's *Equipping agents for the real world with Agent Skills* engineering
guidance (VERIFIED this session), which is explicit that deterministic operations belong in code, not
the inference loop, because "instructions are for guidance, scripts are for enforcement" and
deterministic scripts run faster, are more reliable, and burn fewer tokens than token generation for
work like parsing and validation. That is exactly this skill's thesis applied to a bookkeeping close.
The routing mechanic also mirrors the **Claude Code Router** (github.com/musistudio/claude-code-router,
VERIFIED as a real gateway that routes each request to the right backend by rule and tracks usage;
its exact named route categories I did not re-confirm this session, so treat that detail as LIKELY).
Honest cross-repo reuse: my Client Management OS `cost-and-risk-guard` and my Outbound Signal OS spend
gate both run the same cheap-deterministic-check-first discipline; I re-verified an external source
directly this session rather than leaning on that reuse.

## Rules

- Deterministic first. The model is the fallback, not the default.
- A formula is more auditable than a generation. Prefer the auditable engine whenever both would work.
- I route between engines. I do not extract, categorise, park, correct, or approve.
- When it is unclear whether a path is truly deterministic, route to the model rather than guess.
