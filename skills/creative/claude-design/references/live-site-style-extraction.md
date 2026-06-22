# Live-Site Style Extraction — Design Tokens from Reference Sites

When the user says «сделай мой сайт в таком стиле» pointing to a live URL, do NOT guess the palette or "eyeball" the CSS. Extract the real design tokens programmatically using browser DevTools.

## Workflow

### 1. Navigate and capture structure

```
browser_navigate(url)
browser_snapshot(full=true)          — full DOM outline
browser_scroll(direction='down')     — scroll through the whole page
browser_snapshot(full=true)          — capture remaining sections
```

Document the **page structure** — what sections exist and in what order (hero → about → features → pricing → FAQ → contact → footer). This structure is what the user wants replicated.

### 2. Extract computed styles (colors, fonts, sizes)

Run `getComputedStyle()` on representative elements via `browser_console(expression=...)`:

```javascript
// Get design tokens from key elements
(function(){
  const res = {};
  const body = document.body;
  const h1 = document.querySelector('h1');
  const h2 = document.querySelector('h2');
  const nav = document.querySelector('nav') || document.querySelector('header nav');
  const btns = document.querySelectorAll('a, button');
  
  // Body — base colors
  const bs = getComputedStyle(body);
  res.body = { bg: bs.backgroundColor, color: bs.color, font: bs.fontFamily };
  
  // Headings — typography
  if(h2) { const s = getComputedStyle(h2);
    res.h2 = { color: s.color, size: s.fontSize, weight: s.fontWeight, 
               transform: s.textTransform, font: s.fontFamily }; }
  if(h1) { const s = getComputedStyle(h1);
    res.h1 = { color: s.color, size: s.fontSize, weight: s.fontWeight, font: s.fontFamily }; }
  
  // Buttons — find styled ones (non-default bg)
  const btnData = [];
  btns.forEach(b => { const s = getComputedStyle(b);
    if(s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.border !== '0px none rgb(0, 0, 0)') {
      btnData.push({ text: b.innerText.slice(0,20), color: s.color, bg: s.backgroundColor,
                     size: s.fontSize, radius: s.borderRadius, py: s.paddingTop, px: s.paddingLeft }); }});
  res.buttons = btnData.slice(0,5);
  
  // Specific sections — background colors
  const sections = document.querySelectorAll('section, [class*="wp-block"], [class*="elementor"]');
  const bgs = {};
  sections.forEach((el,i) => {
    if(el.children.length < 3) return;
    const c = getComputedStyle(el).backgroundColor;
    if(c && c !== 'rgba(0, 0, 0, 0)' && c !== 'rgb(255, 255, 255)') {
      bgs[`section_${i}`] = { bg: c, text: el.innerText.slice(0,30).replace(/\n/g,' ').trim() }; }});
  res.sectionBgs = bgs;
  
  return JSON.stringify(res, null, 2);
})()
```

### 3. Extract all non-default background colors across the entire page

```javascript
(function(){
  const colors = {};
  document.querySelectorAll('*').forEach(el => {
    const c = getComputedStyle(el).backgroundColor;
    if(c && c !== 'rgba(0, 0, 0, 0)' && c !== 'rgb(255, 255, 255)' && 
       c !== 'transparent' && !colors[c]) {
      if(!colors[c]) colors[c] = [];
      colors[c].push(el.tagName + (el.id ? '#'+el.id : '') + 
        (el.className ? '.'+el.className.slice(0,30) : ''));
    }
  });
  return JSON.stringify(colors, null, 2);
})()
```

### 4. Check images

```javascript
const imgs = document.querySelectorAll('img');
const res = [];
imgs.forEach((img,i) => {
  if(img.src && !img.src.includes('data:')) {
    res.push({ index: i, src: img.src, alt: img.alt.slice(0,20), 
               w: img.width, h: img.height, loading: img.loading });
  }
});
JSON.stringify(res, null, 2)
```

### 5. Detect page framework

```javascript
const isWordPress = !!document.querySelector('[id^="wp-"], [class*="wp-"], link[href*="wp-content"]');
const isElementor = !!document.querySelector('[data-elementor-type]');
JSON.stringify({ wordpress: isWordPress, elementor: isElementor, 
  custom: !isWordPress && !isElementor })
```

## Applying Extracted Tokens

Once you have real values, translate them into CSS custom properties:

```css
:root {
  --color-bg: #D4D9E6;           /* body background */
  --color-surface: #ffffff;       /* card backgrounds */
  --color-text: #222;             /* body text */
  --color-heading: #00063A;       /* h2 color */
  --color-accent: #00063A;        /* primary accent */
  --color-subtext: #555;          /* muted text */
  --font-heading: 'Montserrat', sans-serif;
  --font-body: 'Montserrat', system-ui, sans-serif;
  --h2-size: 40px;
  --h2-weight: 700;
  --h2-transform: uppercase;
  --btn-radius: 10px;
  --btn-py: 16px;
  --btn-px: 32px;
  --card-radius: 16px;
  --section-padding: 80px 0;
}
```

## ⚠️ Pitfalls

- **Do NOT guess colors from a screenshot.** Always extract programmatically via `getComputedStyle()`. The user will notice if your navy is wrong by a few hex digits.
- **WordPress/Elementor sites have many nested wrappers** — ignore `wp-block-*` and `elementor-*` DOM structure. Focus on content layout and extracted CSS values.
- **Don't copy proprietary UI verbatim** — extract design principles (density, hierarchy, spacing, color posture), not pixel-perfect branded layouts.
- **Check actual loaded fonts** — `getComputedStyle(element).fontFamily` tells you the real font. Find the closest Google Fonts equivalent.
