"""
market_scanner.py — AI-Powered Market Scanner
Scans top equities with AI-generated insights and complete data fields.
"""

import streamlit as st
import pandas as pd
from data_fetcher import fetch_stock_data
from signal_detector import detect_signals
from decision_engine import generate_decision
from llm_engine import generate_scanner_insight

# Predefined basket of stocks to scan with diverse momentum
TOP_TICKERS = [
    "RELIANCE.NS", "TSLA", "BTC-USD", "NVDA", "MSTR",
    "AAPL", "MSFT", "GOOGL", "HDFCBANK.NS", "COIN"
]

def _format_price(price, ticker):
    """Format price with correct currency symbol."""
    if ticker.endswith(".NS") or ticker.endswith(".BO"):
        return f"₹{price:,.2f}"
    return f"${price:,.2f}"

def _clean_action(action_str):
    """Clean action string for display."""
    clean = action_str.replace("📈", "").replace("🛑", "").replace("⏸️", "")
    # Take only the first part before the dash
    if "—" in clean:
        clean = clean.split("—")[0]
    elif " - " in clean:
        clean = clean.split(" - ")[0]
    return clean.strip()

def render_market_scanner():
    """Render the automated market scanner in the UI."""
    st.markdown("## 🔍 Live Market Scanner")
    st.markdown("<p style='color:#7d8590; font-size:0.9rem;'>AI-powered scan of Top 10 Global & Indian Equities for immediate actionable signals.</p>", unsafe_allow_html=True)
    
    if st.button("🚀 Run Full Market Scan", type="primary", use_container_width=True):
        st.divider()
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        results = []
        
        for idx, ticker in enumerate(TOP_TICKERS):
            status_text.markdown(f"<p style='color:#4facfe;'>⏳ Scanning <strong>{ticker}</strong> ({idx+1}/{len(TOP_TICKERS)})...</p>", unsafe_allow_html=True)
            
            try:
                df = fetch_stock_data(ticker)
                
                if not df.empty and len(df) > 50:
                    signals = detect_signals(df)
                    decision = generate_decision(signals, ticker)
                    
                    # Get AI insight for this ticker
                    ai_insight = generate_scanner_insight(ticker, signals, decision)
                    
                    results.append({
                        "Ticker": ticker,
                        "Price": signals["latest_close"],
                        "Trend": signals["trend"],
                        "Action": _clean_action(decision["action"]),
                        "Confidence": decision["confidence"],
                        "Risk": decision["risk"],
                        "RSI": round(signals["rsi"], 1) if signals["rsi"] else 0,
                        "Volatility": f"{signals['volatility_pct']}%",
                        "AI Insight": ai_insight,
                        "_currency": "₹" if ticker.endswith(".NS") or ticker.endswith(".BO") else "$",
                    })
            except Exception as e:
                pass
                
            progress_bar.progress(int(((idx + 1) / len(TOP_TICKERS)) * 100))
            
        status_text.empty()
        progress_bar.empty()
        
        if not results:
            st.error("Scan failed to process any tickers.")
            return
            
        # Sort by best opportunities
        def action_rank(x):
            x_upper = x.upper()
            if "BUY" in x_upper: return 1
            if "WAIT" in x_upper: return 2
            return 3  # HOLD/EXIT
            
        results.sort(key=lambda r: (action_rank(r["Action"]), -r["Confidence"]))
        
        # ── Top 3 Opportunities ──────────────────────────────────────────
        st.markdown("### 🏆 Top 3 Opportunities")
        cols = st.columns(3)
        for i in range(min(3, len(results))):
            row = results[i]
            with cols[i]:
                action_upper = row["Action"].upper()
                if "BUY" in action_upper:
                    color = "#00e676"
                    badge = "BUY"
                elif "HOLD" in action_upper or "EXIT" in action_upper:
                    color = "#ff6b35"
                    badge = "HOLD"
                else:
                    color = "#ffd93d"
                    badge = "WAIT"
                
                formatted_price = _format_price(row["Price"], row["Ticker"])
                
                st.markdown(f"""
                <div class='glass-card' style='border-top:3px solid {color}; text-align:center; padding:20px 16px;'>
                    <p style='color:#7d8590; font-size:0.7rem; text-transform:uppercase; letter-spacing:1.5px; margin:0 0 4px 0;'>#{i+1} Pick</p>
                    <h2 style='color:#f0f6fc; margin:4px 0; font-size:1.4rem;'>{row['Ticker']}</h2>
                    <p style='color:{color}; font-size:1.1rem; font-weight:700; margin:8px 0;'>{badge}</p>
                    <p style='color:#f0f6fc; font-size:1.2rem; font-weight:800; margin:6px 0;'>{formatted_price}</p>
                    <div style='display:flex; justify-content:center; gap:16px; margin:8px 0;'>
                        <span style='color:#7d8590; font-size:0.75rem;'>Conf: <strong style='color:#f0f6fc;'>{row['Confidence']}%</strong></span>
                        <span style='color:#7d8590; font-size:0.75rem;'>RSI: <strong style='color:#f0f6fc;'>{row['RSI']}</strong></span>
                    </div>
                    <p style='color:#8b949e; font-size:0.78rem; margin:8px 0 0 0; line-height:1.4; font-style:italic;'>{row['AI Insight'][:100]}</p>
                </div>
                """, unsafe_allow_html=True)
                
        st.markdown("<br>", unsafe_allow_html=True)
        
        # ── Full Scan Ledger ─────────────────────────────────────────────
        st.markdown("#### 📋 Full Scan Ledger")
        
        # Create clean display dataframe
        display_data = []
        for r in results:
            display_data.append({
                "Ticker": r["Ticker"],
                "Price": _format_price(r["Price"], r["Ticker"]),
                "Trend": r["Trend"],
                "Action": r["Action"],
                "Confidence": f"{r['Confidence']}%",
                "Risk": r["Risk"],
                "RSI": r["RSI"],
                "Volatility": r["Volatility"],
                "AI Insight": r["AI Insight"][:80],
            })
        
        display_df = pd.DataFrame(display_data)
        st.dataframe(display_df, hide_index=True, use_container_width=True)
        st.success("✅ Market Scan Complete — powered by Llama 3.1 AI")
