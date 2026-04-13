# live_predict.py
'''
import yfinance as yf
import pandas as pd
import joblib
from datetime import datetime, timedelta

# ==============================
# Load trained model
# ==============================
model = joblib.load("best_stock_model.pkl")
print("✅ Model Loaded")

# ==============================
# NIFTY 50 symbols
# ==============================
symbols = [
    "RELIANCE.NS", "TCS.NS", "INFY.NS",
    # baaki tum apne symbols add kar dena
]

# ==============================
# Date range
# ==============================
end = datetime.today()
start = end - timedelta(days=60)

# ==============================
# Download live data
# ==============================
all_data = []

for sym in symbols:
    data = yf.download(sym, start=start, end=end)
    data["Symbol"] = sym
    all_data.append(data)

df = pd.concat(all_data)
df.reset_index(inplace=True)

print("✅ Live data downloaded")

# ==============================
# SIMPLE Feature engineering
# (same type jo training me kiya)
# ==============================
df = df.sort_values(["Symbol", "Date"])

df["MA5"] = (
    df.groupby("Symbol")["Close"]
      .rolling(window=5)
      .mean()
      .reset_index(level=0, drop=True)
)

df["MA10"] = (
    df.groupby("Symbol")["Close"]
      .rolling(window=10)
      .mean()
      .reset_index(level=0, drop=True)
)

df["Return"] = df.groupby("Symbol")["Close"].pct_change()


df = df.dropna()

# ==============================
# Take latest
# ==============================
latest_df = df.sort_values("Date").groupby("Symbol").tail(1)

# ==============================
# Prepare features
# ==============================
X = latest_df[["Open", "High", "Low", "Close", "Volume", "MA5", "MA10", "Return"]]

# ==============================
# Prediction
# ==============================
pred = model.predict(X)
prob = model.predict_proba(X)[:, 1]

latest_df["Prediction"] = pred
latest_df["Confidence"] = prob

print("\n📈 LIVE MARKET PREDICTION\n")

for _, row in latest_df.iterrows():
    direction = "UP 📈" if row["Prediction"] == 1 else "DOWN 📉"
    conf = round(row["Confidence"] * 100, 2)
    print(f"{row['Symbol']} → {direction} ({conf}%)")
'''
# live_predict.py
# ==========================================
# LIVE STOCK PREDICTION – SAFE & STABLE
# ==========================================
'''
import yfinance as yf
import pandas as pd
import joblib
from datetime import datetime, timedelta

# ==========================================
# LOAD MODEL
# ==========================================
model = joblib.load("best_stock_model.pkl")
print("✅ Model loaded")

# ==========================================
# LOAD SYMBOLS
# ==========================================
symbols_df = pd.read_csv("nse_symbols.csv")
symbols = symbols_df["Symbol"].dropna().unique().tolist()
symbols = [s.strip() + ".NS" for s in symbols]

print(f"📌 Total stocks loaded: {len(symbols)}")

# ==========================================
# DATE RANGE (INCREASED FOR MA20 SAFETY)
# ==========================================
END_DATE = datetime.today() - timedelta(days=1)
START_DATE = END_DATE - timedelta(days=120)

# ==========================================
# DOWNLOAD DATA (BATCH SAFE)
# ==========================================
BATCH_SIZE = 20
all_data = []

for i in range(0, len(symbols), BATCH_SIZE):
    batch = symbols[i:i + BATCH_SIZE]

    try:
        data = yf.download(
            batch,
            start=START_DATE,
            end=END_DATE,
            group_by="ticker",
            threads=True,
            progress=False
        )

        for sym in batch:
            if sym in data and not data[sym].empty:
                df = data[sym].copy()
                df["Symbol"] = sym
                all_data.append(df)

    except Exception as e:
        print(f"⚠️ Batch error {i}: {e}")

if not all_data:
    raise Exception("❌ No valid stock data downloaded")

df = pd.concat(all_data)
df.reset_index(inplace=True)

print("✅ Live market data downloaded")

# ==========================================
# FEATURE ENGINEERING (ROBUST)
# ==========================================
df = df.sort_values(["Symbol", "Date"])

df["Return"] = df.groupby("Symbol")["Close"].pct_change(fill_method=None)
df["MA5"] = df.groupby("Symbol")["Close"].transform(lambda x: x.rolling(5).mean())
df["MA20"] = df.groupby("Symbol")["Close"].transform(lambda x: x.rolling(20).mean())
df["Prev_Close"] = df.groupby("Symbol")["Close"].shift(1)
df["Price_Change"] = df["Close"] - df["Prev_Close"]

# IMPORTANT: drop only rows where ALL features missing
df = df.dropna(subset=[
    "Open", "High", "Low", "Close", "Volume",
    "Return", "MA5", "MA20", "Prev_Close", "Price_Change"
])

# ==========================================
# LATEST ROW PER STOCK
# ==========================================
latest_df = df.groupby("Symbol").tail(1)

print(f"📊 Stocks ready for prediction: {len(latest_df)}")

if latest_df.empty:
    raise Exception("❌ No stock has sufficient data for prediction")

# ==========================================
# FEATURES
# ==========================================
FEATURES = [
    "Open", "High", "Low", "Close", "Volume",
    "Return", "MA5", "MA20", "Prev_Close", "Price_Change"
]

X = latest_df[FEATURES]

# ==========================================
# PREDICTION
# ==========================================
pred = model.predict(X)
prob = model.predict_proba(X)[:, 1]

latest_df["Prediction"] = pred
latest_df["Confidence"] = prob

# ==========================================
# OUTPUT (TOP SIGNALS)
# ==========================================
print("\n📈 LIVE MARKET PREDICTIONS (TOP 15)\n")

top = latest_df.sort_values("Confidence", ascending=False).head(15)

for _, row in top.iterrows():
    signal = "UP 📈" if row["Prediction"] == 1 else "DOWN 📉"
    conf = round(row["Confidence"] * 100, 2)

    print(
        f"{row['Symbol']} → {signal} | "
        f"Confidence: {conf}% | "
        f"Close: ₹{round(row['Close'], 2)}"
    )
'''

