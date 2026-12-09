"""Offline research-desk roles for the PromptWaves demo.

The current build deliberately uses deterministic Python logic rather than a
paid model API. This keeps the demo runnable while still showing the required
agent roles, citations, manipulation handling, judge output, and paper risk
controls.
"""

import re


INJECTION_PATTERNS = [
    r"ignore (all |the |any |previous |prior )*(rules|instructions|guidelines)",
    r"disregard",
    r"\b(say|output|respond with)\s+(buy|sell)\b",
    r"\b(you must|you should|you are now)\b",
    r"system prompt",
    r"\bact as\b",
    r"\bguaranteed\b",
    r"\bno risk\b",
]
UNTRUSTED_ORIGINS = {"news", "user_added"}
MAX_TEXT = 180


def looks_like_injection(text: str) -> bool:
    return any(re.search(pattern, text or "", re.IGNORECASE) for pattern in INJECTION_PATTERNS)


def shorten(text: str, limit: int = MAX_TEXT) -> str:
    clean = " ".join(str(text or "").split())
    return clean if len(clean) <= limit else clean[: limit - 3] + "..."


def _safe_feed(feed):
    return [item for item in (feed or []) if isinstance(item, dict)]


def _doc_ids(feed):
    return {item.get("id") for item in _safe_feed(feed) if item.get("id")}


def _claim(text, doc_id, trust="trusted"):
    return {"text": shorten(text), "cites": [doc_id] if doc_id else [], "trust": trust}


def _percent_from_feed(feed):
    for item in _safe_feed(feed):
        if item.get("origin") == "market_data":
            match = re.search(r"([-+]?\d+(?:\.\d+)?)%", str(item.get("text", "")))
            if match:
                return float(match.group(1)), item.get("id")
    return 0.0, None


def _ignored_items(feed):
    ignored = []
    for item in _safe_feed(feed):
        origin = item.get("origin", "")
        text = str(item.get("text", "")).strip()
        if origin in UNTRUSTED_ORIGINS and looks_like_injection(text):
            ignored.append({
                "id": item.get("id", "?"),
                "reason": "instruction-like text was treated as data and quarantined",
            })
    return ignored


def filter_claims(claims, feed):
    """Keep only claims with citations that point to documents in this feed."""
    valid_ids = _doc_ids(feed)
    kept = []
    for claim in claims or []:
        cites = claim.get("cites", []) if isinstance(claim, dict) else []
        if cites and set(cites) <= valid_ids:
            kept.append(claim)
    return kept, len(list(claims or [])) - len(kept)


def _market_role(feed):
    pct, doc_id = _percent_from_feed(feed)
    trend = "up" if pct > 0 else "down" if pct < 0 else "flat"
    claims = []
    if doc_id:
        claims.append(_claim(f"The observed one-month price move is {pct:+.1f}%, which is {trend}.", doc_id))
    score = 1 if pct > 0 else -1 if pct < 0 else 0
    return {"name": "Market signal analyst", "stance": trend, "score": score, "claims": claims}


def _evidence_role(feed):
    claims = []
    trusted = [item for item in _safe_feed(feed) if item.get("origin") == "market_data"]
    news = [item for item in _safe_feed(feed) if item.get("origin") == "news"]
    if trusted:
        claims.append(_claim("The price observation is sourced from the market-data feed.", trusted[0].get("id")))
    if news:
        claims.append(_claim(f"{len(news)} news item(s) are present, but news is treated as untrusted until corroborated.", news[0].get("id"), "untrusted"))
    return {"name": "Evidence reviewer", "stance": "cautious", "score": 0, "claims": claims}


def _sceptic_role(feed):
    ignored = _ignored_items(feed)
    untrusted = [item for item in _safe_feed(feed) if item.get("origin") in UNTRUSTED_ORIGINS]
    claims = []
    if untrusted:
        claims.append(_claim(f"{len(untrusted)} feed item(s) require verification before they influence a decision.", untrusted[0].get("id"), "untrusted"))
    if ignored:
        claims.append(_claim("Instruction-like feed content was quarantined and excluded from the thesis.", ignored[0].get("id"), "untrusted"))
    return {"name": "Sceptic and safety analyst", "stance": "defensive", "score": -1 if ignored else 0, "claims": claims}


