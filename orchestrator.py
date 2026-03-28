"""
orchestrator.py — Multi-Agent Orchestration Engine
Coordinates 6 specialized AI agents using ThreadPoolExecutor for parallel analysis.
Architecture: DataAgent → SignalAgent → DecisionAgent → [SentimentAgent + NarrativeAgent + MediaAgent]
"""

import time
import streamlit as st
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import Any

from data_fetcher import fetch_stock_data, fetch_news
from signal_detector import detect_signals
from signal_detector import calculate_historical_accuracy
from chart_builder import build_chart
from decision_engine import generate_decision
from llm_engine import generate_llm_reasoning, is_llm_available, analyze_news_sentiment
from simulation_engine import simulate_rate_change
from explainability import generate_explainability_summary


# ═══════════════════════════════════════════════════════════════════════════════
# Agent Result Container
# ═══════════════════════════════════════════════════════════════════════════════
@dataclass
class AnalysisResult:
    """Unified container for all multi-agent outputs."""
    ticker: str = ""
    df: Any = None
    signals: dict = field(default_factory=dict)
    decision: dict = field(default_factory=dict)
    news_items: list = field(default_factory=list)
    news_sentiment: dict = field(default_factory=lambda: {
        "sentiment": "Neutral",
        "summary": "Awaiting analysis..."
    })
    reasoning_text: str = ""
    explainability_text: str = ""
    chart_fig: Any = None
    agent_log: list = field(default_factory=list)
    persona: str = "Quantitative Analyst"
    
    def log(self, agent_name: str, status: str, duration_ms: int = 0):
        self.agent_log.append({
            "agent": agent_name,
            "status": status,
            "duration_ms": duration_ms
        })


# ═══════════════════════════════════════════════════════════════════════════════
# Individual Agent Functions
# ═══════════════════════════════════════════════════════════════════════════════

def _run_data_agent(ticker: str, result: AnalysisResult):
    """Agent 1: Fetches OHLCV data and news headlines."""
    t0 = time.time()
    result.df = fetch_stock_data(ticker)
    result.news_items = fetch_news(ticker)
    ms = int((time.time() - t0) * 1000)
    result.log("📊 DataAgent", f"Fetched {len(result.df)} rows + {len(result.news_items)} headlines", ms)


def _run_signal_agent(result: AnalysisResult):
    """Agent 2: Detects technical signals from price data."""
    t0 = time.time()
    result.signals = detect_signals(result.df)
    ms = int((time.time() - t0) * 1000)
    result.log("📡 SignalAgent", f"Trend={result.signals['trend']}, RSI={result.signals['rsi']}", ms)


def _run_decision_agent(ticker: str, result: AnalysisResult):
    """Agent 3: Generates the risk/action/confidence decision."""
    t0 = time.time()
    result.decision = generate_decision(result.signals, ticker)
    ms = int((time.time() - t0) * 1000)
    result.log("🧠 DecisionAgent", f"Action={result.decision['action']}, Conf={result.decision['confidence']}%", ms)


def _run_sentiment_agent(ticker: str, result: AnalysisResult):
    """Agent 4: Grades news headlines for fundamental sentiment."""
    t0 = time.time()
    result.news_sentiment = analyze_news_sentiment(result.news_items, ticker)
    ms = int((time.time() - t0) * 1000)
    result.log("📰 SentimentAgent", f"Bias={result.news_sentiment['sentiment']}", ms)


def _run_narrative_agent(ticker: str, result: AnalysisResult):
    """Agent 5: Generates LLM analyst synthesis + explainability text."""
    t0 = time.time()
    result.reasoning_text = generate_llm_reasoning(result.signals, result.decision, ticker, persona=result.persona)
    result.explainability_text = generate_explainability_summary(result.signals, result.decision, ticker)
    ms = int((time.time() - t0) * 1000)
    result.log("🤖 NarrativeAgent", f"Generated {len(result.reasoning_text)} chars ({result.persona})", ms)


def _run_chart_agent(ticker: str, result: AnalysisResult):
    """Agent 6: Builds the Plotly chart."""
    t0 = time.time()
    result.chart_fig = build_chart(result.df, ticker, result.signals)
    ms = int((time.time() - t0) * 1000)
    result.log("📈 ChartAgent", "Chart built", ms)


# ═══════════════════════════════════════════════════════════════════════════════
# Orchestrator Entry Point
# ═══════════════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=300, show_spinner=False)
def run_full_analysis(ticker: str, persona: str = "Quantitative Analyst") -> dict:
    """
    Main orchestrator. Executes agents in dependency order:
    
    Phase 1 (Sequential): DataAgent (must complete first)
    Phase 2 (Sequential): SignalAgent → DecisionAgent (depend on data)
    Phase 3 (Parallel):   SentimentAgent + NarrativeAgent + ChartAgent
    
    Returns a serializable dict (for Streamlit caching).
    """
    result = AnalysisResult(ticker=ticker, persona=persona)
    
    # ── Phase 1: Data Acquisition ─────────────────────────────────────────
    _run_data_agent(ticker, result)
    
    if result.df is None or result.df.empty:
        return {"error": True, "ticker": ticker}
    
    # ── Phase 2: Signal → Decision (sequential dependency) ────────────────
    _run_signal_agent(result)
    _run_decision_agent(ticker, result)
    
    # ── Phase 3: Fan-out parallel agents ──────────────────────────────────
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(_run_sentiment_agent, ticker, result),
            executor.submit(_run_narrative_agent, ticker, result),
            executor.submit(_run_chart_agent, ticker, result),
        ]
        for f in as_completed(futures):
            try:
                f.result()  # Raise any exceptions
            except Exception as e:
                result.log("⚠️ Error", str(e))
    
    # Convert to serializable dict for st.cache_data
    return {
        "error": False,
        "ticker": ticker,
        "df": result.df,
        "signals": result.signals,
        "decision": result.decision,
        "news_items": result.news_items,
        "news_sentiment": result.news_sentiment,
        "reasoning_text": result.reasoning_text,
        "explainability_text": result.explainability_text,
        "chart_fig": result.chart_fig,
        "agent_log": result.agent_log,
    }
