# Natural Gas Storage Valuation

**Pricing a natural gas storage contract using real Henry Hub market data (2015–2026), in Python.**

*Author: Shobitha Sajjehundi Mahadesh, MS Finance, Brandeis University*

Inspired by the structure of bank quantitative research case studies: a commodity trading desk asks the quant team to (1) estimate gas prices for any date and (2) value a client's storage contract.

![Project dashboard](dashboard_preview.png)

**[Open the live interactive dashboard](https://shobitham1005-jpg.github.io/natural-gas-storage-valuation/dashboard.html)** (rotate the 3D charts, hover for values) · [3D storage value surface](https://shobitham1005-jpg.github.io/natural-gas-storage-valuation/storage_value_3d.html)

---

## Key finding

**Storage makes its money from volatility and shocks, not from the average seasonal pattern.**

- Using only the smooth trend + seasonality forecast, a sample 2027 contract is worth **–$0.21M**: the expected winter–summer spread (~$0.30/MMBtu) does not cover carrying costs.
- Using actual historical prices, the same contract earned **+$2.35M** in 2025/26 (Winter Storm Fern spike) and **+$1.36M** in 2024/25 (buying at record lows).
- A forecast that only captures the average season therefore **undervalues storage**. This is why trading desks value storage as an *option* on future price moves and use the futures curve rather than a point forecast.

![Contract values](contract_values.png)

---

## Data

| Item | Detail |
|---|---|
| Source | U.S. EIA, via FRED (series `MHHNGSP`) |
| Series | Henry Hub natural gas spot price, monthly average, $/MMBtu |
| Period used | January 2015 – November 2026 (143 months) |
| Range | $1.49 (Mar 2024) to $8.81 (Aug 2022) |

---

## Method

### Task 1: Price estimation (`task1_price_model.py`)

Model:

```
Price(t) = a + b·t + c·sin(2πt/12) + d·cos(2πt/12)
```

- `t` = months since January 2015; the sine/cosine pair captures the 12-month heating cycle.
- Fitted by ordinary least squares.
- **Design choice:** Jan 2021 – Jun 2023 (Winter Storm Uri and the post-2022 energy crisis) is excluded from fitting so a one-off shock does not distort the normal seasonal pattern. It is still shown on the chart.
- **Validation:** the model is fitted without the final 12 months and tested on them.
- `estimate_price(date)` returns:
  - inside the data: linear interpolation between actual monthly prices
  - up to 12 months beyond the data: the fitted model

| Output | Value |
|---|---|
| Base level | $2.55/MMBtu |
| Long-run trend | +$0.04/MMBtu per year (essentially flat) |
| Seasonal swing | ±$0.26/MMBtu (winter high, spring low) |
| Holdout error (last 12 months) | $0.78/MMBtu mean absolute error |

### Task 2: Storage contract valuation (`task2_storage_contract.py`)

```
Contract value = sales revenue − purchase cost − injection/withdrawal fees − transport − storage rent
```

The function handles any set of injection and withdrawal dates, and enforces:
- maximum storage capacity (cannot inject beyond it)
- available inventory (cannot withdraw more than is stored)

Example terms: 1,000,000 MMBtu capacity, 500,000 MMBtu per injection/withdrawal, $50,000/month rent, $0.01/MMBtu fee each way, $25,000 per transport trip.

| Contract | Buy | Sell | Value |
|---|---|---|---|
| Forward 2027 (model forecast) | Apr–May 2027 | Oct–Nov 2027 | **–$211,244** |
| 2025/26 (actual prices) | May–Jun 2025 | Dec 2025 – Jan 2026 | **+$2,350,000** |
| 2024/25 (actual prices) | Mar–Apr 2024 | Dec 2024 – Jan 2025 | **+$1,355,000** |

### Extension: when is storage worth it? (`visuals.py`)

For every buy month and sell month, the median contract value across 2015–2026 (1M MMBtu, after all costs). The median is used so the 2022 crisis and storm spikes don't dominate.

![Storage value heatmap](storage_value_heatmap.png)

- **Best historical window: buy April–June, sell in January** (median ≈ +$0.4M per 1M MMBtu).
- Most other combinations lose money after costs: storage only pays when the buy–sell spread clearly exceeds the cost of carry.
- An interactive 3D version is in `storage_value_3d.html` (open in a browser and drag to rotate).

---

## Robustness: is the result real or luck? (`robustness.py`)

Testing 132 buy/sell windows and reporting the best one invites a "lucky backtest". Three checks:

**1. Year by year, not just the median** (value in $M, 1M MMBtu, after costs)

| Window | Profitable years | Median | Worst | Best |
|---|---|---|---|---|
| Buy Apr → sell Jan | 7 of 11 | +$0.40M | –$3.90M | +$3.73M |
| Buy May → sell Jan | 7 of 11 | +$0.44M | –$5.39M | +$4.08M |
| Buy Jun → sell Jan | 7 of 11 | +$0.42M | –$4.90M | +$4.23M |

Excluding buy years 2020–2022, all three are still profitable in 5 of 8 years (median ≈ +$0.33–0.36M).

**2. Regime split: does excluding the crisis drive the model?**

| Fit | Seasonal swing | Trend |
|---|---|---|
| 2021–23 excluded | ±$0.26 | +$0.04/yr |
| 2021–23 included | ±$0.20 | +$0.08/yr |

The seasonal shape is similar either way; the exclusion mainly stops the 2022 spike from inflating the trend.

**3. Conclusion**

The spring-buy / January-sell pattern is **real but not reliable**: it wins about two years in three, yet one bad year (buying at 2022's high prices before the crash) wipes out several good ones. A storage owner would **lock in the spread with futures** (buy summer futures, sell winter futures) rather than take the unhedged price risk.

---

![Gas price model](task1_model.png)

## Market context: what the model cannot see

| Period | Price move | Driver |
|---|---|---|
| 2020 | Lows near $1.60–1.80 | COVID-19 demand collapse |
| Feb 2021 | Spike to ~$5.35 | Winter Storm Uri |
| 2022 | Peak $8.81 | Energy crisis after Russia's invasion of Ukraine |
| 2024 | Record low $1.49 | Mild winter, record production, storage well above average |
| 2025 | Average rises ~56% | New LNG export capacity lifting demand |
| Jan 2026 | ~$7.72 monthly average | Winter Storm Fern: heating demand up, production freeze-offs |

The common thread is **storage levels**: full storage means low prices, drained storage means high prices.

---

## Limitations

1. **No fundamentals.** The model uses only time and season, not storage levels, weather, production, LNG exports, macro conditions or geopolitics.
2. **Shocks are unpredictable** by a smooth seasonal model, and the fitted seasonal swing is smaller than real winter spikes.
3. **Monthly averages** smooth out daily spikes (e.g., Henry Hub daily prices well above the monthly average during storms).
4. **Simplifications:** no interest/financing cost, no transport delays, flat fees, monthly resolution.
5. **Forecast horizon:** estimates only up to 12 months beyond the data.

## Next steps

- Add EIA weekly storage levels (vs. 5-year average) as a model input.
- Replace the forecast with the **Henry Hub futures curve** (market-implied prices).
- Value the **option** to inject/withdraw flexibly using Monte Carlo simulation of mean-reverting prices, and compare with the intrinsic value above.

---

## How to run

```bash
pip install pandas numpy matplotlib plotly
python main.py                    # load and clean data -> Nat_Gas.csv, gas_prices.png
python task1_price_model.py       # price model -> task1_model.png
python task2_storage_contract.py  # contract valuation examples
python visuals.py                 # contract_values.png, heatmap, 3D surface
python robustness.py              # year-by-year and regime checks
```

`dashboard.html` is a self-contained one-page summary (open it in any browser).

`main.py` expects `MHHNGSP.csv`, downloaded from https://fred.stlouisfed.org/series/MHHNGSP (Download → CSV).

## Files

| File | Purpose |
|---|---|
| `main.py` | Load, clean and plot Henry Hub data |
| `task1_price_model.py` | Trend + seasonality model and `estimate_price()` |
| `task2_storage_contract.py` | `price_storage_contract()` and three examples |
| `visuals.py` | Contract value chart, heatmap and 3D surface |
| `robustness.py` | Year-by-year and regime-split checks |
| `dashboard.html` | One-page visual summary of the project |
| `Nat_Gas.csv` | Cleaned monthly prices, 2015–2026 |

## Sources

- Henry Hub spot price data: FRED series MHHNGSP (U.S. EIA)
- EIA, *Today in Energy*: "Spot Henry Hub natural gas prices hit a historic low in 2024" (Jan 2025)
- EIA, *Today in Energy*: "EIA expects higher wholesale U.S. natural gas prices as demand increases" (Jan 2025)
- EIA, *Today in Energy*: "In 2025, U.S. natural gas spot prices increased from 2024's record low" (Jan 2026)
- EIA, *Short-Term Energy Outlook*, February 2026 (Winter Storm Fern)
