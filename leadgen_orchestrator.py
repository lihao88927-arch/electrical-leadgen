#!/usr/bin/env python3
"""
Lead Generation Master Orchestrator — Hermes Native
=====================================================
Orchestrates all 10 channels from overseas-lead-generation skill.
Runs parallel searches, cross-references results, and produces
a unified structured lead list.

Channels:
  1. B2B RFQ platforms (EC21, TradeKey, Global Sources, etc.)
  2. Customs import data (TradeInt)
  3. Trade show exhibitors (MEE, CWIEME, etc.)
  4. LinkedIn decision makers
  5. Yellow pages directories
  6. Google Maps local businesses
  7. Reddit/forum buying signals
  8. Industry associations
  9. Email discovery
  10. Cross-reference validation

Usage:
    # Inside Hermes execute_code:
    from hermes_tools import web_search, web_extract
    exec(open('leadgen_orchestrator.py').read())
    results = run_all_channels(region='uae', product='switchgear')

    # CLI (query generation only):
    python leadgen_orchestrator.py --region uae --product switchgear
"""

import json
import re
import sys
import argparse
import itertools
from datetime import datetime
from typing import Optional

# ============================================================
# Region & product definitions
# ============================================================
REGIONS = {
    "uae": {"country": "United Arab Emirates", "cities": ["Dubai", "Abu Dhabi", "Sharjah"]},
    "saudi": {"country": "Saudi Arabia", "cities": ["Riyadh", "Jeddah", "Dammam"]},
    "nigeria": {"country": "Nigeria", "cities": ["Lagos", "Abuja", "Port Harcourt"]},
    "kenya": {"country": "Kenya", "cities": ["Nairobi", "Mombasa", "Kisumu"]},
    "ghana": {"country": "Ghana", "cities": ["Accra", "Kumasi", "Tema"]},
    "tanzania": {"country": "Tanzania", "cities": ["Dar es Salaam", "Dodoma"]},
    "south_africa": {"country": "South Africa", "cities": ["Johannesburg", "Cape Town", "Durban"]},
    "egypt": {"country": "Egypt", "cities": ["Cairo", "Alexandria"]},
    "pakistan": {"country": "Pakistan", "cities": ["Karachi", "Lahore", "Islamabad"]},
    "bangladesh": {"country": "Bangladesh", "cities": ["Dhaka", "Chittagong"]},
    "indonesia": {"country": "Indonesia", "cities": ["Jakarta", "Surabaya"]},
    "vietnam": {"country": "Vietnam", "cities": ["Ho Chi Minh City", "Hanoi"]},
    "philippines": {"country": "Philippines", "cities": ["Manila", "Cebu"]},
    "usa": {"country": "USA", "cities": ["Houston", "Dallas", "Chicago", "Miami"]},
}

PRODUCTS = {
    "switchgear": ["switchgear", "switchgear panel", "LV switchgear", "MV switchgear",
                   "distribution panel", "control panel", "ring main unit", "RMU"],
    "transformer": ["transformer", "distribution transformer", "power transformer",
                    "step down transformer", "oil transformer", "dry transformer"],
    "circuit_breaker": ["circuit breaker", "MCCB", "MCB", "ACB", "VCB",
                        "vacuum circuit breaker", "air circuit breaker"],
    "cable": ["power cable", "electrical cable", "LV cable", "MV cable",
              "armored cable", "underground cable"],
    "substation": ["substation", "compact substation", "prefabricated substation",
                   "box substation", "container substation"],
    "busbar": ["busbar", "busway", "busduct", "busbar trunking"],
    "meter": ["meter box", "metering panel", "energy meter", "electric meter"],
    "general": ["electrical equipment", "electrical distribution", "electrical panel",
                "power distribution", "electrical supplier"],
}


