# Service / Rental Landing Page — Compact Interactive Pattern

For one-off service landing pages: equipment rental, event services, consultancies.
Mobile-first, dark or light theme, designed to convert visitors into leads.

This is the **service/rental counterpart** to `rapid-event-landing.md` (which covers
temporary event info sites like group trips). Use the appropriate pattern based on
whether you're promoting a **service** or coordinating an **event**.

## When to Use This Pattern

- Equipment/robot rental (robot dog, photo booth, audiovisual)
- Event services (animation, DJ, catering)
- Consultancy bookings
- Any page with: tariffs/pricing → features → FAQ → contact CTA

## Page Structure (in order)

1. **Hero** — badge + headline + price indicator + 2 CTA buttons
2. **Stats Row** — 4-column credibility metrics (model name, events count, delivery, docs)
3. **Tariffs** — 3-column pricing cards with hit tag on bestseller
4. **Use Cases** — 4-column grid (who this is for: birthdays, corporate, weddings, etc.)
5. **Features / Advantages** — 2-column icon+text grid (safety, branding, official docs, delivery)
6. **Gallery** — horizontal scroll strip (photos + video thumbnails)
7. **About Operator** — 2-column: who you are + collaboration offer
8. **FAQ** — clickable accordion for common questions
9. **Contact** — centered card with phone, Telegram link, booking CTA
10. **CTA Footer** — full-width gradient banner with final call to action

## Section Spacing

```css
section { padding:40px 0; }
@media(max-width:768px) { section { padding:30px 0; } }
```

Tighter than event sites (40px vs 60px) — service pages should be scannable, not leisurely.

## Tariff Card Pattern

```html
<div class="tariff-grid">
  <div class="tariff-card">
    <div class="icon">🚀</div>
    <h3>Шоу-старт</h3>
    <div class="duration">30 минут</div>
    <div class="price-big">6 000 ₽</div>
    <ul>
      <li>Показательное выступление</li>
      <li>Танцы под музыку</li>
    </ul>
  </div>
  <div class="tariff-card hit">
    <div class="hit-tag">ХИТ</div>
    <div class="icon">🎮</div>
    <h3>Интерактив</h3>
    <div class="duration">1 час</div>
    <div class="price-big">10 000 ₽</div>
    <ul>...</ul>
  </div>
  <div class="tariff-card">
    <div class="icon">🏆</div>
    <h3>Кибер-Турнир</h3>
    <div class="duration">2 часа</div>
    <div class="price-big">16 000 ₽</div>
    <ul>...</ul>
  </div>
</div>
```

### Tariff Card CSS Key
```css
.tariff-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:16px; }
@media(max-width:768px) { .tariff-grid { grid-template-columns:1fr; } }
.tariff-card { background:var(--surface); border-radius:var(--radius-md); padding:24px;
  border:1px solid var(--border); box-shadow:var(--shadow-card); position:relative; overflow:hidden; }
.tariff-card::before { content:''; position:absolute; top:0; left:0; right:0; height:3px;
  background:var(--gradient-btn); opacity:0; transition:opacity .3s; }
.tariff-card:hover { transform:translateY(-4px); border-color:rgba(0,240,255,.3);
  box-shadow:var(--shadow-hover); }
.tariff-card:hover::before { opacity:1; }
.tariff-card.hit::before { opacity:1; }
.tariff-card.hit { border-color:rgba(255,187,0,.3); }
.tariff-card .hit-tag { position:absolute; top:12px; right:12px;
  background:var(--accent); color:#000; font-size:9px; font-weight:800;
  padding:3px 10px; border-radius:50px; text-transform:uppercase; letter-spacing:.5px; }
.tariff-card .price-big { font-size:28px; font-weight:800; font-family:'Space Grotesk',monospace;
  color:var(--accent); margin-bottom:10px; }
.tariff-card ul li { font-size:13px; color:var(--subtext); padding:4px 0;
  padding-left:20px; position:relative; line-height:1.5; }
.tariff-card ul li::before { content:'▸'; position:absolute; left:0; color:var(--primary); }
```

## Use Cases Grid (4-column)

```css
.event-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; }
@media(max-width:768px) { .event-grid { grid-template-columns:repeat(2,1fr); } }
.event-card { background:var(--surface); border:1px solid var(--border);
  border-radius:var(--radius-sm); padding:20px 16px; text-align:center; transition:all .3s; }
.event-card:hover { transform:translateY(-3px); border-color:rgba(255,61,255,.3);
  box-shadow:var(--shadow-hover); }
.event-card .emoji { font-size:32px; display:block; margin-bottom:8px; }
.event-card h4 { font-size:13px; font-weight:700; margin-bottom:3px; }
.event-card p { font-size:11px; color:var(--subtext); line-height:1.5; }
```

