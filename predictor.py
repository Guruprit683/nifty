# ==========================================
# Prediction Engine — Fintech Grade
# ==========================================

import yfinance as yf
import pandas as pd
import joblib
import streamlit as st
from config import MODEL_PATH, FEATURE_COLUMNS


# ==========================================
# LOAD MODEL ONCE
# ==========================================   
try:
    model = joblib.load(MODEL_PATH)
except Exception as e:
    st.error(f"❌ Failed to load model: {e}")
    model = None

# ==========================================
# DATA LOADER (CACHED)
# ==========================================
@st.cache_data(ttl=900)  # 15 min
def load_data(symbol, start, end):
    try:
        df = yf.download(symbol, start=start, end=end, progress=False)
        if df.empty:
            st.warning(f"⚠ No data for {symbol}")
        return df
    except Exception as e:
        st.warning(f"⚠ Failed to download {symbol}: {e}")
        return pd.DataFrame()

# ==========================================
# FEATURE BUILDER
# ==========================================
def build_features(df):
    if df is None or df.empty:
        return pd.DataFrame()

    try:
        close = df["Close"]
        df["Return"] = close.pct_change()
        df["MA5"] = close.rolling(5).mean()
        df["MA20"] = close.rolling(20).mean()
        df["Prev_Close"] = close.shift(1)
        df["Price_Change"] = close - df["Prev_Close"]
        return df.dropna()
    except Exception as e:
        st.warning(f"⚠ Feature building failed: {e}")
        return pd.DataFrame()

# ==========================================
# LIVE PRICE FETCHER
# ==========================================
def get_live_price(symbol):
    try:
        ticker = yf.Ticker(symbol)
        price = ticker.fast_info.get("last_price", None)
        if price:
            return float(price)
    except Exception:
        pass

    # fallback
    try:
        hist = yf.Ticker(symbol).history(period="1d")
        if not hist.empty:
            return float(hist["Close"].iloc[-1])
    except Exception:
        pass

    return None

def get_52_week_levels(symbol):
    try:
        df_52 = yf.Ticker(symbol).history(period="1y")

        if df_52.empty:
            return None, None

        return df_52["High"].max(), df_52["Low"].min()

    except:
        return None, None


# ==========================================
# MAIN PREDICTION FUNCTION
# ==========================================
def predict_stock(symbol, start, end):
    if model is None:
        st.error(" Model not loaded.")
        return None

    df = load_data(symbol, start, end)
    if df.empty:
        return None
    # Multi-index safety
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = build_features(df)
    if df.empty:
        return None
    latest = df.tail(1)
    try:
        X = latest[FEATURE_COLUMNS]
    except Exception:
        st.warning(f"⚠ FEATURE_COLUMNS mismatch for {symbol}")
        return None
    try:
        pred = int(model.predict(X)[0])
        prob = float(model.predict_proba(X)[0][1])
    except Exception:
        st.warning(f"⚠ Prediction failed for {symbol}")
        return None
    live_price = get_live_price(symbol)
    return {
        "prediction": pred,
        "confidence": prob,
        "last_close": float(latest["Close"].values[0]),
        "live_price": live_price,
        "df": df
    }
    