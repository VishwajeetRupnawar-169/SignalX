"""
chart_builder.py — Premium Plotly Chart Construction
Builds candlestick + volume + RSI charts with SMA/Bollinger Bands overlays, 
signal annotations, and branded premium theming.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def build_chart(
    df: pd.DataFrame,
    ticker: str,
    signals: dict | None = None,
) -> go.Figure:
    """
    Build a premium 3-panel professional dashboard chart: 
    1. Candlestick + SMA + Bollinger Bands
    2. Volume Bars
    3. RSI (14)
    """
    # Calculate RSI
    close = df["Close"]
    deltas = close.diff()
    gain = deltas.clip(lower=0).rolling(14).mean()
    loss = (-deltas.clip(upper=0)).rolling(14).mean()
    rs = gain / loss
    rsi_series = 100 - (100 / (1 + rs))
    
    # Calculate Bollinger Bands
    sma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    upper_bb = sma20 + (std20 * 2)
    lower_bb = sma20 - (std20 * 2)
    sma50 = close.rolling(50).mean()

    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.04,
        row_heights=[0.6, 0.2, 0.2],
        subplot_titles=None,
    )

    # ── Candlestick ──────────────────────────────────────────────────────
    fig.add_trace(go.Candlestick(
        x=df["Date"],
        open=df["Open"],
        high=df["High"],
        low=df["Low"],
        close=df["Close"],
        name="OHLC",
        increasing_line_color="#00e676",
        decreasing_line_color="#ff3d00",
        increasing_fillcolor="rgba(0, 230, 118, 0.3)",
        decreasing_fillcolor="rgba(255, 61, 0, 0.3)",
    ), row=1, col=1)

    # ── Bollinger Bands Overlay ─────────────────────────────────────────
    if len(df) >= 20:
        fig.add_trace(go.Scatter(
            x=df["Date"], y=upper_bb, mode="lines",
            name="Upper BB", line=dict(color="rgba(167, 139, 250, 0.4)", width=1, dash="dot"),
            showlegend=False
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=df["Date"], y=lower_bb, mode="lines",
            name="Lower BB", fill="tonexty", fillcolor="rgba(167, 139, 250, 0.05)",
            line=dict(color="rgba(167, 139, 250, 0.4)", width=1, dash="dot"),
            showlegend=False
        ), row=1, col=1)

    # ── SMA overlays ───────────────────────────────────────────────────
    if len(df) >= 20:
        fig.add_trace(go.Scatter(
            x=df["Date"], y=sma20, mode="lines",
            name="SMA 20",
            line=dict(color="#4facfe", width=1.5),
        ), row=1, col=1)

    if len(df) >= 50:
        fig.add_trace(go.Scatter(
            x=df["Date"], y=sma50, mode="lines",
            name="SMA 50",
            line=dict(color="#00f2fe", width=1.5),
        ), row=1, col=1)

    # ── Volume bars ──────────────────────────────────────────────────────
    if "Volume" in df.columns:
        colors = ["rgba(0,230,118,0.6)" if c >= o else "rgba(255,61,0,0.6)" 
                  for c, o in zip(df["Close"], df["Open"])]
        fig.add_trace(go.Bar(
            x=df["Date"],
            y=df["Volume"],
            name="Volume",
            marker_color=colors,
            showlegend=False,
        ), row=2, col=1)

    # ── RSI (14) Subplot ──────────────────────────────────────────────────
    fig.add_trace(go.Scatter(
        x=df["Date"], y=rsi_series, mode="lines",
        name="RSI 14", line=dict(color="#a78bfa", width=1.5)
    ), row=3, col=1)
    
    # RSI Overbought/Oversold lines
    fig.add_hline(y=70, line_dash="dash", line_color="rgba(255,61,0,0.5)", line_width=1, row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="rgba(0,230,118,0.5)", line_width=1, row=3, col=1)

    # ── Premium Layout ───────────────────────────────────────────────────
    fig.update_layout(
        title=None,
        template="plotly_dark",
        height=650,
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis_rangeslider_visible=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Outfit, sans-serif", color="#8b9bb4"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color="#8b9bb4"),
        ),
        xaxis=dict(gridcolor="rgba(255,255,255,0.03)", showgrid=True),
        yaxis=dict(gridcolor="rgba(255,255,255,0.03)", showgrid=True, title="Price"),
        xaxis2=dict(gridcolor="rgba(255,255,255,0.03)"),
        yaxis2=dict(gridcolor="rgba(255,255,255,0.03)", title="Vol", showticklabels=False),
        xaxis3=dict(gridcolor="rgba(255,255,255,0.03)"),
        yaxis3=dict(gridcolor="rgba(255,255,255,0.03)", title="RSI", range=[0, 100], tickvals=[30, 50, 70]),
    )

    return fig
