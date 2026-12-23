import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------------------------------------------
# Visuals for Project A
# 1. Contract value chart for the three example contracts
# 2. Historical storage value by buy month and sell month
#    (heatmap PNG + interactive 3D surface HTML)
# ------------------------------------------------------------

df = pd.read_csv("Nat_Gas.csv", parse_dates=["Dates"])
price = df.set_index("Dates")["Prices"]

# ---------- 1. Contract value chart ----------
contracts = pd.DataFrame({
    "Contract": ["Forward 2027\n(model forecast)", "2025/26\n(actual prices)", "2024/25\n(actual prices)"],
    "Gross spread": [308_756, 2_920_000, 2_025_000],
    "Costs": [-520_000, -570_000, -670_000],
})
contracts["Net value"] = contracts["Gross spread"] + contracts["Costs"]

x = np.arange(len(contracts))
w = 0.27
plt.figure(figsize=(9, 4.5))
plt.bar(x - w, contracts["Gross spread"] / 1e6, w, label="Gross trading profit", color="#4C78A8")
plt.bar(x, contracts["Costs"] / 1e6, w, label="Costs (rent, fees, transport)", color="#F58518")
plt.bar(x + w, contracts["Net value"] / 1e6, w, label="Contract value", color="#54A24B")
for i, v in enumerate(contracts["Net value"] / 1e6):
    label = f"${v:,.2f}M" if v >= 0 else f"-${abs(v):,.2f}M"
    plt.text(i + w, v + (0.08 if v >= 0 else -0.25), label, ha="center", fontsize=9)
plt.axhline(0, color="black", linewidth=0.8)
plt.xticks(x, contracts["Contract"])
plt.ylabel("$ millions")
plt.title("Storage contract value: 1M MMBtu, buy in 2 months, sell in 2 months")
plt.legend(fontsize=8)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("contract_values.png", dpi=150)
print("Saved contract_values.png")

# ---------- 2. Historical value by buy month x sell month ----------
VOLUME = 1_000_000         # MMBtu
RENT = 50_000              # $ per month
FEE = 0.01                 # $ per MMBtu, each way
TRANSPORT = 25_000         # $ per trip (2 trips)

months = range(1, 13)
values = np.full((12, 12), np.nan)   # rows = buy month, cols = sell month

for b in months:
    for s in months:
        hold = (s - b) % 12          # months between buying and selling (sell within 11 months)
        if hold == 0:
            continue
        results = []
        for year in range(2015, 2026):
            buy_date = pd.Timestamp(year=year, month=b, day=1)
            sell_date = buy_date + pd.DateOffset(months=hold)
            if buy_date in price.index and sell_date in price.index:
                spread = price[sell_date] - price[buy_date]
                cost = RENT * (hold + 1) + FEE * VOLUME * 2 + TRANSPORT * 2
                results.append(spread * VOLUME - cost)
        if results:
            values[b - 1, s - 1] = np.median(results)   # median: less distorted by 2022 and storm spikes

labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
grid = pd.DataFrame(values / 1e6, index=labels, columns=labels)
grid.to_csv("storage_value_by_month.csv")

best = grid.stack().idxmax()
print(f"Best historical (median) pair: buy {best[0]}, sell {best[1]} -> ${grid.loc[best]:.2f}M")

lim = np.nanmax(np.abs(values / 1e6))
plt.figure(figsize=(8, 6.5))
im = plt.imshow(values / 1e6, cmap="RdYlGn", vmin=-lim, vmax=lim)
plt.colorbar(im, label="Median contract value ($M)")
plt.xticks(range(12), labels)
plt.yticks(range(12), labels)
plt.xlabel("Sell month")
plt.ylabel("Buy month")
for i in range(12):
    for j in range(12):
        if not np.isnan(values[i, j]):
            plt.text(j, i, f"{values[i, j] / 1e6:.1f}", ha="center", va="center", fontsize=7)
plt.title("Median storage contract value by buy and sell month\n(Henry Hub, 2015-2026, 1M MMBtu, after costs)")
plt.tight_layout()
plt.savefig("storage_value_heatmap.png", dpi=150)
print("Saved storage_value_heatmap.png")

# Interactive 3D surface (open the HTML file in a browser)
try:
    import plotly.graph_objects as go
    fig = go.Figure(data=[go.Surface(
        z=values / 1e6, x=labels, y=labels, colorscale="RdYlGn", cmid=0,
        colorbar=dict(title="$M"),
        hovertemplate="Buy %{y}<br>Sell %{x}<br>Value $%{z:.2f}M<extra></extra>",
    )])
    fig.update_layout(
        title="Median storage contract value by buy and sell month (Henry Hub 2015-2026)",
        scene=dict(xaxis_title="Sell month", yaxis_title="Buy month", zaxis_title="Value ($M)"),
        height=650,
    )
    fig.write_html("storage_value_3d.html", include_plotlyjs="cdn")
    print("Saved storage_value_3d.html (open it in a browser and drag to rotate)")
except ImportError:
    print("Plotly not installed: run  pip install plotly  then rerun to make the 3D chart")
