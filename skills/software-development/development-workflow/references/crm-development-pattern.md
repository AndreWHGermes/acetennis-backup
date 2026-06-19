# Marketplace Development Pattern (Лесницы)

> Updated 2026-06-12 — evolved from CRM Mini App to Marketplace model

## Core Distinction: CRM vs Marketplace

| Aspect | CRM (old model) | Marketplace (current model) |
|--------|-----------------|---------------------------|
| **Roles** | Admin, Manager, Surveyor, Manufacturer, Partner | Admin, Surveyor, Manufacturer, Client |
| **Manager** | Human role with interface | **Automated** by AI agent/bot |
| **Client** | Just a data record | Has a **portal** — logs in by phone, sees own order |
| **Commission** | Fixed % of sale price | **Margin model**: client_price - manufacturer_bid - commissions = platform profit |
| **Manufacturer pricing** | Sees sale price | **HIDDEN** — sees anonymous spec, bids own price |
| **Data model** | Employee management | Multi-sided platform with tenders |

## Three-Role Architecture (Current MVP)

The system has exactly 3 human roles + 1 client portal:

### 1. Administrator (👑) — platform owner
- Sees ALL clients, deals, finances
- Manages partners (roles, commissions)
- Assigns orders to manufacturers manually (for now)
- Full kanban + table + finance dashboard

### 2. Surveyor (📐) — external partner
- Gets tasks assigned by system
- Visits client, measures, photographs
- Enters dimensions into system
- Sees only their own clients (stages application → contract)
- Has profile with balance: earned / in-work / expected

### 3. Manufacturer (🏭) — external partner
- Gets anonymous specifications (no client contacts, no sale price)
- Bids their price (future: anonymous bidding system)
- After selection: sees full client data
- Sees only clients at contract → completed stages
- **Client contacts locked** until status >= contract
- Has profile with balance + commission rate

### 4. Client Portal (👤)
- Logs in by phone number
- Sees ONLY their own order
- 14-stage pipeline visualization
- Documents tab
- Support chat placeholder

## File Structure

```
v3/
├── core-data.js    # Data: entities, statuses, test records
├── index.js        # Logic: all JS functions, state management
├── index.html      # Presentation: HTML + CSS
```

For larger projects with >3 roles, use **multi-page** structure (separate HTML per role) with shared core-data.js.

## Directory for Project Files

Develop in: `/opt/data/stairs-miniapp/v3/`

## Setup

1. Hermes writes core-data.js directly via write_file
2. Hermes writes first index.html + index.js draft
3. Delegate patching to Cloud Code (one function at a time)
4. Deploy as Docker container on host:
   ```bash
   docker cp hermes-gateway:/opt/data/stairs-miniapp/v3/*.html /root/project/
   docker cp hermes-gateway:/opt/data/stairs-miniapp/v3/*.js /root/project/
   docker cp hermes-gateway:/opt/data/stairs-miniapp/v3/*.js /root/project/
   chmod 644 /root/project/*
   docker build -t stairs-crm /root/project/
   docker run -d --name stairs-crm --network stairs_net -p 8086:80 stairs-crm
   ```

Register in Caddy:
```
app.spbstairs.info { reverse_proxy 127.0.0.1:8086 }
caddy reload
```

## User Preferences (Андрей)

- Light theme for business tools (dark theme rejected for CRM)
- Mobile-first (all field workers use phones)
- Multi-page over single-page ("ты как будто делаешь одностраничный сайт а нужно многостраничную структуру")
- Research existing platforms before building ("давай не будем фантазировать")
- No manager role in UI (automated by agent)
- Three-role architecture: admin, surveyor, manufacturer
- Client enters by phone number, not user account
- No reinvention — adapt existing patterns
