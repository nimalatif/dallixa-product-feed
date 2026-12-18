import requests, re, sys
from datetime import datetime, timezone

STORE_URL = "https://www.quantumaesthetics.com/products.json?limit=250"
OUTPUT_FILE = "dallixa_product_feed.tsv"
BRAND = "Dallixa"
PRODUCT_BASE = "https://www.quantumaesthetics.com/products/"

def strip_html(html):
    return re.sub(r'<[^>]+>', ' ', html or '').replace('  ', ' ').strip()

def clean(s):
    return str(s).replace('\t', ' ').replace('\n', ' ').replace('\r', '').strip()

def main():
    resp = requests.get(STORE_URL, timeout=30)
    resp.raise_for_status()
    products = resp.json().get('products', [])

    if not products:
        print("ERROR: No products returned from Shopify", file=sys.stderr)
        sys.exit(1)

    rows = ["id\ttitle\tdescription\tlink\timage_link\tprice\tavailability\tbrand\ttarget_countries\tseller_name"]
    for p in products:
        variants = p.get('variants', [])
        images = p.get('images', [])
        price = variants[0]['price'] if variants else ''
        avail = 'in stock' if any(v.get('available') for v in variants) else 'out of stock'
        img = images[0]['src'] if images else ''
        link = PRODUCT_BASE + p['handle']
        desc = clean(strip_html(p.get('body_html', '')))[:500]
        rows.append(
            f"{p['id']}\t{clean(p['title'])}\t{desc}\t{link}\t{img}\t{price} TRY\t{avail}\t{BRAND}\tTR\tQuantum Aesthetics"
        )

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(rows))

    # Always update timestamp to keep repo active (prevents GitHub 60-day inactivity disable)
    with open('last_refreshed.txt', 'w') as f:
        f.write(f"Last refreshed: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n")
        f.write(f"Products: {len(products)}\n")

    print(f"OK: {len(products)} products written to {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
