"""
chat_agent.py — Conversational AI Chat Agent
Interactive chatbot using HuggingFace Inference API with stock context injection.
"""

import streamlit as st
import json
from llm_engine import is_llm_available, _call_llm

def render_chat_agent(ticker: str, signals: dict, decision: dict, news_sentiment: dict, persona: str = "Quantitative Analyst"):
    """Renders the interactive chat agent UI."""
    st.markdown("#### 💬 Ask the AI Analyst")
    
    if not is_llm_available():
        st.markdown("""
        <div style='background:rgba(255,171,64,0.1); border:1px solid rgba(255,171,64,0.3); border-radius:12px; padding:16px; text-align:center;'>
            <p style='color:#ffab40; margin:0; font-size:0.9rem;'>⚠️ Set <code>HUGGINGFACE_API_KEY</code> in your <code>.env</code> file to activate the AI Chat Agent.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    # Reset chat on ticker change or persona change
    session_key = f"chat_history_{ticker}_{persona.replace(' ', '')}"
    if "current_chat_state" not in st.session_state or st.session_state["current_chat_state"] != f"{ticker}_{persona}":
        st.session_state[session_key] = []
        st.session_state["current_chat_state"] = f"{ticker}_{persona}"

    messages = st.session_state[session_key]

    system_prompt = f"""You are SignalX AI, acting as a {persona}. You are an elite equity research assistant analyzing {ticker}.
    
LIVE MARKET CONTEXT:
- Price: {signals['latest_close']:.2f} | Trend: {signals['trend']} | RSI: {signals['rsi']}
- Volatility: {signals['volatility_pct']}% | Breakout: {signals['breakout_detected']}
- Action: {decision['action']} | Risk: {decision['risk_score']}/100 | Confidence: {decision['confidence']}%
- News Sentiment: {news_sentiment['sentiment']}

Answer concisely (max 3 sentences). Match the tone, priorities, and vocabulary of a {persona}. Be data-driven."""

    # Chat history display
    chat_container = st.container(height=450, border=True)
    with chat_container:
        if not messages:
            st.markdown(
                f"<div style='text-align:center; padding:60px 20px; color:#5a6a85;'>"
                f"<p style='font-size:1.1rem;'>🤖 SignalX AI is ready for <strong style='color:#00f2fe;'>{ticker}</strong></p>"
                f"<p style='font-size:0.85rem;'>Ask about risk, trends, technicals, or news sentiment...</p>"
                f"</div>", unsafe_allow_html=True
            )
            
        for msg in messages:
            with st.chat_message(msg["role"]):
                bg_color = "rgba(79,172,254,0.1)" if msg["role"] == "assistant" else "rgba(255,255,255,0.05)"
                text_color = "#e6edf3" if msg["role"] == "assistant" else "#c9d1d9"
                border_color = "rgba(79,172,254,0.3)" if msg["role"] == "assistant" else "rgba(255,255,255,0.1)"
                st.markdown(f"<div style='background:{bg_color}; border:1px solid {border_color}; color:{text_color}; padding:14px; border-radius:8px; font-size:0.95rem; line-height:1.6;'>{msg['content']}</div>", unsafe_allow_html=True)

    # Chat input
    if prompt := st.chat_input(f"Ask about {ticker}..."):
        messages.append({"role": "user", "content": prompt})
        
        with chat_container:
            with st.chat_message("user"):
                st.markdown(f"<div style='background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1); color:#c9d1d9; padding:14px; border-radius:8px; font-size:0.95rem; line-height:1.6;'>{prompt}</div>", unsafe_allow_html=True)

            with st.chat_message("assistant"):
                with st.spinner("Analyzing..."):
                    try:
                        api_messages = [{"role": "system", "content": system_prompt}]
                        for m in messages[-6:]:
                            api_messages.append({"role": m["role"], "content": m["content"]})
                            
                        # Use LLM call with proper format
                        reply = _call_llm(api_messages, max_tokens=250, temperature=0.5)
                        st.markdown(f"<div style='background:rgba(79,172,254,0.1); border:1px solid rgba(79,172,254,0.3); color:#e6edf3; padding:14px; border-radius:8px; font-size:0.95rem; line-height:1.6;'>{reply}</div>", unsafe_allow_html=True)
                        messages.append({"role": "assistant", "content": reply})
                    except Exception as e:
                        err_msg = f"Connection error: {e}"
                        st.error(err_msg)
                        messages.append({"role": "assistant", "content": err_msg})
