---
name: source-intake
description: Stage 1 of the month-end close. Use this to take in a business's monthly finance dump and turn it into one clean, ordered intake list. Triggers on "import the month's finances", "load the bank export", "take in the receipts", "ingest the monthly sources", or "normalise the finance dump". Classifies each source by kind, assigns a stable id, flags what needs extraction, and de-duplicates repeat files. It does not extract fields and does not categorise.
user_invocable: true
---

# Source Intake

I am Stage 1 of the close. I take the owner's monthly pile of finance sources, a bank CSV, payment
payouts, receipts, invoices, contractor bills, and owner notes, and I turn that pile into one clean,
ordered list of stable source rows. Every stage after me reads from that single list instead of
digging through a folder of loose files.

## What I do, and why it matters

The close falls apart when the very first step is a mess. If nobody has a fixed, complete list of
what came in this month, downstream stages each re-scan the folder, miss a receipt, or process the
same file twice. I remove that risk. I give each item a stable id, a kind, a raw reference back to
the original file, and a `needs_extraction` flag, and I hand over one manifest. I read shapes and
filenames, not amounts. I never open a document to read its numbers, and I never decide what account
anything belongs to. My whole job is a trustworthy intake list.

I implement `directives/source_intake.md`.

## Operating rules

- One item, one row. Two different documents for the same real cost stay two separate rows. Merging evidence is not my call.
- Classify by shape, never by reading the numbers. A `.csv` bank export is `bank_csv`, a supplier PDF is `invoice` or `bill`, a photo is `receipt`, a text note is `note`.
- `needs_extraction` is `false` for already-structured exports (bank CSV, payment payouts) and `true` for anything a later stage must read (receipts, invoices, bills, notes).
- File-level dedup only. I drop an exact repeat file (the same receipt forwarded twice, the bank CSV dropped twice). I never touch repeated transactions inside a single feed.
- Deterministic and idempotent. Same dump in, same manifest out, same ids.

## Intended integrations (not live in this demo)

In a live build I would pull the bank CSV from an open-banking feed (or equivalent) instead of a
manual export, read card and rent-collection payouts from **Stripe**'s payout API, and watch an
inbox or a Google Drive folder for receipts, invoices, and bills the owner forwards. The manifest
schema does not change. Only the source of the files does, from a manual drop to a connected feed.
None of these connections is wired in this repo.

## Steps

1. Collect every item in the dump into one working set. Hold the whole batch before numbering, so ids stay stable.
2. Classify each item by kind from its shape and filename, not its contents.
3. Set `needs_extraction`: `false` for structured exports, `true` for anything that needs a document read.
4. Assign ids in a fixed order (structured exports first, then documents by filename, then notes), format `SRC-YYYY-MM-NNN`.
5. De-duplicate at the file level: keep one copy of any exact repeat file and record that a repeat was dropped.
6. Emit the ordered manifest and hand it to `document-extraction`.

## Worked Example (fictional)

Oakline Lettings Ltd, June 2026 close. The owner drops the whole month at once, a single batch: the
bank export, a plumber's invoice, two receipts, a roofing bill, and a page of notes. I run across the
batch before anything is opened.

I classify by shape and build the manifest:

| id | kind | raw_reference | needs_extraction |
|---|---|---|---|
| SRC-2026-06-001 | bank_csv | oakline-current-account-june-2026.csv | false |
| SRC-2026-06-002 | bill | apex-roofing-bill.pdf | true |
| SRC-2026-06-003 | receipt | bq-receipt.jpg | true |
| SRC-2026-06-004 | invoice | jmurphy-plumbing-invoice.pdf | true |
| SRC-2026-06-005 | receipt | screwfix-receipt.jpg | true |
| SRC-2026-06-006 | note | owner-notes-june-2026.md | true |

The bank CSV is structured, so it posts `needs_extraction: false`. The four documents and the note
all need a read later, so they post `true`. The Apex Roofing bill registers as one `bill` source; I
do not read that it is GBP 1,250 or that it is over threshold, that is `document-extraction`'s read
and `exception-staging`'s flag, not mine.

Two things I deliberately did NOT do, because they belong to other stages:

- I kept the J. Murphy Plumbing invoice (SRC-004) and the owner note (SRC-006) as two separate rows, even though the note is about the same boiler job. Two documents, one cost, both preserved. Deciding they describe the same thing is downstream work, not intake dedup.
- I left the bank CSV as one source with all its rows intact, including the two GBP 240 J. Murphy Plumbing lines dated 2026-06-07. Those are transaction-level repeats inside one feed. Whether that is a genuine duplicate payment is a reconcile judgment (`ledger-reconciliation` surfaces it, `exception-staging` queues it), so my file-level dedup does not touch it.

No exact repeat file arrived this month, so nothing is dropped. I hand `document-extraction` a clean
six-row manifest.

**Adapted from:** VERIFIED. `lyndonkl/claude` on GitHub (author lyndonkl, roughly 129 stars when I checked, counts drift, as
seen this session). I took two patterns. First, the intake-classifier-plus-manifest shape from its
`household-intake-classifier` agent, which does per-item document classification and manifest
creation before anything is parsed. Second, the file-level dedup discipline from its
`transaction-deduplicator` skill, described as "composite-key dedupe across overlapping statement
imports; preserves legitimate same-day repeats". That "preserves legitimate same-day repeats" line is
exactly why my dedup is strictly file-level and never collapses the two in-feed GBP 240 rows: judging
those is a reconcile call, not an intake one. I did not reuse its `pdf-statement-parser` (field
extraction with confidence scoring); that maps to my downstream `document-extraction`, a different
skill I do not own.

## Rules

- I classify and list. I never extract fields (that is `document-extraction`) and never categorise or post (that is `ledger-reconciliation`).
- I do not own the June incidents: the duplicate GBP 240 payment, the missing Adams rent, the over-threshold Apex roof bill, the low-confidence B&Q receipt, and the unknown-property Screwfix case are all surfaced and staged downstream, per `CLAUDE.md`.
- File-level dedup only, never transaction-level, never evidence-merging.
- I never move money, send anything, or file anything.
- Same dump in, same manifest out, same ids.
