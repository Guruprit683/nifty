'''# ==================================================
# STOCK AI PRO — FINTECH GRADE DASHBOARD
# ==================================================
import streamlit as st
import pandas as pd
import yfinance as yf
import joblib
import plotly.graph_objects as go
from datetime import datetime, timedelta
from streamlit_autorefresh import st_autorefresh
import json
import numpy as np

# ==================================================
# AUTO REFRESH (10 sec)
# ==================================================
st_autorefresh(interval=10000, key="refresh")

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="Stock AI Pro",
    page_icon="📈",
    layout="wide"
)

# ==================================================
# LOAD MODEL + METRICS
# ==================================================
model = joblib.load("best_stock_model.pkl")

with open("model_metrics.json") as f:
    metrics = json.load(f)

# ==================================================
# UTILS
# ==================================================
@st.cache_data(ttl=600)
def get_live_price(symbol):
    """Get the live stock price with fallback"""
    try:
        return yf.Ticker(symbol).fast_info["last_price"]
    except:
        try:
            hist = yf.Ticker(symbol).history(period="1d")
            return hist["Close"].values[-1]
        except:
            return None

def signal(conf):
    if conf >= 0.6:
        return "BUY 🟢"
    elif conf <= 0.4:
        return "SELL 🔴"
    else:
        return "HOLD 🟡"

@st.cache_data(ttl=3600)
def fetch_stock_data(symbol, start, end):
    """Fetch historical stock data and compute features"""

    df = yf.download(symbol, start=start, end=end, progress=False)

    if df.empty:
        return df

    # flatten columns if multi-index
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # ===== SAFE CLOSE EXTRACTION =====
    close = df["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]

    # ===== FEATURES =====
    df["Return"] = close.pct_change()
    df["MA5"] = close.rolling(5).mean()
    df["MA20"] = close.rolling(20).mean()
    df["Prev_Close"] = close.shift(1)
    df["Price_Change"] = close - df["Prev_Close"]

    return df


FEATURES = [
    "Open","High","Low","Close","Volume",
    "Return","MA5","MA20","Prev_Close","Price_Change"
]

# ==================================================
# SIDEBAR
# ==================================================
st.sidebar.title("📊 Stock AI Pro")

menu = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Top Stocks Screener", "Model Performance", "About"]
)

symbols = pd.read_csv("nse_symbols.csv")["Symbol"].dropna().unique().tolist()
symbol_map = {s: s + ".NS" for s in symbols}
selected = st.sidebar.selectbox("Select Stock", symbols)
symbol = symbol_map[selected]

# ==================================================
# FETCH DATA
# ==================================================
END = datetime.today() - timedelta(days=1)
START = END - timedelta(days=180)

df = fetch_stock_data(symbol, START, END)

if not df.empty:
    latest = df.tail(1)
    X = latest[FEATURES]
    pred = model.predict(X)[0]
    prob = model.predict_proba(X)[0][1]
    live_price = get_live_price(symbol)
    last_close = latest["Close"].values[0]
else:
    pred = None
    prob = None
    live_price = None
    last_close = None

# ==================================================
# DASHBOARD
# ==================================================
if menu == "Dashboard":
    st.title(f"📈 {selected} — Live AI Prediction")

    if df.empty:
        st.warning("No data available for this stock.")
    else:
        # 6 columns for metrics
        c1, c2, c3, c4, c5, c6 = st.columns(6)

        # Colored signals
        def colored_metric(label, value, conf=None):
            if conf is not None:
                if conf >= 0.6:
                    return st.metric(label, value, delta=None)
                elif conf <= 0.4:
                    return st.metric(label, value, delta=None)
                else:
                    return st.metric(label, value, delta=None)
            return st.metric(label, value)

        c1.metric("Live Price", f"₹ {round(live_price,2)}" if live_price else "N/A")
        c2.metric("Last Close", f"₹ {round(last_close,2)}")
        c3.metric("Signal", signal(prob))
        c4.metric("Confidence", f"{round(prob*100,2)}%")
        c5.metric("Prediction", "UP 📈" if pred else "DOWN 📉")

        predicted_price = last_close * (1 + (prob - 0.5) * 0.1)  # scale factor 10%
        c6.metric("Predicted Price", f"₹ {round(predicted_price,2)}")

        # Candlestick + Moving Averages
        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='Candlestick'
        ))
        fig.add_trace(go.Scatter(x=df.index, y=df['MA5'], name="MA5", line=dict(color='orange')))
        fig.add_trace(go.Scatter(x=df.index, y=df['MA20'], name="MA20", line=dict(color='purple')))
        fig.update_layout(template="plotly_dark", height=500)
        st.plotly_chart(fig, use_container_width=True)

# ==================================================
# TOP STOCKS SCREENER
# ==================================================
elif menu == "Top Stocks Screener":
    st.title("🔥 Top 10 Strongest Stocks Today")

    rows = []
    for s in symbols[:30]:  # limit for speed, can increase
        sym = s + ".NS"
        try:
            d = fetch_stock_data(sym, START, END)
            if d.empty or len(d) < 50:
                continue
            x = d.tail(1)[FEATURES]
            prob_s = model.predict_proba(x)[0][1]
            pred_s = model.predict(x)[0]
            last_close_val = d.tail(1)["Close"].values[0]
            predicted_price_val = last_close_val * (1 + (prob_s - 0.5) * 0.1)
            rows.append([s, round(prob_s*100,2), signal(prob_s), f"₹ {round(predicted_price_val,2)}"])
        except:
            continue

    if rows:
        screen = pd.DataFrame(rows, columns=["Stock","Confidence %","Signal","Predicted Price"])
        screen = screen.sort_values("Confidence %", ascending=False).head(10)
        st.dataframe(screen, use_container_width=True)

        # Clickable chart
        selected_stock_chart = st.selectbox("Select a stock for chart", screen["Stock"])
        chart_symbol = selected_stock_chart + ".NS"
        chart_data = fetch_stock_data(chart_symbol, START, END)
        if not chart_data.empty:
            fig = go.Figure()
            fig.add_trace(go.Candlestick(
                x=chart_data.index,
                open=chart_data['Open'],
                high=chart_data['High'],
                low=chart_data['Low'],
                close=chart_data['Close']
            ))
            fig.add_trace(go.Scatter(x=chart_data.index, y=chart_data['MA20'], name="MA20", line=dict(color='purple')))
            fig.update_layout(template="plotly_dark", height=450)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No stock data available at the moment.")

# ==================================================
# MODEL PERFORMANCE
# ==================================================
elif menu == "Model Performance":
    st.title("📊 Model Validation")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Decision Tree", f"{metrics['Decision Tree']*100:.2f}%")
    c2.metric("Random Forest ⭐", f"{metrics['Random Forest']*100:.2f}%")
    c3.metric("XGBoost", f"{metrics['XGBoost']*100:.2f}%")
    c4.metric("Ensemble", f"{metrics['Ensemble']*100:.2f}%")
    st.success("Production Model: Random Forest")

# ==================================================
# EXPLAINABILITY
# ==================================================

# ==================================================
# ABOUT
# ==================================================
else:
    st.title("ℹ️ About")
    st.markdown("""
    **Stock AI Pro** is an end-to-end ML trading intelligence system.

    ✔ Live market data  
    ✔ AI prediction engine  
    ✔ Probabilistic signals  
    ✔ Fintech-grade UI  

    ⚠️ Educational use only.
    """)
    


# ==================================================
# STOCK AI PRO — Fintech Grade Dashboard
# ==================================================
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
from streamlit_autorefresh import st_autorefresh

import warnings

# ===== Ignore ResourceWarning =====
warnings.filterwarnings("ignore", category=ResourceWarning)

# modules
from predictor import predict_stock,get_52_week_levels
from recommender import get_recommendation
from risk_engine import calculate_risk
from history_tracker import log_prediction
from forecast import generate_forecast
# config
from config import AUTO_REFRESH_INTERVAL, HISTORY_DAYS ,SYMBOL_MAP

from news_engine import get_stock_sentiment

#from design import set_page, load_css, sidebar, header, card











# ==========================================
# PAGES
#


# ==================================================
# AUTO REFRESH
# ==================================================
st_autorefresh(interval=AUTO_REFRESH_INTERVAL, key="refresh")

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="Stock AI Pro",
    page_icon="📈",
    layout="wide"
)



# ==================================================
# SIDEBAR
# ==================================================
st.sidebar.title(" Stock AI Pro")

menu = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "AI Screener", "Forecast" ,"News","History", "About"]
)

# ==================================================
# SYMBOLS
# ==================================================
symbols = pd.read_csv("nse_symbols.csv")["Symbol"].dropna().unique().tolist()

# ==================================================
# DATE RANGE
# ==================================================
END = datetime.today() - timedelta(days=1)
START = END - timedelta(days=HISTORY_DAYS)

# ==================================================
# DASHBOARD
# ==================================================
if menu == "Dashboard":
    st.title(" AI Trading Terminal")
    st.markdown("### Select Company")

    selected = st.selectbox(
        "Select Stock",
        ["None"] + list(symbols),
        index=0,
        label_visibility="collapsed"
    )

    if selected == "None":
        st.info("Please select a company to start analysis.")
        st.stop()

    symbol = selected + ".NS"
    result = predict_stock(symbol, START, END)

    if result is None:
        st.warning("No data available.")
        st.stop()

    df = result["df"]
    pred = result["prediction"]
    prob = result["confidence"]
    last_close = result["last_close"]
    live_price = result.get("live_price", None)
    high_52, low_52 = get_52_week_levels(symbol)
    


    recommendation = get_recommendation(prob)
    risk = calculate_risk(df)
    log_prediction(selected, pred, prob, last_close)

    # ================= Metrics
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Last Close", f"₹ {round(last_close,2)}")
    c2.metric("Prediction", "UP " if pred else "DOWN ")
    c3.metric("Confidence", f"{round(prob*100,2)}%")
    c4.metric("Risk Level", risk)
    c5.metric("AI Action", recommendation)

    # ================= Live vs Expected
    st.subheader("Smart Price Targets")
    col_live, col_pred = st.columns(2)
    col_live.metric("Live Market Price", f"₹ {round(live_price,2)}" if live_price else "N/A")
    predicted_price = last_close * (1 + (prob-0.5)*0.1)
    col_pred.metric("Next Expected Price", f"₹ {round(predicted_price,2)}")

    st.subheader(" 52 Week Levels")
    c6, c7 = st.columns(2)

    c6.metric("52W High ", f"₹ {round(high_52,2)}" if high_52 else "N/A")
    c7.metric("52W Low ", f"₹ {round(low_52,2)}" if low_52 else "N/A")


    # ================= Chart
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='Price'
    ))
    if "MA20" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df['MA20'], name="MA20"
        ))
    fig.update_layout(template="plotly_dark", height=500)
    st.plotly_chart(fig, width='stretch')

    

# ==================================================
# AI SCREENER — LIVE UPDATE
# ==================================================
elif menu == "AI Screener":
    st.title(" AI Smart Stock Screener (Live Update)")
    st.caption("Top opportunities ranked by AI confidence")

    basket = symbols[:15]  # scan only 15 stocks
    progress = st.progress(0)
    status = st.empty()

    df_screen = pd.DataFrame(columns=["Stock","Confidence %","Direction"])
    table = st.dataframe(df_screen, width='stretch')
    chart_data_dict = {}

    for i, s in enumerate(basket):
        sym = s + ".NS"
        status.text(f"Scanning {s} ...")

        r = predict_stock(sym, START, END)
        if r is None:
            continue

        df_screen.loc[len(df_screen)] = [
            s,
            round(r["confidence"]*100,2),
            "UP " if r["prediction"] else "DOWN "
        ]

        table.dataframe(df_screen.sort_values("Confidence %", ascending=False).head(10))
        chart_data_dict[s] = r
        progress.progress((i+1)/len(basket))

    status.text("Scan complete ")

    # Chart after scan
    if chart_data_dict:
        selected_stock = st.selectbox(
            "Select a stock to view chart",
            list(chart_data_dict.keys())
        )
        df_chart = chart_data_dict[selected_stock]["df"]

        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=df_chart.index,
            open=df_chart['Open'],
            high=df_chart['High'],
            low=df_chart['Low'],
            close=df_chart['Close'],
            name='Price'
        ))
        if "MA20" in df_chart.columns:
            fig.add_trace(go.Scatter(
                x=df_chart.index,
                y=df_chart['MA20'],
                name="MA20",
                line=dict(color='purple')
            ))
        fig.update_layout(template="plotly_dark", height=450)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No stock data available.")
# ==================================================
# FORECAST
# ==================================================
elif menu == "Forecast":

    st.title(" 7-Day Stock Forecast")
    st.caption("AI-powered forecast with attractive visualization")

    selected = st.selectbox(
        "Select Stock to Forecast",
        ["None"] + list(symbols),
        index=0,
        label_visibility="collapsed"
    )

    if selected == "None":
        st.info("Please select a company to forecast.")
        st.stop()

    symbol = selected + ".NS"

    # Call the forecast function
    df_forecast = generate_forecast(symbol, START, END)

    if df_forecast is not None:
        st.subheader("Forecast Data")
        st.dataframe(df_forecast.set_index('Date'), width='stretch')


# ==================================================
# NEWS
# ==================================================
elif menu == "News":

    st.title(" Stock News & Sentiment")

    selected = st.selectbox(
        "Select Stock",
        ["None"] + list(symbols),
        index=0
    )

    if selected == "None":
        st.info("Please select a stock to view news.")
        st.stop()

    symbol = selected + ".NS"

   
    company_name = SYMBOL_MAP.get(symbol, selected)

    with st.spinner("Fetching latest news..."):
        sentiment, headlines = get_stock_sentiment(company_name)

    # ================= Sentiment display
    st.subheader(f" {company_name} – Sentiment Analysis")

    if sentiment > 0:
        st.success(f"Market Sentiment: **Positive  ({sentiment})**")
    elif sentiment < 0:
        st.error(f"Market Sentiment: **Negative  ({sentiment})**")
    else:
        st.warning("Market Sentiment: **Neutral **")

    st.caption("Based on latest news headlines")

    # ================= Headlines display
    st.subheader(" Latest News Headlines")

    if headlines:
        for h in headlines:
            st.markdown(f"- {h}")
    else:
        st.info("No recent news found.")

# ==================================================
# HISTORY
# ==================================================
elif menu == "History":
    st.title(" Prediction History")
    try:
        hist = pd.read_csv("prediction_history.csv")
        st.dataframe(hist.tail(50), width='stretch')
    except:
        st.info("No history yet.")

# ==================================================
# ABOUT
# ==================================================
else:
    st.title(" About Stock AI Pro")
    st.markdown("""
    AI powered stock intelligence platform.

    ✔ Real-time prediction  
    ✔ Confidence scoring  
    ✔ Risk analytics  
    ✔ Smart recommendations  
    ✔ Historical tracking  

    Built for research & education.
    """)
'''
# ==================================================
# STOCK AI PRO — Fintech Grade Dashboard
# ==================================================

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
from streamlit_autorefresh import st_autorefresh
import warnings

