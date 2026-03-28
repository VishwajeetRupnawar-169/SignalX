"""
simulation_engine.py — Step 6: Simulation Engine
Simulates the impact of interest rate changes on risk & confidence.
"""

import copy


def simulate_rate_change(decision: dict, signals: dict, bps_change: int) -> dict:
    """
    Simulate how a rate change (in basis points) would alter the decision.

    Logic:
        • Rate hike (+bps) → increases risk, decreases confidence
          (higher rates = tighter liquidity, bearish for equities)
        • Rate cut  (-bps) → decreases risk, increases confidence
          (lower rates = easier liquidity, bullish for equities)

    Scaling:
        • Each +25bps adds ~8 risk points, removes ~6 confidence points
        • Breakout stocks are more sensitive to rate hikes
        • Bearish stocks get hurt more by hikes

    Args:
        decision:   original decision dict from decision_engine
        signals:    original signals dict from signal_detector
        bps_change: rate change in basis points (+25, +50, -25, etc.)

    Returns:
        A new decision dict with adjusted risk_score, risk label,
        confidence, action, and a 'rate_impact_note' field.
    """
    sim = copy.deepcopy(decision)

    # ── Compute delta ────────────────────────────────────────────────────
    units = bps_change / 25  # each 25bps = 1 unit

    risk_delta = int(units * 8)
    conf_delta = int(units * -6)

    # Extra sensitivity adjustments
    if signals["trend"] == "Bearish" and bps_change > 0:
        risk_delta += int(units * 3)      # bearish + rate hike = extra pain
    if signals["breakout_detected"] and bps_change > 0:
        conf_delta -= int(units * 4)      # breakout may fail under tighter policy

    if signals["trend"] == "Bullish" and bps_change < 0:
        conf_delta += int(abs(units) * 3) # bullish + rate cut = extra boost

    # ── Apply delta ──────────────────────────────────────────────────────
    sim["risk_score"] = max(0, min(100, decision["risk_score"] + risk_delta))
    sim["confidence"] = max(0, min(100, decision["confidence"] + conf_delta))

    # ── Re-derive risk label ─────────────────────────────────────────────
    if sim["risk_score"] >= 60:
        sim["risk"] = "High"
    elif sim["risk_score"] >= 30:
        sim["risk"] = "Medium"
    else:
        sim["risk"] = "Low"

    # ── Re-derive action ─────────────────────────────────────────────────
    if signals["breakout_detected"] and sim["risk"] != "High":
        sim["action"] = "📈 Consider BUYING — breakout holds even after rate adjustment."
    elif signals["trend"] == "Bullish" and sim["risk"] != "High":
        sim["action"] = "📈 Consider BUYING — bullish trend resilient to rate scenario."
    elif signals["trend"] == "Bearish" or sim["risk"] == "High":
        sim["action"] = "🛑 HOLD / EXIT — risk elevated under simulated rate scenario."
    else:
        sim["action"] = "⏸️ WAIT — unclear outlook under this rate scenario."

    # ── Impact note ──────────────────────────────────────────────────────
    direction = "hike" if bps_change > 0 else "cut"
    sim["rate_impact_note"] = (
        f"Simulating a <strong>{abs(bps_change)}bps rate {direction}</strong>: "
        f"risk moved {'+' if risk_delta >= 0 else ''}{risk_delta}pts → "
        f"<strong>{sim['risk_score']}/100</strong>, "
        f"confidence shifted {'+' if conf_delta >= 0 else ''}{conf_delta}pts → "
        f"<strong>{sim['confidence']}%</strong>."
    )

    return sim
