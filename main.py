import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print("Starting...")

# 1. Load the downloaded file (FRED series MHHNGSP: Download -> CSV)
df = pd.read_csv("MHHNGSP.csv")
print("File loaded. Columns:", list(df.columns))

# 2. Clean
df.columns = ["Dates", "Prices"]
df["Dates"] = pd.to_datetime(df["Dates"])
df["Prices"] = pd.to_numeric(df["Prices"], errors="coerce")
df = df.dropna()

# 3. Keep 2015 onwards
df = df[df["Dates"] >= "2015-01-01"].reset_index(drop=True)

# 4. Save a clean copy
df.to_csv("Nat_Gas.csv", index=False)

# 5. Summary
print(df.head())
print("Rows:", len(df))
print("First date:", df["Dates"].min().date(), " Last date:", df["Dates"].max().date())
print("Min price:", df["Prices"].min(), " Max price:", df["Prices"].max())

df["Month"] = df["Dates"].dt.month
print("\nAverage price by month:")
print(df.groupby("Month")["Prices"].mean().round(2))

# 6. Plot and save as an image
plt.figure(figsize=(11, 4))
plt.plot(df["Dates"], df["Prices"], marker="o", markersize=3)
plt.title("Henry Hub natural gas spot price (monthly, $/MMBtu)")
plt.xlabel("Date")
plt.ylabel("Price ($/MMBtu)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("gas_prices.png", dpi=150)
print("\nChart saved as gas_prices.png")
