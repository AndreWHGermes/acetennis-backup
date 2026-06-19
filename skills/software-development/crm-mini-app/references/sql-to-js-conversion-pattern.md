# SQL Schema to JavaScript Object Model Conversion Pattern

> Pattern documented from session 15.06.2026 — CRM Лестницы core-data.js creation

## When to Use This Pattern

- Converting a 21+ table SQL schema into a JavaScript prototype data layer
- Building realistic test data from real business messages/communications
- Creating a comprehensive object model that preserves foreign key relationships
- Prototyping a CRM/marketplace with complex multi-entity relationships

## The Core Pattern

### 1. Database-First Analysis
Start with the complete domain model:
- 8 core entity types (users, partners, clients, leads, site_visits, measurements, quotes, deals)
- 13 reference tables (materials, services, delivery_zones, etc.)
- 27-step status pipeline
- Role-based data filtering rules
- Financial calculation models (commission splits, margin tracking)

### 2. JavaScript Entity Arrays
Convert each SQL table to a JavaScript array with complete test records:

```javascript
// USERS (all people in system)
const users = [
    {
        id: 1,
        full_name: "Андрей Лестница", 
        phone: "+7 921 408-99-90",
        email: "andrey@spbstairs.info",
        telegram_id: 399924132,
        role_type: "admin",
        is_active: true,
        created_at: "2026-01-15T10:00:00Z"
    },
    // ... 5 more realistic records
];
```

### 3. Foreign Key Integrity
Maintain all FK relationships in the JavaScript model:
- partners.user_id → users.id
- clients.responsible_user_id → users.id  
- deals.client_id → clients.id
- payments.deal_id → deals.id

### 4. Real Business Data
Populate with actual domain knowledge, not generic placeholders:
- Real Russian names and phone numbers
- Actual stair types: "Г-образная с площадкой", "Винтовая металлическая"
- Real materials: "Дуб цельноламельный 40мм", "Сосна срощенно-ламельная 20мм"
- Real addresses: "СПб, Приморский р-н, ул. Камышовая 12"
- Realistic prices: 120,000–700,000 ₽ range
- Business-appropriate sources: "Яндекс Директ", "Рекомендация", "ВКонтакте"

### 5. Domain Constants
Export status pipelines and business rules:

```javascript
const CLIENT_STATUSES = [
    "application", "contact", "scheduled_measurement", 
    "measurement_done", "calculation", "proposal_sent",
    // ... 14 total stages
];

const STATUS_COLORS = {
    application: "#6b7280",      // Grey
    contact: "#3b82f6",          // Blue  
    scheduled_measurement: "#f59e0b", // Yellow
    // ... color per status
};

const PARTNER_ROLES = {
    admin: "Администратор",
    surveyor: "Инженер-замерщик", 
    manufacturer: "Изготовитель",
    // ...
};
```

### 6. Helper Functions
Include data access utilities:

```javascript
const DataUtils = {
    getClient: (id) => clients.find(c => c.id === id),
    getUser: (id) => users.find(u => u.id === id),
    getClientsByStatus: (status) => clients.filter(c => c.status === status),
    getClientsByResponsible: (userId) => clients.filter(c => c.responsible_user_id === userId),
    getUserEarnings: (userId) => payments.filter(p => p.user_id === userId).reduce((sum, p) => sum + p.amount, 0),
    // ...
};
```

## Source Data Integration

### Mining Telegram Groups
Extract real entities from business communications:
- Client names, phone numbers, addresses from work chats  
- Actual project specifications and dimensions
- Partner names and roles from message signatures
- Real timeline patterns (lead → measurement → production)

Example extraction from "Замеры / клиенты БРО" group analysis:
```
Participants identified:
- Андрей (399924132) — администратор, расчёт, КП
- Ирина (6759653158) — замерщик  
- Илья @Lestnici78 (5763935250) — изготовитель (Loft BRO)
- Алексей Партнёр (5644554596) — партнёр, комиссия
- Полина Манагер (1488640290) — менеджер входящих

Sample client data:
- Размеры: 3200×1400×4800мм (высота×ширина×глубина)
- Материалы: дуб, сосна, бук, ясень, металл+стекло
- Цены: 145,000–520,000 ₽ диапазон  
- Адресы: СПб районы + Ленинградская область
```

### Business Logic Validation
Preserve domain-specific calculation rules:
- Material coefficients: Сосна=1.0, Лиственница=1.6, Бук=2.0, Ясень=2.3, Дуб=2.6
- Commission structure: Surveyor 8%, Manager 5%, Admin 15%, Advertising Partner 12%
- Payment stages: Advance/Manufacturing/Delivery/Balance with % splits
- Status progression rules: which roles see which stages

## Implementation Notes

### File Size Management 
- Target: ~35KB final core-data.js file
- Include 6+ realistic records per main entity
- 10+ records for reference tables (materials, services)
- Full comment documentation explaining business context

### Hermes vs Cloud Code Division
- **Hermes writes core-data.js directly** — this is algorithmic data definition
- **Cloud Code handles UI rendering** — HTML/CSS/JS presentation layer  
- Never ask Cloud Code to generate large data arrays — it hits token limits

### Export Pattern
Support both browser and Node.js environments:
```javascript
// Global export for browser
if (typeof window !== 'undefined') {
    window.CRM_DATA = CRM_DATA;
    window.DataUtils = DataUtils;
}

// Node.js export
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { CRM_DATA, DataUtils };
}
```

## Validation Checklist

- [ ] All FK relationships preserved and testable
- [ ] Status pipeline covers complete business process (14+ stages)
- [ ] Real names, addresses, phone numbers (not "John Doe", "123 Main St")  
- [ ] Business calculations work correctly (commissions, material multipliers)
- [ ] Role-based filtering logic implemented
- [ ] Helper functions cover common access patterns
- [ ] File size under 40KB 
- [ ] Both browser and Node.js compatible exports

## Common Pitfalls

1. **Generic placeholder data** — "Client #1", "Test Address" destroys realism
2. **Missing FK integrity** — orphaned records break filtering logic
3. **Incomplete business rules** — missing status colors, role definitions
4. **No domain validation** — phone formats, price ranges, material coefficients
5. **Western-centric naming** — use Russian names for Russian market CRM
6. **Oversimplified relationships** — real business has many-to-many and optional FK links

## Extension Points

When the prototype proves the concept:
- Replace arrays with SQLite/PostgreSQL backend
- Add file upload handling for measurement photos
- Implement real-time status sync via WebSockets
- Add role-based API endpoints with JWT auth
- Create automated commission calculation triggers

## Session Context

This pattern emerged from converting a 21-table SQL specification for a B2B marketplace (стаир manufacturing) into a working JavaScript prototype. Real Telegram group analysis provided authentic business terminology, participant roles, and pricing models that would never appear in generic CRM tutorials.

The resulting core-data.js file serves as both the prototype data layer AND the specification for the production backend — ensuring complete continuity from prototype to implementation.