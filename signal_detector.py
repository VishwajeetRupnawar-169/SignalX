"""
signal_detector.py — Step 3: Signal Detection (Rule-Based)
Detects breakout, support, trend, volatility, and RSI signals.
"""

import numpy as np
import pandas as pd


def detect_signals(df: pd.DataFrame) -> dict:
    """
    Rule-based signal detection on OHLCV data.

    Signals detected:
        • Breakout  — close crosses above 20-day rolling high
        • Support   — 20-day rolling low as a support floor
        • Trend     — SMA 20/50 crossover (Bullish / Bearish / Neutral)
        • Volatility — annualised standard deviation of daily returns
        • RSI (14)  — relative strength index

    Args:
        df: DataFrame with Date, Open, High, Low, Close columns.

    Returns:
        dict with all signal metadata.
    """
    close = df["Close"].values
    high  = df["High"].values
    low   = df["Low"].values
    n     = len(close)

    # ── Breakout Detection ───────────────────────────────────────────────
    lookback = 20
    breakout_detected = False
    breakout_level = None

    if n > lookback:
        rolling_high = pd.Series(high).rolling(lookback).max().values
        latest_close = close[-1]
        prev_high = rolling_high[-2]

        if not np.isnan(prev_high) and latest_close > prev_high:
            breakout_detected = True
            breakout_level = float(prev_high)

    # ── Support Detection ────────────────────────────────────────────────
    support_window = 20
    support_level = None

    if n > support_window:
        rolling_low = pd.Series(low).rolling(support_window).min().values
        if not np.isnan(rolling_low[-1]):
            support_level = float(rolling_low[-1])

    # ── Trend via SMA crossover ──────────────────────────────────────────
    trend = "Neutral"
    sma20_val = None
    sma50_val = None

    if n >= 50:
        sma20_val = float(pd.Series(close).rolling(20).mean().values[-1])
        sma50_val = float(pd.Series(close).rolling(50).mean().values[-1])
        if not (np.isnan(sma20_val) or np.isnan(sma50_val)):
            trend = "Bullish" if sma20_val > sma50_val else "Bearish"

    # ── Volatility (annualised %) ────────────────────────────────────────
    volatility = 0.0
    if n >= 20:
        daily_returns = pd.Series(close).pct_change().dropna()
        volatility = float(daily_returns.tail(20).std() * np.sqrt(252) * 100)

    # ── RSI (14-period) ──────────────────────────────────────────────────
    rsi = None
    if n >= 15:
        deltas = pd.Series(close).diff()
        gain = deltas.clip(lower=0).rolling(14).mean()
        loss = (-deltas.clip(upper=0)).rolling(14).mean()
        rs = gain / loss
        rsi_series = 100 - (100 / (1 + rs))
        val = rsi_series.iloc[-1]
        rsi = round(float(val), 2) if not np.isnan(val) else None

    # ── Latest price info ────────────────────────────────────────────────
    latest_date_raw = df["Date"].iloc[-1]
    latest_date = (
        str(latest_date_raw.date()) if hasattr(latest_date_raw, "date") else str(latest_date_raw)
    )

    return {
        "breakout_detected": breakout_detected,
        "breakout_level": breakout_level,
        "support_level": support_level,
        "trend": trend,
        "sma20": round(sma20_val, 2) if sma20_val else None,
        "sma50": round(sma50_val, 2) if sma50_val else None,
        "volatility_pct": round(volatility, 2),
        "rsi": rsi,
        "latest_close": float(close[-1]),
        "latest_date": latest_date,
    }
