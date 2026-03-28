"""
app.py — SignalX: AI Decision Intelligence Engine for Investors
Premium Hackathon Build — Multi-Agent Orchestrated Architecture with Llama 3.1
"""

import streamlit as st
import os
import socket

from orchestrator import run_full_analysis
from llm_engine import is_llm_available, generate_ai_decision_insight
from simulation_engine import simulate_rate_change
from chat_agent import render_chat_agent
from market_scanner import render_market_scanner
from tts_engine import generate_audio_briefing
from pdf_generator import generate_pdf_report

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SignalX — AI Decision Intelligence",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════════════════════
# Premium Fintech CSS — All UI Bugs Fixed
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Base ─────────────────────────────────────────────────────────────── */
html, body, [class*="st-"] { font-family: 'Inter', -apple-system, sans-serif !important; }
.stApp {
    background: linear-gradient(165deg, #0a0e1a 0%, #0d1117 40%, #0a0e1a 100%);
    color: #c9d1d9;
}

/* ── Animated Accent Line ─────────────────────────────────────────────── */
@keyframes shimmer {
    0% { background-position: -200% center; }
    100% { background-position: 200% center; }
}
.accent-line {
    height: 2px;
    background: linear-gradient(90deg, transparent, #00f2fe, #4facfe, #00f2fe, transparent);
    background-size: 200% auto;
    animation: shimmer 3s linear infinite;
    border-radius: 2px;
    margin: 0.5rem 0 1.5rem 0;
}

/* ── Typography ───────────────────────────────────────────────────────── */
h1 {
    background: linear-gradient(135deg, #00f2fe 0%, #4facfe 50%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800 !important;
    letter-spacing: -1.5px;
    font-size: 2.4rem !important;
    line-height: 1.1 !important;
}
h2, h3 { color: #f0f6fc !important; font-weight: 700 !important; letter-spacing: -0.5px; }
h4, h5 { color: #d2dce6 !important; font-weight: 600 !important; }

/* ── Glass Cards ──────────────────────────────────────────────────────── */
[data-testid="stMetric"], .glass-card {
    background: rgba(13, 17, 23, 0.6) !important;
    border: 1px solid rgba(48, 54, 61, 0.8) !important;
    border-radius: 12px !important;
    padding: 20px !important;
    backdrop-filter: blur(20px) !important;
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255,255,255,0.03) !important;
    transition: all 0.25s ease !important;
}
[data-testid="stMetric"]:hover, .glass-card:hover {
    border-color: rgba(0, 242, 254, 0.3) !important;
    box-shadow: 0 8px 32px rgba(0, 242, 254, 0.08), inset 0 1px 0 rgba(255,255,255,0.05) !important;
    transform: translateY(-2px) !important;
}

[data-testid="stMetricLabel"] {
    color: #7d8590 !important;
    font-size: 0.72rem !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 1.2px !important;
}
[data-testid="stMetricValue"] {
    color: #f0f6fc !important;
    font-size: 1.6rem !important;
    font-weight: 800 !important;
}

/* ── Sidebar ──────────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #0a0e1a 100%) !important;
    border-right: 1px solid rgba(48,54,61,0.5) !important;
}
section[data-testid="stSidebar"] [data-testid="stTextInput"] input {
    background: rgba(22, 27, 34, 0.9) !important;
    border: 1px solid rgba(48, 54, 61, 0.8) !important;
    border-radius: 10px !important;
    color: #f0f6fc !important;
    font-size: 1rem !important;
    padding: 12px 14px !important;
    font-weight: 600 !important;
}
section[data-testid="stSidebar"] [data-testid="stTextInput"] input:focus {
    border-color: #4facfe !important;
    box-shadow: 0 0 0 3px rgba(79, 172, 254, 0.15) !important;
}

/* FIX #6: Sidebar collapse/expand arrow button ─────────────────────── */
button[data-testid="stSidebarCollapsedControl"],
button[data-testid="stBaseButton-headerNoPadding"],
section[data-testid="stSidebar"] button[kind="headerNoPadding"] {
    background: rgba(13, 17, 23, 0.8) !important;
    border: 1px solid rgba(48, 54, 61, 0.6) !important;
    border-radius: 8px !important;
    color: #7d8590 !important;
    transition: all 0.2s ease !important;
}
button[data-testid="stSidebarCollapsedControl"]:hover,
button[data-testid="stBaseButton-headerNoPadding"]:hover {
    background: rgba(79, 172, 254, 0.1) !important;
    border-color: rgba(79, 172, 254, 0.4) !important;
    color: #4facfe !important;
}
/* Override any default arrow icon styling in sidebar */
section[data-testid="stSidebar"] [data-testid="stBaseButton-headerNoPadding"] {
    background: transparent !important;
    border: none !important;
    color: #4facfe !important;
}

/* ── Verdict Box ──────────────────────────────────────────────────────── */
.verdict-box {
    background: linear-gradient(135deg, rgba(13,17,23,0.95), rgba(22,27,34,0.9));
    border-left: 5px solid #4facfe;
    border-radius: 10px;
    padding: 20px 24px;
    margin: 1rem 0;
    font-size: 1.15rem;
    font-weight: 700;
    color: #f0f6fc;
    box-shadow: 0 4px 24px rgba(0,0,0,0.3);
    letter-spacing: -0.3px;
}
.verdict-box.buy { border-left-color: #00e676; }
.verdict-box.hold { border-left-color: #ff6b35; }
.verdict-box.wait { border-left-color: #ffd93d; }

/* ── Section Headers ──────────────────────────────────────────────────── */
.section-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 1.5rem 0 0.8rem 0;
}
.section-header .icon {
    width: 36px; height: 36px;
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.1rem;
}
.section-header .icon.blue { background: rgba(79,172,254,0.12); }
.section-header .icon.green { background: rgba(0,230,118,0.12); }
.section-header .icon.purple { background: rgba(167,139,250,0.12); }
.section-header .icon.orange { background: rgba(255,107,53,0.12); }

/* ── Dividers ─────────────────────────────────────────────────────────── */
hr {
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, rgba(48,54,61,0.6), transparent) !important;
    margin: 2rem 0 !important;
}

/* ── Tabs ──────────────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(13,17,23,0.5);
    border-radius: 10px;
    padding: 4px;
    border: 1px solid rgba(48,54,61,0.5);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    padding: 8px 20px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.3px !important;
    color: #7d8590 !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(79,172,254,0.1) !important;
    color: #4facfe !important;
}

/* ── Agent Log ────────────────────────────────────────────────────────── */
.agent-log {
    background: rgba(13,17,23,0.8);
    border: 1px solid rgba(48,54,61,0.5);
    border-radius: 8px;
    padding: 14px 18px;
    font-family: 'Courier New', monospace;
    font-size: 0.78rem;
    color: #7d8590;
    line-height: 2;
}
.agent-log .agent-name { color: #4facfe; font-weight: 700; }
.agent-log .agent-status { color: #00e676; }
.agent-log .agent-time { color: #7d8590; opacity: 0.7; }

/* Fix expander styling */
[data-testid="stExpander"] {
    border: 1px solid rgba(48, 54, 61, 0.4) !important;
    border-radius: 10px !important;
    overflow: hidden;
}
[data-testid="stExpander"] summary {
    background: rgba(13, 17, 23, 0.6) !important;
    color: #c9d1d9 !important;
    font-weight: 600 !important;
    padding: 12px 16px !important;
}
[data-testid="stExpander"] summary:hover {
    background: rgba(79, 172, 254, 0.05) !important;
}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background: rgba(13, 17, 23, 0.4) !important;
}

/* ── Buttons ──────────────────────────────────────────────────────────── */
.stDownloadButton button, .stButton button[kind="primary"] {
    background: linear-gradient(135deg, rgba(79,172,254,0.15), rgba(0,242,254,0.1)) !important;
    border: 1px solid rgba(79,172,254,0.3) !important;
    color: #4facfe !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    transition: all 0.2s ease !important;
}
.stDownloadButton button:hover, .stButton button[kind="primary"]:hover {
    background: linear-gradient(135deg, rgba(79,172,254,0.25), rgba(0,242,254,0.2)) !important;
    border-color: #4facfe !important;
    box-shadow: 0 0 20px rgba(79,172,254,0.15) !important;
}

/* ── Info/Success/Warning boxes ────────────────────────────────────────── */
.stAlert { border-radius: 10px !important; }

/* ── Streamlit default overrides ──────────────────────────────────────── */
header { visibility: hidden !important; height: 0 !important; }
#MainMenu { visibility: hidden !important; }
.stDeployButton { display: none !important; }
.block-container { padding-top: 2rem !important; }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 0.5rem 0;'>
        <h1 style='font-size:2rem !important; margin:0; letter-spacing:-2px;'>SignalX</h1>
        <p style='color:#7d8590; font-size:0.78rem; margin-top:4px; letter-spacing:1.2px; text-transform:uppercase;'>AI Decision Intelligence Engine</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<div class='accent-line'></div>", unsafe_allow_html=True)
    
    ticker = st.text_input("Active Ticker", value="RELIANCE.NS", help="Try: AAPL, MSFT, TCS.NS, NVDA")
    
    # FIX #7: Persona Toggles
    st.markdown("<p style='color:#7d8590; font-size:0.75rem; margin-bottom:4px;'>AI Persona</p>", unsafe_allow_html=True)
    selected_persona = st.selectbox(
        "AI Persona", 
        ["Quantitative Analyst", "Warren Buffet Value Investor", "High-Frequency Trader", "Retail Retailer Crypto-Bro"], 
        label_visibility="collapsed"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Sidebar status indicators
    llm_status = "🟢 Connected" if is_llm_available() else "🔴 Offline"
    st.markdown(f"""
    <div style='background:rgba(13,17,23,0.6); border:1px solid rgba(48,54,61,0.5); border-radius:10px; padding:14px;'>
        <p style='color:#7d8590; font-size:0.7rem; text-transform:uppercase; letter-spacing:1.2px; margin:0 0 10px 0; font-weight:700;'>System Status</p>
        <p style='color:#c9d1d9; font-size:0.82rem; margin:0 0 6px 0;'>LLM Engine: <strong>{llm_status}</strong></p>
        <p style='color:#c9d1d9; font-size:0.82rem; margin:0 0 6px 0;'>Model: <strong style='color:#a78bfa;'>Llama 3.1 8B</strong></p>
        <p style='color:#c9d1d9; font-size:0.82rem; margin:0;'>Architecture: <strong style='color:#4facfe;'>Multi-Agent</strong></p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style='background:rgba(13,17,23,0.4); border:1px solid rgba(48,54,61,0.3); border-radius:10px; padding:14px;'>
        <p style='color:#7d8590; font-size:0.7rem; text-transform:uppercase; letter-spacing:1.2px; margin:0 0 10px 0; font-weight:700;'>Agents Active</p>
        <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 8px;'>
            <div style='color:#c9d1d9; font-size:0.8rem;'>📊 Data</div>
            <div style='color:#c9d1d9; font-size:0.8rem;'>📡 Signal</div>
            <div style='color:#c9d1d9; font-size:0.8rem;'>🧠 Decision</div>
            <div style='color:#c9d1d9; font-size:0.8rem;'>📰 Sentiment</div>
            <div style='color:#c9d1d9; font-size:0.8rem;'>🤖 Narrative</div>
            <div style='color:#c9d1d9; font-size:0.8rem;'>📈 Chart</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # FIX #8: Local QR Code generator for mobile demo
    with st.expander("📱 Mobile Network Demo"):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            demo_url = f"http://{local_ip}:8501"
            qr_api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=150x150&data={demo_url}"
            st.markdown(f"""
            <div style='text-align:center;'>
                <img src='{qr_api_url}' width='150' style='border-radius:10px; border:2px solid #4facfe; padding:4px;'/>
                <p style='color:#7d8590; font-size:0.75rem; margin-top:8px;'>Scan to open on your phone<br><strong style='color:#c9d1d9;'>{demo_url}</strong></p>
            </div>
            """, unsafe_allow_html=True)
        except Exception:
            st.caption("Connect to a network to unlock mobile demo.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("Built for Hackathon 2026 · Powered by Llama 3.1")


# ═══════════════════════════════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════════════════════════════
tab1, tab2 = st.tabs(["📊 Deep Analysis", "🔍 Market Scanner"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — MARKET SCANNER
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    render_market_scanner()

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — MAIN ANALYSIS (Orchestrator-Driven)
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    if not ticker:
        st.warning("Enter a stock ticker in the sidebar to begin.")
        st.stop()

    # ── Run Multi-Agent Orchestrator ──────────────────────────────────────
    with st.spinner(f"Deploying 6 AI agents on {ticker}..."):
        result = run_full_analysis(ticker, selected_persona)
    
    if result.get("error"):
        st.error(f"No data found for **{ticker}**. Check the ticker symbol and try again.")
        st.stop()

    # Unpack results
    df = result["df"]
    signals = result["signals"]
    decision = result["decision"]
    news_items = result["news_items"]
    ns = result["news_sentiment"]
    reasoning_text = result["reasoning_text"]
    explainability_text = result["explainability_text"]
    chart_fig = result["chart_fig"]
    agent_log = result["agent_log"]
    
    # ══════════════════════════════════════════════════════════════════════
    # SECTION 1: Header + Price Chart
    # ══════════════════════════════════════════════════════════════════════
    st.markdown(f"""
    <div style='display:flex; align-items:baseline; gap:16px; margin-bottom:4px;'>
        <h2 style='margin:0;'>{ticker}</h2>
        <span style='color:#7d8590; font-size:0.9rem;'>as of {signals['latest_date']}</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<div class='accent-line'></div>", unsafe_allow_html=True)
    
    st.plotly_chart(chart_fig, use_container_width=True, config={'displayModeBar': False})

    # ── Interactive Backtest ────────────────────────────────────────────
    b_res = signals.get("backtest_result", {})
    if b_res.get("found"):
        if st.button("▶️ Run Historical Backtest on this Setup", type="primary"):
            b_color = "#00e676" if b_res.get("return_pct", 0) > 0 else "#ff6b35"
            st.markdown(f"""
            <div style='background:rgba(13,17,23,0.7); padding:12px 20px; border-radius:10px;
                        border-left:4px solid {b_color}; margin:0.5rem 0 1rem 0; font-size:0.95rem; color:#c9d1d9;'>
                {b_res['message']}
            </div>
            """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # SECTION 2: Technical Metrics
    # ══════════════════════════════════════════════════════════════════════
    m1, m2, m3, m4 = st.columns(4)
    
    trend_icon = "🟢" if signals["trend"] == "Bullish" else "🔴" if signals["trend"] == "Bearish" else "⚪"
    vol_icon = "🔴" if signals["volatility_pct"] > 30 else "🟡" if signals["volatility_pct"] > 20 else "🟢"
    
    m1.metric("Trend", f"{trend_icon} {signals['trend']}")
    m2.metric("Volatility", f"{vol_icon} {signals['volatility_pct']}%")
    m3.metric("RSI (14)", f"{signals['rsi'] if signals['rsi'] else 'N/A'}")
    m4.metric("Breakout", "✅ Yes" if signals["breakout_detected"] else "— No")

    # ══════════════════════════════════════════════════════════════════════
    # SECTION 3: AI Decision Verdict (#1 — AI-powered decision)
    # ══════════════════════════════════════════════════════════════════════
    st.divider()
    st.markdown("<div class='section-header'><div class='icon blue'>🧠</div><h3 style='margin:0;'>AI Decision Engine</h3></div>", unsafe_allow_html=True)
    
    act_str = decision["action"].lower()
    v_class = "buy" if "buy" in act_str else "hold" if ("hold" in act_str or "exit" in act_str) else "wait"
    clean_action = decision['action'].replace('🛑', '').replace('📈', '').replace('⏸️', '').strip()
    
    st.markdown(
        f"<div class='verdict-box {v_class}'>{clean_action}</div>",
        unsafe_allow_html=True
    )

    d1, d2, d3 = st.columns(3)
    d1.metric("Signal", decision["signal"])
    d2.metric("Risk Score", f"{decision['risk_score']}/100", f"{decision['risk']}", delta_color="off")
    d3.metric("Confidence", f"{decision['confidence']}%")

    # AI-enhanced rationale (#1)
    ai_rationale = generate_ai_decision_insight(signals, decision, ticker, ns, selected_persona)
    
    col_why, col_risk = st.columns([1.5, 1])
    with col_why:
        st.markdown("##### 💡 AI Rationale")
        st.markdown(f"<div style='color:#8b949e; font-size:0.92rem; line-height:1.65;'>{ai_rationale}</div>", unsafe_allow_html=True)
    with col_risk:
        st.markdown("##### ⚠️ Risk Factors")
        for rf in decision["risk_factors"]:
            st.markdown(f"<span style='color:#ff6b35; font-size:0.9rem;'>• {rf}</span>", unsafe_allow_html=True)
        if not decision["risk_factors"]:
            st.markdown("<span style='color:#7d8590; font-size:0.9rem;'>• None identified</span>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # SECTION 4: News & Fundamental Sentiment (#2 — AI sentiment)
    # ══════════════════════════════════════════════════════════════════════
    st.divider()
    st.markdown("<div class='section-header'><div class='icon green'>📰</div><h3 style='margin:0;'>AI Market Sentiment</h3></div>", unsafe_allow_html=True)
    
    ns_color = "#00e676" if ns["sentiment"] == "Bullish" else "#ff6b35" if ns["sentiment"] == "Bearish" else "#ffd93d"
    
    col_ns, col_nl = st.columns([1, 1.5])
    with col_ns:
        st.markdown(f"""
        <div class='glass-card' style='text-align:center; border-top:2px solid {ns_color}; padding:24px 16px;'>
            <p style='color:#7d8590; font-size:0.7rem; text-transform:uppercase; letter-spacing:1.5px; margin:0;'>AI Fundamental Bias</p>
            <h1 style='color:{ns_color}; font-size:2.2rem; margin:8px 0;'>{ns['sentiment']}</h1>
            <p style='color:#8b949e; font-size:0.85rem; margin:0; line-height:1.5;'>{ns['summary']}</p>
        </div>
        """, unsafe_allow_html=True)
    with col_nl:
        if news_items:
            for idx, item in enumerate(news_items[:4]):
                border_style = "border-bottom:1px solid rgba(48,54,61,0.4);" if idx < min(3, len(news_items)-1) else ""
                st.markdown(f"""
                <div style='padding:8px 0; {border_style}'>
                    <span style='color:#7d8590; font-size:0.72rem; text-transform:uppercase;'>{item.get('publisher', 'News')}</span><br>
                    <a href='{item.get('link', '#')}' target='_blank' style='color:#c9d1d9; text-decoration:none; font-size:0.88rem; line-height:1.4;'>{item.get('title', 'Untitled')}</a>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("<p style='color:#7d8590; padding:20px; text-align:center;'>No recent headlines available.</p>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # SECTION 5: AI Synthesis + Chat Agent
    # ══════════════════════════════════════════════════════════════════════
    st.divider()
    st.markdown("<div class='section-header'><div class='icon purple'>🤖</div><h3 style='margin:0;'>AI Intelligence Layer</h3></div>", unsafe_allow_html=True)
    
    col_ai, col_chat = st.columns([1, 1])
    
    with col_ai:
        llm_badge = "🟢 Llama 3.1 · HuggingFace" if is_llm_available() else "🔵 Algorithmic Template"
        st.markdown(f"<p style='color:#7d8590; font-size:0.75rem; margin-bottom:8px;'>{llm_badge}</p>", unsafe_allow_html=True)
        st.info(reasoning_text, icon="🧠")
        
        # FIX #4: Macro simulation with proper HTML rendering
        st.markdown("#### ⚡ Macro Simulation")
        sim_options = {"No Change": 0, "Rate Cut -50bps": -50, "Rate Hike +50bps": +50}
        selected_sim = st.radio("Scenario:", list(sim_options.keys()), horizontal=True, label_visibility="collapsed")
        
        if sim_options[selected_sim] != 0:
            sim_res = simulate_rate_change(decision, signals, sim_options[selected_sim])
            st.markdown(f"""
            <div class='glass-card' style='padding:14px 18px; border-left:3px solid #4facfe; margin-top:8px;'>
                <p style='color:#c9d1d9; font-size:0.88rem; margin:0; line-height:1.5;'>{sim_res['rate_impact_note']}</p>
            </div>
            """, unsafe_allow_html=True)

    with col_chat:
        render_chat_agent(ticker, signals, decision, ns, selected_persona)

    # ══════════════════════════════════════════════════════════════════════
    # SECTION 6: Exports & Agent Log (Deferred — loads LAST)
    # ══════════════════════════════════════════════════════════════════════
    st.divider()
    st.markdown("<div class='section-header'><div class='icon orange'>📦</div><h3 style='margin:0;'>Export & Diagnostics</h3></div>", unsafe_allow_html=True)
    
    exp_col1, exp_col2 = st.columns(2)
    
    with exp_col1:
        pdf_buffer = generate_pdf_report(ticker, signals, decision, reasoning_text, ns)
        st.download_button(
            label="📄 Download Institutional PDF Report",
            data=pdf_buffer,
            file_name=f"SignalX_{ticker}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
        
    with exp_col2:
        summary_clean = explainability_text.replace("*", "").replace("#", "")
        audio_path = generate_audio_briefing(ticker, signals['trend'], decision['action'], summary_clean)
        if audio_path and os.path.exists(audio_path):
            st.audio(audio_path, format="audio/mp3")
        else:
            st.caption("Audio generation unavailable.")
    
    # FIX #5: Multi-Agent Execution Log with proper expander styling
    with st.expander("Multi-Agent Orchestrator Log", expanded=False):
        log_lines = []
        for entry in agent_log:
            log_lines.append(
                f"<span class='agent-name'>{entry['agent']}</span> "
                f"&rarr; <span class='agent-status'>{entry['status']}</span> "
                f"<span class='agent-time'>({entry['duration_ms']}ms)</span>"
            )
        
        if log_lines:
            st.markdown(
                f"<div class='agent-log'>{'<br>'.join(log_lines)}</div>",
                unsafe_allow_html=True
            )
        else:
            st.caption("No agent logs available.")
