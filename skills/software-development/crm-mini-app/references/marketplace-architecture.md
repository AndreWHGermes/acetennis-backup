# Marketplace Architecture for Order-Based Business (Stairs)

> Emerged from session 2026-06-12. The business model evolved from "CRM with employees" to "multi-sided marketplace for custom orders."

## Core Concept

This is NOT an employer-employee CRM. It's a **B2B marketplace** where:
- **Client** places an order (custom staircase)
- **Partners** (surveyors, manufacturers) fulfill parts of the order
- **AI Agent** (bot) replaces the manager role — handles leads, assigns surveyors, runs bidding
- **System Owner** (platform creator) configures commissions, manages partners, collects platform margin

## Full Order Flow

```
1. LEAD GENERATION
   Client discovers the platform (site/ad/referral) → leaves a contact
   ↓
2. INITIAL CONTACT (Agent)
   AI bot calls/chats with client, explains process, collects basic info
   ↓
3. CLIENT PATH (two options):
   ┌──────────────────────────┐
   │ OPTION A: Self-service   │  OPTION B: Surveyor visit
   │ Client fills dimensions  │  Agent assigns surveyor
   │ uploads photos online    │  Surveyor visits, measures
   │ system calculates CP     │  enters dimensions, calculates
   └──────────┬───────────────┘
              │
              ▼
4. QUOTE APPROVED
   Client agrees on price and specification
   ↓
5. ANONYMOUS BIDDING ⭐ (key marketplace mechanic)
   System sends anonymous specification to ALL active manufacturers:
   - NO client name/phone/address
   - NO sale price
   - Only: dimensions, material, type, configuration, deadline
   Each manufacturer bids their price
   ↓
6. SELECTION
   System (or client) selects best bid (price + timeline + quality)
   ↓
7. CONTRACT
   Client signs contract with selected manufacturer
   Manufacturer now sees full client contact info
   Client pays advance to manufacturer
   ↓
8. MANUFACTURING
   Manufacturer produces. Manufacturer pays commission % to system.
   ↓
9. SYSTEM DISTRIBUTES COMMISSIONS
   System distributes:
   - Surveyor's % (of client price)
   - Agent's % (of client price)
   - System owner keeps the margin:
     margin = client_price - manufacturer_bid - surveyor_commission - agent_commission
   ↓
10. DELIVERY + INSTALLATION
11. FINAL PAYMENT
12. COMPLETED
```

## Financial Model (Example)

```
Client price:                        400 000 ₽
Manufacturer bid:                    250 000 ₽
──────────────────────────────────────────
System margin:                       150 000 ₽
  - Surveyor commission (5% of 400k):  -20 000 ₽
  - Agent commission (3% of 400k):     -12 000 ₽
──────────────────────────────────────────
System owner profit:                  118 000 ₽
```

**Key principle:** The manufacturer NEVER knows the client price. The client NEVER knows the manufacturer's cost. Only the system owner sees both numbers.

## Partner Balance States

Each partner profile shows 3 distinct balance states:

| State | Label | Meaning |
|-------|-------|---------|
| `earned` | Заработано | Completed deals, paid out |
| `inWork` | В работе | Active deals, frozen until completion |
| `expected` | Ожидается | Confirmed future payments (signed contracts) |

Never merge these into one number — the user needs to see the breakdown.

## Client Portal

The client logs in by PHONE NUMBER (not a user account). They see:

1. **My Order** — big visual 14-stage pipeline scale with current stage marked
2. **Documents** — CP, contract, delivery act, installation act
3. **Support** — chat with AI agent (placeholder)

The client NEVER sees:
- Other clients
- Other people's finances
- Manufacturer names/contacts
- System internals

## UI Entry Screen (4 roles only)

```
┌──────────────────────────────┐
│        🪜 Лестницы           │
│   Маркетплейс заказов        │
│        Выберите роль         │
│                              │
│  👑 Администратор            │
│     Управление системой       │
│                              │
│  📐 Инженер-замерщик         │
│     Выезды, замеры, расчёты  │
│                              │
│  🏭 Изготовитель             │
│     Производство, монтаж     │
│                              │
│  👤 Клиент                   │
│     Мой заказ, статус        │
└──────────────────────────────┘
```

Note: NO "Manager" role — the agent automates that function.