warnings.filterwarnings("ignore", category=ResourceWarning)

# ===============================
# YOUR MODULES
# ===============================
from predictor import predict_stock, get_52_week_levels
from recommender import get_recommendation
from risk_engine import calculate_risk
from history_tracker import log_prediction
from forecast import generate_forecast
from config import AUTO_REFRESH_INTERVAL, HISTORY_DAYS, SYMBOL_MAP
from news_engine import get_stock_sentiment


# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="Stock AI Pro",
    page_icon="",
    layout="wide"
)

# ==================================================
# PROFESSIONAL LIGHT UI
# ==================================================
def load_css():
    st.markdown("""
    <style>

    .stApp{
        background:#f6f8fc;
        font-family: 'Segoe UI', sans-serif;
    }

    section[data-testid="stSidebar"]{
        background:white;
        border-right:1px solid #e5e7eb;
    }

    h1{
        color:#1f2937;
        font-weight:700;
    }

    h2,h3{
        color:#374151;
    }

    div[data-testid="metric-container"]{
        background:white;
        border-radius:12px;
        padding:20px;
        border:1px solid #e5e7eb;
        box-shadow:0px 4px 12px rgba(0,0,0,0.05);
        transition:0.2s;
    }

    div[data-testid="metric-container"]:hover{
        transform:translateY(-3px);
        box-shadow:0px 10px 20px rgba(0,0,0,0.08);
    }

    .stButton>button{
        background:#2563eb;
        color:white;
        border-radius:8px;
        border:none;
        padding:10px 20px;
        font-weight:600;
    }

    .stButton>button:hover{
        background:#1d4ed8;
    }

    div[data-baseweb="select"]{
        border-radius:8px;
        border:1px solid #d1d5db;
        background:white;
    }

    .stDataFrame{
        border-radius:10px;
        overflow:hidden;
        border:1px solid #e5e7eb;
    }

    .js-plotly-plot{
        border-radius:12px;
        background:white;
        padding:10px;
        border:1px solid #e5e7eb;
    }

    </style>
    """, unsafe_allow_html=True)

