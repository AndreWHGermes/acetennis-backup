# Event Landing Page — Full Content Architecture

Complete template for temporary informational trip/event sites. Built and validated during the Sablino 2026 caves trip project (June 2026).

## When to use

- One-day or weekend group trips, hikes, outings
- Temporary event sites (live for days, not months)
- Need to communicate: route, schedule, equipment, participants, weather
- 10-20 people, mobile-first (everyone checks on phone)
- No domain needed — IP-based URL is sufficient, no SEO

## Section Ordering (top to bottom)

```
1. HEADER      — logo + nav links + LANGUAGE TOGGLE button
2. HERO        — date badge + COUNTDOWN TIMER + title + contact line + 2 nav buttons + hero image
3. WEATHER     — 3-card strip (morning/day/evening), NO meta row
4. MAP         — Leaflet.js with numbered markers + legend + hardcoded OSRM driving route
5. LOCATIONS   — clickable card grid (3×2 for 6 items), each opens modal
6. SCHEDULE    — 4 info cards in 2×2 grid
7. HISTORY     — 3 expandable cards → modals with full text + photo
8. GALLERY     — horizontal scroll strip, title "Галерея фото", only LOCAL images
9. EQUIPMENT   — 5 icon cards in 2-column grid (NO power bank)
10. PARTICIPANTS — family cards + total box
11. CTA/FOOTER — gradient block with phone, organizer name, final message
```

**Spacing rule:** All sections use `padding:30px 0` (not 50-60px). Compact, continuous scroll. Users reject loose, airy layouts for informational sites.

## Hero Buttons Pattern

Replace internal anchor links ("Карта маршрута", "Что посмотреть") with functional navigation buttons that open Yandex.Navigator directly:

```html
<a href="https://yandex.ru/navi/?whatshere%5Bpoint%5D=30.800398%2C59.671975&whatshere%5Bzoom%5D=15" class="btn-nav">
  <span><span class="label">Базовая точка 1</span>🗿 Памятник Ал. Невскому</span>
</a>
<a href="https://yandex.ru/navi/?whatshere%5Bpoint%5D=30.8087468%2C59.6443178&whatshere%5Bzoom%5D=15" class="btn-nav">
  <span><span class="label">Базовая точка 2</span>🌊 Тосненский водопад</span>
</a>
```

**Yandex.Navigator URL format:**
```
https://yandex.ru/navi/?whatshere%5Bpoint%5D=LON%2CLAT&whatshere%5Bzoom%5D=15
```

URL-encode brackets: `[` → `%5B`, `]` → `%5D`. Coordinates are `longitude,latitude` (NOT lat,lon).

For mobile deep links (opens Yandex.Navigator app directly):
```
yandexnavi://build_route_on_map?lat_to=LAT&lon_to=LON
```

The web URL is safer — works even without the app installed (falls back to browser).

**Button styling:**
- Outlined pill buttons matching primary color
- Small uppercase label above main text
- `border-radius: 50px; padding: 13px 24px`
- Two buttons side by side, flex-wrap for mobile

## Weather Block

Pull data from Yandex.Weather (yandex.ru/pogoda) for the specific location. Display as **3 compact equal-width cards ONLY** — users WILL ask to remove the bottom meta row (humidity, UV, water temp) as visual clutter. Do not include it proactively.

```html
<div class="weather-strip">
  <div class="weather-card">
    <div class="weather-time">☀️ Утро</div>
    <div class="weather-temp">+17°</div>
    <div class="weather-detail">облачно, ветер 1,6 м/с</div>
  </div>
  <!-- Repeat for День, Вечер — exactly 3 cards, equal 1fr width -->
</div>
```

CSS (compact, symmetrical):
```css
.weather-strip { display:grid; grid-template-columns:repeat(3,1fr); gap:8px; }
.weather-card { background:var(--surface); border-radius:12px; padding:14px 8px;
  text-align:center; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.weather-temp { font-size:28px; font-weight:800; font-family:'Space Grotesk',monospace; }
.weather-detail { font-size:10px; color:var(--subtext); line-height:1.3; }
```

Key rules:
- Combine weather + wind into ONE line per card — not two separate lines
- **NO humidity, UV index, water temp, daylight, or attribution row.** Users consistently remove these as clutter.
- Exactly 3 cards: morning / day / evening, strict 1fr 1fr 1fr grid
- flex centering inside each card for perfect symmetry
- Place between hero and map sections — not at the bottom of the page

