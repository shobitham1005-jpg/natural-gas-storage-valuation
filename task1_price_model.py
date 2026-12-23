import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Task 1: Natural gas price model (trend + seasonality)
# Price(t) = a + b*t + c*sin(2*pi*t/12) + d*cos(2*pi*t/12)
# t = months since the first date

# 1. Load the clean data made by main.py
df = pd.read_csv("Nat_Gas.csv", parse_dates=["Dates"])
start = df["Dates"].min()


def months_since_start(dates):
    dates = pd.to_datetime(dates)
    return (dates.dt.year - start.year) * 12 + (dates.dt.month - start.month) + (dates.dt.day - 1) / 30.0


def design_matrix(t):
    t = np.asarray(t, dtype=float)
    return np.column_stack([
        np.ones_like(t),
        t,
        np.sin(2 * np.pi * t / 12),
        np.cos(2 * np.pi * t / 12),
    ])


df["t"] = months_since_start(df["Dates"])

# 2. Decision: leave out the 2021-2023 energy-crisis period when fitting
EXCLUDE_CRISIS = True
crisis = (df["Dates"] >= "2021-01-01") & (df["Dates"] < "2023-07-01")
fit_mask = ~crisis if EXCLUDE_CRISIS else pd.Series(True, index=df.index)

# 3. Holdout test: fit without the last 12 months, then test on them
test_mask = df["Dates"] > df["Dates"].max() - pd.DateOffset(months=12)
train = df[fit_mask & ~test_mask]
test = df[test_mask]

coef_train, *_ = np.linalg.lstsq(design_matrix(train["t"]), train["Prices"], rcond=None)
pred_test = design_matrix(test["t"]) @ coef_train
mae = np.mean(np.abs(test["Prices"] - pred_test))
print(f"Holdout test (last 12 months): mean absolute error = ${mae:.2f}/MMBtu")

# 4. Final model: fit on all usable data
final = df[fit_mask]
coef, *_ = np.linalg.lstsq(design_matrix(final["t"]), final["Prices"], rcond=None)
a, b, c, d = coef
amplitude = np.sqrt(c**2 + d**2)
print(f"Base level a = {a:.2f}, trend b = {b*12:+.3f} $/year, seasonal swing = +/-{amplitude:.2f} $")


# 5. The function the desk needs: give a date, get a price
def estimate_price(date):
    date = pd.Timestamp(date)
    last = df["Dates"].max()
    if date > last + pd.DateOffset(months=12):
        raise ValueError("Only estimates up to 12 months past the last data point.")
    t = months_since_start(pd.Series([date])).iloc[0]
    if df["Dates"].min() <= date <= last:
        # Inside the data: interpolate between actual observations
        return float(np.interp(t, df["t"], df["Prices"]))
    # Past the data: use the fitted trend + seasonality model
    return float((design_matrix([t]) @ coef)[0])


# 6. Try it
for d_ in ["2018-06-15", "2022-08-01", "2026-01-15", "2027-01-01", "2027-07-01"]:
    print(d_, "->", round(estimate_price(d_), 2))

# 7. Chart: actual prices, fitted model, and 12-month forecast
future = pd.date_range(df["Dates"].max(), df["Dates"].max() + pd.DateOffset(months=12), freq="MS")
all_dates = pd.Series(pd.date_range(df["Dates"].min(), future.max(), freq="MS"))
fitted = design_matrix(months_since_start(all_dates)) @ coef

plt.figure(figsize=(11, 4))
plt.plot(df["Dates"], df["Prices"], marker="o", markersize=3, label="Actual")
plt.plot(all_dates, fitted, label="Trend + seasonality model")
plt.axvspan(pd.Timestamp("2021-01-01"), pd.Timestamp("2023-07-01"), color="grey", alpha=0.15, label="Excluded from fit")
plt.axvline(df["Dates"].max(), linestyle="--", color="black", linewidth=0.8)
plt.title("Henry Hub gas price: model and 12-month forecast")
plt.ylabel("Price ($/MMBtu)")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("task1_model.png", dpi=150)
print("\nChart saved as task1_model.png")