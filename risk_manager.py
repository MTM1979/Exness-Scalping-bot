# modules/risk_manager.py (v2 with spike suppression)
import numpy as np
import pandas as pd
try:
    import MetaTrader5 as mt5
except Exception:
    mt5 = None

from config import MAX_CONCURRENT_TRADES, MAX_VOLUME_PER_TRADE

def check_pre_trade(symbol, volume, account_info=None, positions=None):
    if volume > MAX_VOLUME_PER_TRADE:
        return False, f"Volume {volume} exceeds max {MAX_VOLUME_PER_TRADE}"
    if account_info is not None:
        try:
            ml = float(getattr(account_info, 'margin_level', 0))
            if ml != 0 and ml < 100:
                return False, f"Low margin level: {ml}"
        except Exception:
            pass
    if positions is not None and len(positions) >= MAX_CONCURRENT_TRADES:
        return False, "Max concurrent trades reached"
    if is_spike(symbol):
        return False, "Volatility spike detected"
    return True, "OK"

def is_spike(symbol, bars=20):
    try:
        if mt5 is None:
            return False
        rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, bars)
        if rates is None or len(rates) < 15:
            return False
        df = pd.DataFrame(rates)
        df['range'] = df['high'] - df['low']
        atr = df['range'].rolling(14).mean().iloc[-2]
        last_range = df['range'].iloc[-1]
        return last_range > 2 * atr
    except Exception:
        return False
