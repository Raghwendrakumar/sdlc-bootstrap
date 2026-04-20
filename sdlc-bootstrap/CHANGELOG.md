# Changelog

All notable changes to this project will be documented in this file.

## 2026-04-20
- Added Indian Stock Market Analyzer app at `apps/indian_stock_analyzer/app.py`.
- Analyses 60+ NSE-listed stocks using technical indicators (RSI, MACD, Bollinger Bands, MA20/50/200, momentum) and fundamental metrics (P/E, P/B, ROE, revenue growth, debt/equity, dividend yield).
- Scores each stock with a configurable Technical vs Fundamental weight and ranks top 10 investment opportunities.
- Added sector filter, risk level filter (Low/Medium/High), interactive candlestick chart, radar score breakdown, and momentum/RSI visualisations.
- Added dependency manifest at `apps/indian_stock_analyzer/requirements.txt`.
- Added usage guide at `apps/indian_stock_analyzer/README.md`.
- Refined the stock analyzer to support live NIFTY 500 constituent loading (with curated-universe fallback) and top-10 ranking across that broader universe.
- Added dynamic analysis scale controls (stocks-to-analyze and parallel worker count) to keep large-universe scans practical.
- Improved NIFTY 500 constituent loading reliability by using NSE index API as the primary source and Wikipedia table parsing as secondary fallback.
- Added auto cache-clear and one-time retry when live NIFTY 500 fetch fails, reducing sticky fallback behavior from cached transient errors.
- Added a bundled local NIFTY 500 snapshot at `apps/indian_stock_analyzer/nifty500_snapshot.csv` and wired it as fallback before the curated universe.
- Fixed NSE symbol normalization for `.NS` tickers to prevent malformed symbols during snapshot loading.
- Added `lxml` dependency in `apps/indian_stock_analyzer/requirements.txt` to support HTML table parsing in environments where live endpoints are available.
- Fixed `StreamlitDuplicateElementId` by adding explicit unique keys to Plotly chart elements rendered across tabs.

## 2026-04-18
- Added a standalone Python script at `fibonacci.py` to generate and print a Fibonacci series for a user-provided term count.

## 2026-04-06
- Added a new Streamlit app at `apps/crude_oil_predictor/app.py` to forecast future crude oil prices.
- Added app dependency manifest at `apps/crude_oil_predictor/requirements.txt`.
- Added app usage guide at `apps/crude_oil_predictor/README.md`.
- Fixed a `TypeError` in metric rendering by normalizing Yahoo `Close` data to a single numeric `price` column and safely extracting scalar values.
