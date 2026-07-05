# Source Intake (Stage 1 SOP)

Stage 1 of the close, and the policy behind the `source-intake` skill. It turns the owner's monthly
pile of finance sources into one clean, ordered list of stable source rows, so every stage after it
reads from a single intake list instead of a folder of loose files.

## Objective

Take everything the owner drops for the month and produce one intake manifest. Each item becomes one
source row with a stable id, a kind, a raw reference back to the original file, and a needs-extraction
flag. I do not read any document for its contents here, and I do not categorise anything. The output
is a list the rest of the pipeline can trust to be complete, ordered, and stable.

## When it runs

At the top of the monthly close, the moment the owner's dump lands. The June 2026 dump for Oakline
Lettings arrives as a single batch, the whole set of sources at once, and this stage runs across the
batch before any document is opened.

## Inputs

The monthly dump, in whatever shape the owner sends it:

- a bank CSV export (the current-account feed for the month),
- payment-processor payouts (a Stripe or similar payout export), when the business takes money that way,
- receipts (photos or PDFs of supplier purchases),
- invoices (supplier invoices, for example a plumber's bill),
- contractor bills (larger job bills),
- owner notes (freeform text about what a payment was for).

## The source row

Every item becomes exactly one row:

| Field | Meaning |
|---|---|
| id | stable identifier, `SRC-YYYY-MM-NNN`, assigned in a fixed order so a re-run of the same dump produces the same ids |
| kind | one of `bank_csv`, `payment_payout`, `receipt`, `invoice`, `bill`, `note` |
| raw_reference | the original filename, export id, or note location, so the row always points back to its real source |
| needs_extraction | `true` if a later stage must read fields off it (receipts, invoices, bills, notes), `false` for already-structured exports (bank CSV, payment payouts) |

## Steps

1. Collect every item in the dump into one working set. Treat the batch as a batch: hold the whole set before numbering, so ids stay stable.
2. Classify each item by kind from its shape and filename, not from its contents. A `.csv` bank export is `bank_csv`, a supplier PDF is `invoice` or `bill`, a photo is `receipt`, a text note is `note`.
3. Set needs_extraction: `false` for structured exports, `true` for anything that needs a document read.
4. Assign ids in a fixed order (structured exports first, then documents by filename, then notes) so the manifest is deterministic and idempotent.
5. De-duplicate at the file level only. If the same file or export arrived twice (a receipt forwarded twice, the bank CSV dropped twice), keep one and drop the exact repeat, and record that a repeat was dropped.
6. Emit one intake manifest, the ordered list of source rows, and hand it to `document-extraction`.

## Rules

- One item, one row. Two different documents for the same real cost (a supplier invoice and an owner note about the same job) stay two rows. Merging evidence is not intake's call.
- Classify by shape, never by reading the numbers. Field values belong to `document-extraction`.
- File-level dedup only. Repeated transactions inside a single feed are not touched here. Whether two same-day payments are a genuine double-payment is a reconcile judgment, owned downstream.
- Deterministic. Same dump in, same manifest out, same ids.

## Boundary (what this stage does NOT do)

- It does not extract fields, amounts, dates, or vendors. That is `document-extraction` (Stage 2).
- It does not categorise, score confidence, or post anything to the ledger. That is `ledger-reconciliation` (Stage 3).
- It does not detect the duplicate GBP 240 payment inside the bank feed, the missing rent, the over-threshold roof bill, the low-confidence receipt, or the unknown-property parking case. Those are surfaced and staged downstream, per `CLAUDE.md`.
- It never moves money, sends anything, or files anything.

## Intended integration (not live in this demo)

In a live build this stage would pull the bank CSV from an open-banking feed (TrueLayer or Plaid)
instead of a manual export, read payment payouts from the processor's payout API (Stripe), and watch
an inbox or a Google Drive folder for the receipts, invoices, and bills the owner forwards. The
manifest schema stays the same either way. Only the source of the files changes, from a manual drop
to a connected feed. None of these connections is wired in this repo.
