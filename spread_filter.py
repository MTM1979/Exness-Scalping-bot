# modules/spread_filter.py (v2 with adaptive limit)
import time, csv, os
import pandas as pd
from config import SPREAD_THRESHOLDS, get_dynamic_spread_limit, SPREAD_LOG_CSV, USE_ADAPTIVE_SPREADS

try:
    import MetaTrader5 as mt5
except Exception:
    mt5 = None

def get_spread(symbol):
    try:
        if mt5 is None:
            return float('inf')
        tick = mt5.symbol_info_tick(symbol)
        if not tick:
            return float('inf')
        info = mt5.symbol_info(symbol)
        if not info or info.point == 0:
            return float('inf')
        spread_points = (tick.ask - tick.bid) / info.point
        _log_spread(symbol, spread_points)
        return spread_points
    except Exception:
        return float('inf')

def _log_spread(symbol, spread):
    try:
        os.makedirs(os.path.dirname(SPREAD_LOG_CSV), exist_ok=True)
        with open(SPREAD_LOG_CSV, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([int(time.time()), symbol, spread])
    except Exception:
        pass

def get_adaptive_limit(symbol, lookback_minutes=60, quantile=0.8):
    try:
        if not os.path.exists(SPREAD_LOG_CSV):
            return None
        df = pd.read_csv(SPREAD_LOG_CSV, names=["time","symbol","spread"])
        df = df[df["symbol"] == symbol]
        if df.empty:
            return None
        cutoff = int(time.time()) - (lookback_minutes * 60)
        df = df[df["time"] >= cutoff]
        if len(df) < 10:
            return None
        return df["spread"].quantile(quantile)
    except Exception:
        return None

def get_spread_limit(symbol):
    if USE_ADAPTIVE_SPREADS:
        limit = get_adaptive_limit(symbol)
        if limit:
            return limit
    return get_dynamic_spread_limit(symbol)
