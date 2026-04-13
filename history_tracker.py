# ==================================================
# HISTORY TRACKER — SAVE ALL PREDICTIONS
# ==================================================

import pandas as pd
import os
from datetime import datetime


FILE = "prediction_history.csv"


def log_prediction(symbol, prediction, confidence, price):
    """
    Save each prediction to history.
    """

    row = {
        "Date": datetime.now(),
        "Symbol": symbol,
        "Prediction": prediction,
        "Confidence": confidence,
        "Price": price
    }

    df = pd.DataFrame([row])

    if not os.path.exists(FILE):
        df.to_csv(FILE, index=False)
    else:
        df.to_csv(FILE, mode="a", header=False, index=False)


def load_history():
    if os.path.exists(FILE):
        return pd.read_csv(FILE)
    else:
        return pd.DataFrame()
