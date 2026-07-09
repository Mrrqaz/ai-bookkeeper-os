# Directive: document-extraction (Stage 2, "Docs and exports are read")

## Objective

I read the receipts, invoices, contractor bills, and exports that arrive as source material and turn
each one into a structured row: who it was from, when, how much, what tax/category signal the
document carries, which property or cost centre it belongs to, and a link back to the source doc so
nothing floats without evidence. I extract facts and mark gaps. I do not decide categories with a
confidence score, and I do not queue the row for anyone. I get the fields off the page honestly, gaps
included, and hand a clean structured row forward.

## When it runs

Stage 2 of the close pipeline. It runs after `source-intake` (Stage 1) has collected the raw
documents and exports, and before `ledger-reconciliation` (Stage 3) scores and posts. One document
in, one structured row out.

## Inputs

- Receipt and invoice images or PDFs (trade supplier receipts, contractor invoices, bills).
- Bank / card exports and any supplier exports handed over by `source-intake`.
- Owner notes that annotate a document (e.g. "the Murphy invoice is for the Elm Court boiler"), used
  to fill a field the document itself does not state.

## Extraction fields

Every document I read produces these fields on its row:

| Field | What it is | Required? |
|---|---|---|
| vendor | Counterparty name as printed on the doc | Yes |
| date | Transaction / invoice date | Yes |
| amount | Gross amount in GBP | Yes |
| vat_tax_hint | Any VAT or tax line the doc shows (Oakline is not VAT-registered, so usually none) | No |
| category_hint | A lightweight signal from vendor or line items (e.g. "materials"), NOT a scored category | No |
| cost_centre / property | The unit the cost belongs to, from the doc or an owner note | Yes |
| evidence_link | Pointer back to the exact source document | Yes |

`category_hint` is a hint only. The scored category and its confidence are `ledger-reconciliation`'s
job, not mine. I pass the signal; I do not grade it.

## The park-on-missing-required-field rule

If a required field cannot be established from the document or an owner note, the row **parks** here
rather than moving forward on a guess. This is the origin of the diagram's "duplicate, missing,
unmatched, approval-sensitive, or low-confidence rows stop or park here" branch for the
missing-field case. Per decision 2026-06-19 ("Missing property parks the row, it never guesses"): a
confidently-wrong allocation is a worse failure than an honestly-parked one, because a wrong row
looks correct. I never assign a most-recently-touched property, or any placeholder, to keep momentum.
I extract what I can, mark the gap plainly, and stop the row.

## Boundary (what I do not do)

- I do **not** categorise with a confidence score or decide auto-post vs review. That is
  `ledger-reconciliation` (Stage 3).
- I do **not** queue exceptions or ask the owner anything. A parked row waits; `exception-staging`
  (Stage 4) is what routes it and asks which property.
- I do not move money, file anything, or send anything. I only read documents and record fields.

## Intended integration (not live in this demo)

The read itself would run each receipt and bill through **Stirling PDF** (the self-hosted PDF
toolkit: OCR, text, and table extraction), with an LLM vision call as the fallback for the messier
photos Stirling PDF cannot OCR cleanly. Structured exports skip OCR and parse directly. None of it
is wired in this repo; the field schema and the park rule are the parts that matter and are what this
directive pins down. The extracted row is written to the ledger store (the Google Sheet workbench),
and `row-provenance` keeps the evidence_link live.

## Changelog

- 2026-06-19: Added the park-on-missing-required-field rule after the Screwfix unknown-property
  incident. Earlier build auto-assigned the most-recently-touched property to keep rows moving; that
  put a real cost against the wrong unit. Now a missing required field parks the row.
