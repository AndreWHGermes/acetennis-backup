# CRM Data Relationship Patterns (AmoCRM / Bitrix24)

The user asked to study how AmoCRM and Bitrix24 structure relationships between entities (windows, connections, linked entities) so the stairs CRM can follow similar patterns.

## Core Relationship Model in Modern CRMs

Both AmoCRM and Bitrix24 follow a **linked-entity model** where a central "deal/lead" record connects to multiple related entities through **many-to-many relationships with context**.

### AmoCRM Entity Model

```
Lead/Contact/Company ──┬── Deal (main transaction)
                       ├── Task (action items with deadline + assignee)
                       ├── Event/History (calls, emails, meetings, notes — chronological)
                       ├── Custom Fields (user-defined: dimensions, material, stair type)
                       ├── Catalog Elements (products/services with quantity + price)
                       ├── Segments/Tags (filterable labels)
                       └── Linked Entities (any other entity in the system via links API)
```

**Key pattern:** AmoCRM has **no fixed schema** for entities. Everything is a lead/contact/company with custom fields. Relationships are created via the **links API** — any entity can link to any other entity.

**Relationship directions:**
- 1:M — one deal has many tasks, events, catalog elements
- M:N — contacts ↔ companies, deals ↔ contacts (multiple contacts per deal)
- **Bidirectional links** — the link object stores metadata: `{from_entity, to_entity, link_type, created_at}`

### Bitrix24 Entity Model

```
CRM ──┬── Lead (raw inquiry)
      ├── Contact (person)
      ├── Company (organization)
      ├── Deal (transaction, linked to contact/company)
      ├── Invoice (financial document from deal)
      ├── Quote (proposal from deal)
      ├── Product Catalog (items, prices, properties)
      ├── Activity (call, email, meeting, task — on timeline)
      └── Smart Process (custom entity type, user-defined schema)
```

**Key pattern:** Bitrix24 is more structured — separate entity types for different business objects, but **Smart Processes** allow creating ANY custom entity type with ANY fields. Smart Processes can be linked to each other and to standard CRM entities.

**Smart Process = mini-CRM within CRM** — define your own fields, stages (pipeline), permissions, automation rules. This is how you'd build "Stair Order" as a custom entity.

## Applicable Patterns for Stairs CRM

Based on these reference systems, the stairs CRM entity graph should be:

```
Client (Lead/Contact hybrid)
  │
  ├── Deal (one active deal per client)
  │   ├── Stair Specification (custom fields table — dimensions, material, type)
  │   ├── Deal Finance (payment stages, commission splits)
  │   ├── Payments (actual money movements)
  │   ├── Documents (KP, contract, acts, photos — linked by type)
  │   ├── Events/History (status changes, calls, visits — timeline)
  │   ├── Tasks (measurement, production, delivery — with assignee + deadline)
  │   └── Linked Notes (free-form comments per client or per deal)
  │
  └── Contact Info (phone, address, telegram — shared across deals if repeat client)
```

**Relationship management ideas from AmoCRM:**
1. **Timeline/Feed** — all events per client in reverse-chronological order (calls, visits, status changes, payment received). One scrollable feed.
2. **Quick-linked entities** — from any client card, one-tap to create: task, document, payment, note. Like AmoCRM's "+" floating button.
3. **Tag-based filtering** — AmoCRM-style tags for client source, urgency, material type. Multi-select filter.
4. **Kanban per pipeline stage** — like AmoCRM's funnel view: each column = status, cards = clients. Horizontal scroll.
5. **Bidirectional links** — if a task is created from a client card, clicking the task shows "Opened from: Client Name" and clicking the client card shows "Open tasks: [task count]"

**Additional features from Bitrix24 that apply:**
1. **Repeating clients** — Bitrix24 separates Contact and Deal. A client can have multiple deals (different staircases for different properties). Each deal has its own lifecycle independent of the client.
2. **Product catalog** — Bitrix24 has a catalog of products/services with standard prices. For stairs: predefine material prices, equipment packages, optional services. Select from catalog when building a quote.
3. **Smart Process as "Measurement"** — create a custom entity "Measurement" with fields: date, surveyor, dimensions (H/W/L), photos (up to 10), notes. Linked 1:1 to Deal. This enforces that every approved deal has a completed measurement record.
4. **Activity planning with deadline** — each "next step" is a concrete activity with a date. The system alerts when overdue.
5. **Role-based entity visibility** — Bitrix24 restricts what roles see which entity types. Surveyor sees only Measurement + their Tasks. Manufacturer sees Quote + Production Tasks.

## Implementation Notes

For the current prototype (phase 1), all relationships are simulated via JS array joins (FK fields). For production, the relationships above map naturally to:

- **SQL (PostgreSQL):** foreign keys + join tables for M:N
- **API endpoints:** `/api/clients/:id/deals`, `/api/deals/:id/events`, etc.
- **Frontend:** each entity gets a card/modal with tabs for its linked entities
