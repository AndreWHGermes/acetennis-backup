---
name: discount-data-pipeline
description: "Fetch client discount data from external booking system APIs (appevent.ru etc.), normalize phone numbers, merge multi-tag discounts per client, and serve as JSON for a pricing calculator."
version: 1.0.0
author: Hermes Agent for Андрей
license: MIT
platforms: [linux]
---

# Discount Data Pipeline

## Overview

Fetch client discount/tag data from an external booking system API, normalize phone numbers to `+7XXXXXXXXXX` format, merge multiple tags per client, and store as a JSON file that a pricing calculator can query by phone number.

This pattern applies to any external booking system that supports tag-based client filtering (appevent.ru, yClients, etc.) where you need to know "what discounts does this phone number qualify for."

## When to Use This Skill

- External booking system exposes `GET /api/clients?tag_id=N` endpoints
- Multiple tag IDs represent different discount tiers
- A client can have multiple tags (accumulating discounts)
- You need to look up discounts by phone number in a pricing calculator
- The server cannot reach the booking API directly (IP block, CORS) but the browser can

## Architecture

```
Browser session (authenticated) 
  → Fetch API via browser console (5 parallel requests)
  → Normalize phone numbers
  → Merge by phone (accumulate tags)
  → Save as JSON
    → discounts_full.json (real phones, secure)
    → discounts.json (masked phones, public)
```

## Process

### Step 1: Authenticate in Browser

Navigate to the booking system login page (e.g. `https://appevent.ru/login`). Log in manually or via browser automation. Verify login succeeded by checking for the dashboard/sidebar.

### Step 2: Extract Cookie from Browser Console

```javascript
// In browser F12 console:
document.cookie.split('; ').filter(c => c.startsWith('___dc=') || c.startsWith('domain_sid=')).join('; ')
```

Copy the full cookie string. Note: `___dc` is the session token. These cookies expire/token rotates — need fresh extraction on each run.

### Step 3: Run Queries via Browser Console

Since the server's IP may be blocked, run the fetch directly in the browser console:

```javascript
(async () => {
  const tags = [
    {id: 21361, name: 'NTRP 3.5+', discount: '-100 руб/ч'},
    {id: 21364, name: 'Индивидуальная -100', discount: '-100 руб/ч'},
    // ... add all relevant tag IDs
  ];
  const all = {};
  for (const tag of tags) {
    const r = await fetch(`https://appevent.ru/api/clients?detailed=1&tag_id=${tag.id}`);
    const d = await r.json();
    for (const client of d.list) {
      let phone = client.pnumber_formated || client.pnumber;
      phone = '+' + phone.replace(/\D/g, '');
      if (!all[phone]) all[phone] = {phone, tags: []};
      if (!all[phone].tags.find(t => t.id === tag.id)) {
        all[phone].tags.push({id: tag.id, name: tag.name, discount: tag.discount});
      }
    }
  }
  // Copy the result
  console.log(JSON.stringify({clients: Object.values(all).sort((a,b) => a.phone.localeCompare(b.phone))}, null, 2));
})();
```

### Step 4: Phone Number Normalization

Different APIs return phones in different formats:
- `+7 (981) 950-06-57` → `+79819500657`
- `79819500657` → `+79819500657`
- `89819500657` → `+79819500657`

Algorithm: strip all non-digits, if 11 digits starting with `8` → replace `8` with `+7`, if 11 digits starting with `7` → prefix `+`, if 10 digits → prefix `+7`.

### Step 5: Merge by Phone

Since a client can appear in multiple tag queries, merge by phone number:
```python
by_phone = {}
for tag in TAGS:
    for client in fetch(tag.id):
        phone = normalize(client.pnumber)
        if phone not in by_phone:
            by_phone[phone] = {"phone": phone, "tags": []}
        if tag.id not in existing_ids[phone]:
            by_phone[phone]["tags"].append(tag_info)
```

### Step 6: Save Two JSON Files

1. **Full** (`discounts_full.json`) — real phone numbers, includes `fio` field. Store in protected directory.
2. **Public** (`discounts.json`) — phone numbers masked (`+7900****3299`), only `phone` + `tags`. Safe to check into repo or serve publicly.

```json
{
  "updated": "2026-06-10T09:41:00+00:00",
  "clients": [
    {
      "phone": "+7900****3299",
      "tags": [
        {"id": 21361, "name": "NTRP 3.5+", "discount": "-100 руб/ч"}
      ]
    }
  ]
}
```

### Step 7: Calculator Integration

The pricing calculator does a lookup by phone number on form submit:
```python
def get_discounts(phone):
    data = json.load(open("discounts_full.json"))
    for client in data["clients"]:
        if client["phone"] == phone:
            return client["tags"]
    return []
```

If a client has multiple tags, ALL discounts apply cumulatively. Show the breakdown in the calculator result.

## Files

### Python script (`fetch_discounts.py`)

Structure:
1. Define `TAGS` list with `{id, name, discount}`
2. Define `normalize_phone(raw)` — handles `+7(...)`, `8XXX`, `7XXX`
3. Define `mask_phone(phone)` — shows only first 4 + last 4 digits
4. Define `fetch_via_urllib(tag_id, cookie)` — try direct HTTP, fallback to hardcoded data
5. Main loop: fetch all tags → merge by phone → save full + public JSON
6. Print summary (masked phone + tag names)

### JSON output (`discounts.json`)

Consumed by the pricing calculator. Minimal format: only phone (masked) + tags list.

### Node.js / Browser Fallback (`fetch_discounts.js`)

When the server cannot reach the API (IP block), keep a Node.js version or the browser console snippet as fallback. Update the JSON file manually after running the browser console fetch.

## Pitfalls

- **Cookie expiration** — the `___dc` (domain session cookie) has an unknown TTL. If fetches return `{}` or empty, re-login and extract fresh cookies.
- **IP block from server** — the Hetzner/Timeweb server IP may be blocked by the booking system. Use browser console fetch as fallback.
- **Phone format differences** — `pnumber_formated` (with formatting) vs `pnumber` (raw). Always prefer `pnumber_formated` then fallback to `pnumber`.
- **Tags may overlap** — a client can have multiple active tags. Do NOT deduplicate by client, deduplicate by (client, tag_id).
- **Masked phones in public JSON** — NEVER expose real phone numbers in the file served to the calculator frontend. Use `mask_phone()` which shows `+7900****3299`.
- **Empty responses** — the API returns `{"list":[...]}` even when empty. Check `data.get("list", [])` not `data["list"]`.
- **Paginated results** — if the API returns more than 50 clients, check `page.next` and iterate. The example API has `page.next: null` for small datasets.
- **Tag IDs may change** — when the user adds/removes discount tiers in the booking system, the tag IDs need updating in the script.

## Example: Tennis School Discount Tiers

For ACE Tennis School (acetennis.ru) on appevent.ru:

| Tag ID | Name | Effect |
|--------|------|--------|
| 21361 | NTRP 3.5+ | -100 руб/ч |
| 21364 | Индивидуальная -100 | -100 руб/ч |
| 21363 | Индивидуальная -200 | -200 руб/ч |
| 21365 | Индивидуальная -300 | -300 руб/ч |
| 10492 | VIP | -300 руб/ч |

Total discount for a client = sum of all their tag discounts.
