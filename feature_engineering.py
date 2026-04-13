import pandas as pd
import numpy as np


# =============================
# LOAD DATA
# =============================
# change file name if needed
df = pd.read_csv("nse_live_data.csv")


# =============================
# BASIC CLEANING
# =============================
print("Original Shape:", df.shape)

# remove duplicates
df = df.drop_duplicates()

# convert date
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# remove invalid dates
df = df.dropna(subset=["Date"])

# sort properly
df = df.sort_values(["Symbol", "Date"])

# reset index
df = df.reset_index(drop=True)


# =============================
# HANDLE MISSING VALUES
# =============================
# forward fill company wise
df = df.groupby("Symbol").apply(lambda x: x.fillna(method="ffill"))
df = df.reset_index(drop=True)


# =============================
# FEATURE ENGINEERING
# =============================

# Daily Return
df["Return"] = df.groupby("Symbol")["Close"].pct_change()

# Moving Averages
df["MA5"] = df.groupby("Symbol")["Close"].transform(lambda x: x.rolling(5).mean())
df["MA20"] = df.groupby("Symbol")["Close"].transform(lambda x: x.rolling(20).mean())

# Previous day close
df["Prev_Close"] = df.groupby("Symbol")["Close"].shift(1)

# Price change
df["Price_Change"] = df["Close"] - df["Prev_Close"]


# =============================
# TARGET CREATION
# =============================
# Tomorrow up or down
df["Tomorrow_Close"] = df.groupby("Symbol")["Close"].shift(-1)

df["Target"] = np.where(df["Tomorrow_Close"] > df["Close"], 1, 0)


# =============================
# DROP EXTRA / NaN rows
# =============================
df = df.dropna()


print("After Feature Engineering:", df.shape)


# =============================
# SAVE NEW DATA
# =============================
df.to_csv("processed_nse_data.csv", index=False)

print("✅ Feature engineering complete.")
print("📁 File saved as processed_nse_data.csv")