## Countdown Timer

Event sites benefit from a live countdown to the event start. Place it in the hero section next to the date badge.

```html
<div class="timer-block" id="timerBlock">
  <div class="timer-label">Таймер контрольной связи</div>
  <div class="timer-digits" id="timerDigits">--:--:--</div>
</div>
```

**CSS — green → red transition:**
```css
.timer-block { display:inline-flex; align-items:center; background:var(--surface);
  border:1.5px solid var(--secondary); border-radius:50px; padding:10px 20px; transition:border-color .5s; }
.timer-block.warn { border-color:var(--primary); }
.timer-digits { font-family:'Space Grotesk',monospace; font-size:22px; font-weight:800;
  color:var(--secondary); transition:color .5s; }
.timer-block.warn .timer-digits { color:var(--primary); animation:pulse .8s infinite; }
```

**JS — countdown to target date:**
```javascript
var target = new Date('2026-06-20T11:00:00+03:00');
var warnAt = new Date('2026-06-20T09:00:00+03:00'); // turns red 2h before

function updateTimer(){
  var diff = target - new Date();
  if(diff <= 0){
    digitsEl.textContent = '📞 Контрольный звонок!';
    blockEl.classList.add('warn');
    return;
  }
  var h = Math.floor(diff/3600000);
  var m = Math.floor((diff%3600000)/60000);
  var s = Math.floor((diff%60000)/1000);
  digitsEl.textContent = String(h).padStart(2,'0')+':'+String(m).padStart(2,'0')+':'+String(s).padStart(2,'0');
  if(new Date() >= warnAt) blockEl.classList.add('warn');
}
setInterval(updateTimer, 1000);
```

Key rules:
- Green border/digits normally, red + pulse when < 2 hours remain
- When countdown hits zero, show text like "📞 Контрольный звонок!" instead of 00:00:00
- Timezone: always include `+03:00` (MSK) or relevant offset
- Place in `.hero-top` flex row alongside the date badge

## Bilingual i18n (Russian/Chinese)

For trips with mixed-language participants, add a language toggle. Use `data-i18n` attributes + a JS translation object + localStorage persistence.

**PITFALL: Button innerHTML race condition on mobile.** If the language toggle button has `data-i18n="lang_btn"` and `applyLang` modifies its `innerHTML` during the click event, mobile Chrome fires a second click — the language flashes to target and bounces back to original. The user WILL report this as "переводится и тут же обратно."

**Fix:** Remove `data-i18n` from the toggle button entirely. Give it an `id="langBtn"` and update its text manually via `textContent` inside `applyLang`:

```html
<button class="lang-btn" id="langBtn" onclick="toggleLang()">🇨🇳 中文</button>
```

```javascript
function applyLang(l){
  document.querySelectorAll('[data-i18n]').forEach(function(el){
    var k = el.getAttribute('data-i18n');
    if(i18n[l] && i18n[l][k]) el.innerHTML = i18n[l][k];
  });
  lang = l;
  // Manual button update — avoids mobile DOM-race
  var btn = document.getElementById('langBtn');
  if(btn) btn.textContent = l==='zh' ? '🇷🇺 Русский' : '🇨🇳 中文';
}

function toggleLang(){
  var next = lang==='ru'?'zh':'ru';
  localStorage.setItem('sablino-lang', next);
  applyLang(next);
}

// Initial load
if(lang !== 'ru') applyLang(lang);
else { var btn = document.getElementById('langBtn'); if(btn) btn.textContent = '🇨🇳 中文'; }
```

**PITFALL: Translation key mismatch between JS ID mapping and i18n object.** The `openCave` function constructs i18n keys from DOM `id` values via `.replace()` chain. If the replace chain doesn't cover all IDs, some modals silently fall back to Russian. Example: `openCave('grafsky')` produced key `cave_grafsky_text` but i18n had `cave_graf_text` (missing 'sky'). Fix by extending the replace chain to cover ALL IDs:

```javascript
var titleKey = 'cave_'+id
  .replace('zhemchuzhnaya','zhem')
  .replace('santamaria','santa')
  .replace('vodopad','vod')
  .replace('grafsky','graf')       // ← missing = modal stays Russian
  .replace('tupichki','tup')       // ← missing = modal stays Russian
  +'_title';
```

