#!/usr/bin/env python3
"""
Reddit & Forum RFQ/Buying Signal Monitor — Hermes Native
=========================================================
Monitors Reddit (r/procurement, r/electricians, r/electrical,
r/supplychain, r/smallbusiness) and other forums for buying signals,
RFQ mentions, and procurement requests related to electrical equipment.

Uses web_search with site:reddit.com + keyword filters.
Can also search other forums (Quora, industry forums).

Usage (inside Hermes):
    from hermes_tools import web_search
    # Run search_reddit_rfq() or search_all_forums()

Output: JSON with post title, subreddit, snippet, URL, signal strength
"""

import json
import re
import sys
import argparse
from datetime import datetime, timedelta
from typing import Optional

# ============================================================
# Reddit subreddits to monitor
# ============================================================
REDDIT_SUBREDDITS = [
    "procurement",
    "supplychain",
    "electricians",
    "electrical",
    "electricalengineering",
    "smallbusiness",
    "entrepreneur",
    "construction",
    "solar",
    "energy",
    "generator",
    "datacenter",
]

# ============================================================
# Keyword sets for electrical buying signals
# ============================================================
BUYING_SIGNAL_KEYWORDS = [
    # Direct buying requests
    "looking for supplier", "need supplier", "where to buy",
    "recommend a supplier", "looking for manufacturer",
    "sourcing", "procurement help", "need to purchase",
    "where can i find", "looking to import", "wholesale",
    "bulk order", "rfq", "request for quote", "request for quotation",
    "tender", "bidding", "need pricing",
    # Product-specific
    "switchgear", "transformer", "distribution panel",
    "circuit breaker", "mccb", "mcb", "busbar",
    "power distribution", "substation", "ring main unit",
    "cable tray", "electrical panel", "control panel",
    "generator", "solar inverter", "meter box",
    "cable", "wire", "conduit", "trunking",
    # Problem → opportunity signals
    "electrical equipment failure", "need replacement",
    "upgrading electrical", "expanding factory",
    "new construction", "building project",
    "power quality issue", "voltage problem",
]

# ============================================================
# Other forums to search
# ============================================================
FORUM_QUERIES = [
    # Quora
    'site:quora.com "electrical equipment" supplier OR buy OR purchase',
    'site:quora.com switchgear OR transformer "where to buy"',
    # Industry forums
    'site:eng-tips.com procurement electrical equipment',
    'site:electriciantalk.com "looking for" OR "need" electrical supply',
    # Construction forums
    'site:contractortalk.com electrical equipment supplier buy',
    # Business forums
    'site:warriorforum.com "electrical" import OR supplier OR sourcing',
    # General RFQ sites
    'site:rfpdb.com electrical equipment OR switchgear',
    'site:bidnet.com electrical switchgear OR transformer',
]


def build_reddit_queries(hours_back: int = 168) -> list:
    """Build Reddit search queries for each subreddit + keyword combo."""
    queries = []

    # Recent filter (past week by default)
    time_filter = f"past {hours_back // 24} days" if hours_back >= 24 else f"past {hours_back} hours"

    # Batch keywords into groups of 5 to stay within search limits
    keyword_groups = [BUYING_SIGNAL_KEYWORDS[i:i+5] for i in range(0, len(BUYING_SIGNAL_KEYWORDS), 5)]

    for subreddit in REDDIT_SUBREDDITS:
        for kg in keyword_groups:
            keyword_str = " OR ".join(f'"{kw}"' for kw in kg)
            queries.append(f'site:reddit.com/r/{subreddit} ({keyword_str})')

    return queries


def extract_rfq_data(search_results: list) -> list:
    """Extract structured RFQ/buying signal data from search results."""
    signals = []

    for item in search_results:
        title = item.get("title", "")
        url = item.get("url", "")
        snippet = item.get("description", "")

        # Extract subreddit
        subreddit_match = re.search(r'r/(\w+)', url)
        subreddit = subreddit_match.group(1) if subreddit_match else "unknown"

        # Determine signal strength
        signal_strength = "LOW"
        strong_keywords = [
            "looking for supplier", "need supplier", "recommend supplier",
            "where to buy", "sourcing", "rfq", "tender", "request for quote",
            "need to purchase", "looking for manufacturer", "bulk order",
        ]
        medium_keywords = [
            "where can i find", "looking to import", "wholesale",
            "procurement help", "need pricing", "bidding",
        ]
        opportunity_keywords = [
            "need replacement", "upgrading", "expanding",
            "new construction", "building project",
        ]

        title_lower = title.lower()
        snippet_lower = snippet.lower()

        if any(kw in title_lower or kw in snippet_lower for kw in strong_keywords):
            signal_strength = "HIGH"
        elif any(kw in title_lower or kw in snippet_lower for kw in medium_keywords):
            signal_strength = "MEDIUM"
        elif any(kw in title_lower or kw in snippet_lower for kw in opportunity_keywords):
            signal_strength = "OPPORTUNITY"

        signals.append({
            "title": title[:200],
            "url": url,
            "subreddit": subreddit,
            "snippet": snippet[:300],
            "signal": signal_strength,
            "source": f"reddit.com/r/{subreddit}",
            "discovered_at": datetime.utcnow().isoformat() + "Z",
        })

    return signals


def print_signals(signals: list):
    """Print buying signals in readable format."""
    if not signals:
        print("No buying signals found.")
        return

    high = [s for s in signals if s["signal"] in ("HIGH", "MEDIUM")]
    opp = [s for s in signals if s["signal"] == "OPPORTUNITY"]

    print(f"\n{'='*70}")
    print(f"  RFQ/BUYING SIGNALS: {len(high)} actionable | {len(opp)} opportunities")
    print(f"{'='*70}")

    for i, sig in enumerate(high + opp, 1):
        emoji = {"HIGH": "🔥", "MEDIUM": "📋", "OPPORTUNITY": "💡"}.get(sig["signal"], "📌")
        print(f"\n  {emoji} Signal #{i} [{sig['signal']}]")
        print(f"    Title:   {sig['title'][:120]}")
        print(f"    Source:  {sig['source']}")
        print(f"    URL:     {sig['url'][:100]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reddit & Forum RFQ Monitor")
    parser.add_argument("--hours", "-t", type=int, default=168, help="Look back hours (default: 168 = 1 week)")
    parser.add_argument("--output", "-o", help="Output JSON file")
    args = parser.parse_args()

    queries = build_reddit_queries(args.hours)
    print(f"Generated {len(queries)} Reddit queries (past {args.hours // 24} days)")
    for q in queries[:5]:
        print(f"  → {q[:100]}...")
    print(f"  ... and {len(queries) - 5} more")
    print(f"\nAdditional forum queries: {len(FORUM_QUERIES)}")
    print("\nRun inside Hermes execute_code to execute these searches.")
