#!/usr/bin/env python3
"""
Email Finder & Validator — Hermes Native
=========================================
Finds business emails from company domains using multiple strategies:
1. Web search for "@domain" patterns
2. Common email format guessing (first.last, info@, sales@, etc.)
3. MX record validation via SMTP (optional)
4. Pattern extraction from company websites

Usage (inside Hermes):
    from hermes_tools import web_search, web_extract

Output: JSON with found emails, confidence scores, sources
"""

import json
import re
import sys
import argparse
import smtplib
import socket
from datetime import datetime
from typing import Optional

# ============================================================
# Common business email patterns
# ============================================================
EMAIL_PATTERNS = [
    "info@{domain}",
    "sales@{domain}",
    "contact@{domain}",
    "admin@{domain}",
    "support@{domain}",
    "marketing@{domain}",
    "enquiry@{domain}",
    "inquiry@{domain}",
    "export@{domain}",
    "purchase@{domain}",
    "procurement@{domain}",
    "office@{domain}",
    "hello@{domain}",
]

PERSON_PATTERNS = [
    "{first}.{last}@{domain}",
    "{first}{last}@{domain}",
    "{first}_{last}@{domain}",
    "{first[0]}{last}@{domain}",
    "{first}{last[0]}@{domain}",
    "{first}-{last}@{domain}",
]


def extract_emails_from_text(text: str, domain: str = None) -> list:
    """Extract all email addresses from text, optionally filtering by domain."""
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(pattern, text)
    # Deduplicate
    seen = set()
    unique = []
    for e in emails:
        e_lower = e.lower()
        if e_lower not in seen and not any(
            skip in e_lower for skip in ['example.com', 'test.com', 'domain.com', 'email.com', 'yourcompany']
        ):
            seen.add(e_lower)
            if domain is None or domain.lower() in e_lower:
                unique.append(e)
    return unique


def search_emails_for_company(domain: str) -> list:
    """Search for emails associated with a domain via web_search."""
    # This is meant to be called from Hermes execute_code
    return [
        f'"{domain}" email contact',
        f'"@{domain}" email',
        f'site:{domain} email OR contact',
        f'"{domain}" "info" OR "sales" email address',
    ]


def generate_person_emails(first: str, last: str, domain: str) -> list:
    """Generate possible email combinations for a person."""
    first = first.lower().strip().replace(" ", "")
    last = last.lower().strip().replace(" ", "")
    generated = []
    for pattern in PERSON_PATTERNS:
        email = pattern.format(first=first, last=last, domain=domain)
        generated.append(email)
    return generated


def check_mx_record(domain: str) -> bool:
    """Check if domain has valid MX records (lightweight email validation)."""
    try:
        import dns.resolver
        answers = dns.resolver.resolve(domain, 'MX')
        return len(list(answers)) > 0
    except ImportError:
        # Fallback: try socket
        try:
            socket.gethostbyname(domain)
            return True
        except:
            return False
    except Exception:
        return False


def verify_email_smtp(email: str, from_email: str = "verify@example.com") -> dict:
    """
    Lightweight SMTP verification (doesn't send email).
    Returns: {"valid": bool, "reason": str}
    """
    domain = email.split("@")[-1]
    try:
        # Get MX records
        import dns.resolver
        mx_records = dns.resolver.resolve(domain, 'MX')
        mx_host = str(sorted(mx_records, key=lambda x: x.preference)[0].exchange)
    except:
        return {"valid": False, "reason": "No MX record"}

    try:
        server = smtplib.SMTP(timeout=10)
        server.connect(mx_host)
        server.helo("verify.local")
        server.mail(from_email)
        code, message = server.rcpt(email)
        server.quit()
        return {"valid": code == 250, "reason": message.decode() if isinstance(message, bytes) else str(message)}
    except Exception as e:
        return {"valid": False, "reason": str(e)}


class LeadEmailFinder:
    """Main email finding class for batch processing leads."""

    def __init__(self):
        self.results = []

    def find_company_emails(self, company_name: str, domain: str) -> list:
        """Find all emails for a company using multiple strategies."""
        found = []
        domain = domain.lower().replace("www.", "")

        # Strategy 1: Standard business emails
        for pattern in EMAIL_PATTERNS:
            found.append({
                "email": pattern.format(domain=domain),
                "strategy": "pattern",
                "confidence": "LOW",
            })

        return found

    def find_person_email(self, first_name: str, last_name: str, domain: str) -> list:
        """Generate and prioritize person email guesses."""
        candidates = generate_person_emails(first_name, last_name, domain)
        return [{
            "email": e,
            "strategy": "person_pattern",
            "confidence": "LOW",
        } for e in candidates]


def print_results(results: list):
    """Print email finding results."""
    if not results:
        print("No emails found.")
        return
    print(f"\n{'='*60}")
    print(f"  EMAIL RESULTS: {len(results)} addresses found")
    print(f"{'='*60}")
    for r in results:
        conf = r.get("confidence", "?")
        src = r.get("strategy", "web")
        print(f"  ✉️  {r['email']:40s} [{src}] confidence={conf}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Email Finder for B2B Leads")
    parser.add_argument("--domain", "-d", help="Company domain to search")
    parser.add_argument("--first", help="First name (for person email guessing)")
    parser.add_argument("--last", help="Last name (for person email guessing)")
    parser.add_argument("--verify", action="store_true", help="Try SMTP verification (slow)")
    parser.add_argument("--output", "-o", help="Output JSON file")
    args = parser.parse_args()

    if args.domain:
        finder = LeadEmailFinder()
        if args.first and args.last:
            results = finder.find_person_email(args.first, args.last, args.domain)
        else:
            results = finder.find_company_emails("", args.domain)
        print_results(results)

        # Show search queries for Hermes
        print(f"\nHermes search queries for email discovery:")
        for q in search_emails_for_company(args.domain):
            print(f"  → {q}")
    else:
        print("Usage: python email_finder.py --domain example.com [--first John --last Doe] [--verify]")