# live_predict.py
# ==================================================
# LIVE STOCK PRICE DIRECTION PREDICTION (NSE)
# INDUSTRY-READY | SAFE | SCALABLE
# ==================================================

import yfinance as yf
import pandas as pd
import joblib
from datetime import datetime, timedelta

# ==================================================
# LOAD TRAINED MODEL
# ==================================================
MODEL_PATH = "best_stock_model.pkl"
model = joblib.load(MODEL_PATH)
print("✅ Model loaded")

# ==================================================
# LOAD SYMBOLS FROM CSV
# ==================================================
symbols_df = pd.read_csv("nse_symbols.csv")

# column assumed: Symbol
symbols = symbols_df["Symbol"].dropna().unique().tolist()
symbols = [s.strip() + ".NS" for s in symbols]

print(f"📌 Total stocks loaded: {len(symbols)}")

# ==================================================
# DATE RANGE (ENOUGH FOR MA20)
# ==================================================
END_DATE = datetime.today() - timedelta(days=1)
START_DATE = END_DATE - timedelta(days=120)

# ==================================================
# DOWNLOAD LIVE DATA (BATCH SAFE)
# ==================================================
BATCH_SIZE = 20
all_data = []

for i in range(0, len(symbols), BATCH_SIZE):
    batch = symbols[i:i + BATCH_SIZE]

    try:
        data = yf.download(
            batch,
            start=START_DATE,
            end=END_DATE,
            group_by="ticker",
            threads=True,
            progress=False
        )

        for sym in batch:
            if sym in data and not data[sym].empty:
                df_sym = data[sym].copy()
                df_sym["Symbol"] = sym
                all_data.append(df_sym)

    except Exception as e:
        print(f"⚠️ Error in batch {i}: {e}")

if not all_data:
    raise Exception("❌ No valid stock data downloaded")

df = pd.concat(all_data)
df.reset_index(inplace=True)

print("✅ Live market data downloaded")

# ==================================================
# FEATURE ENGINEERING (MATCH TRAINING EXACTLY)
# ==================================================
df = df.sort_values(["Symbol", "Date"])

df["Return"] = df.groupby("Symbol")["Close"].pct_change(fill_method=None)
df["MA5"] = df.groupby("Symbol")["Close"].transform(lambda x: x.rolling(5).mean())
df["MA20"] = df.groupby("Symbol")["Close"].transform(lambda x: x.rolling(20).mean())

df["Prev_Close"] = df.groupby("Symbol")["Close"].shift(1)
df["Price_Change"] = df["Close"] - df["Prev_Close"]

# Drop only rows where required features missing
df = df.dropna(subset=[
    "Open", "High", "Low", "Close", "Volume",
    "Return", "MA5", "MA20", "Prev_Close", "Price_Change"
])

# ==================================================
# TAKE LATEST ROW PER STOCK (SAFE COPY)
# ==================================================
latest_df = df.groupby("Symbol").tail(1).copy()

print(f"📊 Stocks ready for prediction: {len(latest_df)}")

if latest_df.empty:
    raise Exception("❌ No stock has sufficient data for prediction")

# ==================================================
# MODEL FEATURES (ORDER MATTERS)
# ==================================================
FEATURES = [
    "Open",
    "High",
    "Low",
    "Close",
    "Volume",
    "Return",
    "MA5",
    "MA20",
    "Prev_Close",
    "Price_Change"
]

X = latest_df[FEATURES]

# ==================================================
# PREDICTION
# ==================================================
pred = model.predict(X)
prob = model.predict_proba(X)[:, 1]

latest_df.loc[:, "Prediction"] = pred
latest_df.loc[:, "Confidence"] = prob

# ==================================================
# DISPLAY OUTPUT (TOP CONFIDENCE SIGNALS)
# ==================================================
print("\n📈 LIVE MARKET PREDICTIONS (TOP 15)\n")

top = latest_df.sort_values("Confidence", ascending=False).head(15)

for _, row in top.iterrows():
    signal = "UP 📈" if row["Prediction"] == 1 else "DOWN 📉"
    conf = round(row["Confidence"] * 100, 2)

    print(
        f"{row['Symbol']} → {signal} | "
        f"Confidence: {conf}% | "
        f"Close: ₹{round(row['Close'], 2)}"
    )

