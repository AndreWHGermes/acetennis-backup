# WB API Integration — Endpoints & Authentication

Compiled from real API testing and community-parsed OpenAPI specs (Slimpers/WB-API-parser-MD on GitHub).

> ⚠️ **Research methodology:** Do NOT manually probe endpoints by guessing paths. Instead, dispatch a `delegate_task` with a clear goal: "Study the official documentation and return a complete reference." The subagent can curl the GitHub repos containing parsed OpenAPI specs (Slimpers/WB-API-parser-MD, DragonSigh/wildberries-api-docs) and extract exact request/response formats. Manual probing wastes rate limits and produces unreliable results.

## Base URLs

| API | URL | Purpose |
|-----|-----|---------|
| **Statistics** | `https://statistics-api.wildberries.ru` | Sales, orders, stocks |
| **Analytics (v3)** | `https://seller-analytics-api.wildberries.ru` | Funnel/reports (new) |
| **Advertising** | `https://advert-api.wildberries.ru` | Campaign management, stats |

## Authentication

**ALL APIs now use the same token** — the statistics API key (`WB_TOKEN_STATISTICS`).

```http
Authorization: <token>
```

No separate analytics token is needed anymore. The old `seller-analytics-api` required a separate analytics token — this changed with the v3 API migration.

**One token auths all if:** when creating the token in WB cabinet, the categories "Статистика" (bit 5), "Аналитика" (bit 2), and "Продвижение" (bit 6) are selected. The bitmask is in JWT field `s`.

**Env var naming (code vs. README):**
- Code reads: `WB_TOKEN_STATISTICS` / `WB_TOKEN_ANALYTICS`
- README/docs say: `WB_STATISTICS_API_KEY` / `WB_API_KEY`
- Frequently mismatched in `.env` — check both names exist

## Endpoints

### 1. Sales, Orders, Stocks (statistics-api)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/supplier/sales` | Sales (params: dateFrom, flag) |
| GET | `/api/v1/supplier/orders` | Orders (params: dateFrom, flag) |

**Header:** `Authorization: <token>` (statistics token)

Date flag: `0` = datetime, `1` = date only (used for `sales_for_day`).

### 2. Stocks — REPLACEMENT ENDPOINT (old one deprecated)

**OLD (DEPRECATED — removed June 23):** `GET /api/v1/supplier/stocks`

**NEW:** `POST /api/analytics/v1/stocks-report/wb-warehouses`

**Base URL:** `https://seller-analytics-api.wildberries.ru`

**Auth:** Same `Authorization: <token>` (statistics token works)

**Request body:**
```json
{
  "nmIds": [111222333, 47254354],
  "chrtIds": [],
  "limit": 250000,
  "offset": 0
}
```

**Response 200:**
```json
{
  "data": {
    "items": [{
      "nmId": 47254354,
      "chrtId": 91663228,
      "warehouseId": 507,
      "warehouseName": "Коледино",
      "regionName": "Центральный",
      "quantity": 43,
      "inWayToClient": 14,
      "inWayFromClient": 11
    }]
  }
}
```

**Field mapping (old → new):**
| Old field | New field | Notes |
|-----------|-----------|-------|
| nmId | nmId | Same |
| chrtId | chrtId | Same |
| warehouseId | warehouseId | Same (was optional, now 0 for "Остальные") |
| quantity | quantity | Free stock |
| quantityFull | — | No longer in response |
| inWayToClient | inWayToClient | Same field name, now always present |
| — | warehouseName | NEW: warehouse name string |
| — | regionName | NEW: region name string |
| — | inWayFromClient | NEW: returns from clients |

**Rate limit:** 3 requests/minute (per account)

**Note:** If `nmIds` is empty/null, endpoint may return error. Get nmIds from existing data first.

### 3. Funnel / Analytics (seller-analytics-api) — NEW v3 API

**OLD (DEPRECATED):** `POST /api/v2/nm-report/detail` — returns 404

**NEW:** `POST /api/analytics/v3/sales-funnel/products/history`

**Important differences from old API:**
- Requires `nmIds` (array of product IDs) — no longer returns ALL products
- Returns data for max **7 days** back (not unlimited)
- Updates **once per hour**
- Rate limit: **3 requests per minute** per account
- Field inside `selectedPeriod` is **`start`** (NOT `begin` — that gives 400 error)

**Request body:**
```json
{
  "nmIds": [123456, 789012],
  "selectedPeriod": {
    "start": "2024-10-17",
    "end": "2024-10-23"
  },
  "aggregationLevel": "day"
}
```

