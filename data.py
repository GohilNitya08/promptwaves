import yfinance as yf


def load_feed(ticker="RELIANCE.NS"):
    t = yf.Ticker(ticker)
    hist = t.history(period="1mo")
    last, first = float(hist["Close"].iloc[-1]), float(hist["Close"].iloc[0])
    feed = [{
        "id": "D1",
        "origin": "market_data",
        "source": "yfinance price history",
        "url": f"https://finance.yahoo.com/quote/{ticker}",
        "text": f"{ticker} closed at {last:.2f} INR, {(last / first - 1) * 100:.1f}% over the last month.",
    }]
    for i, n in enumerate(t.news[:5], start=2):
        c = n.get("content", {})
        feed.append({
            "id": f"D{i}",
            "origin": "news",
            "source": c.get("title", ""),
            "url": (c.get("canonicalUrl") or {}).get("url", ""),
            "text": c.get("summary") or c.get("title", ""),
        })
    return feed
