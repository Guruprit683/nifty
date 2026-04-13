# ===================================
# Risk Calculation Module — Dynamic
# ===================================

import numpy as np

def calculate_risk(df, all_vols=None):
    """
    Dynamic volatility-based risk model.
    - df: single stock historical data
    - all_vols: list of volatilities of multiple stocks (optional)
    """

    if df is None or len(df) < 10:
        return "Unknown"

    returns = df["Close"].pct_change().dropna()
    if len(returns) == 0:
        return "Unknown"

    vol = np.std(returns)

    # ===== Dynamic thresholds using percentiles =====
    if all_vols is not None and len(all_vols) > 1:
        low_thresh = np.percentile(all_vols, 33)
        high_thresh = np.percentile(all_vols, 66)
    else:
        # fallback static thresholds
        low_thresh = 0.005
        high_thresh = 0.02

    if vol < low_thresh:
        return "LOW "
    elif vol < high_thresh:
        return "MEDIUM "
    else:
        return "HIGH "

