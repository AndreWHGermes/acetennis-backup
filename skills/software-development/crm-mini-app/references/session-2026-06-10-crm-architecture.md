# CRM Mini App — Session Notes (10 June 2026)

## Architecture Evolution

### Initial state (dark theme, desktop)
- Dark theme (`#1a1a2e` background)
- Desktop-first layout (full sidebar, full-width table)
- Single interface for all roles
- User said: "общая концепция нравится, но нужны доработки"

### Iteration 1: Light theme + mobile-first + three roles
User requested:
- **White/light background** for business tool
- **Phone screen format** (mobile-first, ~390px)
- **Surveyor interface** — only their clients, dimensions input + calculator
- **Manager interface** — all clients, new lead creation
- **Manufacturer interface** — production clients, document links, dynamic price list
- **Calculator tied to client card** — not standalone
- **Documents + prices** in manufacturer card

Delivered: `/opt/data/stairs-miniapp/v2/index.html` (light theme, mobile, three roles, inline calculator)

### Key architectural decisions
1. **Separate supergroups per role** — surveyors and manufacturers NEVER in the same group
2. **Each participant communicates with the SYSTEM** — not with each other
3. **@GermesMCP_bot is NOT involved** in project bots
4. **Calculator saves into client card** — dimensions persist in the client record
5. **Price list is dynamic and editable** inline in manufacturer card
6. **Documents are links** (contract template, drawing, approval, photos)

### Three-role data scope
| Role | Sees | Stages |
|------|------|--------|
| Manager | All clients | All |
| Surveyor | Assigned only | Lead → Contact → Measurement |
| Manufacturer | Production only | Production → Delivery → Completed |

### Business process flow (approved)
Lid (incoming call → manager creates) → Surveyor visits, enters dimensions → Calculator runs → KP generated → Manager selects option → Sent to client → Production → Delivery

### Light theme specification
- Background: `#f5f6fa`, cards: `#ffffff` with `#e8e8ee` borders
- Text: `#1a1a2e` (dark), secondary: `#888`
- Accent/buttons: `#1a1a2e` (dark slate)
- Status colors per stage (gray/blue/yellow/orange/blue/green/dark-green)
- Input fields: `#f8f9fb` background, `#e8e8ee` borders
- Modals: bottom-sheet style with rounded top corners, drag handle
- Tab bar at bottom: Клиенты / Канбан / Настройки
- Role switcher at top: segmented control

### Prototype paths
- v1 (dark, desktop): `/opt/data/stairs-miniapp/index.html`
- v2 (light, mobile, roles): `/opt/data/stairs-miniapp/v2/index.html`
- Server: `127.0.0.1:8765` (v2)
