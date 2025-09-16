# dashboard/app.py (v2 with adaptive spreads + spike badge)
import streamlit as st
from config import SYMBOLS_ACTIVE, AUTO_SIGNAL_THRESHOLD, MANUAL_SIGNAL_THRESHOLD
from modules import signal_engine, sentiment_filter, spread_filter, trade_executor, risk_manager

st.set_page_config(page_title="ScalperBot Dashboard v2", layout="wide")
st.title("📈 ScalperBot Monitor v2")

st.sidebar.header("🔧 Controls")
run_auto = st.sidebar.checkbox("Enable Auto-entry", value=False)

for symbol in SYMBOLS_ACTIVE:
    score, sentiment = signal_engine.generate_signal(symbol)
    spread = spread_filter.get_spread(symbol)
    limit = spread_filter.get_spread_limit(symbol)
    sentiment_ok = sentiment_filter.can_trade(symbol)
    spike = risk_manager.is_spike(symbol)

    st.subheader(f"{symbol}")
    col1, col2, col3 = st.columns(3)
    col1.metric("Signal Strength", f"{score}%", delta="↑" if score > 85 else "↓")
    col2.metric("Spread", f"{spread:.2f}/{limit:.2f}", delta="✅" if spread <= limit else "⚠️")
    col3.metric("Sentiment OK", "✅" if sentiment_ok else "❌")

    if spike:
        st.markdown("<div style='color:red;font-weight:bold;'>⚡ Spike Warning</div>", unsafe_allow_html=True)

    if score >= AUTO_SIGNAL_THRESHOLD and sentiment_ok and spread <= limit and not spike and run_auto:
        st.markdown("<div style='color:blue;font-weight:bold;'>✅ Auto BUY Triggered</div>", unsafe_allow_html=True)

    if score >= MANUAL_SIGNAL_THRESHOLD:
        if st.button(f"🟦 Manual BUY {symbol}"):
            trade_executor.execute_trade(symbol, "BUY", 0.01, manual=True)
        if st.button(f"🟥 Manual SELL {symbol}"):
            trade_executor.execute_trade(symbol, "SELL", 0.01, manual=True)
