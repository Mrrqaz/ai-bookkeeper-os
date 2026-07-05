#!/usr/bin/env python3
"""reconcile_ledger.py

Illustrative reconciliation pass for the AI Bookkeeper OS reference repo.

I compare a bank feed against the ledger's rent roll expectations and a simple
payment threshold, then surface the three money problems the fixture is built
around: a duplicate payment, a missing rent, and an over threshold payment.
This is a sanitised, fictional demo, not a live pipeline: the data is embedded
inline, there is no file access, no network, and no credentials.

Reconciliation finds the problems. In the full system exception-staging is what
then routes and queues them for the owner. This script only does the finding.
"""

from collections import Counter
from decimal import Decimal

# Any single payment above this waits for a human. Same idea as the standing
# payment-approval-gate: the system prepares the yes or no, it never releases funds.
OVER_THRESHOLD = Decimal("500.00")

# Bank feed sample. "in" is money received, "out" is money paid. The "ref" on a
# credit is the payment reference I reconcile rent against. I keep amounts as
# strings and build Decimal on read so money stays exact.
BANK_FEED = [
    # Rent credits that actually landed this month.
    {"date": "2026-06-01", "payee": "Okafor", "amount": "1150.00", "direction": "in", "ref": "12 Elm Court"},
    {"date": "2026-06-02", "payee": "Patel", "amount": "1200.00", "direction": "in", "ref": "4 Birch Lane"},
    {"date": "2026-06-01", "payee": "Tenant 22 Oak Rise", "amount": "1095.00", "direction": "in", "ref": "22 Oak Rise"},
    {"date": "2026-06-03", "payee": "Tenant 9 Cedar Close", "amount": "1175.00", "direction": "in", "ref": "9 Cedar Close"},
    {"date": "2026-06-02", "payee": "Tenant 15 Ash Grove", "amount": "1075.00", "direction": "in", "ref": "15 Ash Grove"},
    # Payments out. The J. Murphy Plumbing row appears twice on the same date for
    # the same amount: that is the duplicate. Only one is a real cost.
    {"date": "2026-06-07", "payee": "J. Murphy Plumbing", "amount": "240.00", "direction": "out", "ref": "12 Elm Court boiler"},
    {"date": "2026-06-07", "payee": "J. Murphy Plumbing", "amount": "240.00", "direction": "out", "ref": "12 Elm Court boiler"},
    {"date": "2026-06-18", "payee": "Apex Roofing", "amount": "1250.00", "direction": "out", "ref": "roof repair"},
    # A couple of normal under threshold payments so the feed is not all problems.
    {"date": "2026-06-03", "payee": "Landlord Insurance", "amount": "320.00", "direction": "out", "ref": "annual policy"},
    {"date": "2026-06-01", "payee": "Accounting Software", "amount": "45.00", "direction": "out", "ref": "subscription"},
]

# Rent roll: what recurring rent is expected each month. Adams at 7 Willow Way is
# expected but never landed in the feed above, which is the missing rent problem.
# Note that 15 Ash Grove and Adams are both 1,075.00, so I match on the property
# reference, not on amount, or I would falsely tie Adams to the Ash Grove credit.
RENT_ROLL = [
    {"tenant": "Okafor", "property": "12 Elm Court", "amount": "1150.00"},
    {"tenant": "Patel", "property": "4 Birch Lane", "amount": "1200.00"},
    {"tenant": "Tenant", "property": "22 Oak Rise", "amount": "1095.00"},
    {"tenant": "Tenant", "property": "9 Cedar Close", "amount": "1175.00"},
    {"tenant": "Tenant", "property": "15 Ash Grove", "amount": "1075.00"},
    {"tenant": "Adams", "property": "7 Willow Way", "amount": "1075.00"},
]


def find_duplicates(feed):
    """Flag payments where the same date, payee, and amount appear more than once.

    I key on the triple (date, payee, amount). A count above one means the same
    payment landed twice, which is the duplicate cost the owner should not pay for.
    """
    counts = Counter((r["date"], r["payee"], r["amount"]) for r in feed)
    exceptions = []
    for (date, payee, amount), count in counts.items():
        if count > 1:
            exceptions.append(
                {
                    "type": "duplicate",
                    "detail": f"{payee} on {date} appears {count} times, only one is a real cost",
                    "amount": Decimal(amount),
                }
            )
    return exceptions


def find_missing_rents(feed, rent_roll):
    """Flag rent roll expectations that never showed up as a credit in the feed.

    I match on the property reference of incoming credits, not on amount, so two
    different tenants who happen to pay the same figure do not cancel each other.
    """
    received_refs = {r["ref"] for r in feed if r["direction"] == "in"}
    exceptions = []
    for expected in rent_roll:
        if expected["property"] not in received_refs:
            exceptions.append(
                {
                    "type": "missing",
                    "detail": f"{expected['tenant']} rent for {expected['property']} expected but not received",
                    "amount": Decimal(expected["amount"]),
                }
            )
    return exceptions


def find_over_threshold(feed):
    """Flag any outgoing payment above the approval threshold."""
    exceptions = []
    for row in feed:
        if row["direction"] == "out" and Decimal(row["amount"]) > OVER_THRESHOLD:
            exceptions.append(
                {
                    "type": "over_threshold",
                    "detail": f"{row['payee']} payment on {row['date']} is above the GBP {format(OVER_THRESHOLD, ',.2f')} gate",
                    "amount": Decimal(row["amount"]),
                }
            )
    return exceptions


def reconcile(feed, rent_roll):
    """Run all three checks and return one combined exception list. Pure, no printing."""
    exceptions = []
    exceptions.extend(find_duplicates(feed))
    exceptions.extend(find_missing_rents(feed, rent_roll))
    exceptions.extend(find_over_threshold(feed))
    return exceptions


def main():
    print("Ledger reconciliation (demo)")
    print(f"Over threshold gate = GBP {format(OVER_THRESHOLD, ',.2f')}")
    print("-" * 78)
    exceptions = reconcile(BANK_FEED, RENT_ROLL)
    print(f"Found {len(exceptions)} exception(s):")
    print("-" * 78)
    for item in exceptions:
        amount = format(item["amount"], ",.2f")
        print(f"[{item['type']:<14}] GBP {amount:>10}  {item['detail']}")
    print("-" * 78)
    print("Reconciliation finds the problems. Exception-staging then queues them for the owner.")


if __name__ == "__main__":
    main()
