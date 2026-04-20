import datetime as dt

import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error


DEFAULT_SYMBOL = "CL=F"


def load_price_history(symbol: str, period: str = "5y") -> pd.DataFrame:
    """Fetch historical daily prices from Yahoo Finance."""
    data = yf.download(symbol, period=period, interval="1d", auto_adjust=True, progress=False)
    if data.empty or "Close" not in data:
        return pd.DataFrame()

    close_data = data["Close"]
    if isinstance(close_data, pd.DataFrame):
        # yfinance can return multi-level columns; keep the first close column.
        close_data = close_data.iloc[:, 0]

    history = close_data.to_frame(name="price")
    history.index = pd.to_datetime(history.index)
    history = history.dropna()
    history["price"] = pd.to_numeric(history["price"], errors="coerce")
    history = history.dropna()
    return history


def latest_scalar(df: pd.DataFrame, column: str) -> float:
    """Return the latest numeric value from a dataframe column as a float."""
    value = df[column].iloc[-1]
    if isinstance(value, pd.Series):
        value = value.iloc[0]
    return float(value)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Build lag and rolling window features for one-step-ahead prediction."""
    feature_df = df.copy()
    feature_df["lag_1"] = feature_df["price"].shift(1)
    feature_df["lag_2"] = feature_df["price"].shift(2)
    feature_df["lag_3"] = feature_df["price"].shift(3)
    feature_df["roll_mean_7"] = feature_df["price"].shift(1).rolling(window=7).mean()
    feature_df["roll_mean_30"] = feature_df["price"].shift(1).rolling(window=30).mean()
    feature_df["roll_std_7"] = feature_df["price"].shift(1).rolling(window=7).std()
    feature_df["trend_7"] = feature_df["price"].shift(1) - feature_df["price"].shift(8)

    feature_df = feature_df.dropna()
    return feature_df


def train_model(df: pd.DataFrame) -> tuple[RandomForestRegressor, pd.DataFrame, pd.Series, float]:
    feature_df = add_features(df)
    x = feature_df.drop(columns=["price"])
    y = feature_df["price"]

    split_index = int(len(feature_df) * 0.8)
    if split_index < 30:
        split_index = max(1, len(feature_df) - 1)

    x_train, x_test = x.iloc[:split_index], x.iloc[split_index:]
    y_train, y_test = y.iloc[:split_index], y.iloc[split_index:]

    model = RandomForestRegressor(
        n_estimators=300,
        max_depth=10,
        min_samples_leaf=2,
        random_state=42,
    )
    model.fit(x_train, y_train)

    if len(x_test) > 0:
        pred = model.predict(x_test)
        mae = float(mean_absolute_error(y_test, pred))
    else:
        mae = float("nan")

    return model, x, y, mae


def forecast_future_prices(history: pd.DataFrame, model: RandomForestRegressor, days: int) -> pd.DataFrame:
    """Iteratively forecast future prices using latest known and predicted values."""
    temp = history.copy()
    forecasts = []
    dates = []

    for step in range(days):
        latest = add_features(temp)
        features = latest.drop(columns=["price"]).iloc[-1:]
        next_price = float(model.predict(features)[0])

        next_date = temp.index[-1] + dt.timedelta(days=1)
        while next_date.weekday() >= 5:
            next_date += dt.timedelta(days=1)

        temp.loc[next_date, "price"] = next_price
        dates.append(next_date)
        forecasts.append(next_price)

    return pd.DataFrame({"date": dates, "predicted_price": forecasts}).set_index("date")


def main() -> None:
    st.set_page_config(page_title="Crude Oil Price Predictor", layout="wide")
    st.title("Crude Oil Future Price Predictor")
    st.caption("Model: Random Forest on lagged daily WTI features (Yahoo Finance symbol CL=F).")

    col_a, col_b = st.columns(2)
    with col_a:
        horizon = st.slider("Forecast horizon (business days)", min_value=5, max_value=60, value=15)
    with col_b:
        period = st.selectbox("Historical lookback", options=["1y", "2y", "5y", "10y"], index=2)

    if st.button("Run Forecast", type="primary"):
        with st.spinner("Downloading data and training model..."):
            history = load_price_history(DEFAULT_SYMBOL, period=period)

            if len(history) < 80:
                st.error("Not enough historical data to train a reliable model.")
                return

            model, _, _, mae = train_model(history)
            forecast_df = forecast_future_prices(history, model, horizon)

        last_observed = latest_scalar(history, "price")
        predicted_end = latest_scalar(forecast_df, "predicted_price")
        expected_change_pct = ((predicted_end - last_observed) / last_observed) * 100

        metric_col1, metric_col2, metric_col3 = st.columns(3)
        metric_col1.metric("Last observed close ($/bbl)", f"{last_observed:.2f}")
        metric_col2.metric("Predicted close at horizon", f"{predicted_end:.2f}")
        metric_col3.metric("Expected change", f"{expected_change_pct:.2f}%")

        if not np.isnan(mae):
            st.info(f"Backtest MAE on holdout segment: {mae:.2f} USD/bbl")

        chart_df = pd.concat(
            [
                history.tail(120).rename(columns={"price": "historical"}),
                forecast_df.rename(columns={"predicted_price": "forecast"}),
            ],
            axis=0,
        )
        st.line_chart(chart_df)

        st.subheader("Forecasted Daily Prices")
        st.dataframe(forecast_df.style.format({"predicted_price": "{:.2f}"}), use_container_width=True)

        st.warning(
            "This is an educational forecast based on historical patterns only and is not financial advice."
        )


if __name__ == "__main__":
    main()
