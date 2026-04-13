# ==========================================
# Forecast Module — 7-Day Stock Prediction (Interactive)
# ==========================================

import pandas as pd
import numpy as np
from datetime import timedelta
import streamlit as st
import plotly.graph_objects as go
from predictor import predict_stock

# ==========================
# Forecast function
# ==========================
def generate_forecast(symbol, start, end, last_days=30, forecast_days=7):
    """
    Generates 7-day forecast with interactive Plotly chart
    and confidence bands using historical volatility.
    """

    result = predict_stock(symbol, start, end)
    if result is None:
        st.warning("No data available for forecasting.")
        return None

    df = result["df"]

    # ================= Forecast calculation
    last_close = df['Close'].iloc[-1]
    avg_return = df['Return'].mean()
    std_return = df['Return'].std()
    forecast_prices = []
    lower_band = []
    upper_band = []

    price = last_close
    for i in range(forecast_days):
        noise = np.random.normal(0, std_return)
        price = price * (1 + avg_return + noise)
        forecast_prices.append(price)
        # ±1 std confidence band
        lower_band.append(price * (1 - std_return))
        upper_band.append(price * (1 + std_return))

    forecast_index = [df.index[-1] + timedelta(days=i+1) for i in range(forecast_days)]
    df_forecast = pd.DataFrame({
        "Date": forecast_index,
        "Forecast_Price": forecast_prices,
        "Lower_Band": lower_band,
        "Upper_Band": upper_band
    })

    # ================= Plotly interactive chart
    fig = go.Figure()

    # Historical Close
    fig.add_trace(go.Scatter(
        x=df.index[-last_days:],
        y=df['Close'].iloc[-last_days:],
        mode='lines+markers',
        name="Historical Close",
        line=dict(color='blue'),
        marker=dict(size=6)
    ))

    # Forecast
    fig.add_trace(go.Scatter(
        x=df_forecast['Date'],
        y=df_forecast['Forecast_Price'],
        mode='lines+markers',
        name="Forecast Next 7 Days",
        line=dict(color='orange', dash='dash'),
        marker=dict(symbol='x', size=8)
    ))

    # Confidence Band
    fig.add_trace(go.Scatter(
        x=df_forecast['Date'].tolist() + df_forecast['Date'][::-1].tolist(),
        y=df_forecast['Upper_Band'].tolist() + df_forecast['Lower_Band'][::-1].tolist(),
        fill='toself',
        fillcolor='rgba(255,165,0,0.2)',
        line=dict(color='rgba(255,165,0,0)'),
        hoverinfo="skip",
        showlegend=True,
        name="Confidence Band ±1σ"
    ))

    fig.update_layout(
        title=f"{symbol} — 7 Days Forecast",
        xaxis_title="Date",
        yaxis_title="Price (₹)",
        template="plotly_dark",
        height=500,
        hovermode="x unified"
    )

    st.plotly_chart(fig, width='stretch')


    # ================= Return forecast table
    return df_forecast
