#!/usr/bin/env python3
"""
Made-in-China Easy Sourcing RFQ Scraper
========================================
Scrapes buying requests (RFQs) from Made-in-China.com's Easy Sourcing platform.

Relies on Hermes web_extract tool for anti-bot HTTP fetching.

Usage (inside Hermes via execute_code):
  from hermes_tools import terminal
  # Then run: python mic_rfq_scraper.py [args]

Usage (standalone with cached HTML):
  python mic_rfq_scraper.py --file suppliers.html

Modes:
  --category CAT   Filter by keyword category (electrical, machinery, etc.)
  --detail          Also fetch individual RFQ detail pages for quotation records
  --limit N         Limit results
  --output FILE     Save JSON to file (default: stdout)
  --list-categories List available category filters
"""

import re
import json
import sys
import argparse
import os
from datetime import datetime


# ============================================================
# Category keyword definitions
# ============================================================
CATEGORY_KEYWORDS = {
    'electrical': [
        'electrical', 'circuit', 'breaker', 'transformer', 'switchgear',
        'switch', 'socket', 'plug', 'cable', 'wire', 'connector',
        'power supply', 'battery', 'charger', 'solar panel', 'inverter',
        'generator', 'motor', 'relay', 'sensor', 'fuse', 'capacitor',
        'resistor', 'diode', 'led driver', 'pcb', 'wiring', 'conduit',
        'distribution box', 'mcb', 'mccb', 'contactor', 'insulator',
        'voltage regulator', 'rectifier', 'thyristor', 'surge protector',
        'wiring harness', 'terminal block', 'busbar', 'cable gland',
        'control panel', 'electric', 'substation', 'transmission',
        'magnet', 'coil', 'solenoid', 'electromagnetic', 'wattmeter',
    ],
    'electronics': [
        'bluetooth', 'speaker', 'earphone', 'headphone', 'earbud',
        'charger', 'power bank', 'adapter', 'usb', 'hdmi', 'display',
        'screen', 'monitor', 'tv', 'television', 'audio', 'video',
        'camera', 'smart', 'phone', 'tablet', 'laptop', 'computer',
        'keyboard', 'mouse', 'router', 'modem', 'antenna', 'amplifier',
        'projector', 'led', 'lcd', 'touch screen', 'wearable',
        'electronic', 'printed circuit', 'arduino', 'raspberry',
        'microcontroller', 'fpga', 'semiconductor', 'chip', 'module',
    ],
    'machinery': [
        'machine', 'machinery', 'cnc', 'lathe', 'milling', 'press',
        'shredder', 'crusher', 'conveyor', 'pump', 'compressor',
        'turbine', 'engine', 'hydraulic', 'pneumatic', 'automation',
        'robot', 'production line', 'packaging machine', 'filling',
        'extruder', 'injection mold', 'stamping', 'welding',
        'cutting machine', 'drilling', 'grinding', 'polishing',
        'processing', 'weighing', 'briquette', 'plant', 'factory',
        'manufacturing line', 'blower', 'mixer', 'agitator',
    ],
    'industrial': [
        'industrial', 'equipment', 'valve', 'pipe', 'fitting',
        'bearing', 'gear', 'shaft', 'spring', 'seal', 'gasket',
        'filter', 'boiler', 'heat exchanger', 'cooling tower',
        'refrigeration', 'compressor', 'pump', 'measurement',
        'testing equipment', 'laboratory', 'instrument',
    ],
    'auto': [
        'auto', 'car', 'vehicle', 'motorcycle', 'truck', 'tire',
        'brake', 'clutch', 'engine part', 'shock absorber', 'suspension',
        'exhaust', 'filter', 'headlight', 'taillight', 'bumper',
        'mirror', 'spark plug', 'alternator', 'starter', 'scooter',
        'atv', 'forklift', 'trailer', 'wheel',
    ],
    'construction': [
        'construction', 'building', 'concrete', 'steel structure',
        'scaffold', 'door', 'window', 'floor', 'tile', 'marble',
        'granite', 'sanitary', 'bathroom', 'kitchen', 'plumbing',
        'roofing', 'insulation', 'wall panel', 'ceiling', 'weighbridge',
        'truck scale', 'prefab', 'container house',
    ],
    'chemical': [
        'chemical', 'resin', 'polymer', 'plastic raw', 'additive',
        'pigment', 'coating', 'paint', 'adhesive', 'solvent',
        'fertilizer', 'pesticide', 'api', 'raw material', 'powder',
        'granule', 'hplc', 'reagent', 'acid', 'oxide', 'hydroxide',
    ],
    'medical': [
        'medical', 'hospital', 'surgical', 'syringe', 'cannula',
        'needle', 'mask', 'glove', 'protective', 'diagnostic',
        'patient', 'dental', 'implant', 'orthopedic', 'wheelchair',
        'disposable', 'sterile', 'clinical', 'pharmaceutical',
        'medicine', 'health', 'iv', 'blood', 'catheter',
    ],
    'textile': [
        'textile', 'fabric', 'garment', 'clothing', 'apparel',
        't-shirt', 'shirt', 'jacket', 'coat', 'dress', 'jeans',
        'uniform', 'shoe', 'bag', 'leather', 'cotton', 'polyester',
        'yarn', 'thread', 'woven', 'knit', 'softshell', 'croc',
    ],
    'lighting': [
        'light', 'lamp', 'bulb', 'fixture', 'chandelier',
        'street light', 'floodlight', 'spotlight', 'downlight',
        'track light', 'panel light', 'tube light', 'lantern',
        'illumination', 'lumen',
    ],
    'furniture': [
        'furniture', 'chair', 'table', 'desk', 'sofa', 'bed',
        'cabinet', 'shelf', 'wardrobe', 'mattress', 'cushion',
        'office furniture', 'home furniture',
    ],
    'hardware': [
        'tool', 'hardware', 'screw', 'bolt', 'nut', 'nail', 'hinge',
        'lock', 'handle', 'ladder', 'drill bit', 'saw', 'wrench',
        'pliers', 'hammer', 'measuring tape', 'fastener',
    ],
    'packaging': [
        'packaging', 'package', 'box', 'carton', 'bag', 'bottle',
        'label', 'wrapper', 'container', 'pallet', 'stretch film',
        'print', 'paper bag', 'plastic bag', 'pouch',
    ],
}


