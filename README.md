# AI Bookkeeper OS

**Reference/example implementation assembled to complement the Accounting AI system demo on my portfolio. This is not the live production Autoage source.** No real credentials, client data, pricing, or proprietary SOP internals are in this repo. The fictional business and every number below match the fixture data used in the real Accounting AI demo, for continuity between the two.

This repo answers a different question than the demo video does. The video shows the system turning a small business's monthly financial mess into a reconciled close pack. This repo shows how I'd actually architect it: which real, proven patterns I'd start from, how I'd assemble them into something coherent, and how I'd organize the result the way a production system actually gets organized, not as a pile of prompts.

This is the **System Pack** route: the close installed into Claude Code. The same skills and boundaries run as an **AI Employee** on the **Hermes** runtime for a buyer who wants the role handled without operating the AI layer; only the control surface changes.

## System map

Five pipeline stages, matched to the real Accounting AI system's diagram, plus four controls that run underneath the whole flow, plus one read-side skill the diagram doesn't box:

```mermaid
flowchart LR
    SRC[source-intake] --> DOC[document-extraction]
    DOC --> LED[ledger-reconciliation]
    LED --> EXC[exception-staging]
    EXC --> PACK[month-end-pack]
    PACK --> CLOSE{{"Prepared close pack"}}

    GATE[payment-approval-gate]
    PROV[row-provenance]
    LEARN[learning-loop]
    COST[cost-and-model-routing]
    QUERY[ledger-query]

    DOC -.missing field parks.-> EXC
    LED -.surfaces problems.-> EXC
    EXC -.drafts held by.-> GATE
    DOC -.writes through.-> PROV
    LED -.writes through.-> PROV
    PACK -.every figure traces to.-> PROV
    EXC -.correction feeds.-> LEARN
    LEARN -.promoted rule informs.-> LED
    COST -.routes model calls in.-> DOC
    COST -.routes model calls in.-> LED
    QUERY -.reads.-> PACK

    style CLOSE fill:#f4f4f4,stroke:#333,stroke-width:2px
```

The flow along the top is the arc a transaction actually moves through, from a receipt landing in the monthly dump to a line in the close pack. The five things underneath aren't a stage anyone visits, they're infrastructure the top row depends on: `row-provenance` is what every posted row keeps its evidence through, `payment-approval-gate` is what every payment, filing, and external send waits on, `cost-and-model-routing` is what decides whether a piece of work even needs the model, and `learning-loop` is what turns an owner's correction into a rule the categoriser can reuse once a human promotes it. `ledger-query` is the tenth skill and the one addition beyond the diagram's boxes: the five stages and four controls all write or govern the ledger, and answering the owner's questions about the finished ledger ("what changed this month?") is a genuinely different, read-only job. It earned its own skill rather than being folded into `month-end-pack`, the same call I made on my Client Management OS repo when a real pillar had no box of its own. See `context/decisions-log.md`'s 2026-06-27 entry.

## The skills

| Skill | Diagram stage/control | What it does |
|---|---|---|
| `source-intake` | 1. Finance sources come in | Normalises the monthly dump (bank export, payouts, receipts, invoices, contractor bills, owner notes) into stable source rows, classifying by kind and de-duping at the file level, without extracting fields or categorising |
| `document-extraction` | 2. Docs and exports are read | Reads each receipt and invoice and extracts vendor, date, amount, VAT/tax hint, category hint, property, and an evidence link; parks any row missing a required field instead of guessing which property to charge |
| `ledger-reconciliation` | 3. Ledger gets reconciled | Categorises to the chart of accounts with a confidence score (posts at or above 75%, parks below), matches the bank feed against the ledger and the rent roll, and surfaces the duplicate, missing, and over-threshold problems |
| `exception-staging` | 4. Exceptions are staged | Turns the surfaced problems and parked rows into one ordered review queue (type, severity, title, detail, suggested action) and drafts the gated owner and tenant messages, held for approval |
| `month-end-pack` | 5. Month-end pack is created | Assembles the P&L, per-property breakdown, open items, actions taken, approval checklist, and evidence links into a prepared close pack, and never implies anything was filed, paid, or signed off |
| `payment-approval-gate` | Control: Approval before risk | The single unconditional gate: no payment moves, nothing is filed, no message is sent without the owner's yes, with a hard GBP 500 hold on larger payments |
| `row-provenance` | Control: Sheet stays current | Keeps every row's source, category, confidence, match status, reason, and next action attached, and drills any figure back to the source document that justifies it |
| `learning-loop` | Control: Learning loop | Turns an owner correction into a proposed reusable vendor/category rule and waits for the owner to promote it before it changes how future rows are categorised |
| `cost-and-model-routing` | Control: Cost + review control | Decides per task whether a deterministic path (import, formula, rent-roll match, cache) can handle it, spending the model only on messy receipts and genuine judgment calls |
| `ledger-query` | Read-side (10th, not a diagram box) | Answers the owner's plain-English questions strictly from the reconciled ledger with the exact row cited, and refuses to recompute a fresh-but-different answer |

