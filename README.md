# PromptWaves Signal Desk

An offline demo research desk for Indian stocks. It turns a live or cached feed into cited analyst views, a transparent forecast, and a paper portfolio.

## Current features

- NSE ticker feed through `yfinance` with document IDs and source URLs
- Three deterministic analyst roles: market signal, evidence reviewer, and sceptic
- Judge output with direction, probability, reasons, and citations
- Citation validation: claims with missing or empty document IDs are dropped
- Untrusted news and manual feed items are labelled and injection-like instructions are quarantined
- Rule-based paper portfolio with position, sector, cash, and stress-test limits
- Add a feed item and rerun the analysis to see the updated result

## Data sources

- yfinance / Yahoo Finance for NSE price history and available news (`.NS` tickers)

## AI disclosure

- AI model: none in the current build; analyst and judge roles are deterministic offline demo logic.
- AI coding assistant used: Claude (Anthropic) and Codex.

## Run locally

```powershell
pip install -r requirements.txt
streamlit run app.py
```

This is for education and paper trading only. It is not investment advice and does not place trades.