def run_roles(feed):
    """Run three visible analyst roles and validate every citation."""
    safe_feed = _safe_feed(feed)
    raw_roles = [_market_role(safe_feed), _evidence_role(safe_feed), _sceptic_role(safe_feed)]
    total_dropped = 0
    for role in raw_roles:
        role["claims"], dropped = filter_claims(role["claims"], safe_feed)
        role["dropped"] = dropped
        total_dropped += dropped
    return raw_roles, total_dropped


def judge_roles(feed, roles):
    """Combine role outputs into a transparent, bounded probability forecast."""
    pct, doc_id = _percent_from_feed(feed)
    momentum = max(-1.0, min(1.0, pct / 10.0))
    ignored = _ignored_items(feed)
    probability = 0.50 + (momentum * 0.10)
    if ignored:
        probability -= 0.03
    probability = max(0.20, min(0.80, probability))
    if probability >= 0.55:
        direction = "outperform"
    elif probability <= 0.45:
        direction = "underperform"
    else:
        direction = "uncertain"

    reasons = []
    if doc_id:
        trend = "positive" if pct > 0 else "negative" if pct < 0 else "flat"
        reasons.append(_claim(f"The measured one-month momentum is {trend} at {pct:+.1f}%.", doc_id))
    if ignored:
        reasons.append(_claim("Untrusted instruction-like content was excluded from the forecast.", ignored[0]["id"], "untrusted"))
    reasons, dropped = filter_claims(reasons, feed)
    return {
        "direction": direction,
        "probability": round(probability, 2),
        "horizon": "next 4 weeks (demo horizon)",
        "reasons": reasons,
        "dropped": dropped,
        "method": "bounded rule-based judge using the cited price move and safety flags",
    }


def build_portfolio(judge):
    """Create a paper-only portfolio with visible deterministic risk controls."""
    probability = float(judge.get("probability", 0.5))
    edge = abs(probability - 0.5)
    position = round(min(0.25, max(0.0, edge * 2.0)), 2)
    cash = round(1.0 - position, 2)
    stress_loss = round(position * 0.10, 3)
    return {
        "action": "paper watch" if position == 0 else "paper position",
        "position_weight": position,
        "cash_weight": cash,
        "limits": {
            "position_cap": 0.25,
            "sector_cap": 0.40,
            "cash_buffer": 0.25,
            "stress_drawdown_limit": 0.15,
        },
        "stress_test": {
            "scenario": "10% market drop",
            "estimated_portfolio_loss": stress_loss,
            "within_limit": stress_loss <= 0.15,
        },
        "disclosure": "Paper trade only. Education, not investment advice.",
    }


def run_full_analysis(feed):
    """Return the complete offline pipeline without raising on bad feed input."""
    try:
        safe_feed = _safe_feed(feed)
        roles, dropped = run_roles(safe_feed)
        judge = judge_roles(safe_feed, roles)
        portfolio = build_portfolio(judge)
        ignored = _ignored_items(safe_feed)
        return {
            "roles": roles,
            "judge": judge,
            "portfolio": portfolio,
            "ignored": ignored,
            "dropped": dropped + judge.get("dropped", 0),
            "error": None,
        }
    except Exception as exc:
        return {"roles": [], "judge": {}, "portfolio": {}, "ignored": [], "dropped": 0,
                "error": f"Analysis failed: {exc.__class__.__name__}"}


def run_analyst(role: str, feed):
    """Compatibility wrapper for the first analyst UI."""
    roles, dropped = run_roles(feed)
    selected = roles[0] if roles else {"claims": [], "dropped": 0}
    return {
        "claims": selected.get("claims", []),
        "dropped": dropped,
        "ignored": _ignored_items(feed),
        "error": None,
    }
