#!/usr/bin/env python3
"""categorize_transaction.py

Illustrative transaction categoriser for the AI Bookkeeper OS reference repo.

I map a vendor to a chart of accounts category using a deterministic rule table,
attach a confidence score, and decide whether the row auto posts or parks for a
human to review. This is a sanitised, fictional demo, not a live pipeline: the
data is embedded inline, there is no file access, no network, and no credentials.

The confidence numbers are fixed per vendor to model how unambiguous that
vendor's categorisation is. Recurring rent is certain at 99. A general DIY store
like B&Q is genuinely ambiguous at 62, because the same receipt could be property
materials or something personal. In the real system these scores would come from
the categorisation model per cost-and-model-routing. Here they are illustrative,
so the demo stays deterministic and reproducible.
"""

from decimal import Decimal

# I keep this a demo tunable knob, not a claimed production threshold. Rows whose
# confidence lands at or above this line auto post. Anything below parks for review.
AUTO_POST_THRESHOLD = 75

# Three categories only, matching the fixture's chart of accounts.
CATEGORY_INCOME = "income"
CATEGORY_DIRECT_PROPERTY = "direct property"
CATEGORY_OVERHEADS = "overheads"

# Deterministic vendor to (category, confidence) rule table. Keys are lowercase
# vendor keywords I match as substrings, so "B&Q Warrington" still resolves to "b&q".
# Substring matching is a demo simplification: a production table would use a
# normalised vendor id, not a loose keyword.
VENDOR_RULES = {
    "rent": (CATEGORY_INCOME, 99),
    "j. murphy plumbing": (CATEGORY_DIRECT_PROPERTY, 96),
    "apex roofing": (CATEGORY_DIRECT_PROPERTY, 94),
    "b&q": (CATEGORY_DIRECT_PROPERTY, 62),
    "screwfix": (CATEGORY_DIRECT_PROPERTY, 88),
    "landlord insurance": (CATEGORY_OVERHEADS, 98),
    "accounting software": (CATEGORY_OVERHEADS, 99),
}

# An unrecognised vendor gets a low default so it always parks rather than posting
# to the wrong account on a guess.
UNKNOWN_CATEGORY = "uncategorised"
UNKNOWN_CONFIDENCE = 30

# Small illustrative batch. Amounts are strings so I can build Decimal cleanly.
SAMPLE_TRANSACTIONS = [
    {"vendor": "Rent - Okafor (12 Elm Court)", "amount": "1150.00"},
    {"vendor": "B&Q Warrington", "amount": "128.00"},
    {"vendor": "J. Murphy Plumbing", "amount": "240.00"},
    {"vendor": "Landlord Insurance (annual)", "amount": "320.00"},
    {"vendor": "Unknown Vendor Ltd", "amount": "75.00"},
]


def categorize(vendor):
    """Return (category, confidence) for a vendor using the deterministic rule table.

    I match the first rule whose keyword appears in the vendor string. An
    unrecognised vendor returns the low default so it parks for review instead of
    silently auto posting to the wrong account.
    """
    key = vendor.lower()
    for keyword, (category, confidence) in VENDOR_RULES.items():
        if keyword in key:
            return category, confidence
    return UNKNOWN_CATEGORY, UNKNOWN_CONFIDENCE


def decide_status(confidence):
    """Confidence decides the outcome: at or above the line posts, below parks."""
    if confidence >= AUTO_POST_THRESHOLD:
        return "posted"
    return "review"


def process(transactions):
    """Categorise a batch and return a list of result rows. Pure, no printing."""
    results = []
    for txn in transactions:
        category, confidence = categorize(txn["vendor"])
        results.append(
            {
                "vendor": txn["vendor"],
                # Decimal keeps money exact for display, no float drift.
                "amount": Decimal(txn["amount"]),
                "category": category,
                "confidence": confidence,
                "status": decide_status(confidence),
            }
        )
    return results


def main():
    print("Transaction categoriser (demo)")
    print(f"AUTO_POST_THRESHOLD = {AUTO_POST_THRESHOLD} (demo tunable, not a production rule)")
    print("-" * 78)
    header = f"{'VENDOR':<32} {'CATEGORY':<16} {'CONF':>5} {'AMOUNT':>10}  STATUS"
    print(header)
    print("-" * 78)
    for row in process(SAMPLE_TRANSACTIONS):
        amount = format(row["amount"], ",.2f")
        print(
            f"{row['vendor']:<32} "
            f"{row['category']:<16} "
            f"{row['confidence']:>4}% "
            f"GBP {amount:>7}  "
            f"{row['status']}"
        )
    print("-" * 78)
    print("Rent posts at 99% (auto posted). B&Q parks at 62% (below the line, review).")


if __name__ == "__main__":
    main()
