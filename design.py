# design.py
import streamlit as st


# =====================================================
# PAGE
# =====================================================
def set_page():
    st.set_page_config(
        page_title="Stock AI Pro",
        page_icon="📈",
        layout="wide"
    )


# =====================================================
# CSS
# =====================================================
def load_css():
    st.markdown("""
    <style>

    /* background */
    .stApp {
        background-color: #f5f7fb;
    }

    /* remove streamlit padding */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }

    /* sidebar */
    section[data-testid="stSidebar"] {
        background-color: white;
        border-right: 1px solid #eee;
    }

    /* ===== CARD ===== */
    .card {
        background: white;
        padding: 18px;
        border-radius: 16px;
        border: 1px solid #e6e8ef;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }

    .card-title {
        font-size: 14px;
        color: #6b7280;
        margin-bottom: 8px;
        font-weight: 600;
    }

    .card-value {
        font-size: 28px;
        font-weight: 700;
        color: #111827;
    }

    .green { color: #16a34a; }
    .orange { color: #f59e0b; }
    .red { color: #dc2626; }

    </style>
    """, unsafe_allow_html=True)


# =====================================================
# SIDEBAR
# =====================================================
def sidebar():
    st.sidebar.title("📈 Stock AI Pro")

    page = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "AI Screener", "Forecast", "News", "History", "About"]
    )
    return page


# =====================================================
# HEADER
# =====================================================
def header():
    st.title("AI Trading Terminal")
    st.caption("Real-time AI-powered stock analysis")


# =====================================================
# CARD MAKER
# =====================================================
def card(title, value, color=""):
    st.markdown(f"""
        <div class="card">
            <div class="card-title">{title}</div>
            <div class="card-value {color}">{value}</div>
        </div>
    """, unsafe_allow_html=True)
