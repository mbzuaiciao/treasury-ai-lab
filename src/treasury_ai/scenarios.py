"""Frozen illustrative portfolio; amounts are foreign currency units."""
from decimal import Decimal
from treasury_ai.treasury import exposure, residual, stress_usd

RATES = {"EUR": "1.10", "GBP": "1.25", "JPY": "0.007"}
CASHFLOWS = [
    {"currency": "EUR", "date": "2027-03-31", "amount": 12000000},
    {"currency": "EUR", "date": "2027-03-31", "amount": -4000000},
    {"currency": "EUR", "date": "2027-06-30", "amount": 6000000},
    {"currency": "GBP", "date": "2027-03-31", "amount": 3000000},
    {"currency": "GBP", "date": "2027-06-30", "amount": -2000000},
    {"currency": "JPY", "date": "2027-03-31", "amount": -900000000},
]
FORWARDS = [
    {"currency": "EUR", "date": "2027-03-31", "amount": -3000000},
    {"currency": "JPY", "date": "2027-03-31", "amount": 300000000},
]
SCENARIOS = {
    "USD strengthens": {"EUR": "-0.10", "GBP": "-0.10", "JPY": "-0.10"},
    "USD weakens": {"EUR": "0.10", "GBP": "0.10", "JPY": "0.10"},
    "Adverse divergence": {"EUR": "-0.12", "GBP": "-0.08", "JPY": "0.15"},
    "Reverse divergence": {"EUR": "0.12", "GBP": "0.08", "JPY": "-0.15"},
}
RATIOS = ("0", "0.50", "0.75", "1")

def evaluate():
    net = exposure(CASHFLOWS, FORWARDS)
    rows = []
    for ratio in RATIOS:
        remaining = {key: residual(amount, ratio) for key, amount in net.items()}
        gross = sum(abs(amount) * Decimal(RATES[key[0]])
                    for key, amount in remaining.items())
        changes = {name: stress_usd(remaining, RATES, shock)
                   for name, shock in SCENARIOS.items()}
        rows.append((ratio, gross, changes, max(Decimal(0), -min(changes.values()))))
    return rows

if __name__ == "__main__":
    print("Synthetic exposures (foreign currency units):")
    for key, amount in sorted(exposure(CASHFLOWS, FORWARDS).items()):
        print(*key, amount)
    print("Ratio | gross USD | scenario changes USD | worst loss USD")
    for ratio, gross, changes, loss in evaluate():
        print(ratio, f"{gross:,.2f}", {k: f"{v:,.2f}" for k,v in changes.items()}, f"{loss:,.2f}")
