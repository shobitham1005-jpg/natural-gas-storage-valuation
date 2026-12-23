import pandas as pd

# Reuse the price function from Task 1
from task1_price_model import estimate_price

# Task 2: Value a natural gas storage contract
# Value = money from selling gas - money spent buying gas - all costs


def price_storage_contract(
    injection_dates,          # dates we buy gas and put it into storage
    withdrawal_dates,         # dates we take gas out and sell it
    volume_per_injection,     # MMBtu bought on each injection date
    volume_per_withdrawal,    # MMBtu sold on each withdrawal date
    max_storage,              # maximum MMBtu the facility can hold
    storage_cost_per_month,   # fixed rent for the facility, $ per month
    inject_withdraw_fee,      # $ per MMBtu moved in or out
    transport_cost_per_trip,  # $ per delivery to or from the facility
    price_func=estimate_price,
    verbose=True,
):
    events = [(pd.Timestamp(d), "inject") for d in injection_dates] + \
             [(pd.Timestamp(d), "withdraw") for d in withdrawal_dates]
    events.sort(key=lambda e: e[0])

    stored = 0.0
    cash = 0.0
    fees = 0.0
    transport = 0.0

    for date, kind in events:
        price = price_func(date)
        if kind == "inject":
            volume = min(volume_per_injection, max_storage - stored)  # cannot exceed capacity
            cash -= volume * price
            stored += volume
        else:
            volume = min(volume_per_withdrawal, stored)               # cannot sell more than we hold
            cash += volume * price
            stored -= volume
        fees += volume * inject_withdraw_fee
        transport += transport_cost_per_trip
        if verbose:
            print(f"{date.date()}  {kind:<8}  {volume:>12,.0f} MMBtu  @ ${price:5.2f}   in storage: {stored:>12,.0f}")

    first, last = events[0][0], events[-1][0]
    months = (last.year - first.year) * 12 + (last.month - first.month) + 1
    rent = months * storage_cost_per_month

    value = cash - fees - transport - rent
    if verbose:
        print(f"\nGross trading profit:   ${cash:>14,.0f}")
        print(f"Injection/withdraw fees: -${fees:>13,.0f}")
        print(f"Transport costs:         -${transport:>13,.0f}")
        print(f"Storage rent ({months} months): -${rent:>13,.0f}")
        print(f"CONTRACT VALUE:          ${value:>14,.0f}")
    return value


# Shared contract terms
terms = dict(
    volume_per_injection=500_000,
    volume_per_withdrawal=500_000,
    max_storage=1_000_000,
    storage_cost_per_month=50_000,
    inject_withdraw_fee=0.01,
    transport_cost_per_trip=25_000,
)

print("\n=== Example 1: forward contract (uses the model's forecast) ===")
price_storage_contract(
    injection_dates=["2027-04-01", "2027-05-01"],
    withdrawal_dates=["2027-10-01", "2027-11-01"],
    **terms,
)

print("\n=== Example 2: backtest on real history (summer 2025 -> winter 2025/26) ===")
price_storage_contract(
    injection_dates=["2025-05-01", "2025-06-01"],
    withdrawal_dates=["2025-12-01", "2026-01-01"],
    **terms,
)

print("\n=== Example 3: what if we had held gas from spring 2024 to winter 2024/25? ===")
price_storage_contract(
    injection_dates=["2024-03-01", "2024-04-01"],
    withdrawal_dates=["2024-12-01", "2025-01-01"],
    **terms,
)