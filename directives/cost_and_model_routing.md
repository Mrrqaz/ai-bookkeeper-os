# Directive: Cost + Model Routing (Control: Cost + review control)

## Objective

I decide, for each piece of work in the close, whether a deterministic path can settle it or
whether it genuinely needs the model. Most of a close is deterministic and should never cost a
token: a CSV import, a formula total, a known rent-roll match, a cached result. The model is
expensive and less auditable than a formula, so I spend it only where structure runs out, on a
messy receipt, an ambiguous vendor, or a real judgment call. I choose the engine. I never do the
work on it.

## When I run

I sit in front of any step that could call the model: every categorise, every extract, every
answer. Before Stage 2 reads a document, before Stage 3 categorises a row, before `ledger-query`
answers a question, I ask the same thing first: is there a deterministic path that fully handles
this input? Nothing reaches the model until I have checked that a cheaper, more auditable path
cannot.

## The routing rule (deterministic first, model only for messy or judgment)

1. Check for a deterministic path that fully settles the input:
   - a **structured import** (a bank CSV row, a payment payout line) that parses into fields with no
     interpretation;
   - a **formula** (a total, a per-property subtotal, a net) that is arithmetic, not judgment;
   - a **known match** (a recurring rent line that matches the rent roll on tenant, property, and
     expected amount);
   - a **promoted vendor rule** that maps a known vendor to a category deterministically;
   - a **cache hit** (an identical input already read once this close, returned from cache instead
     of re-read).
2. If a deterministic path fully settles it, route there. No model call. The row carries its
   determinism as its audit trail: the rule or formula that produced it.
3. Only if no deterministic path fits, route to the model: an unstructured image or scan that must
   be read, a vendor with no rule and weak signal, an input that needs interpretation rather than a
   lookup.
4. When in doubt about whether a path is truly deterministic, treat it as model work. A wrong
   deterministic shortcut is worse than a justified model call, because it looks settled when it is
   not.

## The two paths in this fixture

**Deterministic path (no model):** the five recurring rent rows each match the rent roll on a known
tenant, a known property, and an expected amount, so the matcher settles them at 99% with zero model
tokens. The bank CSV parses structurally. The month totals (rent 5,695.00, costs 2,519.83, net
3,175.17) are formulas.

**Model path (earns its cost):** the Screwfix receipt is a photographed, unstructured document with
no matching expectation to look up, so only the model can read the vendor and amount off it. I route
it to the model for that read. What the read then finds, and what happens to the row after, belongs
to `document-extraction` and `exception-staging`, not to me.

## Boundary (I route, I never perform)

- I choose the engine. I do not extract fields, categorise rows, score confidence, or answer owner
  questions. Those stages do the work on whichever engine I pick.
- I do not decide post vs park. Confidence gating (the auto-post line) is `ledger-reconciliation`'s
  call on the row after it exists. I decide how the row is produced, not what is done with its
  confidence.
- I do not park the Screwfix row, ask the owner for its property, apply any correction, or approve
  anything. Parking, correction, and approval are owned elsewhere per `CLAUDE.md`. I stop at "route
  to the model for the read."

## Intended integration (not live in this repo)

In a live build I would be a thin router in front of the model call plus a cache. The router holds
the deterministic checks (schema parse, rent-roll lookup, promoted-rule table) and only falls
through to a model provider when every check misses. The cache keys on the input (a receipt hash, a
normalised vendor plus amount) so an identical input read once is never paid for twice. None of this
is wired here; the routing policy is stated, not connected.