load_css()

# ==================================================
# AUTO REFRESH
# ==================================================
st_autorefresh(interval=AUTO_REFRESH_INTERVAL, key="refresh")


# ==================================================
# SIDEBAR
# ==================================================
st.sidebar.title(" Stock AI Pro")

menu = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "AI Screener", "Forecast", "News", "History", "About"]
)


# ==================================================
# SYMBOLS
# ==================================================
symbols = pd.read_csv("nse_symbols.csv")["Symbol"].dropna().unique().tolist()

# ==================================================
# DATE RANGE
# ==================================================
END = datetime.today() - timedelta(days=1)
START = END - timedelta(days=HISTORY_DAYS)


# ==================================================
# DASHBOARD
# ==================================================
if menu == "Dashboard":

    st.title(" AI Trading Terminal")
    st.markdown("### Select Company")

    selected = st.selectbox(
        "Select Stock",
        ["None"] + list(symbols),
        index=0,
        label_visibility="collapsed"
    )

    if selected == "None":
        st.info("Please select a company to start analysis.")
        st.stop()

    symbol = selected + ".NS"

    result = predict_stock(symbol, START, END)

    if result is None:
        st.warning("No data available.")
        st.stop()

    df = result["df"]
    pred = result["prediction"]
    prob = result["confidence"]
    last_close = result["last_close"]
    live_price = result.get("live_price", None)

    high_52, low_52 = get_52_week_levels(symbol)

    recommendation = get_recommendation(prob)
    risk = calculate_risk(df)

    log_prediction(selected, pred, prob, last_close)

    

    c1,c2,c3,c4,c5 = st.columns(5)

    price_button = f"""
    <div style='
    background:white;   
    padding:15px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;
    box-shadow:0 4px 10px rgba(0,0,0,0.05);'>
    <h4>Last Close</h4>
    <button style='
    background:#2563eb;
    color:white;
    border:none;
    padding:10px 20px;
    border-radius:8px;
    font-size:16px;'>
    ₹ {round(last_close,2)}
    </button>
    </div>
    """

    direction = "UP " if pred else "DOWN "
    color = "#16a34a" if pred else "#dc2626"

    prediction_button = f"""
    <div style='
    background:white;
    padding:15px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;'>
    <h4>Prediction</h4>
    <button style='
    background:{color};
    color:white;
    border:none;
    padding:10px 20px;
    border-radius:8px;
    font-size:16px;'>
    {direction}
    </button>
    </div>
    """

    confidence_button = f"""
    <div style='
    background:white;
    padding:15px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;'>
    <h4>Confidence</h4>
    <button style='
    background:#9333ea;
    color:white;
    border:none;
    padding:10px 20px;
    border-radius:8px;
    font-size:16px;'>
    {round(prob*100,2)} %
    </button>
    </div>
    """

    risk_button = f"""
    <div style='
    background:white;
    padding:15px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;'>
    <h4>Risk Level</h4>
    <button style='
    background:#f59e0b;
    color:white;
    border:none;
    padding:10px 20px;
    border-radius:8px;
    font-size:16px;'>
    {risk}
    </button>
    </div>
    """

    action_button = f"""
    <div style='
    background:white;
    padding:15px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;'>
    <h4>AI Action</h4>
    <button style='
    background:#0ea5e9;
    color:white;
    border:none;
    padding:10px 20px;
    border-radius:8px;
    font-size:16px;'>
    {recommendation}
    </button>
    </div>
    """

    c1.markdown(price_button, unsafe_allow_html=True)
    c2.markdown(prediction_button, unsafe_allow_html=True)
    c3.markdown(confidence_button, unsafe_allow_html=True)
    c4.markdown(risk_button, unsafe_allow_html=True)
    c5.markdown(action_button, unsafe_allow_html=True)
    st.subheader("Smart Price Targets")

    predicted_price = last_close * (1 + (prob - 0.5) * 0.1)

    c6, c7 = st.columns(2)

    live_button = f"""
    <div style='
    background:white;
    padding:20px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;
    box-shadow:0 4px 10px rgba(0,0,0,0.05);'>
    <h4>Live Market Price</h4>
    <button style='
    background:#10b981;
    color:white;
    border:none;
    padding:12px 25px;
    border-radius:8px;
    font-size:18px;
    font-weight:600;'>
    ₹ {round(live_price,2) if live_price else "N/A"}
    </button>
    </div>
    """

    pred_button = f"""
    <div style='
    background:white;
    padding:20px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;
    box-shadow:0 4px 10px rgba(0,0,0,0.05);'>
    <h4>Next Expected Price</h4>
    <button style='
    background:#6366f1;
    color:white;
    border:none;
    padding:12px 25px;
    border-radius:8px;
    font-size:18px;
    font-weight:600;'>
    ₹ {round(predicted_price,2)}
    </button>
    </div>
    """

    c6.markdown(live_button, unsafe_allow_html=True)
    c7.markdown(pred_button, unsafe_allow_html=True)

    st.subheader("52 Week Levels")

    c8, c9 = st.columns(2)

    high_button = f"""
    <div style='
    background:white;
    padding:20px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;
    box-shadow:0 4px 10px rgba(0,0,0,0.05);'>
    <h4>52 Week High</h4>
    <button style='
    background:#ef4444;
    color:white;
    border:none;
    padding:12px 25px;
    border-radius:8px;
    font-size:18px;
    font-weight:600;'>
    ₹ {round(high_52,2) if high_52 else "N/A"}
    </button>
    </div>
    """

    low_button = f"""
    <div style='
    background:white;
    padding:20px;
    border-radius:12px;
    text-align:center;
    border:1px solid #ddd;
    box-shadow:0 4px 10px rgba(0,0,0,0.05);'>
    <h4>52 Week Low</h4>
    <button style='
    background:#14b8a6;
    color:white;
    border:none;
    padding:12px 25px;
    border-radius:8px;
    font-size:18px;
    font-weight:600;'>
    ₹ {round(low_52,2) if low_52 else "N/A"}
    </button>
    </div>
    """

    c8.markdown(high_button, unsafe_allow_html=True)
    c9.markdown(low_button, unsafe_allow_html=True)

    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='Price'
    ))

    if "MA20" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['MA20'],
            name="MA20"
        ))

    fig.update_layout(height=500)

    st.plotly_chart(fig, use_container_width=True)


