# ===================================
# Trading Recommendation Engine — Dynamic
# ===================================

def get_recommendation(probability):
    """
    Converts model confidence probability into BUY / SELL / HOLD
    """
    if probability is None:
        return "NO DATA"

    # ===== Dynamic thresholds =====
    BUY_THRESHOLD = 0.55
    SELL_THRESHOLD = 0.45

    if probability >= BUY_THRESHOLD:
        return "BUY "
    elif probability <= SELL_THRESHOLD:
        return "SELL "
    else:
        return "HOLD "