**CHECKLIST: Every `data-i18n` slot must exist.** After building the HTML, grep for untranslated slots:
```bash
grep -oP 'data-i18n="\K[^"]+' index.html | while read k; do
  grep -q "\"$k\"" <(python3 -c "import json; keys=open('i18n_keys.json').read(); print(keys)") || echo "MISSING: $k"
done
```
Common misses: weather cards (День/Вечер), legend items, CTA phone lines, schedule cards.

Key rules:
- All translatable elements get `data-i18n="key"` attribute
- Button shows the OPPOSITE language: "🇨🇳 中文" on Russian, "🇷🇺 Русский" on Chinese
- Translation object keys map 1:1 between languages
- Use Simplified Chinese (zh-Hans) for mainland Chinese guests
- Translate modal content too — cave descriptions and history blocks need full Chinese versions

## Map Pattern (Leaflet + OSM + OSRM)

Always use Leaflet.js + OpenStreetMap, not Yandex iframe. For driving routes between points, use OSRM API (free, no key) to get road-following coordinates — never draw a straight line and call it a driving route.

**CRITICAL: Hardcode the OSRM route.** Client-side `fetch()` to `router.project-osrm.org` can fail silently (CORS, network conditions, browser quirks). When it fails, the driving route never renders and the user sees only the dashed walking polyline — then complains "this route is wrong, you can only walk it."

**Correct workflow:**
1. Call OSRM server-side ONCE during development:
   ```bash
   curl -s 'https://router.project-osrm.org/route/v1/driving/LON1,LAT1;LON2,LAT2?geometries=geojson&overview=full' | python3 -c "
   import sys,json; d=json.load(sys.stdin)
   coords=d['routes'][0]['geometry']['coordinates']
   js='['+','.join(f'[{c[1]:.6f},{c[0]:.6f}]' for c in coords)+']'
   print(f'// {len(coords)} points, {d[\"routes\"][0][\"distance\"]/1000:.1f}km')
   print(js)
   "
   ```
2. Copy the JS array directly into your code as `var driveCoords = [...];`
3. Draw the driving route from the hardcoded array — zero reliance on client fetch:
   ```javascript
   var driveLine = L.polyline(driveCoords, {color:'#c75b39', weight:5, opacity:.85}).addTo(map);
   driveLine.bindPopup('<b>🚗 Автопереезд</b><br>4,3 км, ~6 мин');
   ```
4. Draw the walking route FIRST (thin, dashed, low opacity) so the driving route renders on TOP.

The user will reject straight-line routes 3+ times. Hardcoded OSRM coordinates solve this permanently. See `references/leaflet-numbered-markers.md` for the layering recipe.

**Layering order matters:**
1. Walking polyline: dashed green, weight:2, opacity:.35 — drawn FIRST
2. Driving polyline: solid terracotta, weight:5, opacity:.85 — drawn SECOND (on top)

```javascript
var map = L.map('map').setView([CENTER_LAT, CENTER_LON], ZOOM);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap', maxZoom: 18
}).addTo(map);

var pts = [
  {n:1, t:'Name', lat:59.6719, lon:30.8004, c:'#primary'},
  // ... 6 points total
];

pts.forEach(function(p){
  var icon = L.divIcon({
    className:'num-marker',
    html:'<div style="background:'+p.c+';...">'+p.n+'</div>',
    iconSize:[32,32], iconAnchor:[16,16], popupAnchor:[0,-16]
  });
  L.marker([p.lat, p.lon], {icon:icon}).addTo(map).bindPopup('<b>'+p.n+'</b>. '+p.t);
});

L.polyline(pts.map(function(p){return [p.lat,p.lon];}), {
  color:'#primary', weight:2, opacity:.4, dashArray:'8,8'
}).addTo(map);
```

**Legend CSS:**
```css
.map-legend { display:grid; grid-template-columns:repeat(3,1fr); gap:6px 12px; }
.map-legend-item { display:flex; align-items:center; gap:5px; font-size:11px; font-weight:600; }
.map-legend-dot { width:12px; height:12px; border-radius:50%; border:2px solid #fff; }
```

**Marker colors — use semantic mapping:**
- Start point: primary color
- Main attractions: secondary/accent
- Intermediate points: muted variants
- End point: distinctive color

## Location Cards + Modals

6 items in 3×2 grid. Each opens a modal with:
- Title (emoji + name) — translated via i18n
- **4 paragraphs** of engaging text: (1) name origin story, (2) physical description + unique features, (3) history/geology/discovery, (4) practical tips for visitors
- Real photo (clickable to fullscreen)
- Full Chinese translation under the `zh` i18n object as `cave_ID_text` and `cave_ID_title`