# ==================================================
# AI SCREENER
# ==================================================
elif menu == "AI Screener":

    st.title(" AI Smart Stock Screener")

    basket = symbols[:15]

    progress = st.progress(0)
    status = st.empty()

    df_screen = pd.DataFrame(
        columns=["Stock", "Confidence %", "Direction"]
    )

    table = st.dataframe(df_screen, use_container_width=True)

    chart_data_dict = {}

    for i, s in enumerate(basket):

        sym = s + ".NS"
        status.text(f"Scanning {s} ...")

        r = predict_stock(sym, START, END)

        if r is None:
            continue

        df_screen.loc[len(df_screen)] = [
            s,
            round(r["confidence"] * 100, 2),
            "UP " if r["prediction"] else "DOWN "
        ]

        table.dataframe(
            df_screen.sort_values(
                "Confidence %",
                ascending=False
            ).head(10),
            use_container_width=True
        )

        chart_data_dict[s] = r

        progress.progress((i + 1) / len(basket))

    status.text("Scan complete")

    if chart_data_dict:

        selected_stock = st.selectbox(
            "Select a stock to view chart",
            list(chart_data_dict.keys())
        )

        df_chart = chart_data_dict[selected_stock]["df"]

        fig = go.Figure()

        fig.add_trace(go.Candlestick(
            x=df_chart.index,
            open=df_chart['Open'],
            high=df_chart['High'],
            low=df_chart['Low'],
            close=df_chart['Close']
        ))

        if "MA20" in df_chart.columns:
            fig.add_trace(go.Scatter(
                x=df_chart.index,
                y=df_chart['MA20']
            ))

        fig.update_layout(height=450)

        st.plotly_chart(fig, use_container_width=True)


