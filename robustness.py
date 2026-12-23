import numpy as np
import pandas as pd

# ------------------------------------------------------------
# Robustness checks: is the result real or luck?
# 1. Trial count: how many buy/sell windows were tested
# 2. Year-by-year results for the best windows (not just the median)
# 3. Does excluding the 2021-23 crisis change the model?
# ------------------------------------------------------------

df = pd.read_csv("Nat_Gas.csv", parse_dates=["Dates"])
price = df.set_index("Dates")["Prices"]

VOLUME, RENT, FEE, TRANSPORT = 1_000_000, 50_000, 0.01, 25_000


def window_value(year, buy_month, sell_month):
    hold = (sell_month - buy_month) % 12
    buy = pd.Timestamp(year=year, month=buy_month, day=1)
    sell = buy + pd.DateOffset(months=hold)
    if buy not in price.index or sell not in price.index:
        return np.nan
    cost = RENT * (hold + 1) + FEE * VOLUME * 2 + TRANSPORT * 2
    return (price[sell] - price[buy]) * VOLUME - cost


# 1. Trial count
pairs = [(b, s) for b in range(1, 13) for s in range(1, 13) if b != s]
print(f"1. Buy/sell windows tested: {len(pairs)}")

# 2. Year by year for the best windows
print("\n2. Year-by-year value ($M) for the best windows")
names = {4: "Apr", 5: "May", 6: "Jun"}
rows = {}
for b in [4, 5, 6]:
    vals = {y: window_value(y, b, 1) for y in range(2015, 2026)}
    rows[f"{names[b]} -> Jan"] = vals
table = pd.DataFrame(rows).T / 1e6
print(table.round(2).to_string())
for name, r in table.iterrows():
    r = r.dropna()
    print(f"   {name}: profitable in {int((r > 0).sum())} of {len(r)} years, "
          f"median ${r.median():.2f}M, worst ${r.min():.2f}M, best ${r.max():.2f}M")
table.round(3).to_csv("robustness_by_year.csv")

# Excluding crisis years from the window test
calm = table.drop(columns=[2020, 2021, 2022], errors="ignore")
print("\n   Excluding buy years 2020-2022:")
for name, r in calm.iterrows():
    r = r.dropna()
    print(f"   {name}: profitable in {int((r > 0).sum())} of {len(r)} years, median ${r.median():.2f}M")


# 3. Model with vs without the crisis period
start = df["Dates"].min()
t = ((df["Dates"].dt.year - start.year) * 12 + (df["Dates"].dt.month - start.month)).astype(float)
X = np.column_stack([np.ones_like(t), t, np.sin(2 * np.pi * t / 12), np.cos(2 * np.pi * t / 12)])
crisis = ((df["Dates"] >= "2021-01-01") & (df["Dates"] < "2023-07-01")).values

print("\n3. Model fit with and without the 2021-23 crisis")
for label, mask in [("Crisis excluded", ~crisis), ("Crisis included", np.ones(len(df), bool))]:
    coef, *_ = np.linalg.lstsq(X[mask], df["Prices"].values[mask], rcond=None)
    amp = np.hypot(coef[2], coef[3])
    print(f"   {label:16s}: base ${coef[0]:.2f}, trend {coef[1]*12:+.3f} $/yr, seasonal swing +/-${amp:.2f}")
