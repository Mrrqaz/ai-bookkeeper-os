# AI Bookkeeper OS

This is a reference implementation of an **AI bookkeeping close system**: the pipeline that turns
a small business's monthly financial mess (bank export, receipts, invoices, contractor bills, and
owner notes) into a reconciled, evidence-linked month-end pack, built to complement the Accounting
AI system demo on my portfolio. It exists to show how I'd actually architect this, not to describe
it in prose.

This repo shows the **System Pack** route: the close installed into Claude Code as skills, directives,
and a thin execution layer. The same close runs as an **AI Employee** on the **Hermes** runtime for a
buyer who wants the role handled without operating the AI layer; the skills and boundaries are the same,
only the control surface changes.

## The boundary that defines it

This system does bookkeeping, not accounting sign-off. It categorises, reconciles, flags, drafts,
and assembles the close pack. It does **not** move money, file VAT or tax, release client money,
give tax advice, or sign off the accounts. Every one of those is a human's decision, and the
system's job is to get the numbers clean and the evidence attached so that human decides fast.
The line I hold to throughout this repo: the system prepares the close, a person approves and files it.

## System shape

Five pipeline stages a source row moves through, plus four controls that run underneath the whole
flow rather than living in one stage, plus one read-side skill the diagram doesn't box:

1. `source-intake` (Stage 1: Finance sources come in)
2. `document-extraction` (Stage 2: Docs and exports are read)
3. `ledger-reconciliation` (Stage 3: Ledger gets reconciled)
4. `exception-staging` (Stage 4: Exceptions are staged)
5. `month-end-pack` (Stage 5: Month-end pack is created)
6. `payment-approval-gate` (Control: Approval before risk)
7. `row-provenance` (Control: Sheet stays current)
8. `learning-loop` (Control: Learning loop)
9. `cost-and-model-routing` (Control: Cost + review control)
10. `ledger-query` (read-side, not a diagram box)

Stages 1-5 are the visible arc a transaction moves through. Stages 6-9 aren't a scene anyone
visits, they're infrastructure every stage above depends on. `ledger-query` is the tenth skill and
not one of the diagram's boxes: the real demo answers an owner asking "what changed this month?"
straight from the reconciled ledger with the evidence cited, and that read-side ability is a
genuinely different job from the write-side pipeline that produced the ledger. It earned its own
skill rather than being wedged into `month-end-pack`. See `context/decisions-log.md` for the
reasoning.

## Who owns what (read this before assuming a skill's scope)

Several worked examples touch the same incident from two sides. The ownership is fixed so no two
skills claim the same mechanic:

- **The over-threshold roof payment (Apex Roofing, GBP 1,250):** `exception-staging` *flags* it into
  the review queue as an over-threshold row. `payment-approval-gate` is the standing rule that makes
  any payment over GBP 500 (and every external send) *wait for a human*. Exception-staging surfaces;
  the gate holds. Neither performs the payment.
- **The gated tenant chaser (missing rent):** `exception-staging` *drafts* the chaser message.
  `payment-approval-gate` is why it sits *unsent* until the owner approves. Drafting and holding are
  two different skills.
- **The low-confidence receipt (B&Q at 62%):** `ledger-reconciliation` *posts it to review* because
  its category confidence is under the auto-post line. `learning-loop` is where the owner's later
  *correction* becomes a reusable vendor rule. Same vendor, two different moments, two different skills.
- **The three money problems (duplicate payment, missing rent, over-threshold roof):**
  `ledger-reconciliation` *surfaces* them during the reconcile pass (feed vs ledger vs rent-roll
  expectations). `exception-staging` *stages and queues* them for the owner. Reconciliation finds;
  exception-staging routes.
- **"What changed this month?":** only `ledger-query` answers owner questions from the reconciled
  ledger. No pipeline stage answers questions; they produce the ledger that ledger-query reads.

## Operating principles

1. **Deterministic by default, AI only where it earns its cost.** Bank-feed imports, formula
   totals, and recurring-rent matching are deterministic. The model is spent only on messy receipts
   and genuine judgment calls, per `cost-and-model-routing`. A rent row posting at 99% never touches
   the model.
2. **Confidence decides auto-post vs review.** A categorised row above the confidence line posts
   automatically; below it, it parks in the review queue. The threshold is a demo-tunable number,
   not a claimed production ruleset.
3. **No risky action moves without a human.** No payment, no filing, no external send happens on the
   system's own authority. `payment-approval-gate` is unconditional, the same discipline as the
   client-facing gate in my Client Management OS repo, reused here because it's the right pattern
   for both.
4. **Every row keeps its evidence.** Each ledger row carries source, category, confidence, match
   status, reason, and next action, and drills back to the actual source document through
   `row-provenance`. A number with no traceable source is a bug, not a row.
5. **Corrections become rules, but only a human promotes them.** When the owner re-codes a vendor,
   `learning-loop` proposes a reusable rule and waits for approval before it changes how future
   rows get categorised. It never silently rewrites the categoriser.
6. **Integrations are stated, not wired.** Every skill names the real tool/API it would connect to
   (a bank CSV or open-banking feed and Stripe payouts, Stirling PDF for receipt/invoice parsing, a
   Google Sheet workbench with QuickBooks as the accounting system of record for accountant review,
   Gmail for sends). None of it is live in this repo.

## File map

- `context/business-profile.md`: the fictional business being kept, its chart of accounts, and the owner persona
- `context/ledger-fixture.md`: the fictional June transactions and the four incidents the worked examples reference
- `context/decisions-log.md`: fictional seeded decisions showing the skills in use, including the boundary calls that shaped the system
- `directives/`: 10 policy SOPs, one per skill
- `.claude/skills/`: the 10 skills
- `executions/`: 3 illustrative deterministic scripts

## Worked example

All worked examples reference a fictional UK residential lettings firm, **Oakline Lettings Ltd**, its
**owner/operator** (the single approver), and a fixed set of counterparties and tenants
(`context/ledger-fixture.md`). This is the same fixture set used in the real Accounting AI demo,
reused here for continuity between the video and this repo, not invented fresh. The fixture being a
UK lettings firm rather than the SaaS finance workbench the portfolio also describes is deliberate
demo-video continuity, not drift: the same close engine serves both, and Stripe appears here as the
card/rent-collection payout rail (gross-vs-fee-vs-net payout reconciliation is a defined mechanic in
`ledger-reconciliation`), just not exercised by June's bank-transfer rent. One name,
**Apex Roofing**, also appears in my Client Management OS repo as a client; here it is a roofing
contractor Oakline pays. Different fictional universes, different roles, same throwaway name.