# ============================================================
# Data fetching (supports multiple backends)
# ============================================================
SOURCING_URL = 'https://sourcing.made-in-china.com/suppliers.html'


def fetch_via_hermes():
    """Fetch using Hermes's built-in web_extract (bypasses anti-bot)."""
    try:
        from hermes_tools import web_extract
        result = web_extract(urls=[SOURCING_URL], char_limit=100000)
        content = result['results'][0].get('content', '')
        if content:
            return content
    except ImportError:
        pass
    except Exception as e:
        sys.stderr.write(f"hermes_tools.web_extract failed: {e}\n")
    return None


def fetch_via_urllib():
    """Fallback: standard urllib (may not get SSR content)."""
    import urllib.request
    import ssl
    
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }
    
    req = urllib.request.Request(SOURCING_URL, headers=headers)
    resp = urllib.request.urlopen(req, timeout=30, context=ctx)
    return resp.read().decode('utf-8', errors='replace')


def fetch_from_file(path):
    """Read cached HTML from file."""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


# ============================================================
# RFQ Parser
# ============================================================
def parse_rfq_entries(content):
    """Parse RFQ entries from suppliers.html content."""
    results = []
    
    # Find the RFQ data line
    for line in content.split('\n'):
        if 'Email Confirmed' in line and 'Select RFQ' in line:
            rfq_line = line
            break
    else:
        return results
    
    # Match [TEXT](URL) pairs with sourcing request URLs
    entries = re.findall(
        r'\[([^\]]+?)\]\((https://sourcing\.made-in-china\.com/request/[^)]+)\)',
        rfq_line
    )
    
    for text, url in entries:
        # Clean markdown images
        clean = re.sub(r'!\[Image \d+\]\([^)]+\)', '', text).strip()
        
        entry = {'rfq_url': url}
        
        # Split on "Email Confirmed Select RFQ"
        parts = clean.split('Email Confirmed Select RFQ', 1)
        if len(parts) == 2:
            header = parts[0].strip().lstrip('[')
            body = parts[1].strip()
            
            header_words = header.split()
            if len(header_words) >= 2:
                entry['buyer_initial'] = header_words[0]
                # Multi-word country detection
                multi_word = [
                    'Saudi Arabia', 'United Arab Emirates', 'United States',
                    'South Africa', 'South Korea', 'New Zealand',
                    'Sri Lanka', 'Hong Kong', 'Puerto Rico',
                    'Czech Republic', 'Dominican Republic', 'Costa Rica',
                ]
                country_found = False
                header_lower = header.lower()
                for mwc in sorted(multi_word, key=len, reverse=True):
                    mwc_lower = mwc.lower()
                    suffix = ',' + mwc_lower
                    if header_lower.endswith(suffix):
                        mwc_words = mwc.split()
                        entry['buyer_country'] = ' '.join(header_words[-len(mwc_words):])
                        entry['buyer_name'] = ' '.join(header_words[1:-len(mwc_words)]).strip(',')
                        country_found = True
                        break
                    suffix = ' ' + mwc_lower
                    if header_lower.endswith(suffix) and not header_lower.endswith(',' + mwc_lower):
                        mwc_words = mwc.split()
                        entry['buyer_country'] = ' '.join(header_words[-len(mwc_words):])
                        entry['buyer_name'] = ' '.join(header_words[1:-len(mwc_words)])
                        country_found = True
                        break
                
                if not country_found:
                    entry['buyer_country'] = header_words[-1].strip(',')
                    entry['buyer_name'] = ' '.join(header_words[1:-1])
            else:
                entry['buyer_name'] = 'Unknown'
                entry['buyer_country'] = 'Unknown'
        else:
            entry['buyer_name'] = 'Unknown'
            entry['buyer_country'] = 'Unknown'
            body = clean
        
        # Product name
        budget_idx = body.find('Max Budget:')
        if budget_idx > 0:
            entry['product_name'] = body[:budget_idx].strip()
            after = body[budget_idx:]
        else:
            # No "Max Budget:" - could be different format
            entry['product_name'] = body[:100].strip()
            after = body
        
        # Budget
        bm = re.search(r'Max Budget:\s*(.+?)\s+Purchase Quantity:', after)
        entry['max_budget'] = bm.group(1).strip() if bm else ''
        
        # Quantity (lazy match until double space or date)
        qm = re.search(r'Purchase Quantity:\s*(.+?)(?=\s{2,}|\s+\d{4}-\d{2}-\d{2})', after)
        if qm:
            raw_qty = qm.group(1).strip()
            qty_parts = raw_qty.split(None, 1)
            entry['quantity_value'] = qty_parts[0]
            entry['quantity_unit'] = qty_parts[1].rstrip(')').rstrip('(') if len(qty_parts) > 1 else ''
            qty_end = qm.end()
        else:
            entry['quantity_value'] = ''
            entry['quantity_unit'] = ''
            qty_end = 0
        
        # Date
        dm = re.search(r'(\d{4}-\d{2}-\d{2})', after)
        entry['post_date'] = dm.group(1) if dm else ''
        
        # Site
        sm = re.search(r'From\s+(.+?)\s+\d+\s+Quote', after)
        entry['from_site'] = sm.group(1).strip() if sm else ''
        
        # Quotes left
        qlm = re.search(r'(\d+)\s+Quote\(s\)\s+Left', after)
        entry['quotes_left'] = int(qlm.group(1)) if qlm else 0
        
        # Description
        if dm and qty_end:
            date_idx = after.find(entry['post_date'])
            if date_idx > qty_end:
                desc = after[qty_end:date_idx].strip()
                desc = re.sub(r'^\s*(?:Piece\(s\)|Ton\(s\)|Set\(s\)|Unit\(s\)|Container)\s*', '', desc).strip()
                entry['description'] = desc if desc else ''
            else:
                entry['description'] = ''
        else:
            entry['description'] = ''
        
        # RFQ ID and title from URL
        id_match = re.search(r'/request/([^/]+)/(.+)\.html', url)
        if id_match:
            entry['rfq_id'] = id_match.group(1)
            entry['url_slug'] = id_match.group(2)
        else:
            entry['rfq_id'] = ''
            entry['url_slug'] = ''
        
        results.append(entry)
    
    return results