```javascript
var caves = {
  id: {
    title: '💎 Name',
    text: '<p><strong>Почему такое название?</strong> ...</p><p><strong>Что внутри?</strong> ...</p><p><strong>История / Геология.</strong> ...</p><p><strong>Что вас ждёт.</strong> ...</p>',
    img: 'real-photo-url.jpg',
    imgAlt: 'Description'
  }
};

function openCave(id){
  var titleKey = 'cave_'+id.replace('zhemchuzhnaya','zhem').replace('santamaria','santa').replace('vodopad','vod').replace('grafsky','graf').replace('tupichki','tup')+'_title';
  var textKey = 'cave_'+id.replace('zhemchuzhnaya','zhem' /* ... */)+'_text';
  var title = (i18n[lang] && i18n[lang][titleKey]) ? i18n[lang][titleKey] : caves[id].title;
  var text = (i18n[lang] && i18n[lang][textKey]) ? i18n[lang][textKey] : caves[id].text;
  // ... render modal
}
```

**Writing style for descriptions (4 paragraphs):**
1. **Origin story** — why it's named that way (hook: joke, legend, geological quirk)
2. **Physical description** — what's inside, dimensions, atmosphere, unique features
3. **History/geology** — mining method, discovery date, geological layer, industrial use
4. **Practical tips** — flashlight needed, what to wear, difficulty, photo spots

**PITFALL: Chinese translations for cave modals must exist as separate `cave_*_text`/`cave_*_title` keys in the `zh` i18n object.** The Russian text falls through to the `caves` object defaults, but Chinese needs explicit keys. Every new cave ID requires: (a) short name key for the card button, (b) `_title` key for modal header, (c) `_text` key for full modal body.

## History / Info Blocks

3 expandable cards → modals with full text + photo. Each modal has a translated title (via `hist_ID_title` i18n key) and body (via `hist_ID_full` key for Chinese; Russian falls through to `historyData` defaults).

```javascript
var historyData = {
  caves: {
    title: '🏔️ Откуда взялись пещеры',
    text: '<p>...default Russian text...</p>',
    img: 'photo.jpg', imgAlt: '...'
  },
  nevsky: { /* ... */ },
  legends: { /* ... */ }
};

function openHistory(id){
  var h = historyData[id];
  var titleKey = 'hist_'+id+'_title';
  var title = (i18n[lang] && i18n[lang][titleKey]) ? i18n[lang][titleKey] : h.title;
  var text = h.text;
  var fullKey = 'hist_'+id+'_full';
  if(i18n[lang] && i18n[lang][fullKey]) text = i18n[lang][fullKey];
  var html = '<h3>'+title+'</h3>'+text;
  if(h.img) html += '<img src=\"'+h.img+'\" alt=\"'+(h.imgAlt||'')+'\" ...>';
  document.getElementById('modalBody').innerHTML = html;
  document.getElementById('modalOverlay').classList.add('open');
}
```

**PITFALL: `openHistory` must translate titles too.** Without the `titleKey` lookup, the modal header stays in Russian even when the body is correctly translated. The user WILL notice: "заголовок на русском, а текст на китайском."

**Content depth for history sections:**
- **Cave origins:** mining history (mid-19th c.), Imperial Glass Factory, mining method (chamber-and-pillar), total length (>7 km), protected status (1976), **bat species** (6 kinds with individual descriptions — names, wingspan, hibernation habits, diet, fun facts). Include unique cave fauna (blind crustaceans, relic species).
- **Landmark/monument:** who, what battle, detailed battle account (year, commanders, tactics, outcome), later life and canonization, monument description
- **Legends:** 5 stories minimum — ghost, secret passage, treasure, wedding, natural phenomenon (singing sands). Each with engaging narrative detail, not dry summaries.

**Bats section (always include for cave trips):**
List each species with emoji, name, wingspan, hibernation temperature, interesting fact. Example:
```
🦇 Ночница Брандта — размах 20 см, зимует поодиночке при +2…+4°C
🦇 Прудовая ночница — размах 28 см, съедает 3000 комаров за ночь
🦇 Водяная ночница — умеет плавать и взлетать с воды
🦇 Северный кожанок — выдерживает −5°C, зимует открыто на стенах
🦇 Бурый ушан — уши равны длине тела, просыпается от малейшего шума
🦇 Ночница Наттерера — редчайшая, увидеть — большая удача
```

## Photo Gallery

