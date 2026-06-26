# Marketplace Infrastructure Research (June 2026)

Research done for Andrey's request to build a marketplace analytics + warehouse management system for 2 Ozon + 2 Wildberries accounts.

## Key Finding: BormoStats — Best Open-Source Marketplace Analytics

**The only open-source product approaching MPStats/SelSup level for WB + Ozon.**

- **GitHub:** https://github.com/Bormotoon/BormoStats
- **License:** MIT (free, self-hosted)
- **Stack:** Python 3.14 + FastAPI + React 19 + ClickHouse + Celery + Redis + Docker
- **Language:** Russian + English (fully bilingual)
- **Status:** 128 commits, active development (updated daily), CI/CD, tests
- **Deploy:** `make up` (Docker Compose, one command)

### Features (vs Commercial Tools)

| Feature | BormoStats | MPStats (6 495/mo) | SelSup (4 500/mo) |
|---------|-----------|-------------------|-------------------|
| Automated data collection | ✅ WB+Ozon | ✅ | ✅ |
| Multi-account (4+ stores) | ✅ | ✅ | ✅ |
| Sales analytics | ✅ P&L, daily trends | ✅ 15 tools | ✅ P&L, unit-econ |
| Stock analytics | ✅ warehouse breakdown | ✅ | ✅ |
| Conversion funnel | ✅ views→cart→orders | ✅ | ❌ not shown |
| Ad analytics (ACOS, ROMI) | ✅ | ✅ | ❌ not shown |
| Bidder (auto bid mgmt) | ✅ WB+Ozon | ✅ | ❌ |
| Repricer (dynamic pricing) | ✅ | ❌ | ❌ |
| ABC/XYZ analysis | ✅ | ✅ | ✅ |
| PIM (product enrichment) | ✅ SEO, AI desc | ✅ | ✅ |
| Metabase BI (custom SQL) | ✅ built-in | ❌ | ❌ |
| Telegram alerts | ✅ YAML rules | ❌ | ❌ |
| **Warehouse management** | ❌ | ❌ | ✅ |
| **Picking/packing/shipping** | ❌ | ❌ | ✅ |
| **Worker task generation** | ❌ | ❌ | ✅ |
| **Cheerful ZNAK marking** | ❌ | ❌ | ✅ |
| **1C integration** | ❌ webhooks only | ❌ | ✅ |
| **Label printing** | ❌ | ❌ | ✅ |
| **Price** | **0 RUB (self-hosted)** | 6 495 RUB/mo | 1 800-13 500 RUB/mo |

### What BormoStats Does NOT Cover (gaps to fill)

1. **Warehouse management** — no inventory tracking for own warehouse
2. **Picking/packing tasks** — no worker task generation
3. **Label printing** — no Brother/Zebra printer integration
4. **Marking (Cheerful ZNAK)** — no barcode/marking support

These gaps can be filled by:
- **Sentry WMS** (Python/Flask/React WMS with picking, packing, shipping)
- **brother_ql** (692★ Python driver for Brother QL thermal printers)
- Custom connector modules

## Commercial Tool Analysis

### SelSup (selsup.ru) — RECOMMENDED COMMERCIAL OPTION

- **Price:** 1 800 RUB/mo (Start) to 13 500 RUB/mo (Premium)
- **Covers EVERYTHING:** analytics + warehouse + picking + marking + 1C + PIM
- **Multi-account:** yes (4 stores)
- **Worker interface:** built-in warehouse worker terminal
- **Mobile app:** Android + iOS
- **Best for:** business that wants ONE system covering all needs, no DIY

### MPStats (mpstats.io)

- **Price:** 6 495 RUB/mo
- **Strengths:** deepest analytics (15 tools), ad management, Chrome extension (300k users), AI for cards, A/B testing
- **Weaknesses:** no warehouse, no picking, no 1C integration
- **Best for:** analytics-heavy businesses that use separate WMS/ERP

### SellerFox (sellerden.ru)

- **Price:** Free
- **Type:** External analytics only (competitor monitoring, trends, niches)
- **Cannot use for:** internal analytics, warehouse, supply management

### Shopstat (shopstat.ru)

- **Price:** Free (with paid add-ons)
- **Type:** External + basic internal analytics
- **350k+ users, authorized WB service**
- **Limitation:** no warehouse, no picking

## Architecture Decision (Revised)

**Initial approach (before full research):** Buy MPStats subscription (6 495 RUB/mo)

**After full commercial + OSS research, recommended approach:**

### Option A: Hybrid (RECOMMENDED)
**Cost: 0-4 500 RUB/mo depending on choice**
1. **BormoStats** (free, MIT) — analytics, bidder, repricer, PIM, Telegram alerts
2. **Custom warehouse module** — lightweight SQLite/PostgreSQL for stock tracking + picking tasks for the warehouse worker
3. **Sentry WMS** if warehouse needs grow — full WMS with mobile app

### Option B: Pure Commercial (if budget allows)
**Cost: 4 500 RUB/mo (Business PRO)**
- **SelSup** — covers everything: analytics + warehouse + picking + marking + 1C
- No DIY, no maintenance, support included

### Option C: Full DIY
**Cost: dev time only (2-3 months)**
- Sentry WMS + OzonAPI + wb-api + brother_ql
- Custom analytics dashboard
- Full control but significant dev time

## Multi-Account Structure
- Ozon Account 1 (Client ID + API Key)
- Ozon Account 2 (Client ID + API Key)
- Wildberries Account 1 (API Token)
- Wildberries Account 2 (API Token)

Each account = separate "channel" in whichever system is chosen.

## API Client Libraries (for custom connectors)

### Ozon
- **a-ulianov/OzonAPI** (27★, MIT, Python) — async, pydantic, multi-account. RECOMMENDED.
- https://github.com/a-ulianov/OzonAPI

### Wildberries
- **artanador/wb-api** (9★, Python) — SDK for WB Seller API. Updated June 2026. RECOMMENDED.
- https://github.com/artanador/wb-api

### Universal AI Layer
- **ilyautov/marketplaces-mcp-ru** (2★, MIT, Python) — MCP server for both WB+Ozon. 793 methods. Can connect to Claude/Codex/ChatGPT.
- https://github.com/ilyautov/marketplaces-mcp-ru

### Label Printing
- **brother_ql** (692★, Python) — thermal label printer driver (Brother QL series)
- **zebra_day** (17★, Python) — Zebra ZPL printer library

## Dashboard (port 8097)

A lightweight FastAPI + Chart.js dashboard was built for quick data visualization. See `references/marketplace-dashboard-architecture.md` for API spec. This is intended as a temporary layer until BormoStats or SelSup is deployed with real data.
