"""
chart_builder.py — Plotly chart construction
Builds candlestick charts with SMA overlays and signal annotations.
"""

import pandas as pd
import plotly.graph_objects as go


def build_chart(
    df: pd.DataFrame,
    ticker: str,
    signals: dict | None = None,
) -> go.Figure:
    """
    Build a candlestick chart with SMA overlays and signal level lines.

    Args:
        df:      DataFrame with Date, Open, High, Low, Close columns.
        ticker:  Stock ticker string for chart title.
        signals: Optional dict from signal_detector — adds breakout/support lines.

    Returns:
        plotly Figure object.
    """
    fig = go.Figure()

    # ── Candlestick ──────────────────────────────────────────────────────
    fig.add_trace(go.Candlestick(
        x=df["Date"],
        open=df["Open"],
        high=df["High"],
        low=df["Low"],
        close=df["Close"],
        name="OHLC",
    ))

    # ── SMA 20 overlay ───────────────────────────────────────────────────
    if len(df) >= 20:
        sma20 = df["Close"].rolling(20).mean()
        fig.add_trace(go.Scatter(
            x=df["Date"], y=sma20, mode="lines",
            name="SMA 20",
            line=dict(color="#FFA500", width=1.5),
        ))

    # ── SMA 50 overlay ───────────────────────────────────────────────────
    if len(df) >= 50:
        sma50 = df["Close"].rolling(50).mean()
        fig.add_trace(go.Scatter(
            x=df["Date"], y=sma50, mode="lines",
            name="SMA 50",
            line=dict(color="#00BFFF", width=1.5),
        ))

    # ── Signal level lines ───────────────────────────────────────────────
    if signals:
        if signals.get("breakout_level"):
            fig.add_hline(
                y=signals["breakout_level"],
                line_dash="dash",
                line_color="#00FF7F",
                annotation_text="Breakout Level",
                annotation_position="top left",
            )
        if signals.get("support_level"):
            fig.add_hline(
                y=signals["support_level"],
                line_dash="dash",
                line_color="#FF4500",
                annotation_text="Support Level",
                annotation_position="bottom left",
            )

    # ── Layout ───────────────────────────────────────────────────────────
    fig.update_layout(
        title=f"{ticker}  —  6-Month Price Action",
        xaxis_title="Date",
        yaxis_title="Price",
        template="plotly_dark",
        height=500,
        xaxis_rangeslider_visible=False,
    )

    return fig
