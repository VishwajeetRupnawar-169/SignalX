"""
app.py — SignalX: AI Decision Intelligence Engine for Investors
Main Streamlit application — wires together Steps 1-4.
"""

import streamlit as st
from data_fetcher import fetch_stock_data
from signal_detector import detect_signals
from chart_builder import build_chart
from decision_engine import generate_decision
from explainability import generate_explainability_summary

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SignalX — AI Decision Intelligence",
    page_icon="📡",
    layout="wide",
)

# ── Header ───────────────────────────────────────────────────────────────────
st.title("📡 SignalX — AI Decision Intelligence Engine")
st.caption(
    "Real-time signal detection, risk analysis & actionable insights for investors."
)
st.divider()

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 1 — Ticker Input
# ═══════════════════════════════════════════════════════════════════════════════
ticker = st.text_input(
    "Enter Stock Ticker",
    value="RELIANCE.NS",
    placeholder="e.g. RELIANCE.NS, TCS.NS, INFY.NS, AAPL",
    help="Yahoo Finance format. Indian stocks: .NS (NSE) or .BO (BSE).",
)

if not ticker:
    st.warning("Enter a stock ticker above to begin analysis.")
    st.stop()

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 2 — Fetch Data
# ═══════════════════════════════════════════════════════════════════════════════
with st.spinner("Fetching market data…"):
    df = fetch_stock_data(ticker)

if df.empty:
    st.error(
        f"❌ No data found for **{ticker}**. Check the ticker symbol and try again."
    )
    st.stop()

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 3 — Signal Detection
# ═══════════════════════════════════════════════════════════════════════════════
signals = detect_signals(df)

# ── Chart with signal overlays ───────────────────────────────────────────────
fig = build_chart(df, ticker, signals)
st.plotly_chart(fig, width="stretch")

# ── Signal Summary Metrics ───────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("Trend", signals["trend"])
col2.metric("Volatility", f"{signals['volatility_pct']}%")
col3.metric("RSI (14)", signals["rsi"] if signals["rsi"] else "N/A")
col4.metric("Breakout", "✅ Yes" if signals["breakout_detected"] else "❌ No")

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 4 — Decision Engine
# ═══════════════════════════════════════════════════════════════════════════════
decision = generate_decision(signals, ticker)

st.divider()
st.subheader("🧠 Decision Engine Output")

c1, c2, c3 = st.columns(3)
c1.metric("📊 Signal", decision["signal"])
c2.metric("⚠️ Risk", f"{decision['risk']}  ({decision['risk_score']}/100)")
c3.metric("🎯 Confidence", f"{decision['confidence']}%")

st.markdown(f"**💡 Why:** {decision['why']}")

st.markdown("**🚩 Risk Factors:**")
for rf in decision["risk_factors"]:
    st.markdown(f"- {rf}")

st.info(f"**🔔 Recommended Action:** {decision['action']}")

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 7 — Explainability Layer
# ═══════════════════════════════════════════════════════════════════════════════
st.divider()
st.subheader("📝 Explainability")

summary = generate_explainability_summary(signals, decision, ticker)
st.markdown(summary)

# ── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    f"Data as of {signals['latest_date']}  ·  "
    f"Last close: ₹{signals['latest_close']:,.2f}  ·  "
    f"Powered by SignalX v0.1"
)
