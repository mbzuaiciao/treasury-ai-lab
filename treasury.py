"""Synthetic FX risk calculator; rates are USD per foreign currency unit."""
from collections import defaultdict
from decimal import Decimal

def exposure(cashflows, forwards):
    """Signed receipts/payments and signed foreign legs; group by currency/date."""
    totals = defaultdict(Decimal)
    for row in [*cashflows, *forwards]:
        totals[row["currency"], row["date"]] += Decimal(str(row["amount"]))
    return dict(totals)

def stress_usd(net, rates, shocks):
    """Change in USD value under proportional spot shocks.

    Fixed USD forward legs have zero spot sensitivity. This is an
    undiscounted settlement sensitivity, not mark-to-market valuation.
    """
    return sum((amount * Decimal(str(rates[currency])) *
                Decimal(str(shocks.get(currency, 0)))
                for (currency, date), amount in net.items()), Decimal(0))

def residual(amount, hedge_ratio):
    """Remaining foreign currency after a new offsetting hedge."""
    ratio = Decimal(str(hedge_ratio))
    if not Decimal(0) <= ratio <= Decimal(1):
        raise ValueError("hedge ratio must be between zero and one")
    return Decimal(str(amount)) * (1 - ratio)