# ==================================================
# FORECAST
# ==================================================
elif menu == "Forecast":

    st.title(" 7-Day Stock Forecast")

    selected = st.selectbox(
        "Select Stock to Forecast",
        ["None"] + list(symbols),
        index=0
    )

    if selected == "None":
        st.info("Please select a company to forecast.")
        st.stop()

    symbol = selected + ".NS"

    df_forecast = generate_forecast(symbol, START, END)

    if df_forecast is not None:

        st.dataframe(
            df_forecast.set_index('Date'),
            use_container_width=True
        )


# ==================================================
# NEWS
# ==================================================
elif menu == "News":

    st.title(" Stock News & Sentiment")

    selected = st.selectbox(
        "Select Stock",
        ["None"] + list(symbols),
        index=0
    )

    if selected == "None":
        st.info("Please select a stock.")
        st.stop()

    symbol = selected + ".NS"

    company_name = SYMBOL_MAP.get(symbol, selected)

    sentiment, headlines = get_stock_sentiment(company_name)

    st.subheader(f"{company_name} – Sentiment")

    if sentiment > 0:
        st.success(f"Positive Sentiment ({sentiment})")
    elif sentiment < 0:
        st.error(f"Negative Sentiment ({sentiment})")
    else:
        st.warning("Neutral Sentiment")

    if headlines:
        for h in headlines:
            st.markdown(f"- {h}")


# ==================================================
# HISTORY
# ==================================================
elif menu == "History":

    st.title(" Prediction History")

    try:
        hist = pd.read_csv("prediction_history.csv")
        st.dataframe(hist.tail(50), use_container_width=True)
    except:
        st.info("No history yet.")


# ==================================================
# ABOUT
# ==================================================
else:

    st.title("About Stock AI Pro")

    st.markdown("""
AI powered stock intelligence platform.

✔ Real-time prediction  
✔ Confidence scoring  
✔ Risk analytics  
✔ Smart recommendations  
✔ Historical tracking  

Built for research & education.
""")