Horizontal scroll with `scroll-snap-type: x mandatory`:

```css
.gallery-strip { display:flex; gap:10px; overflow-x:auto; scroll-snap-type:x mandatory; }
.gallery-strip img { width:260px; aspect-ratio:4/3; object-fit:cover; scroll-snap-align:start; flex-shrink:0; }
```

**Photo sources for locations:**
1. User-provided photos — always preferred, never wrong
2. Wikimedia Commons — use DIRECT file URLs ONLY: `https://upload.wikimedia.org/wikipedia/commons/X/Y/FILENAME.jpg`
3. Yandex.Maps / Google Maps photos — harder to extract direct URLs reliably
4. **NEVER: AI-generated images of real locations** — users notice instantly

**⚠️ Wikimedia Commons pitfall:** Do NOT use `/thumb/.../1280px-FILENAME.jpg` URLs. They return 404 ~60% of the time. Always verify URLs with `curl -sL -o /dev/null -w '%{http_code}'` before embedding. Better yet: download all external images to the server and use local paths. In the Sablino project, 5 of 8 Wikimedia URLs were broken — only direct file URLs (e.g. `/commons/1/12/Саблинские_пещеры.jpg`) worked reliably.

**Gallery reliability rule:** For event sites meant to be shared with 10+ people, prefer local files. External URLs break silently and users blame you. Download once, host locally, verify with `ls -la`.

**Label:** Always title the section "Галерея фото" (not "Карты пещер и фото" or generic). Include a subtitle: "10 кадров • листайте →".

**Must-have photos (10 total for a cave/waterfall trip):**
- General overview of the area
- Cave entrance (close-up)
- Cave interior
- Waterfall (main)
- Waterfall (alternate angle)
- Nature reserve sign/info board
- Map/survey of main cave
- Map of secondary cave
- Cave interior detail shot
- Alternate cave entrance

## Equipment List

5-6 items in 2-column grid. Each card: emoji icon + title + 1-2 sentence explanation:

```
👕 Сменная одежда → why it'll get dirty
👟 Обувь → open shoes vs sneakers strategy
🔦 Фонарик → mandatory, why phone isn't enough
🥪 Перекус и вода → food situation, water reminder
🧥 Тёплая кофта → cave temperature vs outside
```

**Writing tips:**
- Explain WHY, not just WHAT
- Include practical decision guidance (e.g. open shoes > sneakers for caves)
- Address the temperature contrast (caves are cold even in summer)
- Mention water separately from food — people forget water
- Do NOT include power banks unless the trip is multi-day

## Participants Block

Family/group cards + total summary:

```html
<div class="people-grid">
  <div class="person-card">
    <div class="fam">🟤 Family Name</div>
    <div class="count">2 adults + 1 child</div>
  </div>
  <!-- repeat -->
</div>
<div class="total-box">
  <div class="big">9 + 5</div>
  <div class="sub">9 adults • 5 children • 14 total</div>
</div>
```

## Deployment Pattern

Single HTML file → server via sshpass:

```bash
sshpass -p 'PASS' ssh root@HOST "cat > /var/www/sablino/index.html" < local.html
```

Caddy serves static files from `/var/www/<dir>/` with `file_server`. No Docker, no build step. See `references/quick-static-site-deploy.md`.

**PITFALL: Bulk JS content edits via direct patching are fragile.** When expanding cave descriptions, history blocks, or Chinese translations, the old strings are long HTML blobs that are hard to match exactly. Use this three-step workflow instead:

1. **Write large new content to separate files** via `write_file` (e.g. `/tmp/new_caves.js`, `/tmp/new_zh_entries.txt`)
2. **Run a Python assembly script** in terminal that reads the main HTML, finds marker boundaries (`var caves = {` … `};`), replaces blocks, and writes the output
3. **Patch the remaining small fixes** (missing braces, individual attributes) with the patch tool

This avoids the endless cycle of "patch failed — old_string not found in file" when the URL-encoded or HTML-escaped content differs by even one character. Validate JS with `node -c` after assembly.

## Color Selection Rule

When user rejects a palette, derive replacement from project CONTEXT:
- Caves/nature/hiking → terracotta + forest green + amber (earth tones)
- Health/fitness → fresh greens + white
- Finance → navy + gold
- Kids → bright primaries
- Luxury → black + cream + gold
- Tech/SaaS/futuristic → coral + violet + cyan (Neon Lab)

**The context IS the palette.** Don't ask the user to pick — do the design thinking.
