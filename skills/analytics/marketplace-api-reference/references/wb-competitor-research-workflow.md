# WB Competitor Research Workflow

## Context
Discovered 2026-07-08: WB public search API (`search.wb.ru`) and card API (`card.wb.ru`)
are blocked from server IPs (Timeweb, Hetzner). Authorized APIs (`statistics-api`, `content-api`,
`marketplace-api`, `common-api`) continue to work normally.

## Status of competitor data access

| Method | Status | Notes |
|--------|--------|-------|
| `search.wb.ru` (public) | ❌ 429/403 | Rate limited + Cloudflare, server IP blocked |
| `card.wb.ru` (public) | ❌ 403 | Blocked entirely (Angie nginx fork) |
| `www.wildberries.ru` | ❌ Cloudflare | CAPTCHA challenge, browser automation blocked |
| `content-api` /content/v2/get/cards/list | ✅ Works | But returns ONLY own cards, not competitors |
| `statistics-api` /api/v1/analytics/competitors/goods | ❌ 404 | Endpoint does not exist |
| `marketplace-api` /api/v3/competitors | ❌ 404 | Endpoint does not exist |
| `common-api` /api/v1/tariffs/commission | ✅ Works | Commission rates by category, but no competitor data |

## Search API changes (mid-2026)

The WB search API now requires the `resultset=catalog` parameter. Without it,
returns HTTP 500: "поле resultset должно быть задано".

**Working request format:**
```python
url = ("https://search.wb.ru/exactmatch/ru/male/v5/search?"
       "ab_instants=1&curr=rub&dest=-1257786&"
       "query={query}&resultset=catalog&sort=popular&spp=30&limit=100")
```

**Parameters:**
- `resultset=catalog` — REQUIRED (new as of mid-2026)
- `dest=-1257786` — Russia region
- `sort=popular|rate|priceup|pricedown`
- `spp=30` — API version
- `limit=100` — max items
- `appType=1` — web (1=web, 32=mobile)
- `curr=rub` — currency

**User-Agent:** Required. `Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36` works.

## What can be done without competitor prices

Even without real-time competitor scraping, the following can be built:

1. **Supply planning** using own sales velocity + stock levels per warehouse
2. **Dynamic pricing** based on own conversion rates and stock levels (if product sells out in <1 day, price can rise)
3. **Content/SEO optimization** via Content API + LLM (DeepSeek) for title, description, characteristics
4. **Category demand analysis** via Commission API (which categories exist, their rates)

## Free/semi-free sources for competitor intel

| Source | Cost | Data provided |
|--------|------|---------------|
| @mpstats_bot (Telegram) | Free / 1500₽/mo | Competitor prices, search queries, market share |
| @wbguard_bot | From 990₽/mo | Card monitoring, competitor prices |
| @wildprice_bot | Free | Price change tracking |
| MPStats.ru Free tier | Free | Basic competitor analytics |
| Manual search (home IP) | Free | From personal browser (not blocked) |
