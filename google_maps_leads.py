#!/usr/bin/env python3
"""
Google Maps Lead Generator — Hermes Native
==========================================
Uses web_search + web_extract to find businesses on Google Maps
by location + product category. Filters by rating/reviews/activity.

Usage (inside Hermes execute_code):
    from hermes_tools import web_search, web_extract
    # or standalone with --standalone flag for CLI testing

Output: CSV/JSON with company name, phone, website, address, rating, reviews
"""

import json
import re
import sys
import argparse
from datetime import datetime
from typing import Optional

# ============================================================
# Search query templates by product + region
# ============================================================
SEARCH_TEMPLATES = {
    "switchgear": [
        '"{city}" "switchgear" electrical supplier company',
        '"{city}" "LV switchgear" OR "MV switchgear" manufacturer distributor',
        '"{city}" "electrical panel" switchgear "phone"',
        '"{city}" "switchgear assembly" OR "panel builder" electrical',
    ],
    "transformer": [
        '"{city}" transformer manufacturer distributor electrical',
        '"{city}" "distribution transformer" supplier company',
        '"{city}" "power transformer" electrical equipment',
    ],
    "distribution": [
        '"{city}" "electrical distributor" equipment supplier',
        '"{city}" "electrical equipment" wholesaler distributor',
        '"{city}" "power distribution" electrical company',
    ],
    "cable": [
        '"{city}" "electrical cable" supplier distributor',
        '"{city}" "power cable" manufacturer company',
    ],
    "general": [
        '"{city}" electrical equipment supplier company phone',
        '"{city}" "electrical contractor" industrial commercial',
        '"{city}" "electrical engineering" procurement company',
    ],
}

# ============================================================
# Region presets (cities for key markets)
# ============================================================
REGION_PRESETS = {
    "uae": ["Dubai", "Abu Dhabi", "Sharjah", "Ajman"],
    "saudi": ["Riyadh", "Jeddah", "Dammam", "Mecca"],
    "nigeria": ["Lagos", "Abuja", "Port Harcourt", "Kano"],
    "kenya": ["Nairobi", "Mombasa", "Kisumu"],
    "south_africa": ["Johannesburg", "Cape Town", "Durban", "Pretoria"],
    "tanzania": ["Dar es Salaam", "Dodoma", "Arusha"],
    "ghana": ["Accra", "Kumasi", "Tema"],
    "egypt": ["Cairo", "Alexandria", "Giza"],
    "pakistan": ["Karachi", "Lahore", "Islamabad", "Faisalabad"],
    "bangladesh": ["Dhaka", "Chittagong", "Khulna"],
    "indonesia": ["Jakarta", "Surabaya", "Bandung", "Medan"],
    "vietnam": ["Ho Chi Minh City", "Hanoi", "Da Nang"],
    "philippines": ["Manila", "Cebu", "Davao"],
    "usa": ["Houston", "Dallas", "Chicago", "Los Angeles", "Miami"],
}

# ============================================================
# Lead extraction from search results
# ============================================================
def extract_leads_from_search(results: list, query_city: str, query_product: str) -> list:
    """Extract structured lead data from web_search results."""
    leads = []
    seen_domains = set()

    for item in results:
        title = item.get("title", "")
        url = item.get("url", "")
        snippet = item.get("description", "")

        # Skip non-business results
        skip_domains = {"youtube.com", "facebook.com", "twitter.com", "instagram.com",
                        "wikipedia.org", "linkedin.com/jobs", "amazon.", "ebay."}
        if any(s in url.lower() for s in skip_domains):
            continue

        # Extract domain
        domain_match = re.search(r'https?://(?:www\.)?([^/]+)', url)
        domain = domain_match.group(1) if domain_match else ""

        if domain in seen_domains:
            continue
        seen_domains.add(domain)

        # Extract company name from title
        company = title.split(" - ")[0].split(" | ")[0].split(" – ")[0].strip()

        # Extract phone from snippet
        phone_match = re.search(r'(\+?\d[\d\s\-().]{7,}\d)', snippet)
        phone = phone_match.group(1) if phone_match else ""

        # Extract email from snippet
        email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', snippet)
        email = email_match.group(1) if email_match else ""

        # Extract address
        address = ""
        addr_patterns = [
            r'(?:Address|Location|Based in)[:\s]+([^.]*)',
            r'([\d]+ [A-Za-z\s]+ (?:Street|St|Road|Rd|Avenue|Ave|Area|Industrial))',
        ]
        for pat in addr_patterns:
            m = re.search(pat, snippet, re.IGNORECASE)
            if m:
                address = m.group(1).strip()
                break

        # Extract rating info
        rating = ""
        reviews = ""
        rating_match = re.search(r'(\d+\.?\d*)\s*(?:stars?|rating|★)', snippet, re.IGNORECASE)
        if rating_match:
            rating = rating_match.group(1)
        review_match = re.search(r'(\d+[\d,]*)\s*reviews?', snippet, re.IGNORECASE)
        if review_match:
            reviews = review_match.group(1)

        lead = {
            "company": company[:100],
            "domain": domain,
            "website": url[:200],
            "phone": phone,
            "email": email,
            "address": address,
            "rating": rating,
            "reviews": reviews,
            "city": query_city,
            "product": query_product,
            "source": "Google Search/Maps",
            "discovered_at": datetime.utcnow().isoformat() + "Z",
        }
        leads.append(lead)

    return leads


