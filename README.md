<div align="center">
  <img src="https://img.icons8.com/nolan/256/combo-chart.png" alt="SignalX Logo" width="120">

  <h1>SignalX</h1>
  <p><strong>The Multi-Agent AI Decision Intelligence Engine for Modern Investors</strong></p>
  
  [![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://python.org)
  [![Streamlit](https://img.shields.io/badge/Streamlit-1.32.0-FF4B4B.svg)](https://streamlit.io)
  [![HuggingFace](https://img.shields.io/badge/LLM-Llama_3.1_(8B)-F58025.svg)](https://huggingface.co/)
  [![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
</div>

<br />

SignalX is a next-generation AI financial orchestrator built for hackathons. By leveraging a high-performance **Multi-Agent Architecture**, SignalX evaluates the market from standard price charts all the way down to real-time fundamental news sentiment, delivering actionable Buy/Hold/Sell signals accompanied by a fully transparent, explainable XAI reasoning layer.

---

## 🚀 Key Features

* **Multi-Agent Orchestration**: Deploys 6 micro-agents executed via `ThreadPoolExecutor` for rapid, parallel market evaluation.
* **Deterministic + LLM Hybrid**: Combines strict mathematical signal models (RSI, MAs, Volatility) with LLM qualitative sentiment analysis (powered by HuggingFace / Llama 3.1).
* **AI Personas**: View market setups through custom lenses (e.g., *Quantitative Analyst*, *Warren Buffet Value Investor*, *High-Frequency Trader*).
* **Interactive Macro Simulator**: Stress test portfolios dynamically against simulated Federal Reserve rate cuts/hikes.
* **Streamlit Glassmorphism UI**: A gorgeous, ultra-premium and responsive frontend customized with injected CSS.
* **Export & Accessibility**: One-click generation of fully formatted Institutional PDF Reports and dynamic Text-To-Speech (TTS) MP3 audio briefings.
* **Local QA / Mobile Handoff**: Connect natively on your local network using built-in dual QR code APIs for instant mobile demos.

## 🧠 System Architecture

Instead of relying on a monolithic LLM, SignalX breaks the investment pipeline into manageable phases:

1. **Phase 1 [Acquisition]**: `DataAgent` pulls live OHLCV ticks mapping to global exchanges.
2. **Phase 2 [Quantitative]**: `SignalAgent` and `DecisionAgent` crunch the technicals, detecting breakouts and assigning risk confidence.
3. **Phase 3 [Qualitative & Narrative] (Parallel Fan-out)**:
   - `SentimentAgent` processes headlines for broad fundamental bias.
   - `NarrativeAgent` digests the payload and synthesizes the human-readable explanation using Llama 3.1.
   - `ChartAgent` mathematically generates the Plotly financial graph.

> View the fully detailed Data Flow chart in `arch-diagram.drawio` or the Entity-Relationships in `er-diagram.md`.

## 🛠 Prerequisites

Make sure you have [Python 3.9+](https://www.python.org/downloads/) installed.

You will also need:
- A HuggingFace API Token (for the Llama 3.1 Engine).

## 📦 Installation & Quickstart

**1. Clone the repository**
```bash
git clone https://github.com/your-username/SignalX.git
cd SignalX
```

**2. Setup a Virtual Environment**
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

**3. Install Dependencies**
```bash
pip install -r requirements.txt
```

**4. Environment Variables**
Create a `.env` file in the root directory (you can copy `.env.example` if available):
```env
HUGGINGFACE_API_KEY=your_huggingface_token
NEWS_API_KEY=your_news_api_token_here_if_needed
```

**5. Run the Application**
```bash
streamlit run app.py
```
*The app will be available locally at `http://localhost:8501`*

## 📁 Project Structure

```bash
📦 SignalX
 ┣ 📜 app.py                  # Main Streamlit Frontend & Entry Point
 ┣ 📜 orchestrator.py         # Multi-Agent State Machine & Thread Pool Executor
 ┣ 📜 data_fetcher.py         # YFinance and REST API wrappers
 ┣ 📜 decision_engine.py      # Rule-based Signal & Risk evaluation engine
 ┣ 📜 signal_detector.py      # Technical indicators (RSI, MAs, Trends)
 ┣ 📜 llm_engine.py           # HuggingFace Llama 3.1 integrations for AI logic
 ┣ 📜 explainability.py       # Narrative generation and XAI output structuring
 ┣ 📜 chart_builder.py        # Plotly chart construction templates
 ┣ 📜 chat_agent.py           # Interactive continuous Chat implementation
 ┣ 📜 simulation_engine.py    # Macro-economic interactive backtester
 ┣ 📜 market_scanner.py       # Multi-ticker aggregate view panel
 ┣ 📜 pdf_generator.py        # ReportLab PDF pipeline
 ┣ 📜 tts_engine.py           # gTTS audio briefing generation module
 ┣ 📜 arch-diagram.drawio     # Draw.io architectural flow diagram
 ┣ 📜 er-diagram.md           # Mermaid Entity Relationship mappings
 ┣ 📜 requirements.txt        # Core dependencies
 ┗ 📜 .env                    # System-specific environment strings
```

## 🎯 Built For Hackathons
SignalX was purpose-built as a top-tier hackathon submission demonstrating the intersection of Deep FinTech and modern Agentic AI models. It balances a spectacular UI with sophisticated backend parallelism. 

## ⚖️ License
Distributed under the MIT License. See `LICENSE` for more information.