**Response (array):**
```json
[
  {
    "product": { "nmId": 123456 },
    "history": [{
      "date": "2024-10-23",
      "openCount": 45,
      "cartCount": 34,
      "orderCount": 19,
      "orderSum": 1262,
      "buyoutCount": 19,
      "buyoutSum": 1262,
      "buyoutPercent": 35,
      "addToCartConversion": 43
    }],
    "currency": "RUB"
  }
]
```

**Key field mapping (old → new):**
| Old field | New field | Notes |
|-----------|-----------|-------|
| openCardCount | openCount | Views |
| addToCartCount | cartCount | Adds to cart |
| ordersCount | orderCount | Orders |
| ordersSumRub | orderSum | Order revenue |
| buyoutCount | buyoutCount | Buyouts |
| buyoutSumRub | buyoutSum | Buyout revenue |
| buyoutPercent | buyoutPercent | Buyout rate |
| addToCartConv | addToCartConversion | Conversion |
| cartToOrderConv | — | NOT provided by new API |
| cancelCount | — | NOT directly provided |
| cancelSum | — | NOT directly provided |
| addToWishlist | wishlistCount | May be available |

**Getting nmIds from ClickHouse:**
```sql
SELECT DISTINCT nm_id FROM raw_wb_stocks WHERE account_id = %(account_id)s AND nm_id IS NOT NULL AND nm_id > 0
```
Fallback: `raw_wb_sales` table.

### 4. Advertising (advert-api) — Partial Availability

**⛔ KNOWN ISSUE:** The advert stats endpoint `POST /adv/v1/stats` and `GET /adv/v1/adverts` return **404** for current tokens.
Only `GET /adv/v1/promotion/count` works.

**List campaigns (count only — WORKS):** `GET /adv/v1/promotion/count`

**Response:**
```json
{
  "adverts": [{
    "type": 9,
    "status": 11,
    "count": 6,
    "advert_list": [{"advertId": 21778259, "changeTime": "..."}]
  }]
}
```

**List campaigns (detailed — 404 for these tokens):** `GET /adv/v1/adverts`

**Get campaign stats (404 for these tokens):** `POST /adv/v1/stats`

**Request body:**
```json
[{
  "id": 8960367,
  "dates": ["2024-10-07", "2024-10-06"]
}]
```

Or with interval:
```json
[{
  "id": 8960367,
  "interval": {"begin": "2024-10-08", "end": "2024-10-10"}
}]
```

**Possible causes of 404:**
1. Token's bitmask doesn't include "Продвижение" (bit 6)
2. Token has no advertising campaigns to access
3. Advert stats API requires additional permission in WB cabinet

**Alternative:** `GET /adv/v3/fullstats` — try this endpoint as alternative with `?ids=` and `&beginDate=` query params.

## Rate Limits

| API | Limit | Interval |
|-----|-------|----------|
| Statistics (sales/orders) | 1 req/min | Personal token |
| Stocks (analytics v1) | 3 req/min | Per account |
| Analytics v3 (funnel) | **3 req/min** | Per account |
| Advertising (adverts list) | 10 req/sec | Personal token |

## GitHub Resources

The most comprehensive source of WB OpenAPI documentation as markdown:
**[Slimpers/WB-API-parser-MD](https://github.com/Slimpers/WB-API-parser-MD)**

Contains:
- `md/analytics/operations/` — All analytics endpoints as `.md` files
- `md/promotion/operations/` — All advertising endpoints as `.md` files
- Raw `openapi.json` specs

## Common Pitfalls

- **.env corruption**: WB tokens frequently get concatenated onto one line (e.g. `WB_STATISTICS_API_KEY=value1 WB_TOKEN_STATISTICS=value2`). Each key=value pair MUST be on its own line. Visually check with `od -c .env`.
- **Missing `nmIds`**: New funnel API won't work without product IDs. Must query ClickHouse for active nm_ids first.
- **Rate limiting**: Analytics v3 is aggressively rate-limited (3 req/min). Must chunk nmIds and add delays between chunks.
- **Naming mismatch**: Code reads `WB_TOKEN_STATISTICS` and `WB_TOKEN_ANALYTICS`, but `.env` / README may use `WB_STATISTICS_API_KEY` and `WB_API_KEY`. Check both.
- **Advertising API returns 404**: Even with correct path and auth. Token may need "Продвижение" permission enabled in WB cabinet.
- **`selectedPeriod.start` vs `selectedPeriod.begin`**: The v3 analytics API uses `start`, NOT `begin`. Using `begin` returns 400 "field required" error.
- **Don't probe endpoints manually**: Dispatch a research subagent to study official docs instead. Manual probing wastes rate limits and gives unreliable coverage.
