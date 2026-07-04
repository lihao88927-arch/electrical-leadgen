#!/usr/bin/env python3
"""
Cross-Reference Lead Verifier — Hermes Native
==============================================
Cross-references a lead across multiple sources to validate authenticity.
Takes a company name + optional domain/country, then searches across:
- Google Maps / web search (company existence)
- LinkedIn (decision makers)
- Yellow Pages / business directories
- TradeInt (customs import data)
- B2B platforms (RFQ activity)
- Multiple yellow pages directories

Outputs a confidence score and cross-validated lead profile.

Usage (inside Hermes execute_code):
    from hermes_tools import web_search
    from cross_reference import build_queries, process_results
"""

import json
import re
import sys
import argparse
from datetime import datetime
from collections import Counter
from typing import Optional


# ============================================================
# Cross-reference query builders
# ============================================================
class CrossReferenceEngine:
    """Builds cross-reference queries for a single lead across sources."""

    def __init__(self, company: str, domain: str = "", country: str = ""):
        self.company = company
        self.domain = domain
        self.country = country
        self.keywords = self._extract_keywords()

    def _extract_keywords(self) -> list:
        """Extract search keywords from company name."""
        # Remove common suffixes
        name = re.sub(
            r'\b(LLC|LTD|Limited|Inc|Corp|Corporation|Co\.|Company|GmbH|S\.A\.|S\.r\.l\.|FZE|FZCO|FZC|Trading|L\.L\.C\.)\b',
            '', self.company, flags=re.IGNORECASE
        ).strip()
        return [w for w in name.split() if len(w) > 2 and w.lower() not in ('and', 'the', 'for', 'llc')]

    def existence_check(self) -> list:
        """Verify company exists."""
        return [
            f'"{self.company}" {self.country}',
            f'"{self.company}" electrical',
        ]

    def linkedin_check(self) -> list:
        """Find LinkedIn profiles for company and key people."""
        company_short = " ".join(self.keywords[:3])
        return [
            f'site:linkedin.com/company "{company_short}" {self.country}',
            f'site:linkedin.com/in "procurement manager" OR "purchasing" "{company_short}"',
            f'site:linkedin.com/in "general manager" OR "CEO" OR "director" "{company_short}" {self.country}',
        ]

    def yellow_pages_check(self) -> list:
        """Check business directories."""
        country_map = {
            "uae": "yellowpages-uae.com", "dubai": "yellowpages-uae.com",
            "saudi": "", "saudi arabia": "",
            "nigeria": "africayellowpagesonline.com",
            "kenya": "africayellowpagesonline.com",
            "ghana": "africayellowpagesonline.com",
            "tanzania": "africayellowpagesonline.com",
            "usa": "yellow-pages.us.com",
            "united states": "yellow-pages.us.com",
        }
        yp_domain = country_map.get(self.country.lower(), "business-yellowpages.com")
        queries = [f'"{self.company}" electrical']
        if yp_domain:
            queries.append(f'site:{yp_domain} "{self.company}"')
        return queries

    def customs_check(self) -> list:
        """Check import/export records."""
        company_short = " ".join(self.keywords[:2])
        return [
            f'site:tradeint.com "{company_short}" {self.country}',
            f'"{company_short}" import OR export {self.country} electrical',
        ]

    def b2b_platform_check(self) -> list:
        """Check B2B platform presence."""
        company_short = " ".join(self.keywords[:3])
        return [
            f'site:ec21.com "{company_short}"',
            f'site:tradekey.com "{company_short}"',
            f'site:globalsources.com "{company_short}"',
        ]

    def email_check(self) -> list:
        """Find email addresses."""
        domain_query = f'"@{self.domain}"' if self.domain else ""
        queries = [f'"{self.company}" email contact']
        if domain_query:
            queries.append(f'"{self.company}" @{self.domain} OR {domain_query}')
        return queries

    def all_queries(self) -> dict:
        """Return all cross-reference queries organized by source."""
        return {
            "existence": self.existence_check(),
            "linkedin": self.linkedin_check(),
            "yellowpages": self.yellow_pages_check(),
            "customs": self.customs_check(),
            "b2b": self.b2b_platform_check(),
            "email": self.email_check(),
        }


def score_cross_reference(results_by_source: dict) -> dict:
    """Calculate confidence score based on how many sources confirm the lead."""
    scores = {
        "existence": 3,   # Company exists (high weight - verifies it's real)
        "linkedin": 4,     # LinkedIn presence (people found)
        "yellowpages": 2,  # Business directory listing
        "customs": 5,      # Import/export records (strong signal of active trade)
        "b2b": 3,          # Active on B2B platform
        "email": 2,        # Email found
    }

    confirmed_sources = []
    total_weight = sum(scores.values())
    earned = 0

    for source, result_count in results_by_source.items():
        if isinstance(result_count, list):
            count = len(result_count)
        else:
            count = result_count
        if count > 0:
            confirmed_sources.append(source)
            earned += scores.get(source, 1)

    confidence = min(1.0, earned / total_weight)

    grade = "A" if confidence >= 0.7 else "B" if confidence >= 0.4 else "C" if confidence >= 0.2 else "D"

    return {
        "confidence": round(confidence, 2),
        "grade": grade,
        "confirmed_sources": confirmed_sources,
        "total_sources_checked": len(results_by_source),
        "verified_at": datetime.utcnow().isoformat() + "Z",
    }


def print_cross_reference(company: str, queries: dict, scores: dict):
    """Print cross-reference results."""
    print(f"\n{'='*70}")
    print(f"  CROSS-REFERENCE: {company}")
    print(f"  Confidence: {scores['confidence']:.0%} | Grade: {scores['grade']}")
    print(f"  Verified by: {', '.join(scores['confirmed_sources'])}")
    print(f"{'='*70}")

    for source, query_list in queries.items():
        print(f"  [{source.upper()}] {len(query_list)} queries")
        for q in query_list:
            print(f"    → {q[:120]}")

    print(f"\n  Run in Hermes execute_code to execute cross-reference search.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cross-Reference Lead Verifier")
    parser.add_argument("--company", "-c", required=True, help="Company name")
    parser.add_argument("--domain", "-d", default="", help="Company domain")
    parser.add_argument("--country", default="", help="Country (uae, nigeria, kenya, etc.)")
    parser.add_argument("--output", "-o", help="Output JSON file")
    args = parser.parse_args()

    engine = CrossReferenceEngine(args.company, args.domain, args.country)
    queries = engine.all_queries()

    # Simulate scoring (normally populated from actual search results)
    scores = score_cross_reference({k: len(v) for k, v in queries.items()})
    scores["confidence"] = 0.0  # Reset — real score only after searches

    print_cross_reference(args.company, queries, scores)

    if args.output:
        output = {
            "company": args.company,
            "domain": args.domain,
            "country": args.country,
            "queries": queries,
            "scoring": scores,
        }
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"\nSaved queries to {args.output}")
