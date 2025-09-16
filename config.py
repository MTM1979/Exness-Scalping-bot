# config.py (v2 with adaptive spread toggle)
from datetime import datetime
try:
    from zoneinfo import ZoneInfo
except Exception:
    ZoneInfo = None

SYMBOLS = [
    "EURUSDc", "AUDUSDc", "NZDUSDc", "USDJPYc", "GBPUSDc",
    "USDCHFc", "USDCADc", "GBPJPYc", "EURGBPc", "EURCHFc", "EURCADc", "CHFJPYc", "XAUUSDc"
]

EXCLUDE_SYMBOLS = {"NZDUSDc", "GBPUSDc", "XAUUSDc", "USDJPYc", "AUDUSDc", "EURUSDc"}
SYMBOLS_ACTIVE = [s for s in SYMBOLS if s not in EXCLUDE_SYMBOLS]

SPREAD_THRESHOLDS = {
    "EURUSDc": 15, "AUDUSDc": 18, "NZDUSDc": 18, "USDJPYc": 15,
    "GBPUSDc": 20, "USDCHFc": 20, "USDCADc": 20, "GBPJPYc": 25,
    "EURGBPc": 15, "EURCHFc": 15, "EURCADc": 20, "CHFJPYc": 20, "XAUUSDc": 50
}

AUTO_SIGNAL_THRESHOLD = 88
MANUAL_SIGNAL_THRESHOLD = 80
SLIPPAGE_PIPS = 3
MAX_CONCURRENT_TRADES = 10
MAX_VOLUME_PER_TRADE = 0.2

TRADE_LOG_CSV = "data/trade_log.csv"
SPREAD_LOG_CSV = "data/spread_log.csv"

USE_ADAPTIVE_SPREADS = True

def get_current_session(london_zone="Europe/London"):
    try:
        now = datetime.now(ZoneInfo(london_zone)) if ZoneInfo else datetime.utcnow()
        hour = now.hour
        if 23 <= hour or hour < 7:
            return "Asian"
        elif 7 <= hour < 13:
            return "London"
        else:
            return "NewYork"
    except Exception:
        return "Unknown"

def get_dynamic_spread_limit(symbol):
    base = SPREAD_THRESHOLDS.get(symbol, 20)
    session = get_current_session()
    if session == "Asian":
        return int(base * 1.2)
    elif session == "London":
        return int(base * 0.9)
    elif session == "NewYork":
        return int(base * 0.95)
    return base
