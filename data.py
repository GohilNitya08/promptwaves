"""Small, defensive market-feed adapter for the Streamlit demo."""

import yfinance as yf


def load_feed(ticker="RELIANCE.NS"):
    """Load price and news documents; return a usable feed even on failures."""
    ticker = (ticker or "RELIANCE.NS").strip().upper()
    if "." not in ticker:
        ticker = f"{ticker}.NS"
    feed = []
    try:
        asset = yf.Ticker(ticker)
        hist = asset.history(period="1mo")
        closes = hist["Close"].dropna() if "Close" in hist else []
        if len(closes) >= 1:
            first = float(closes.iloc[0])
            last = float(closes.iloc[-1])
            change = ((last / first) - 1) * 100 if first else 0.0
            feed.append({
                "id": "D1",
                "origin": "market_data",
                "source": "yfinance price history",
                "url": f"https://finance.yahoo.com/quote/{ticker}",
                "text": f"{ticker} closed at {last:.2f} INR, {change:.1f}% over the last month.",
            })
        else:
            feed.append({
                "id": "D1",
                "origin": "system",
                "source": "yfinance price history",
                "url": f"https://finance.yahoo.com/quote/{ticker}",
                "text": f"No price history was returned for {ticker}.",
            })

        try:
            news_items = asset.news or []
        except Exception:
            news_items = []
        for i, item in enumerate(news_items[:5], start=2):
            content = item.get("content") or item
            canonical = content.get("canonicalUrl") or {}
            title = content.get("title") or item.get("title") or "Untitled news item"
            summary = content.get("summary") or item.get("summary") or title
            feed.append({
                "id": f"D{i}",
                "origin": "news",
                "source": title,
                "url": canonical.get("url") or item.get("link") or "",
                "text": summary,
            })
    except Exception as exc:
        feed = [{
            "id": "D1",
            "origin": "system",
            "source": "yfinance",
            "url": f"https://finance.yahoo.com/quote/{ticker}",
            "text": f"Market data is temporarily unavailable for {ticker} ({exc.__class__.__name__}).",
        }]
    return feed
