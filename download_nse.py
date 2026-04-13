import yfinance as yf
import pandas as pd
import time
from tqdm import tqdm

# ==============================
# SETTINGS
# ==============================
START_DATE = "2025-01-01"
END_DATE = "2026-02-08"   # keep next day of 7th
BATCH_SIZE = 40          # safe for Yahoo
OUTPUT_FILE = "nse_live_data.csv"
# ==============================

# read symbols
symbols_df = pd.read_csv("nse_symbols.csv")
symbols = symbols_df["Symbol"].dropna().unique().tolist()

# convert to Yahoo format
symbols = [s.strip() + ".NS" for s in symbols]

all_data = []

print(f"Total Stocks: {len(symbols)}")

for i in tqdm(range(0, len(symbols), BATCH_SIZE)):
    batch = symbols[i:i+BATCH_SIZE]

    try:
        data = yf.download(
            batch,
            start=START_DATE,
            end=END_DATE,
            group_by="ticker",
            auto_adjust=False,
            threads=True
        )

        for stock in batch:
            if stock in data:
                df = data[stock].copy()
                df["Symbol"] = stock.replace(".NS", "")
                df["Date"] = df.index
                all_data.append(df.reset_index(drop=True))

        time.sleep(2)

    except Exception as e:
        print(f"Error in batch {i}: ", e)

# combine everything
final_df = pd.concat(all_data, ignore_index=True)

# rearrange
cols = ["Date", "Symbol", "Open", "High", "Low", "Close", "Adj Close", "Volume"]
final_df = final_df[cols]

# save
final_df.to_csv(OUTPUT_FILE, index=False)

print("✅ DONE. File saved as:", OUTPUT_FILE)
