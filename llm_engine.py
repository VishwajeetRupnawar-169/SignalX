"""
llm_engine.py — LLM Integration via HuggingFace Inference API
Generates AI reasoning using Meta Llama 3.1 (with graceful template fallback).
"""

import os
import json
import time
from dotenv import load_dotenv

load_dotenv()

_hf_api_key = os.getenv("HUGGINGFACE_API_KEY", "")
_hf_model = os.getenv("HF_MODEL", "meta-llama/Llama-3.1-8B-Instruct")

def is_llm_available() -> bool:
    """Check if a valid Hugging Face API key is configured."""
    return bool(_hf_api_key) and _hf_api_key != "your-api-key-here" and _hf_api_key != "hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"


def _get_client():
    """Create a reusable OpenAI-compatible client pointed at HuggingFace."""
    from openai import OpenAI
    return OpenAI(
        base_url='https://router.huggingface.co/v1',
        api_key=_hf_api_key
    )


def _call_llm(messages: list, max_tokens: int = 250, temperature: float = 0.7, retries: int = 2) -> str:
    """
    Core LLM caller with retry logic for transient HuggingFace 503 errors.
    Returns the response text or raises on permanent failure.
    """
    client = _get_client()
    
    for attempt in range(retries):
        try:
            response = client.chat.completions.create(
                model=_hf_model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            if attempt < retries - 1 and ("503" in str(e) or "overloaded" in str(e).lower() or "loading" in str(e).lower()):
                time.sleep(3)
                continue
            raise e


def generate_llm_reasoning(signals: dict, decision: dict, ticker: str, persona: str = "Quantitative Analyst") -> str:
    """
    Generate a professional analyst-style reasoning paragraph.
    Falls back to a structured template if HuggingFace is unavailable.
    """
    if not is_llm_available():
        return _fallback_reasoning(signals, decision, ticker)

    try:
        prompt = f"""You are a {persona}. Provide a concise (3-4 sentences) 
professional reasoning for the following stock analysis. Be specific and data-driven.

Stock: {ticker}
Latest Close: {signals['latest_close']:.2f}
Trend: {signals['trend']}
RSI (14): {signals['rsi']}
Volatility: {signals['volatility_pct']}% annualised
Breakout Detected: {signals['breakout_detected']}
Support Level: {signals['support_level']}
SMA 20: {signals.get('sma20', 'N/A')}
SMA 50: {signals.get('sma50', 'N/A')}

Decision Signal: {decision['signal']}
Risk: {decision['risk']} ({decision['risk_score']}/100)
Confidence: {decision['confidence']}%
Action: {decision['action']}

Write a professional reasoning paragraph that explains WHY this action is recommended.
Focus on the interplay between signals. Do NOT use bullet points."""

        return _call_llm([
            {"role": "system", "content": f"You are a {persona} providing concise, data-driven analysis."},
            {"role": "user", "content": prompt},
        ])

    except Exception as e:
        return _fallback_reasoning(signals, decision, ticker) + f"\n\n*LLM unavailable: using algorithmic analysis.*"


def generate_ai_decision_insight(signals: dict, decision: dict, ticker: str, ns: dict = None, persona: str = "Quantitative Analyst") -> str:
    """
    AI-enhanced decision insight — adds LLM reasoning to the decision engine output.
    Returns a short AI-generated rationale (2-3 sentences), accounting for both technicals and news.
    """
    if not is_llm_available():
        return decision.get("why", "")
    
    ns_text = ""
    if ns:
        ns_text = f"News Sentiment: {ns.get('sentiment', 'Neutral')} ({ns.get('summary', '')})"
    
    try:
        prompt = f"""As a {persona}, provide a 2-sentence actionable rationale for this trade decision:

Ticker: {ticker} | Price: {signals['latest_close']:.2f}
Signal: {decision['signal']} | Action: {decision['action']}
Risk: {decision['risk']} ({decision['risk_score']}/100) | RSI: {signals['rsi']} | Trend: {signals['trend']}
Volatility: {signals['volatility_pct']}%
{ns_text}

Synthesize the technical action with the news sentiment. If they contradict (e.g. Bearish trend but Bullish news), explicitly state that price momentum hasn't caught up to fundamentals or vice versa. Be specific. No bullet points."""

        return _call_llm([
            {"role": "system", "content": f"You are a {persona} resolving technical and fundamental data. Respond with exactly 2-3 concise sentences."},
            {"role": "user", "content": prompt},
        ], max_tokens=150, temperature=0.6)
    except:
        return decision.get("why", "")


def _fallback_reasoning(signals: dict, decision: dict, ticker: str) -> str:
    """Template-based reasoning when LLM is unavailable."""
    trend = signals["trend"]
    rsi = signals["rsi"]
    vol = signals["volatility_pct"]

    parts = []

    if trend == "Bullish":
        parts.append(
            f"{ticker} is exhibiting bullish momentum with the 20-day SMA trading above "
            f"the 50-day SMA, suggesting continued upward price pressure."
        )
    elif trend == "Bearish":
        parts.append(
            f"{ticker} is showing bearish momentum as the 20-day SMA has crossed below "
            f"the 50-day SMA, indicating weakening price structure."
        )
    else:
        parts.append(
            f"{ticker} is trading in a neutral zone with no clear directional bias "
            f"from moving average crossovers."
        )

    if rsi is not None:
        if rsi > 70:
            parts.append(
                f"The RSI at {rsi} signals overbought conditions, increasing the probability "
                f"of a near-term pullback."
            )
        elif rsi < 30:
            parts.append(
                f"With RSI at {rsi}, the stock is in oversold territory, which could "
                f"present a contrarian buying opportunity if support holds."
            )
        else:
            parts.append(
                f"RSI at {rsi} remains in neutral territory, neither confirming exhaustion "
                f"nor signalling a reversal."
            )

    if vol > 40:
        parts.append(
            f"Annualised volatility of {vol}% indicates elevated risk, warranting "
            f"tighter position sizing."
        )
    elif vol > 25:
        parts.append(
            f"Moderate volatility at {vol}% suggests some price instability but within "
            f"manageable bounds for active traders."
        )

    if signals["breakout_detected"]:
        parts.append(
            f"A confirmed breakout above the {signals['breakout_level']:,.2f} resistance adds conviction "
            f"to the bullish thesis, provided volume sustains."
        )

    if not parts:
        parts.append(f"Insufficient data to generate a detailed reasoning for {ticker}.")

    return " ".join(parts)


def analyze_news_sentiment(news: list, ticker: str) -> dict:
    """
    Analyzes the fundamental sentiment of recent news headlines using the LLM.
    Returns a dict with 'sentiment' (Bullish/Bearish/Neutral) and 'summary'.
    """
    fallback = _keyword_sentiment_fallback(news, ticker) if news else {
        "sentiment": "Neutral",
        "summary": "No recent headlines available for sentiment analysis."
    }

    if not news:
        return fallback

    if not is_llm_available():
        return fallback

    try:
        headlines = "\n".join([f"- {n['title']} ({n['publisher']})" for n in news[:6]])
        prompt = f"""Analyze these recent headlines for {ticker}:
{headlines}

Classify the overall sentiment. Respond with ONLY a JSON object:
{{"sentiment": "Bullish", "summary": "brief reason"}}

sentiment must be exactly one of: "Bullish", "Bearish", or "Neutral".
JSON only, no other text."""

        raw = _call_llm(
            messages=[
                {"role": "system", "content": "You are a financial sentiment analyst. Always respond with valid JSON only, no markdown."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100,
            temperature=0.1,
        )
        
        # Clean markdown wrappers if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        if cleaned.startswith("{"):
            parsed = json.loads(cleaned)
            if "sentiment" in parsed and "summary" in parsed:
                # Validate sentiment value
                if parsed["sentiment"] not in ("Bullish", "Bearish", "Neutral"):
                    parsed["sentiment"] = "Neutral"
                return parsed
        return fallback
        
    except Exception as e:
        print(f"Sentiment analysis error: {e}")
        return fallback


def generate_scanner_insight(ticker: str, signals: dict, decision: dict) -> str:
    """
    Generate a short 1-sentence AI insight for the market scanner.
    """
    if not is_llm_available():
        # Deterministic fallback
        if "BUY" in decision.get("action", ""):
            return f"Technical setup favors entry with {signals['trend'].lower()} momentum and RSI at {signals.get('rsi', 'N/A')}."
        elif "HOLD" in decision.get("action", "") or "EXIT" in decision.get("action", ""):
            return f"Elevated risk detected. {signals['trend']} trend with volatility at {signals.get('volatility_pct', 'N/A')}%."
        return f"Neutral setup. Monitor for breakout above key resistance levels."
    
    try:
        prompt = f"""One sentence trading insight for {ticker}: Price={signals['latest_close']:.2f}, Trend={signals['trend']}, RSI={signals['rsi']}, Action={decision['action'][:30]}"""
        return _call_llm([
            {"role": "system", "content": "You are a trading analyst. Respond with exactly one concise sentence."},
            {"role": "user", "content": prompt},
        ], max_tokens=60, temperature=0.3)
    except:
        return f"{signals['trend']} momentum with RSI at {signals.get('rsi', 'N/A')}."


def _keyword_sentiment_fallback(news: list, ticker: str) -> dict:
    """Simple keyword-based sentiment when LLM is unavailable."""
    if not news:
        return {"sentiment": "Neutral", "summary": "No headlines available for analysis."}
    
    positive_kw = ["surge", "rally", "gain", "rise", "profit", "growth", "beat", "upgrade", "bull", "record", "high", "strong", "positive", "buy", "outperform"]
    negative_kw = ["fall", "drop", "crash", "loss", "decline", "cut", "downgrade", "bear", "weak", "fear", "risk", "sell", "negative", "warning", "miss"]
    
    pos_count = 0
    neg_count = 0
    
    for item in news:
        title_lower = item.get("title", "").lower()
        pos_count += sum(1 for kw in positive_kw if kw in title_lower)
        neg_count += sum(1 for kw in negative_kw if kw in title_lower)
    
    if pos_count > neg_count + 1:
        return {"sentiment": "Bullish", "summary": f"Positive momentum detected across {len(news)} recent headlines for {ticker}."}
    elif neg_count > pos_count + 1:
        return {"sentiment": "Bearish", "summary": f"Negative sentiment prevails across {len(news)} recent headlines for {ticker}."}
    
    return {"sentiment": "Neutral", "summary": f"Mixed signals across {len(news)} recent headlines. No dominant bias detected."}
