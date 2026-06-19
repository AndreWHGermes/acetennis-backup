# UX Audit — Stairs CRM v4 (app.spbstairs.info)

Conducted 14.06.2026 across all 5 pages + 6 roles. Methodology: browser_navigate + browser_vision (screenshot) + browser_console (JS errors) + interactive testing of every tab/button/modal.

## Page-by-Page Findings

### 1. Entry Screen (index.html)
| Issue | Prio | Fix |
|-------|------|-----|
| No loading animation on role click (user taps, nothing happens for 300ms) | 🟡 | Add onclick spinner/transition |
| "Маркетплейс заказов на лестницы" — too long, wraps on 390px | 🟢 | Shorten to "Маркетплейс" or remove subtitle |

**Status: ✅ Good.** Clean role cards with colored icons, clear hierarchy.

### 2. Admin Dashboard (admin.html)
| Issue | Prio | Fix |
|-------|------|-----|
| **5 tab items in top nav** overflow on mobile (390px: ~78px per tab = 390px total, text clips) | 🔴 | Merge Финансы+Команда into one "Управление" tab → 4 tabs |
| **FAB button position** — 84px from bottom, botnav starts at ~55px, only 29px gap | 🟡 | `bottom: calc(72px + env(safe-area-inset-bottom))` |
| **No client editing** in modal — can't change phone/address/budget | 🔴 | Add editable inputs + save button to client modal |
| **No sales chart/timeline** — dashboard only shows static numbers | 🟡 | Add a simple CSS bar chart or mini sparkline |
| **Team tab is read-only** — can't change roles or commissions | 🟡 | Add inline dropdown for role, input for commission% |
| **No delete lead** — created leads can only be moved forward, never removed | 🟡 | Add "Удалить" with confirmation |
| **No pre-filled source** in lead form — user retypes "Яндекс" every time | 🟢 | Add a `<select>` with common sources: Яндекс, ВК, Авито, Сарафанное радио, Рекомендация |

### 3. Surveyor (surveyor.html)
| Issue | Prio | Fix |
|-------|------|-----|
| **Grammar:** "1 замера сегодня" — should be "1 замер сегодня" | 🟢 | Pluralize: `count === 1 ? 'замер' : 'замеров'` |
| **No sorting** — clients appear in data creation order, not by urgency | 🟡 | Sort by status: scheduled_measurement first, then contact, then application |
| **No "выехал на объект" status** — surveyor can't signal they're en route | 🔴 | Add a "Я выехал" button that sets status to a sub-stage or adds a note |
| **No photo upload** in measurement modal | 🔴 | Add `<input type="file" accept="image/*">` — even if just to data URL |
| **No skip measurement button** — when client isn't ready, surveyor can't mark "will do later" | 🟢 | Add "Замер позже" that adds a follow-up task |
| **Calendar is a text list** — no date grid or week view | 🟡 | Replace with a simple 7-day calendar grid layout |
| **FAB is on admin only** — surveyor can't quickly add a new client from their own page | 🟡 | Add FAB to surveyor too for creating follow-up notes |
| **No map integration** — surveyor needs to copy-paste address into maps app | 🟡 | Add "📍 Открыть в картах" link: `https://yandex.ru/maps/?text=...` |

### 4. Manufacturer (manufacturer.html)
| Issue | Prio | Fix |
|-------|------|-----|
| **Only 2 bottom nav items** — looks empty | 🟢 | Add "📅 Календарь" + "📁 Архив" to fill to 4 items |
| **No photo upload** for completed work | 🔴 | Add file input: "📸 Фото готовой работы" |
| **No deadline per order** — manufacturer doesn't know when it's due | 🟡 | Add deadline field in deal data, show as "⏰ до 20.06" on card |
| **No search/filter** — with 10+ orders, scrolling is inefficient | 🟡 | Add search input + status filter |
| **No click-to-call** — phone shown only in modal, not tappable | 🟡 | `<a href="tel:+7...">` |
| **No way to mark "отгружено"** — only "Вперёд →" moves through fixed statuses | 🟡 | Add a quick-status button row: "Отгружено" / "Монтаж завершён" |
| **Profile shows zero earnings** — because manufacturer gets no payments in test data | 🟡 | Add a "расчётная" (estimated) section showing in-progress deal values |

### 5. Client Portal (client.html)
| Issue | Prio | Fix |
|-------|------|-----|
| **Status dots are TINY** — 14 circles at 20px with 8px text | 🔴 | Replace with: horizontal pill-like stages, or vertical timeline with text labels |
| **No "назад" button** after login — can't change phone number | 🟡 | Add a "🔄 Другой номер" link above the first card |
| **Phone not clickable** — no tel: link, user must memorize and dial manually | 🟡 | `<a href="tel:+7...">` everywhere |
| **No photos of staircase examples** — client sees only text specs | 🔴 | Add a "📸 Примеры наших работ" section with stock staircase photos |
| **Prepayment status desync** — deal has prepayment_amount=154000 but shows "⏳ Ожидается" | 🔴 | Compute status from actual payments: `deals.filter(p => p.deal_id === d.id && p.is_paid).length > 0 ? '✅ Оплачено' : '⏳ Ожидается'` |
| **No next-step date** — client doesn't know what happens next or when | 🟡 | Add "📅 Следующий этап: Монтаж, 22 июня" from deal's timeline |
| **No push notification mockup** — client has to actively check the page | 🟢 | Add a note: "Отслеживайте статус — мы уведомим вас в Telegram" |
| **Progress bar at 69% is confusing** — 69% of what? 9 of 13 stages done? | 🟡 | Show "9 из 13 этапов" next to percentage |

## Cross-Cutting Issues (All Pages)
| Issue | Prio | Fix |
|-------|------|-----|
| **No loading states** — all data is synchronous, empty states show nothing | 🟡 | Show "Загрузка..." or skeleton cards |
| **No offline indicator** — if page loads but data doesn't, no message shown | 🟡 | Show "⚠️ Нет соединения" banner |
| **No empty states** — "Нет клиентов" / "Нет заказов" screens missing | 🟡 | Check array length, show friendly empty state |
| **No swipe gestures** — only taps/clicks, no swipe-to-action | 🟢 | Future consideration for mobile-native feel |
| **No haptic feedback** — all interactions are silent | 🟢 | Future: `navigator.vibrate(10)` on button taps |

## Priority Roadmap

### 🔴 Do Now
1. Edit client in admin modal (phone/address)
2. Photo upload in surveyor + manufacturer
3. Client status dots → vertical timeline or horizontal pills
4. Prepayment sync with actual payment data
5. Survéyor "выехал" status

### 🟡 Do Next
6. Tab nav: 5→4 (merge Finance+Team → Settings)
7. Client sort by urgency in surveyor
8. Sortable/filterable order list in manufacturer
9. Calendar with date grid
10. Empty states + loading indicators
11. tel: links on all phone numbers
12. FAB on surveyor page

### 🟢 Polish
13. Grammar fix ("1 замера")
14. Sparse bottom nav (manufacturer)
15. Pre-filled lead source dropdown
16. Loading animation on entry screen
17. Map links in surveyor
