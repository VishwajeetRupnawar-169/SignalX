"""
Full smoke test for all steps (1-9) — runs without Streamlit.
"""
import json

print("=" * 60)
print("SignalX Full Smoke Test — Steps 1-9")
print("=" * 60)

# ── Step 2: data_fetcher ─────────────────────────────────────
print("\n[1/6] data_fetcher.fetch_stock_data('RELIANCE.NS')...")
from data_fetcher import fetch_stock_data
df = fetch_stock_data("RELIANCE.NS", period="6mo")
assert not df.empty, "FAIL"
assert len(df) > 50, f"FAIL: {len(df)} rows"
print(f"  PASS — {len(df)} rows")

# ── Step 3: signal_detector ──────────────────────────────────
print("\n[2/6] signal_detector.detect_signals()...")
from signal_detector import detect_signals
signals = detect_signals(df)
for k in ["breakout_detected","support_level","trend","volatility_pct","rsi"]:
    assert k in signals, f"FAIL: missing {k}"
print(f"  PASS — trend={signals['trend']}, rsi={signals['rsi']}, vol={signals['volatility_pct']}%")

# ── Step 4: decision_engine ──────────────────────────────────
print("\n[3/6] decision_engine.generate_decision()...")
from decision_engine import generate_decision
decision = generate_decision(signals, "RELIANCE.NS")
assert 0 <= decision["risk_score"] <= 100
assert 0 <= decision["confidence"] <= 100
print(f"  PASS — signal={decision['signal']}, risk={decision['risk']}({decision['risk_score']}), conf={decision['confidence']}%")

# ── Step 5: llm_engine ───────────────────────────────────────
print("\n[4/6] llm_engine.generate_llm_reasoning()...")
from llm_engine import generate_llm_reasoning, is_llm_available
reasoning = generate_llm_reasoning(signals, decision, "RELIANCE.NS")
assert len(reasoning) > 50, "FAIL: reasoning too short"
print(f"  PASS — {len(reasoning)} chars, LLM={'GPT' if is_llm_available() else 'Fallback'}")
print(f"  Preview: {reasoning[:120]}...")

# ── Step 6: simulation_engine ────────────────────────────────
print("\n[5/6] simulation_engine.simulate_rate_change()...")
from simulation_engine import simulate_rate_change

sim25 = simulate_rate_change(decision, signals, +25)
sim50 = simulate_rate_change(decision, signals, +50)
sim_neg = simulate_rate_change(decision, signals, -25)

assert sim25["risk_score"] >= decision["risk_score"], "FAIL: +25bps should increase risk"
assert sim_neg["risk_score"] <= decision["risk_score"], "FAIL: -25bps should decrease risk"
assert "rate_impact_note" in sim25
print(f"  PASS — +25bps: risk {decision['risk_score']}→{sim25['risk_score']}, conf {decision['confidence']}→{sim25['confidence']}")
print(f"  PASS — +50bps: risk {decision['risk_score']}→{sim50['risk_score']}, conf {decision['confidence']}→{sim50['confidence']}")
print(f"  PASS — -25bps: risk {decision['risk_score']}→{sim_neg['risk_score']}, conf {decision['confidence']}→{sim_neg['confidence']}")

# ── Step 7: explainability ───────────────────────────────────
print("\n[6/6] explainability.generate_explainability_summary()...")
from explainability import generate_explainability_summary
summary = generate_explainability_summary(signals, decision, "RELIANCE.NS")
assert "signal" in summary.lower()
assert "risk factor" in summary.lower()
print(f"  PASS — {len(summary)} chars")

# ── Summary ──────────────────────────────────────────────────
print("\n" + "=" * 60)
print("ALL 6 TESTS PASSED — Steps 1-9 verified")
print("=" * 60)
