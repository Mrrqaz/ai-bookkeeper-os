#!/usr/bin/env python3
"""close_pack_writer.py

Illustrative month-end pack assembler for the AI Bookkeeper OS reference repo.

I take a small reconciled ledger sample and assemble the month-end pack summary:
the P&L, the open items still waiting on a person, and the approval checklist that
states plainly what the system did not do. This is a sanitised, fictional demo,
not a live pipeline: the data is embedded inline, there is no file access, no
network, and no credentials.

The line the whole repo holds to: the system prepares the close, a person approves
and files it. So this pack files nothing and pays nothing. It assembles evidence
and hands the owner a clean yes or no.

One note on the Apex Roofing roof repair. The GBP 1,250.00 cost is booked into the
P&L (bookkeeping recognises the cost), but the payment itself is held as an open
item awaiting approval because it is over the GBP 500 gate. Booking a cost and
releasing a payment are two different acts. That is why 1,250.00 sits in the costs
total and also appears in open items. It is intended, not a double count.
"""

from decimal import Decimal

# Reconciled income rows (rent received). These 5 sum to 5,695.00.
INCOME_ROWS = [
    {"tenant": "Okafor", "property": "12 Elm Court", "amount": "1150.00"},
    {"tenant": "Patel", "property": "4 Birch Lane", "amount": "1200.00"},
    {"tenant": "Tenant", "property": "22 Oak Rise", "amount": "1095.00"},
    {"tenant": "Tenant", "property": "9 Cedar Close", "amount": "1175.00"},
    {"tenant": "Tenant", "property": "15 Ash Grove", "amount": "1075.00"},
]

# Reconciled cost rows (into the P&L). The duplicate J. Murphy payment is already
# deduplicated here, so plumbing appears once. These 10 sum to 2,519.83.
COST_ROWS = [
    {"counterparty": "J. Murphy Plumbing", "category": "direct property", "amount": "240.00"},
    {"counterparty": "Screwfix", "category": "direct property", "amount": "46.83"},
    {"counterparty": "B&Q", "category": "direct property", "amount": "128.00"},
    {"counterparty": "Apex Roofing", "category": "direct property", "amount": "1250.00"},
    {"counterparty": "Gas safety certificate", "category": "direct property", "amount": "90.00"},
    {"counterparty": "End-of-tenancy cleaning", "category": "direct property", "amount": "145.00"},
    {"counterparty": "Grounds / gardening", "category": "direct property", "amount": "200.00"},
    {"counterparty": "Landlord insurance", "category": "overheads", "amount": "320.00"},
    {"counterparty": "Accounting software", "category": "overheads", "amount": "45.00"},
    {"counterparty": "Bank / payment fees", "category": "overheads", "amount": "55.00"},
]

# Open items: things a person still has to resolve. The missing Adams rent is a
# missing receipt (not part of the 5,695.00 received). The Apex payment is held.
OPEN_ITEMS = [
    {
        "label": "Missing Adams rent (7 Willow Way)",
        "amount": "1075.00",
        "note": "expected on the rent roll, never received, tenant chaser drafted and held",
    },
    {
        "label": "Apex Roofing roof payment",
        "amount": "1250.00",
        "note": "cost booked, payment over the GBP 500 gate, awaiting owner approval",
    },
]


def _money(value):
    """Format a Decimal as GBP with two places and thousands separators."""
    return f"GBP {format(value, ',.2f')}"


def assemble_pack(income_rows, cost_rows, open_items):
    """Assemble the full month-end pack as one text block. Pure, single return path.

    I total income and costs from the reconciled rows, derive net, then lay out the
    P&L, the open items, and the approval checklist. Nothing here files or pays.
    """
    rent_total = sum((Decimal(r["amount"]) for r in income_rows), Decimal("0.00"))
    costs_total = sum((Decimal(r["amount"]) for r in cost_rows), Decimal("0.00"))
    net = rent_total - costs_total

    lines = []
    lines.append("Month-end pack: Oakline Lettings Ltd, June 2026 (demo)")
    lines.append("=" * 66)

    lines.append("")
    lines.append("P&L summary")
    lines.append("-" * 66)
    lines.append(f"  Rent received   {_money(rent_total)}")
    lines.append(f"  Costs           {_money(costs_total)}")
    lines.append(f"  Net             {_money(net)}")

    lines.append("")
    lines.append("Open items (waiting on a person)")
    lines.append("-" * 66)
    for item in open_items:
        lines.append(f"  {item['label']}: {_money(Decimal(item['amount']))}")
        lines.append(f"    {item['note']}")

    lines.append("")
    lines.append("Approval checklist")
    lines.append("-" * 66)
    lines.append("  Nothing was filed. Nothing was paid. The tenant chaser is held.")
    lines.append("  Every gated item above waits for the owner to approve or reject.")

    return "\n".join(lines)


def main():
    # Single print path: assemble once, print once.
    print(assemble_pack(INCOME_ROWS, COST_ROWS, OPEN_ITEMS))


if __name__ == "__main__":
    main()