## Why this shape, and where it came from

I mapped the real Accounting AI system's diagram (five stages, four underlying controls) and its actual scope and fixture data before picking a single skill, then researched the best existing public pattern for each stage and adapted it, the same discipline I used for my other demo repos, [operator-os](https://github.com/Mrrqaz/operator-os), [gtm-engineer-os](https://github.com/Mrrqaz/gtm-engineer-os), [outbound-signal-os](https://github.com/Mrrqaz/outbound-signal-os), and [client-management-os](https://github.com/Mrrqaz/client-management-os). One skill (`ledger-query`) goes beyond the diagram's boxes; the section above explains why. Star and fork counts below are a snapshot from when I checked them and will have moved by the time anyone reads this. The sources, by skill:

- **`source-intake`**: **lyndonkl's `claude`** (roughly 129 stars, verified by fetch): its `household-intake-classifier` (classify each item and build a manifest before anything gets parsed) and its `transaction-deduplicator` (composite-key dedupe that preserves legitimate same-day repeats). I deliberately did not reuse its `pdf-statement-parser`, which maps to the downstream `document-extraction` skill. The "dedupe at the file level, but leave the two identical GBP 240 feed lines for reconciliation to judge" split is my own.
- **`document-extraction`**: **ComposioHQ's `awesome-claude-skills`**, the `invoice-organizer` skill (verified by fetch): its read-the-labels-then-extract-a-fixed-field-schema mechanic. I added the evidence link, the VAT and property fields, and the park-on-missing-required-field rule that its version doesn't have.
- **`ledger-reconciliation`**: **Anthropic's own `financial-services`** repo, its **GL Reconciler** agent (verified by fetch): the find-breaks, trace-root-cause, route-for-sign-off loop. The categorise-with-confidence half is a common rules-then-model pattern I marked LIKELY rather than pinning to one canonical file, since I couldn't fetch a single definitive source for it.
- **`exception-staging`**: **FlorianBruniaux's `claude-code-ultimate-guide`**, the `issue-triage` skill (verified by fetch): a review queue where each item is classified by type, ranked by severity, given a recommended action, and executes nothing until a human validates. I swapped GitHub issues for bookkeeping exceptions. Reinforced by Anthropic's code-review-by-severity pattern.
- **`month-end-pack`**: **Anthropic's `financial-services`** repo, its **Month-End Closer** agent (verified by fetch): it stages every output for human sign-off and never posts to a ledger, which is the exact prepared-not-filed backbone. Secondary: **tylerwhitlock50's `month_end_claude`** (verified by fetch), whose evidence-and-reports layout reinforced attaching evidence to every figure.
- **`payment-approval-gate`**: primary mechanic is the **native Claude Code `PreToolUse` hook** (`permissionDecision: "ask"`), which forces human confirmation before a side-effecting tool runs; the GBP 500 rule is a threshold on top of it. The same human-in-the-loop shape is confirmed by external patterns (or equivalent): **LangChain's HITL middleware** (LangGraph `interrupt()`, with a `when` threshold predicate that maps to the GBP 500 rule) and **HumanLayer** (a purpose-built approval layer, SDK currently mid-rebuild) — cited as pattern confirmation, not as the gate's runtime. This unconditional-gate discipline is the same one my Client Management OS and Outbound Signal OS repos use.
- **`row-provenance`**: **ArunJRK's `audit-flow`** (roughly 13 stars, verified by fetch): it records every traced step with a source reference and links findings back to the exact step, adapted into "every ledger row keeps a source link and drills back to its source document." Secondary, flagged in-text as an npm package that uses Claude rather than a Claude Code skill: **itsmesherry's `claude-audit`** (roughly 9 stars), which enforces `file:line + snippet` on every finding.
- **`learning-loop`**: **BayramAnnakov's `claude-reflect`** and **haddock-development's `claude-reflect-system`** (both verified by fetch): corrections queue up, and a human Applies, Edits, or Skips before anything hits a permanent file. That queue-then-promote human gate is what I reused for "an owner correction becomes a candidate rule, not a live one." The same discipline my Client Management OS and Outbound Signal OS learning loops trace to, re-verified here.
- **`cost-and-model-routing`**: **Anthropic's engineering guidance, "Equipping agents for the real world with Agent Skills"** (verified): deterministic operations belong in code, "instructions are for guidance, scripts are for enforcement," and deterministic scripts are faster, cheaper, and more reliable than token generation. That is this skill's exact thesis. Secondary: **musistudio's `claude-code-router`** (verified as a real rule-based routing gateway with usage tracking; its specific named route categories I flagged LIKELY, not confirmed). The cheap-check-before-spend discipline mirrors my Client Management OS `cost-and-risk-guard` and Outbound Signal OS spend gate.
- **`ledger-query`**: **FareedKhan-dev's `agentic-rag`** (roughly 227 stars, verified by fetch, and honestly a notebook reference implementation, not a Claude Code skill): agentic RAG plus text-to-SQL over a financial dataset with source attribution, the closest real match to "ask your ledger with citations." Secondary: **mindsdb's `claude-plugin`** ("Minds", verified, a generic natural-language database plugin with no row citations). A dedicated read-only ask-your-ledger skill with a never-recompute discipline turned up nowhere in research, so that specific mechanic is my own design (decision 2026-06-27).

