"""
Smoke test for Steps 1-4 — runs without Streamlit.
Tests data_fetcher, signal_detector, decision_engine, chart_builder end-to-end.
"""
import sys, json

print("=" * 60)
print("SignalX E2E Smoke Test — Steps 1-4")
print("=" * 60)

# ── Test 1: data_fetcher ─────────────────────────────────────
print("\n[1/5] Testing data_fetcher.fetch_stock_data('RELIANCE.NS')...")
from data_fetcher import fetch_stock_data

df = fetch_stock_data("RELIANCE.NS", period="6mo")
assert not df.empty, "FAIL: DataFrame is empty for RELIANCE.NS"
assert "Date" in df.columns, "FAIL: Missing 'Date' column"
assert "Close" in df.columns, "FAIL: Missing 'Close' column"
assert len(df) > 50, f"FAIL: Only {len(df)} rows — need 50+ for SMA50"
print(f"  PASS — {len(df)} rows, columns: {list(df.columns)}")

# ── Test 2: signal_detector ──────────────────────────────────
print("\n[2/5] Testing signal_detector.detect_signals()...")
from signal_detector import detect_signals

signals = detect_signals(df)
required_keys = [
    "breakout_detected", "breakout_level", "support_level",
    "trend", "volatility_pct", "rsi", "latest_close", "latest_date",
]
for k in required_keys:
    assert k in signals, f"FAIL: Missing key '{k}'"
print(f"  PASS — All keys present")
print(f"  Signals: {json.dumps(signals, indent=2, default=str)}")

# ── Test 3: decision_engine ──────────────────────────────────
print("\n[3/5] Testing decision_engine.generate_decision()...")
from decision_engine import generate_decision

decision = generate_decision(signals, "RELIANCE.NS")
required_keys = ["signal", "risk", "risk_score", "confidence", "why", "risk_factors", "action"]
for k in required_keys:
    assert k in decision, f"FAIL: Missing key '{k}'"
assert 0 <= decision["risk_score"] <= 100, "FAIL: risk_score out of range"
assert 0 <= decision["confidence"] <= 100, "FAIL: confidence out of range"
assert decision["risk"] in ("Low", "Medium", "High"), "FAIL: invalid risk label"
assert len(decision["risk_factors"]) > 0, "FAIL: no risk factors generated"
print(f"  PASS — All keys valid")
print(f"  Decision: {json.dumps(decision, indent=2, default=str)}")

# ── Test 4: chart_builder ────────────────────────────────────
print("\n[4/5] Testing chart_builder.build_chart()...")
from chart_builder import build_chart

fig = build_chart(df, "RELIANCE.NS", signals)
assert fig is not None, "FAIL: Figure is None"
assert len(fig.data) >= 1, "FAIL: No traces in chart"
print(f"  PASS — Chart created with {len(fig.data)} traces")

# ── Test 5: Invalid ticker ───────────────────────────────────
print("\n[5/5] Testing invalid ticker 'INVALIDTICKER123'...")
df_bad = fetch_stock_data("INVALIDTICKER123", period="6mo")
assert df_bad.empty, "FAIL: Expected empty DataFrame for invalid ticker"
print(f"  PASS — Empty DataFrame returned for invalid ticker")

# ── Summary ──────────────────────────────────────────────────
print("\n" + "=" * 60)
print("ALL 5 TESTS PASSED")
print("=" * 60)