## Features Grid (2-column)

```css
.features-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:12px; }
@media(max-width:768px) { .features-grid { grid-template-columns:1fr; } }
.feature-item { display:flex; align-items:flex-start; gap:12px;
  background:var(--surface); border-radius:var(--radius-sm); padding:16px;
  border:1px solid var(--border); }
.feature-item .icon { font-size:20px; flex-shrink:0; margin-top:2px; }
.feature-item h4 { font-size:13px; font-weight:700; margin-bottom:2px; }
.feature-item p { font-size:12px; color:var(--subtext); line-height:1.5; }
```

## Gallery Strip (horizontal scroll)

```css
.gallery-strip { display:flex; gap:12px; overflow-x:auto; scroll-snap-type:x mandatory;
  padding-bottom:10px; -webkit-overflow-scrolling:touch; }
.gallery-strip img { width:280px; aspect-ratio:4/3; object-fit:cover;
  border-radius:var(--radius-md); box-shadow:var(--shadow-card);
  cursor:pointer; scroll-snap-align:start; flex-shrink:0; transition:transform .3s; }
.gallery-strip img:hover { transform:scale(1.03); }
```

## FAQ Accordion

```javascript
// Toggle with onclick on each item:
// <div class="faq-item" onclick="this.classList.toggle('open')">
```

```css
.faq-item { background:var(--surface); border:1px solid var(--border);
  border-radius:var(--radius-sm); padding:16px 20px; margin-bottom:8px; cursor:pointer; }
.faq-item:hover { border-color:rgba(0,240,255,.2); }
.faq-item .q { font-size:14px; font-weight:700; display:flex;
  justify-content:space-between; align-items:center; }
.faq-item .q .arrow { transition:transform .3s; color:var(--primary); }
.faq-item.open .q .arrow { transform:rotate(180deg); }
.faq-item .a { font-size:13px; color:var(--subtext); line-height:1.7;
  margin-top:10px; display:none; }
.faq-item.open .a { display:block; }
```

## Contact Block (centered card)

```html
<div class="contact-block">
  <div style="font-size:12px;color:var(--subtext);font-weight:600;">📞 Андрей — оператор</div>
  <div class="phone">8 921 408-99-90</div>
  <div class="phone-sub">Звоните или пишите в Telegram</div>
  <a href="https://t.me/mrAndrez" target="_blank" class="btn-primary">💬 Написать в Telegram</a>
</div>
```

```css
.contact-block { background:var(--surface); border:1px solid var(--border);
  border-radius:var(--radius-lg); padding:32px; text-align:center;
  max-width:520px; margin:0 auto; }
.contact-block .phone { font-size:28px; font-weight:800;
  font-family:'Space Grotesk',monospace; color:var(--primary);
  margin:12px 0 6px; letter-spacing:1px; }
```

## Anti-patterns to Avoid

- ❌ **No map on a service landing page** — maps belong on event info pages, not service pages
- ❌ **No schedule/timeline** — service pages use tariffs, not hour-by-hour plans
- ❌ **No participants list** — service pages are about selling, not coordinating a group
- ❌ **Skipping the FAQ** — removes the #1 objection-killer for service pages
- ❌ **Hiding the price** — price indicators in the hero build trust and pre-qualify leads
- ❌ **One-size-fits-all pricing** — always offer 2-3 tiers with a "hit" middle option
- ❌ **No phone number** — service bookings need a clickable call or message CTA

## ⚠️ CRITICAL: This Is a Starting Pattern, NOT a Production Template

**Do NOT reuse this exact block order across multiple projects.** The user rejected three
consecutive sites (Саблинские пещеры, ROBO DOG v1 dark, ROBO DOG v2 Notion) because they
all shared this same skeleton with only color changes. Users notice structural repetition
immediately.

**Before building a service/rental site:**
1. Run Scout to find 5+ real competitor sites in the same industry
2. Study what makes EACH site structurally unique (not just their colors)
3. Create a DESIGN.md with non-template structural decisions (centered pill header,
   hero with image-as-center not side-by-side, diagonal cascades, overlapping decks)
4. Build from the spec, not from this pattern

Full methodology: `references/competitor-driven-design.md`