def score_lead(lead: dict) -> str:
    """Score lead quality A/B/C/D."""
    score = 0
    if lead.get("phone"):
        score += 2
    if lead.get("email"):
        score += 3
    if lead.get("website"):
        score += 1
    if lead.get("address"):
        score += 1
    if lead.get("rating") and float(lead.get("rating", 0)) >= 4.0:
        score += 2
    if lead.get("reviews") and int(lead.get("reviews", "0").replace(",", "")) > 10:
        score += 1

    if score >= 7:
        return "A"
    elif score >= 5:
        return "B"
    elif score >= 3:
        return "C"
    else:
        return "D"


# ============================================================
# Main execution (usable from Hermes execute_code)
# ============================================================
def generate_queries(region: str, product: str) -> list:
    """Generate search queries for a region + product."""
    cities = REGION_PRESETS.get(region, [region])
    templates = SEARCH_TEMPLATES.get(product, SEARCH_TEMPLATES["general"])
    queries = []
    for city in cities:
        for tmpl in templates:
            queries.append(tmpl.format(city=city))
    return queries


def print_summary(leads: list):
    """Print leads summary in structured format."""
    if not leads:
        print("No leads found.")
        return

    a_count = sum(1 for l in leads if score_lead(l) == "A")
    b_count = sum(1 for l in leads if score_lead(l) == "B")
    c_count = sum(1 for l in leads if score_lead(l) == "C")

    print(f"\n{'='*70}")
    print(f"  LEADS SUMMARY: {len(leads)} found | A:{a_count} B:{b_count} C:{c_count}")
    print(f"{'='*70}")

    for i, lead in enumerate(leads, 1):
        grade = score_lead(lead)
        if grade == "D":
            continue
        print(f"\n  Lead #{i} [{grade}]")
        print(f"    Company:  {lead['company']}")
        print(f"    Website:  {lead['website'][:80]}")
        if lead.get("phone"):
            print(f"    Phone:    {lead['phone']}")
        if lead.get("email"):
            print(f"    Email:    {lead['email']}")
        if lead.get("address"):
            print(f"    Address:  {lead['address']}")
        if lead.get("rating"):
            print(f"    Rating:   {lead['rating']}★ ({lead.get('reviews', '?')} reviews)")
        print(f"    City:     {lead['city']} | Product: {lead['product']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Google Maps Lead Generator")
    parser.add_argument("--region", "-r", default="uae", help="Target region (uae, saudi, nigeria, kenya, etc.)")
    parser.add_argument("--product", "-p", default="switchgear", help="Product (switchgear, transformer, distribution, cable, general)")
    parser.add_argument("--output", "-o", help="Output JSON file")
    parser.add_argument("--list-regions", action="store_true", help="List available regions")
    args = parser.parse_args()

    if args.list_regions:
        for name, cities in sorted(REGION_PRESETS.items()):
            print(f"  {name:20s} → {', '.join(cities)}")
        sys.exit(0)

    queries = generate_queries(args.region, args.product)
    print(f"Generated {len(queries)} queries for {args.region}/{args.product}")
    for q in queries:
        print(f"  → {q}")
    print("\nRun inside Hermes execute_code to execute these searches.")
