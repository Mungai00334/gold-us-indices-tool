# Gold / US30 / US100 / Nasdaq Analysis Tool

Python tool that:

- Fetches OHLCV market data for Gold, US30, US100, Nasdaq
- Computes technical indicators (EMA, RSI, MACD, ATR, Bollinger, S/R)
- Pulls macro / fundamental data (FRED, yields, CPI)
- Produces entry, exit, stop-loss, take-profit and trailing-stop guidance
- Summarises everything with the DeepSeek API
- Shows a Streamlit dashboard

## Setup

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt

## Environment

Create `.env`:

    DEEPSEEK_API_KEY=your_key
    FRED_API_KEY=your_key

## Usage

    python run_step1.py          # fetch + print latest prices
    streamlit run dashboard.py   # dashboard

## DISCLAIMER

Educational and research use only. Not financial advice. Signals are
algorithmic estimates and may be wrong. You are solely responsible for
any trading decisions and losses.

## Roadmap

- [x] Project scaffold
- [x] Data ingestion
- [ ] Technical indicators
- [ ] Fundamental data
- [ ] Signal engine (entry / exit / SL / TP / trailing)
- [ ] DeepSeek briefing
- [ ] Streamlit dashboard