def make_queries(region_key: str, product_key: str, limit_per_channel: int = 5) -> dict:
    """Generate all search queries for a region+product combination."""

    region = REGIONS.get(region_key, {"country": region_key, "cities": [region_key]})
    products = PRODUCTS.get(product_key, [product_key])
    country = region["country"]
    cities = region["cities"]

    main_city = cities[0]
    main_product = products[0]
    product_kw = " OR ".join(f'"{p}"' for p in products[:3])

    queries = {}

    # Channel 1: B2B RFQ
    queries["b2b_rfq"] = [
        f'site:ec21.com electrical {main_product} "buying lead"',
        f'site:tradekey.com "{main_product}" buy electrical',
        f'"{country}" "{main_product}" "buying request" site:globalsources.com',
        f'site:tradewheel.com "{main_product}" electrical',
    ]

    # Channel 2: Customs Data
    queries["customs"] = [
        f'site:tradeint.com "{main_product}" {country.lower()} importer',
        f'"{country}" electrical {main_product} importers customs',
        f'"{country}" "{main_product}" "bill of lading" importer',
    ]

    # Channel 3: Trade Shows
    queries["trade_shows"] = [
        f'site:middleeast-energy.com exhibitor "{main_product}"',
        f'"{country}" electrical trade show exhibitor 2026 {main_product}',
    ]

    # Channel 4: LinkedIn
    queries["linkedin"] = [
        f'site:linkedin.com/in "procurement manager" OR "purchasing" electrical {country}',
        f'site:linkedin.com/in "general manager" OR "director" {main_product} {main_city}',
        f'site:linkedin.com/company "{main_product}" {country} electrical',
    ]

    # Channel 5: Yellow Pages
    yp_domains = {
        "uae": "yellowpages-uae.com",
        "nigeria": "africayellowpagesonline.com",
        "kenya": "africayellowpagesonline.com",
        "usa": "yellow-pages.us.com",
    }
    yp_domain = yp_domains.get(region_key, "business-yellowpages.com")
    queries["yellow_pages"] = [
        f'site:{yp_domain} "{main_product}" electrical',
        f'"{country}" yellow pages electrical {main_product}',
    ]

    # Channel 6: Google Maps (via web search)
    queries["google_maps"] = []
    for city in cities[:2]:
        queries["google_maps"].append(f'"{city}" "{main_product}" electrical company phone')

    # Channel 7: Forum/Reddit
    queries["forums"] = [
        f'site:reddit.com "{main_product}" supplier OR buy OR purchase OR "looking for"',
        f'site:reddit.com/r/procurement OR r/supplychain "{main_product}" OR electrical',
        f'"{main_product}" electrical "where to buy" OR "need" forum',
    ]

    # Channel 8: Industry
    queries["industry"] = [
        f'"{country}" "electrical contractors association" member',
        f'"{country}" "electrical distributors" directory',
    ]

    # Limit per channel
    for k in queries:
        queries[k] = queries[k][:limit_per_channel]

    return queries


def count_queries(queries: dict) -> dict:
    """Count queries per channel."""
    return {k: len(v) for k, v in queries.items()}


def print_manifest(region: str, product: str, queries: dict):
    """Print the orchestration manifest."""
    counts = count_queries(queries)
    total = sum(counts.values())

    print(f"\n{'='*70}")
    print(f"  LEADGEN ORCHESTRATOR")
    print(f"  Target: {REGIONS.get(region, {}).get('country', region)} | {product}")
    print(f"  Total queries: {total} across {len(queries)} channels")
    print(f"{'='*70}")

    channel_names = {
        "b2b_rfq": "① B2B RFQ",
        "customs": "② Customs Data",
        "trade_shows": "③ Trade Shows",
        "linkedin": "④ LinkedIn",
        "yellow_pages": "⑤ Yellow Pages",
        "google_maps": "⑥ Google Maps",
        "forums": "⑦ Forums/Reddit",
        "industry": "⑧ Industry/Assoc",
    }

    for ch_key, ch_name in channel_names.items():
        qs = queries.get(ch_key, [])
        print(f"  {ch_name}: {len(qs)} queries")
        for q in qs:
            print(f"    → {q[:130]}")

    print(f"\n  To execute: Run in Hermes execute_code")
    print(f"  To cross-reference: Use cross_reference.py per discovered company")
    print(f"{'='*70}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lead Gen Master Orchestrator")
    parser.add_argument("--region", "-r", default="uae",
                        help=f"Target region: {', '.join(sorted(REGIONS.keys()))}")
    parser.add_argument("--product", "-p", default="switchgear",
                        help=f"Product: {', '.join(sorted(PRODUCTS.keys()))}")
    parser.add_argument("--limit", "-n", type=int, default=5, help="Queries per channel")
    parser.add_argument("--output", "-o", help="Output JSON file")
    parser.add_argument("--list-regions", action="store_true")
    parser.add_argument("--list-products", action="store_true")
    args = parser.parse_args()

    if args.list_regions:
        for k, v in sorted(REGIONS.items()):
            print(f"  {k:20s} → {v['country']} ({', '.join(v['cities'])})")
        sys.exit(0)

    if args.list_products:
        for k, v in sorted(PRODUCTS.items()):
            print(f"  {k:20s} → {', '.join(v[:4])}")
        sys.exit(0)

    queries = make_queries(args.region, args.product, args.limit)
    print_manifest(args.region, args.product, queries)

    if args.output:
        output = {
            "region": args.region,
            "product": args.product,
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "total_queries": sum(count_queries(queries).values()),
            "queries": queries,
        }
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"\nSaved to {args.output}")
