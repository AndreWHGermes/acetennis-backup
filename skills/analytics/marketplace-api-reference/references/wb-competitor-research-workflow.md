# WB Competitor Research Workflow

Use the WB public search API to research competitors before launching a product.

## API Endpoint

**GET** `https://search.wb.ru/exactmatch/ru/male/v5/search`

### Parameters
| Param | Value | Notes |
|-------|-------|-------|
| `query` | URL-encoded search term | Use Russian keywords |
| `dest` | `-1257786` | Russia region (mandatory) |
| `resultset` | `catalog` | Product listing mode |
| `sort` | `popular` / `rate` / `priceup` / `pricedown` | |
| `limit` | `100` | Max items per response |
| `curr` | `rub` | |
| `spp` | `30` | API version |

### Rate Limiting
- ~3 requests/minute before 429 (Too Many Requests)
- Wait 3-5 seconds between requests
- If 429 received, wait 10-15 seconds before retrying
- Use different `User-Agent` strings to avoid detection

## Data Extraction

```python
import urllib.request, json, urllib.parse

query = urllib.parse.quote('your search term')
url = f"https://search.wb.ru/exactmatch/ru/male/v5/search?ab_instants=1&curr=rub&dest=-1257786&query={query}&resultset=catalog&sort=popular&spp=30&limit=100"

req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36",
    "Accept": "*/*"
})

with urllib.request.urlopen(req, timeout=10) as resp:
    data = json.loads(resp.read())

total = data.get('total', 0)          # Total products in category
products = data.get('products', [])    # First 100
```

### Key Response Fields
| Field | Type | Description |
|-------|------|-------------|
| `total` | int | Total products matching query (competition indicator) |
| `products[].id` | int | Product nmId |
| `products[].supplierId` | int | Seller ID |
| `products[].brand` | string | Brand name |
| `products[].name` | string | Product name |
| `products[].sizes[0].price.product` | int | Price in **kopecks** (divide by 100) |
| `products[].reviewRating` | float | Rating 0-5 |
| `products[].feedbacks` | int | Number of reviews |
| `products[].subjectId` | int | WB category ID |

## Competition Level by Total Products

| total | Level | Label |
|-------|-------|-------|
| 0-500 | 🟢 Low — niche is free | Excellent |
| 500-5K | 🟡 Medium — room for good product | Good |
| 5K-50K | 🟠 High — need unique positioning | Challenging |
| 50K+ | 🔴 Very high — extreme competition | Difficult |

## Brand Presence Check

Check if a specific brand already sells on WB:

```python
query = urllib.parse.quote('BRANDNAME')
url = f"...&query={query}&limit=5"
# If total=0, brand is absent from WB
```

## Example: Complete Category Research

```python
import urllib.request, json, urllib.parse, time

searches = {
    'Product Category 1': 'search term 1',
    'Product Category 2': 'search term 2',
}

for name, query in searches.items():
    url = f"...&query={urllib.parse.quote(query)}&limit=100"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        total = data.get('total', 0)
        products = data.get('products', [])
        sellers = set(p.get('supplierId', 0) for p in products)
        prices = [p['sizes'][0]['price']['product']//100 for p in products 
                  if p.get('sizes') and p['sizes'][0].get('price')]
        print(f"{name:40s} | total={total:>7d} | sellers={len(sellers):>3d} | price={min(prices)}-{max(prices)}")
    except Exception as e:
        print(f"{name:40s} | ERROR: {e}")
    time.sleep(3)  # Rate limit protection
```
