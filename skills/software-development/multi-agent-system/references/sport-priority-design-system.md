# Sport Priority Design System

Визуальная система, используемая в CRM Sport Priority (sportpriority.com) для спортивных клубов. Применима для клонов/аналогов систем бронирования и записи.

## Brand Colors

| Role | Hex | Usage |
|------|-----|-------|
| Purple (primary) | `#5f498f` | Buttons, active states, gradients |
| Red (accent) | `#d62445` | Gradient partner, badges |
| Gradient | `linear-gradient(135deg, #5f498f, #d62445)` | Header, primary buttons, hero sections |
| Gradient (reverse) | `linear-gradient(to left, #d62445, #5f498f)` | Secondary headers |
| Blue (theme-blue) | `#00aae7` | Alternative accent theme |
| Green (theme-green) | `#22ba6e` | Success states, alternative theme |
| Background | `#e4e8f1` | Page background (light blue-gray) |
| Card background | `#f8fafe` | White card surface |
| Card border | `#edeef0` | Subtle card borders |
| Text primary | `#101113` | Nearly black |
| Text secondary | `#8f99ab` | Muted text |
| Dark theme bg | `#232527` | Dark mode background |
| Dark theme card | `#252729` | Dark mode card surface |

## Typography

- **Font:** [Comfortaa](https://fonts.google.com/specimen/Comfortaa) — Google Font, современный округлый шрифт
- **Variants:** Regular (400) and Bold (700)
- **Usage:** All text, headings, buttons use Comfortaa
- **Fallback:** Roboto, sans-serif
- **Body size:** 13-14px
- **Headings:** 15-24px depending on context

## Layout & Components

### Header
- Fixed top, height 56px
- Gradient background (purple → red)
- Logo + navigation links in white
- Nav links: 13px, white at 0.7 opacity, hover → solid white + 15% white background

### Cards
- Border-radius: 16px
- Box-shadow: `0 2px 12px rgba(0,0,0,0.08)`
- Border: 1px solid `#edeef0`
- Background: `#f8fafe`
- Header: border-bottom 1px solid `#e8ecf0`, padding 16px 20px
- Body: padding 16px 20px

### Buttons
- **Gradient button:** `linear-gradient(135deg, #5f498f, #d62445)`, white text, rounded
- **Outline button:** 2px solid `#5f498f`, purple text, hover → filled purple
- **Icon button:** No background, `#b0b8c4` icon, hover → red

### Form Elements
- Inputs: border 1.5px solid `#dde1e6`, border-radius 10px, padding 10px 14px
- Focus: border-color `#5f498f`
- Labels: 12px, uppercase, letter-spacing 0.5px, `#8f99ab`
- Toggle switches: 44×24px, green when checked

### Calendar / Time Slots
- Calendar grid: 7-column, 4px gap
- Day cells: aspect-ratio 1, border-radius 10px, 13px bold
- Selected day: purple background, white text
- Today: blue border `#00aae7`
- Disabled: `#dde1e6` text
- Time slots: 3-column grid, 8px gap, 13px bold, border 1.5px `#dde1e6`
- Selected time: purple background
- Booked time: `#f0f1f4` background, `#b0b8c4` text

### Equipment Selection
- Full-width clickable cards
- Same styling as time slots
- Selected state: purple background

### Tabs (Mobile App)
- Bottom tab bar, white background
- Selected tab: accent color (`#d62445`), icon + label
- Active indicator on selected tab

### Badges / Status Pills
- Border-radius: 20px
- Confirmed: `#e9f8f1` bg, `#22ba6e` text (green)
- Trial: `#e6f7fd` bg, `#00aae7` text (blue)
- Primary badge: `#5f498f` bg, white text

### FAB (Floating Action Button)
- Positioned bottom-right
- Purple or gradient background
- White icon
- Used for "add" actions in schedule views

## Dark Theme
- Background: `#232527`
- Cards: `#252729`
- Text: white
- Tabs background: `#101113`
- Toggle colors stay the same

## Icon System
- Custom SVG icon font: `sportpriority` (~317KB set of ~1100 icons)
- Icon class prefix: `sp-` (e.g. `sp-schedule`, `sp-profile`)
- Icons are 20-25px in tab bars

## Page Structure (App Routes from APK)

### Client Pages
- **Home** — cards with clubs near you
- **Schedule** — calendar week/daily view
- **Search** — find clubs by name/location/map
- **Profile** — user info, settings, photo
- **Subscriptions** — active passes, purchase history
- **Club Details** — about, coaches, directions, reviews, schedule, rent, subscriptions
- **Cart** — items before checkout
- **Chat** — messages with club
- **Certificates** — gift certificates
- **Events** — club events list
- **Payment confirmation** — after successful payment

### Admin Pages (Web Cabinet at my.sportpriority.com)
- **Dashboard** — today's visits, revenue, occupancy
- **Schedule** — manage time slots, block times
- **Clients** — client database, visit history
- **Trainers** — manage coaches, schedules
- **Reports** — analytics, export

## Derived Design CSS (applicable to any booking system)

```css
:root {
  --color-purple: #5f498f;
  --color-red: #d62445;
  --color-accent: #d62445;
  --color-blue: #00aae7;
  --color-green: #22ba6e;
  --color-bg: #e4e8f1;
  --color-card: #f8fafe;
  --color-card-border: #edeef0;
  --color-text: #101113;
  --color-text-secondary: #8f99ab;
  --color-white: #ffffff;
  --color-gradient: linear-gradient(135deg, #5f498f, #d62445);
  --font: 'Comfortaa', 'Roboto', sans-serif;
  --shadow: 0 2px 12px rgba(0,0,0,0.08);
  --radius: 16px;
  --radius-sm: 10px;
}
```

## Source
- Extracted from Sport Priority Android app APK v4.5.3 (com.sportpriority.app)
- Backend: `api.sportpriority.com/v1/` (closed, commercial)
- Web app: `my.sportpriority.com`
- Main site: `sportpriority.com`
