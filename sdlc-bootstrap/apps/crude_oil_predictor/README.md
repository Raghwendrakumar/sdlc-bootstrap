# Crude Oil Price Predictor App

This app predicts short-term future prices for WTI crude oil using a machine learning model trained on historical daily close prices.

## Features
- Downloads historical WTI data from Yahoo Finance (`CL=F`)
- Builds lag and rolling statistical features
- Trains a Random Forest regressor
- Forecasts future business-day prices iteratively
- Shows metrics, chart, and forecast table in a Streamlit UI

## Run Locally
1. Install dependencies:
   ```powershell
   pip install -r apps/crude_oil_predictor/requirements.txt
   ```
2. Start the app:
   ```powershell
   streamlit run apps/crude_oil_predictor/app.py
   ```

## Notes
- Forecasts are pattern-based and can be inaccurate during market shocks.
- Output is for educational use only and is not financial advice.
