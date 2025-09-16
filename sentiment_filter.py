# modules/sentiment_filter.py (v2 with TradingEconomics stub)
import os, time, requests
from dotenv import load_dotenv
load_dotenv()

NEWS_API_KEY = os.getenv("NEWS_API_KEY")

CURRENCY_MAP = {
    "USD": ["USD"], "EUR": ["EUR"], "GBP": ["GBP"], "JPY": ["JPY"],
    "AUD": ["AUD"], "NZD": ["NZD"], "CHF": ["CHF"], "CAD": ["CAD"],
    "XAU": ["USD"]
}

def can_trade(symbol):
    if not NEWS_API_KEY:
        return True
    try:
        base = symbol[:3]
        quote = symbol[3:6]
        currencies = CURRENCY_MAP.get(base, []) + CURRENCY_MAP.get(quote, [])
        now = int(time.time())
        url = f"https://api.tradingeconomics.com/calendar?c={NEWS_API_KEY}"
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            return True
        events = resp.json()
        for e in events:
            if not e.get("Country"):
                continue
            if any(cur in e["Country"] for cur in currencies):
                impact = e.get("Importance", "").lower()
                if "high" in impact:
                    try:
                        etime = int(time.mktime(time.strptime(e["Date"], "%Y-%m-%dT%H:%M:%S")))
                        if 0 <= etime - now <= 1800:
                            return False
                    except Exception:
                        continue
        return True
    except Exception:
        return True
