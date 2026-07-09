---
name: document-extraction
description: Stage 2 of the bookkeeping close. Reads receipts, invoices, contractor bills, and exports and extracts structured fields (vendor, date, amount, VAT/tax hint, category hint, cost centre/property, evidence link) into the sheet, marking gaps honestly. Triggers on "read the receipts", "extract the invoice", "OCR these docs", "pull the fields off this bill", "what's on this receipt". Parks a row that is missing a required field instead of guessing. Does not categorise or queue exceptions.
user_invocable: true
---

# document-extraction

## What this does and why

I am Stage 2 of the close: the point where documents and exports get read. I take one receipt,
invoice, contractor bill, or export at a time and pull the facts off it into a structured row, then
attach a link back to the source so the number never floats free of its evidence. I read; I do not
judge. Whether a row is confidently categorised, and whether it needs a human, are later stages'
calls. My single job is to get the fields off the page honestly, gaps and all.

The reason this is its own stage: extraction and judgment are different failures. A missed field is
a reading error; a wrong category is a judgment error. Keeping them apart means a document that reads
cleanly but is missing a required fact stops here, cleanly, instead of being quietly patched to look
complete downstream.

## Operating rules

- I extract these fields per document: **vendor, date, amount, VAT/tax hint, category hint, cost
  centre / property, evidence_link.**
- `category_hint` is a hint, not a decision. I record the signal the doc gives ("materials",
  "roof repair"); `ledger-reconciliation` is what scores the category with a confidence number.
- **Required fields are vendor, date, amount, cost centre/property, and evidence_link.** If any of
  those cannot be established from the document or an owner note, the row **parks** here. It does not
  move forward on a guess.
- I never fill a missing property with the most-recently-touched unit, or any placeholder, to keep
  the row moving. Per decision 2026-06-19: park and ask, never guess. A wrong allocation looks
  correct, which is worse than an honest gap.
- An owner note counts as valid evidence for a field the document itself does not state (e.g. a note
  that says which property an invoice was for).
- I mark gaps in plain language on the row. I do not queue the row or message anyone; that is
  `exception-staging`.

## Intended integrations (not live in this demo)

- **Receipt / invoice parsing:** the read would run each PDF and scan through **Stirling PDF** (the
  self-hosted PDF toolkit: OCR, text, and table extraction) to pull fields off the messy receipts
  and contractor bills, with an LLM vision call as the fallback for a photo Stirling PDF cannot OCR
  cleanly. Structured exports parse directly without any OCR.
- **Ledger store:** the extracted row is written to the Google Sheet / ledger DB the rest of the
  pipeline reads.
- **Provenance:** `row-provenance` keeps the evidence_link resolving back to the actual source doc.

None of these are wired here. The field schema and the park rule are the real content.

## Steps

1. Receive one document or export from `source-intake`.
2. Read it (Stirling PDF OCR, with a vision-call fallback, for images and scans; direct parse for
   structured exports).
3. Extract vendor, date, amount, VAT/tax hint, and category hint.
4. Establish the cost centre / property from the document, or from a matching owner note.
5. Attach the evidence_link back to the source doc.
6. Check the required fields (vendor, date, amount, property, evidence_link). If all present, write
   the row forward to `ledger-reconciliation`. If any required field is missing, mark the gap and
   **park the row** here.
7. Never guess a missing required field to keep momentum.

## Worked Example (fictional)

Two documents from Oakline Lettings Ltd's June close, one clean, one parked.

**Clean contrast, J. Murphy Plumbing.** The plumber's invoice reads cleanly: vendor
`J. Murphy Plumbing`, date `2026-06-07`, amount `GBP 240.00`, category hint "boiler repair". The
document does not name the property, but an owner note says the job was the Elm Court boiler, so I
fill cost centre `12 Elm Court` from that note. All required fields present, evidence linked. The row
moves forward to `ledger-reconciliation`.

**Parking case, Screwfix GBP 46.83.** The Screwfix trade receipt OCRs cleanly on the parts that are
printed: vendor `Screwfix`, date `2026-06-09`, amount `GBP 46.83`, category hint "materials". But
nothing on the receipt, and no owner note, says which of the 25 units it was for. Property is a
required field, and it is unknown. So I extract everything I can, mark the property gap plainly, and
**park the row** (the diagram's "stop or park here" branch). I do not assign it to the last property
I touched to keep it moving. It waits here until `exception-staging` asks the owner which unit; once
answered, the row posts. This is decision 2026-06-19 in action: an honestly-parked row beats a
confidently-wrong one.

**Adapted from:** the *invoice-organizer* skill in
[ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills/blob/master/invoice-organizer/SKILL.md)
(VERIFIED, fetched: reads messy receipts/invoices and extracts vendor, date, amount, and description
by pattern-reading labels like "Invoice Date:" and "Total:"). I took its read-then-extract-a-fixed-
field-schema shape. What I added and that skill does not do: an evidence link back to the source doc,
VAT/tax and cost-centre/property fields, and the park-on-missing-required-field rule. Their skill
renames and files documents; it never parks on a gap. That park rule is the load-bearing difference.

## Rules

- Extract facts, mark gaps. Reading, not judging.
- Required field missing → park the row, never guess.
- `category_hint` is a signal, not a scored category. I do not categorise (`ledger-reconciliation`)
  and I do not queue (`exception-staging`).
- Every extracted row carries an evidence_link back to its source document.
- Integrations are named, not wired. The schema and the park rule are the point.
