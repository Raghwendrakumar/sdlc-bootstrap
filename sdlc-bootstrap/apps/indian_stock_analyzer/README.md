# Indian Stock Market Analyzer

Streamlit application that analyses NSE-listed equities and ranks them by a
composite technical + fundamental score to surface the **top 10 investment
opportunities**.

---

## Features

| Category | Indicators / Metrics |
|---|---|
| **Technical** | RSI (14), MACD, Bollinger Bands, MA20/50/200, Price Momentum (1M/3M/6M), Volume surge, 52-week position |
| **Fundamental** | P/E ratio, P/B ratio, ROE, Revenue growth, Profit margins, Debt/Equity, Dividend yield |
| **Risk** | ATR-based volatility, Debt level, Market cap tier |

### Key Capabilities
- Covers **60+ NSE stocks** from Nifty 50 and Nifty Next 50 universe
- Sector filter (IT, Banking, FMCG, Pharma, Energy, Metals, Auto, Cement)
- Adjustable **Technical vs Fundamental weight** slider
- Risk level filter (Low / Medium / High)
- Interactive candlestick chart with moving averages
- Per-stock radar chart showing all scoring dimensions
- Momentum bar chart and RSI scatter for all top 10 picks
- Full ranked list with export capability

---

## Scoring Methodology

### Technical Score (default 50%)
| Signal | Weight | Best Value |
|---|---|---|
| RSI | 20% | 35–55 (buy zone) |
| MACD | 20% | Positive histogram + bullish crossover |
| MA Trend | 20% | Golden cross + price above MA50/200 |
| Bollinger Band position | 10% | Near lower band |
| Momentum (1M/3M/6M) | 15% | Positive, improving trend |
| Volume | 5% | Volume surge confirms trend |
| 52-week position | 10% | Closer to 52W low = more upside |

### Fundamental Score (default 50%)
| Metric | Weight | Best Value |
|---|---|---|
| P/E Ratio | 25% | 10–15x |
| P/B Ratio | 15% | < 1–3x |
| Revenue Growth | 20% | High positive growth |
| Profit Margins | 15% | High margins |
| ROE | 15% | > 20% |
| Debt/Equity | 5% | < 0.3 |
| Dividend Yield | 5% | 1.5–5% |

---

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
streamlit run app.py
```

App opens at `http://localhost:8501` by default.

---

## Data Source

All data is fetched in real time from **Yahoo Finance** via the `yfinance` library.
NSE tickers use the `.NS` suffix (e.g. `RELIANCE.NS`).

Data is cached for **1 hour** per session to avoid redundant API calls.

---

## Disclaimer

> **This application is for educational and research purposes only.**
> It does not constitute financial advice. Always do your own due diligence
> before making any investment decisions.