# ============================================================
# Detail page fetching
# ============================================================
def fetch_rfq_detail(rfq_url):
    """Fetch individual RFQ detail page for quotation records."""
    try:
        from hermes_tools import web_extract
        result = web_extract(urls=[rfq_url], char_limit=20000)
        content = result['results'][0].get('content', '')
    except Exception:
        return {'quotations': [], 'has_attachment': False}
    
    detail = {
        'quotations': [],
        'has_attachment': 'Attached' in content,
    }
    
    # Parse quotation table in markdown
    rows = re.findall(
        r'\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|',
        content
    )
    
    for row in rows:
        company = row[0].strip()
        biz_type = row[1].strip()
        location = row[2].strip()
        quote_time = row[3].strip()
        
        if company and company not in ('Company Name', '') and '---' not in company:
            detail['quotations'].append({
                'company': company,
                'business_type': biz_type,
                'location': location,
                'quote_time': quote_time,
            })
    
    # Look for links to attached files
    detail['files'] = re.findall(
        r'\[([^\]]+)\]\(([^)]+\.(?:pdf|doc|docx|xls|xlsx|jpg|png|zip|rar))\)',
        content
    )
    
    return detail


# ============================================================
# Category filtering
# ============================================================
def filter_by_category(entries, category):
    """Client-side keyword matching for category."""
    if not category:
        return entries
    
    keywords = CATEGORY_KEYWORDS.get(category.lower(), [])
    if not keywords:
        sys.stderr.write(f"Unknown category '{category}'. Available: {', '.join(CATEGORY_KEYWORDS)}\n")
        return entries
    
    filtered = []
    for entry in entries:
        text = (
            (entry.get('product_name', '') or '') + ' ' +
            (entry.get('description', '') or '')
        ).lower()
        for kw in keywords:
            if kw.lower() in text:
                filtered.append(entry)
                break
    
    return filtered