Two mechanics across this repo have no external source I could verify, and each skill says so directly instead of implying otherwise: the read-only, never-recompute discipline in `ledger-query`, and the park-and-ask-never-guess rule woven through `document-extraction` and `exception-staging`. Those are my own design, and each skill explains what it's informed by even where nothing existed to adapt directly.

## The 3-layer pattern

Built the way I actually structure agentic systems, not a generic repo layout, matching the real Autoage directive/orchestration/execution pattern:

- **`directives/`** (Layer 1): 10 policy SOPs, one per skill, defining what a complete intake row is, which fields must be present before a row can post, how the confidence line and the reconcile pass work, and where the boundaries between skills sit. Named to match the real system's own directive naming convention.
- **`.claude/skills/`** (Layer 2): the 10 skills above, each reading its directive and doing the judgment work a script can't.
- **`executions/`** (Layer 3): 3 small illustrative Python scripts (`categorize_transaction.py`, `reconcile_ledger.py`, `close_pack_writer.py`) implementing the pieces that shouldn't be re-reasoned by an LLM every run: a deterministic vendor-to-category rule table with a confidence gate, a feed-vs-ledger-vs-rent-roll reconcile that surfaces the three money problems, and a close-pack assembler. Runnable, standard library only, fictional data, no live calls.

My two role-class demo repos are pure markdown. This one has a thin real code layer underneath, same as its siblings `outbound-signal-os` and `client-management-os`, because these repos demonstrate a system, not an operating identity, and a system that never touches deterministic code isn't how I'd actually build one. It's also the point of `cost-and-model-routing`: the bulk of a real close is deterministic, and a rent row settling at 99% against the rent roll should never spend a model token.

## Tool leverage

Every skill states its intended integrations, the real tools it would connect to, without wiring them live:

| Category | Tools named |
|---|---|
| Finance sources / intake | A bank CSV export or open-banking feed (or equivalent), Stripe payouts, an inbox or Drive folder of receipts |
| Document extraction | Stirling PDF (self-hosted OCR / text + table extraction) for receipts and bills, with an LLM vision call as fallback |
| Ledger / reconciliation | A Google Sheet workbench (ledger DB or equivalent behind it), the bank feed, Stripe payouts (gross/fee/net), a rent-roll table, and QuickBooks as the accounting system of record for accountant review |
| Review queue | A Google Sheet "Review Queue" tab or a small owner UI |
| Client-facing sends | Gmail for the gated tenant chaser |
| Approvals | Slack or a review tab in the close Sheet, never a payment rail or banking API |
| Reporting / pack | A Sheets or Docs export, a PDF renderer, a CSV + QuickBooks export/sync for the accountant's review |
| Learning / rules | A vendor-rules store the categoriser reads |
| Cost / routing | A deterministic-vs-model router in front of the LLM call, plus a keyed cache |
| Query | A retrieval / query layer over the ledger store |

## Repo structure

- `CLAUDE.md`: the 3-layer architecture note, the "who owns what" ownership map, and operating principles
- `directives/`: the 10 policy SOPs
- `.claude/skills/`: the 10 skills
- `executions/`: 3 illustrative deterministic scripts
- `context/business-profile.md`: the fictional business (Oakline Lettings Ltd), its owner persona, and its chart of accounts
- `context/ledger-fixture.md`: the fictional June close (rent GBP 5,695.00, costs GBP 2,519.83, net GBP 3,175.17) and the four incidents the worked examples reference, reused from the real demo video's own fixture data
- `context/decisions-log.md`: fictional seeded decisions showing the skills in use, including the ownership-boundary calls that shaped where one skill's job ends and another's begins

## About me

I'm Shamas (Qaz) Hamad. I build the systems Autoage AI installs for clients, including the Accounting AI close system this repo complements. Full background and other work: [linkedin.com/in/shamas-hamad-2830b0207](https://linkedin.com/in/shamas-hamad-2830b0207).

Happy to walk through any part of this, or the live system it's modeled on, directly.
