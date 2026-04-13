# news_engine.py
'''import requests
from textblob import TextBlob

NEWS_API_KEY = "24f24547dc844dc8bf0a934a5fc468d4"  # Replace with your key

# Symbol → Company Name mapping
SYMBOL_MAP = {
    "ADANIENT.NS": "Adani Enterprises Ltd",
    "ADANIPORTS.NS": "Adani Ports & SEZ Ltd",
    "APOLLOHOSP.NS": "Apollo Hospitals Enterprise Ltd",
    "ASIANPAINT.NS": "Asian Paints Ltd",
    "AXISBANK.NS": "Axis Bank Ltd",
    "BAJAJ-AUTO.NS": "Bajaj Auto Ltd",
    "BAJFINANCE.NS": "Bajaj Finance Ltd",
    "BAJAJFINSV.NS": "Bajaj Finserv Ltd",
    "BEL.NS": "Bharat Electronics Ltd",
    "BHARTIARTL.NS": "Bharti Airtel Ltd",
    "BPCL.NS": "Bharat Petroleum Corp Ltd",
    "BRITANNIA.NS": "Britannia Industries Ltd",
    "CIPLA.NS": "Cipla Ltd",
    "COALINDIA.NS": "Coal India Ltd",
    "DRREDDY.NS": "Dr. Reddy's Laboratories Ltd",
    "EICHERMOT.NS": "Eicher Motors Ltd",
    "GRASIM.NS": "Grasim Industries Ltd",
    "HCLTECH.NS": "HCL Technologies Ltd",
    "HDFCBANK.NS": "HDFC Bank Ltd",
    "HDFCLIFE.NS": "HDFC Life Insurance Co Ltd",
    "HEROMOTOCO.NS": "Hero MotoCorp Ltd",
    "HINDALCO.NS": "Hindalco Industries Ltd",
    "HINDUNILVR.NS": "Hindustan Unilever Ltd",
    "ICICIBANK.NS": "ICICI Bank Ltd",
    "INDUSINDBK.NS": "IndusInd Bank Ltd",
    "INFY.NS": "Infosys Ltd",
    "ITC.NS": "ITC Ltd",
    "JSWSTEEL.NS": "JSW Steel Ltd",
    "KOTAKBANK.NS": "Kotak Mahindra Bank Ltd",
    "LT.NS": "Larsen & Toubro Ltd",
    "M&M.NS": "Mahindra & Mahindra Ltd",
    "MARUTI.NS": "Maruti Suzuki India Ltd",
    "NESTLEIND.NS": "Nestle India Ltd",
    "NTPC.NS": "NTPC Ltd",
    "ONGC.NS": "Oil & Natural Gas Corporation Ltd",
    "POWERGRID.NS": "Power Grid Corporation of India",
    "RELIANCE.NS": "Reliance Industries Ltd",
    "SBILIFE.NS": "SBI Life Insurance Co Ltd",
    "SBIN.NS": "State Bank of India",
    "SHRIRAMFIN.NS": "Shriram Finance Ltd",
    "SUNPHARMA.NS": "Sun Pharmaceutical Industries Ltd",
    "TATACONSUM.NS": "Tata Consumer Products Ltd",
    "TATAMOTORS.NS": "Tata Motors Ltd",
    "TATASTEEL.NS": "Tata Steel Ltd",
    "TCS.NS": "Tata Consultancy Services Ltd",
    "TECHM.NS": "Tech Mahindra Ltd",
    "TITAN.NS": "Titan Company Ltd",
    "TRENT.NS": "Trent Ltd",
    "ULTRACEMCO.NS": "UltraTech Cement Ltd",
    "WIPRO.NS": "Wipro Ltd"
}


def fetch_stock_news(query, limit=5):
    url = f"https://newsapi.org/v2/everything?q={query}&sortBy=publishedAt&pageSize={limit}&apiKey={NEWS_API_KEY}"
    try:
        res = requests.get(url)
        res.raise_for_status()
        data = res.json()
        articles = data.get("articles", [])
        headlines = [a["title"] for a in articles if "title" in a]
        return headlines
    except Exception as e:
        print(f"Failed fetching news for {query}: {e}")
    return []


def analyze_sentiment(headlines):
    scores = []
    for h in headlines:
        try:
            blob = TextBlob(h)
            scores.append(blob.sentiment.polarity)
        except:
            continue
    return round(sum(scores)/len(scores), 3) if scores else 0

def get_stock_sentiment(symbol):
    headlines = fetch_stock_news(symbol)
    sentiment_score = analyze_sentiment(headlines)
    return sentiment_score, headlines


'''
# news_engine.py
import requests
from textblob import TextBlob
from config import NEWS_API_KEY
#NEWS_API_KEY = "24f24547dc844dc8bf0a934a5fc468d4"   # <-- apni key daalo

def fetch_stock_news(company_name, limit=5):
    url = (
        "https://newsapi.org/v2/everything?"
        f"q={company_name}&"
        "language=en&"
        "sortBy=publishedAt&"
        f"pageSize={limit}&"
        f"apiKey={NEWS_API_KEY}"
    )

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        articles = data.get("articles", [])
        headlines = [a["title"] for a in articles if a.get("title")]

        return headlines

    except Exception as e:
        print("News fetch error:", e)
        return []


def analyze_sentiment(headlines):
    if not headlines:
        return 0.0

    scores = []
    for text in headlines:
        try:
            polarity = TextBlob(text).sentiment.polarity
            scores.append(polarity)
        except:
            continue

    return round(sum(scores) / len(scores), 3) if scores else 0.0


def get_stock_sentiment(company_name):
    headlines = fetch_stock_news(company_name)
    sentiment_score = analyze_sentiment(headlines)
    return sentiment_score, headlines