# ============================================================
# Main
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description='Made-in-China Easy Sourcing RFQ Scraper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Categories: ' + ', '.join(CATEGORY_KEYWORDS.keys())
    )
    parser.add_argument('--category', '-c', help='Category filter (keyword-based)')
    parser.add_argument('--detail', '-d', action='store_true', help='Fetch detail pages (slower, uses web_extract)')
    parser.add_argument('--limit', '-n', type=int, default=0, help='Max results (0=all)')
    parser.add_argument('--output', '-o', help='Output file (default: stdout)')
    parser.add_argument('--file', '-f', help='Read HTML from cached file instead of fetching')
    parser.add_argument('--list-categories', action='store_true', help='List available category filters')
    parser.add_argument('--raw', action='store_true', help='Output raw parsed entries without JSON wrapper')
    args = parser.parse_args()
    
    if args.list_categories:
        for cat, keywords in sorted(CATEGORY_KEYWORDS.items()):
            print(f"  {cat:15s} ({len(keywords)} keywords)")
        return
    
    # Fetch content
    content = None
    
    if args.file:
        sys.stderr.write(f"Reading from file: {args.file}\n")
        content = fetch_from_file(args.file)
    else:
        # Try Hermes web_extract first (most reliable)
        sys.stderr.write("Fetching via Hermes web_extract...\n")
        content = fetch_via_hermes()
        
        if not content:
            # Fallback to urllib
            sys.stderr.write("web_extract unavailable, trying urllib (may miss SSR content)...\n")
            try:
                content = fetch_via_urllib()
            except Exception as e:
                sys.stderr.write(f"ERROR: {e}\n")
                sys.stderr.write("Tip: Run inside Hermes (via execute_code) or use --file with cached HTML\n")
                sys.exit(1)
    
    if not content:
        sys.stderr.write("ERROR: No content fetched\n")
        sys.exit(1)
    
    # Parse
    entries = parse_rfq_entries(content)
    sys.stderr.write(f"Parsed {len(entries)} RFQ entries\n")
    
    if not entries:
        sys.stderr.write("WARNING: No entries found. The page may not contain SSR content.\n")
        sys.stderr.write("Try running inside Hermes (execute_code) which uses anti-bot fetching.\n")
    
    # Filter
    if args.category:
        entries = filter_by_category(entries, args.category)
        sys.stderr.write(f"After category '{args.category}': {len(entries)} entries\n")
    
    # Limit
    if args.limit > 0:
        entries = entries[:args.limit]
    
    # Detail pages
    if args.detail and entries:
        sys.stderr.write(f"Fetching detail pages for {len(entries)} entries...\n")
        for i, entry in enumerate(entries):
            sys.stderr.write(f"  [{i+1}/{len(entries)}] {entry['rfq_id']}\n")
            detail = fetch_rfq_detail(entry['rfq_url'])
            entry['detail'] = detail
    
    # Output
    if args.raw:
        for entry in entries:
            print(json.dumps(entry, ensure_ascii=False))
    else:
        output = {
            'scraped_at': datetime.utcnow().isoformat() + 'Z',
            'source': SOURCING_URL,
            'category_filter': args.category or 'all',
            'total': len(entries),
            'entries': entries,
        }
        json_output = json.dumps(output, ensure_ascii=False, indent=2)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(json_output)
            sys.stderr.write(f"Saved to {args.output}\n")
        else:
            print(json_output)


if __name__ == '__main__':
    main()
