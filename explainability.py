"""
explainability.py — Step 7: Explainability Layer
Generates a human-readable narrative summary:
  "Based on X signals and Y risk factors…"
"""


def generate_explainability_summary(signals: dict, decision: dict, ticker: str) -> str:
    """
    Build a plain-English explainability narrative from signals and decision data.

    Args:
        signals:  dict from signal_detector.detect_signals()
        decision: dict from decision_engine.generate_decision()
        ticker:   stock ticker string

    Returns:
        Multi-line markdown string summarising the analysis.
    """
    # ── Count active signals ─────────────────────────────────────────────
    active_signals: list[str] = []

    if signals["breakout_detected"]:
        active_signals.append(
            f"a **breakout** above the ₹{signals['breakout_level']:,.2f} resistance"
        )
    if signals["support_level"]:
        active_signals.append(
            f"a **support floor** at ₹{signals['support_level']:,.2f}"
        )
    if signals["trend"] != "Neutral":
        active_signals.append(
            f"a **{signals['trend'].lower()} trend** (SMA 20 vs SMA 50)"
        )
    if signals["rsi"] is not None:
        if signals["rsi"] > 70:
            active_signals.append(f"an **overbought RSI** of {signals['rsi']}")
        elif signals["rsi"] < 30:
            active_signals.append(f"an **oversold RSI** of {signals['rsi']}")
        else:
            active_signals.append(f"a **neutral RSI** of {signals['rsi']}")
    if signals["volatility_pct"] > 25:
        active_signals.append(
            f"**elevated volatility** at {signals['volatility_pct']}% annualised"
        )

    num_signals = len(active_signals)
    num_risk_factors = len(decision["risk_factors"])

    # ── Build narrative ──────────────────────────────────────────────────
    lines: list[str] = []

    # Opening line
    lines.append(
        f"📝 **Explainability Summary for {ticker}** "
        f"(as of {signals['latest_date']})"
    )
    lines.append("")

    # Signal count sentence
    signal_list = ", ".join(active_signals[:-1])
    if len(active_signals) > 1:
        signal_list += f", and {active_signals[-1]}"
    elif active_signals:
        signal_list = active_signals[0]
    else:
        signal_list = "no significant signals"

    lines.append(
        f"Based on **{num_signals} signal{'s' if num_signals != 1 else ''}** "
        f"and **{num_risk_factors} risk factor{'s' if num_risk_factors != 1 else ''}**, "
        f"SignalX has analysed {ticker} and identified {signal_list}."
    )
    lines.append("")

    # Risk + Confidence sentence
    lines.append(
        f"The overall risk is assessed as **{decision['risk']}** "
        f"({decision['risk_score']}/100) with a confidence level of "
        f"**{decision['confidence']}%**."
    )
    lines.append("")

    # Risk factor breakdown
    if decision["risk_factors"]:
        lines.append("**Key risk factors considered:**")
        for i, rf in enumerate(decision["risk_factors"], 1):
            lines.append(f"  {i}. {rf}")
        lines.append("")

    # Closing action
    lines.append(f"**Verdict:** {decision['action']}")

    return "\n".join(lines)
