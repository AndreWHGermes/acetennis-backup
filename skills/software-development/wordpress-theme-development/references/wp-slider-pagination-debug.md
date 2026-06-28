# Swiper Slider Debugging — WP Demo Session 27.06.2026

## Problem: White circles at bottom-left of slider

**Reported by:** Фёдор  
**Device:** Mobile (Android phone)  
**Screenshot:** Two white circles with border in bottom-left corner of slider cards

### Investigation steps

1. **Initial assumption:** Swiper pagination bullets → Added Dzen-style bar CSS via Additional CSS → No change
2. **Additional CSS not working:** Moved fix to `frontend.css` plugin file via Docker SSH
3. **Still not working:** Discovered `swiper.min.js` (core only) was loaded instead of `swiper-bundle.min.js`
4. **Actually navigation buttons:** The "two white circles" were `.swiper-button-prev` and `.swiper-button-next`, styled as 40×40px white circles with shadow

### Root cause chain

1. Plugin enqueued `swiper@11/swiper.min.js` (core without Pagination/Navigation modules)  
2. Theme enqueued `swiper@11/swiper-bundle.min.js` (full bundle)  
3. Plugin loaded AFTER theme → overwrote Swiper with core-only version  
4. Pagination module not available → `swiper.params.pagination.type = 'none'` → bullets never render  
5. Navigation buttons in DOM but `type='none'` because no Navigation module  
6. On mobile, nav buttons appeared as white circles in bottom-left corner

### Fixes applied

| Fix | File | Change |
|-----|------|--------|
| Swiper CDN → bundle | `gblocks-block-modes.php` | `swiper.min.js` → `swiper-bundle.min.js` |
| Pagination type explicit | `frontend.js` | `config.pagination = { el: pag, clickable: true, type: 'bullets' }` |
| Dzen-style bars | `frontend.css` | Bullets → 24×3px bars, active=40px |
| Hide nav buttons | `frontend.css` | `.swiper-button-* { display: none !important }` |
| First-slide offset | `frontend.js` | `slidesOffsetBefore = 24` (but tracked double padding later) |
| Remove double padding | `frontend.css` | `.gbm-slider.swiper { padding-left: 0 !important; padding-right: 0 !important }` |
| --wp--preset--color--accent | `variables.css` | Added `#0d9488` to :root |
| Scroll block 100vw | `frontend.css` | `width: 100vw + margin-left: calc(-50vw + 50%)` + scrollbar |
| Scroll first-item align | `frontend.css` | `padding-left: 1.5rem` on scroll container |

### Diagnostic commands

```bash
# Check what Swiper file is actually loaded
ssh host "docker exec wp-demo sh -c 'grep -rn \"swiper.*cdn\\|swiper\\.min\\.js\\|swiper-bundle\" /var/www/html/wp-content/'"

# Check pagination params in browser console
var sw = document.querySelector('[class*=\"gbm-slider\"]')?.swiper;
console.log('type=' + sw.params.pagination.type, 'nav=' + sw.params.navigation?.nextEl?.className);

# Check if bullets render
console.log('bullets=' + document.querySelectorAll('.swiper-pagination-bullet').length);

# Check if navigation buttons render
console.log('nav=' + document.querySelectorAll('.swiper-button-next, .swiper-button-prev').length);
```
