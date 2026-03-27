"""
decision_engine.py — Step 4: Decision Engine (Structured Output)
Produces: Signal, Risk, Confidence, Why, Risk Factors, Action.
"""


def generate_decision(signals: dict, ticker: str) -> dict:
    """
    Produce a structured decision output based on detected signals.

    Args:
        signals: dict from signal_detector.detect_signals()
        ticker:  stock ticker string

    Returns:
        dict with keys: signal, risk, risk_score, confidence,
                        why, risk_factors, action
    """
    # ── Primary Signal ───────────────────────────────────────────────────
    if signals["breakout_detected"]:
        signal = "Breakout Detected"
    elif signals["trend"] == "Bullish":
        signal = "Bullish Momentum"
    elif signals["trend"] == "Bearish":
        signal = "Bearish Momentum"
    else:
        signal = "Neutral / No Clear Signal"

    # ── Risk Assessment ──────────────────────────────────────────────────
    risk_factors: list[str] = []
    risk_score = 0  # cumulative 0-100

    vol = signals["volatility_pct"]
    if vol > 40:
        risk_factors.append(f"High volatility ({vol}% annualised)")
        risk_score += 35
    elif vol > 25:
        risk_factors.append(f"Moderate volatility ({vol}% annualised)")
        risk_score += 20
    else:
        risk_factors.append(f"Low volatility ({vol}% annualised)")
        risk_score += 5

    rsi = signals["rsi"]
    if rsi is not None:
        if rsi > 70:
            risk_factors.append(f"RSI overbought ({rsi})")
            risk_score += 30
        elif rsi < 30:
            risk_factors.append(f"RSI oversold ({rsi})")
            risk_score += 25
        else:
            risk_score += 5

    if signals["trend"] == "Bearish":
        risk_factors.append("Bearish SMA crossover (SMA20 < SMA50)")
        risk_score += 20

    if not signals["breakout_detected"]:
        risk_score += 10

    risk_score = min(risk_score, 100)

    if risk_score >= 60:
        risk_label = "High"
    elif risk_score >= 30:
        risk_label = "Medium"
    else:
        risk_label = "Low"

    # ── Confidence ───────────────────────────────────────────────────────
    confidence = max(0, min(100,
        100 - risk_score + (20 if signals["breakout_detected"] else 0)
    ))

    # ── Why Explanation ──────────────────────────────────────────────────
    why_parts: list[str] = []
    if signals["breakout_detected"]:
        why_parts.append(
            f"Price broke above the {signals['breakout_level']:.2f} resistance "
            f"(20-day high)"
        )
    why_parts.append(
        f"Trend is {signals['trend']} based on SMA 20/50 crossover"
    )
    if rsi is not None:
        if rsi > 70:
            rsi_desc = "overbought conditions"
        elif rsi < 30:
            rsi_desc = "oversold conditions"
        else:
            rsi_desc = "neutral momentum"
        why_parts.append(f"RSI at {rsi} indicates {rsi_desc}")

    why = ". ".join(why_parts) + "."

    # ── Action Recommendation ────────────────────────────────────────────
    if signals["breakout_detected"] and risk_label != "High":
        action = "📈 Consider BUYING — breakout confirmed with manageable risk."
    elif signals["trend"] == "Bullish" and risk_label != "High":
        action = "📈 Consider BUYING — bullish trend intact."
    elif signals["trend"] == "Bearish" or risk_label == "High":
        action = "🛑 HOLD / EXIT — elevated risk or bearish momentum detected."
    else:
        action = "⏸️ WAIT — no clear entry signal. Monitor for breakout or trend shift."

    return {
        "signal": signal,
        "risk": risk_label,
        "risk_score": risk_score,
        "confidence": confidence,
        "why": why,
        "risk_factors": risk_factors,
        "action": action,
    }
