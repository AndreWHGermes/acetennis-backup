---
title: WordPress Theme Development
name: wordpress-theme-development
description: >-
  Build custom WordPress themes from scratch with modern CSS architecture —
  component-based file structure, CSS custom properties system, sticky header,
  section-based Gutenberg layout, burger menu, and performance-optimized fonts.
  Focus on BM Theme pattern (зелено-синяя гамма, Inter, border-radius секций).
category: software-development
triggers:
  - wordpress theme
  - new theme
  - create a wordpress theme
  - theme development
  - bm theme
  - шаблон вордпресс
  - создать тему
  - тема wordpress
---

# WordPress Theme Development — BM Theme Architecture

Build custom WordPress themes with a modern, component-based CSS architecture.

## Theme File Structure

```
bm-theme/
├── style.css                  # Theme metadata
├── index.php                  # Main template
├── header.php                 # Sticky header (transparent→solid on scroll)
├── footer.php                 # Footer with widgets + copyright
├── page.php                   # Page template (landing)
├── single.php                 # Single post
├── archive.php                # Archive with pagination
├── 404.php                    # 404 page
├── functions.php              # Theme support, menus, enqueue
├── screenshot.png             # 1200×900 thumbnail
└── assets/
    ├── css/
    │   ├── variables.css      # :root — CSS custom properties
    │   ├── general.css        # Body, typography, reset
    │   ├── header.css         # Sticky header + burger menu
    │   ├── sections.css       # Gutenberg Group/Cover as sections
    │   ├── cards.css          # Card styles
    │   ├── slider.css         # Swiper slider overrides
    │   └── buttons.css        # Button styles
    ├── js/
    │   ├── header.js          # Scroll handler (scrolled class)
    │   ├── navigation.js      # Burger menu toggle
    │   └── slider.js          # Swiper init
    └── fonts/
        (local Inter .woff2 files)
```

**Principle:** One CSS/JS file per component. Every file in `assets/css/` and `assets/js/` is enqueued separately via `functions.php`. No monolithic `style.css`.

## Color System via CSS Custom Properties

Define ALL colors, radii, fonts, shadows, and spacing in `variables.css`:

```css
:root {
  /* Primary (teal) */
  --c-primary: #0d9488;
  --c-primary-dark: #0f766e;
  --c-primary-light: #14b8a6;

  /* Secondary (blue) */
  --c-secondary: #3b82f6;
  --c-secondary-dark: #2563eb;
  --c-secondary-light: #60a5fa;

  /* Neutrals */
  --c-bg: #ffffff;
  --c-bg-alt: #f8fafc;
  --c-bg-dark: #0f172a;
  --c-text: #1e293b;
  --c-text-light: #64748b;
  --c-text-on-dark: #f1f5f9;
  --c-border: #e2e8f0;

  /* Radii */
  --radius-section: 20px;
  --radius-card: 12px;
  --radius-btn: 8px;

  /* Typography */
  --font-base: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --font-heading: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;

  /* Shadows */
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
  --shadow-md: 0 4px 6px rgba(0,0,0,0.07);
  --shadow-lg: 0 10px 15px rgba(0,0,0,0.1);

  /* Transitions */
  --transition: 0.3s ease;

  /* Layout */
  --header-h: 80px;
}
```

**Rebranding for a new project:**
1. Copy `variables.css`
2. Change `--c-primary`, `--c-secondary` and their variants
3. Adjust `--radius-*` if needed
4. All other CSS files reference these variables — nothing else needs changing

## Sticky Header Pattern

### header.php
```php
<header id="masthead" class="site-header">
  <div class="header__inner">
    <div class="site-branding">
      <a href="<?php echo esc_url(home_url('/')); ?>" class="site-logo">
        <?php bloginfo('name'); ?>
      </a>
    </div>
    <button class="menu-toggle" aria-label="Меню" aria-expanded="false">
      <span class="menu-toggle__icon"></span>
    </button>
    <nav id="site-navigation" class="main-navigation">
      <?php
      wp_nav_menu([
        'theme_location' => 'primary',
        'menu_class'     => 'nav-menu',
        'container'      => false,
        'fallback_cb'    => false,
      ]);
      ?>
    </nav>
  </div>
</header>
```

### header.css
```css
.site-header {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  z-index: 100;
  padding: 1rem 0;
  background: transparent;
  transition: background var(--transition), box-shadow var(--transition);
}

.site-header.scrolled {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  box-shadow: var(--shadow-sm);
}
```

### header.js
```javascript
document.addEventListener('DOMContentLoaded', function() {
  var header = document.querySelector('.site-header');
  if (!header) return;

  function handleScroll() {
    header.classList.toggle('scrolled', window.scrollY > 50);
  }

  window.addEventListener('scroll', handleScroll, { passive: true });
  handleScroll(); // initial check
});
```

## Burger Menu Pattern

### navigation.js
```javascript
document.addEventListener('DOMContentLoaded', function() {
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.querySelector('.main-navigation');
  if (!toggle || !nav) return;

  toggle.addEventListener('click', function() {
    var expanded = toggle.getAttribute('aria-expanded') === 'true' ? 'false' : 'true';
    toggle.setAttribute('aria-expanded', expanded);
    nav.classList.toggle('toggled');
    document.body.classList.toggle('menu-open');
  });

  // Close on Escape
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && nav.classList.contains('toggled')) {
      toggle.click();
      toggle.focus();
    }
  });

  // Close on click outside
  document.addEventListener('click', function(e) {
    if (nav.classList.contains('toggled') && !nav.contains(e.target) && !toggle.contains(e.target)) {
      toggle.click();
    }
  });

  // Close on resize (mobile→desktop)
  var resizeTimer;
  window.addEventListener('resize', function() {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function() {
      if (window.innerWidth >= 782 && nav.classList.contains('toggled')) {
        toggle.click();
      }
    }, 200);
  });
});
```

### header.css — mobile nav
```css
/* Mobile: hidden by default */
.main-navigation {
  display: none;
  position: absolute;
  top: 100%;
  left: 0;
  width: 100%;
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(10px);
}

.main-navigation.toggled {
  display: block;
}

/* Desktop: inline flex */
@media (min-width: 782px) {
  .main-navigation {
    display: flex;
    position: static;
    background: none;
    backdrop-filter: none;
    width: auto;
  }
  .menu-toggle {
    display: none;
  }
  body.menu-open {
    overflow: auto; /* undo mobile lock */
  }
}

/* Mobile body lock when menu open */
body.menu-open {
  overflow: hidden;
}
```

## Section-Based Layout — Cover Blocks as Wrappers (BM Theme Architecture)

**User preference (Фёдор):** EVERY section on the page is a Gutenberg Cover block with `align="full"`. Even invisible/white sections use a Cover wrapper. Cover blocks contain all content — headings, cards, sliders, galleries.

### Cover block structure

```html
<!-- wp:cover {"customOverlayColor":"#ffffff","dimRatio":100,"align":"full","minHeight":0} -->
<div class="wp-block-cover alignfull" style="min-height:0">
  <span aria-hidden="true" class="wp-block-cover__background has-background-dim" style="background-color:#ffffff"></span>
  <div class="wp-block-cover__inner-container">
    <!-- ALL content here: headings, groups, sliders, galleries -->
  </div>
</div>
<!-- /wp:cover -->
```

### Cover variants

| Variant | HTML attributes | Purpose |
|---|---|---|
| **White (invisible)** | `customOverlayColor="#ffffff" dimRatio="100" align="full" minHeight="0"` | Pure content section, no visible background |
| **Light grey** | `customOverlayColor="#f1f5f9" dimRatio="100" align="full"` | Subtle section differentiation |
| **Brand teal** | `customOverlayColor="#0d9488" dimRatio="100" align="full"` | Accent/highlight section |
| **Dark** | `customOverlayColor="#0f172a" dimRatio="100" align="full"` | Dark section with white text (`textColor="base"`) |
| **Image + blue overlay** | `url="..." dimRatio="60" customOverlayColor="#1e3a5f" align="full"` | Full-bleed background image with dark blue overlay |

### CSS — Cover full-width but WITH internal padding

```css
.entry-content > .wp-block-cover {
  border-radius: var(--radius-section);
  padding: 4rem 2rem;
  margin-bottom: 2rem;
}

/* alignfull — stretches beyond entry-content to viewport edges */
.entry-content > .wp-block-cover.alignfull {
  border-radius: 0;
  /* padding PRESERVED — internal spacing still needed */
  /* (do NOT set padding-left:0 / padding-right:0 here) */
}

/* Mobile: padding reduced but still present */
@media (max-width: 768px) {
  .entry-content > .wp-block-cover {
    padding: 2rem 1.5rem;
  }
  .entry-content > .wp-block-cover.alignfull {
    padding: 2rem 1.5rem !important;
    border-radius: 0 !important;
  }
}
```

**CRITICAL:** Do NOT remove padding from `.alignfull` sections. Cover blocks must have internal padding even when full-width — the user explicitly asked for this (Фёдор: "должен быть внутренний отступ обязательно").

### How alignfull works

WordPress theme CSS traditionally defines:
```css
.alignfull {
  margin-left: calc(-50vw + 50%);
  margin-right: calc(-50vw + 50%);
  max-width: 100vw;
  width: 100vw;
}
```

This formula:
- Takes the element out of its parent's padding
- Centers it relative to the viewport
- Spans the full viewport width

#### 🚨 PITFALL: `.entry-content` horizontal padding breaks `alignfull`

**Root cause (fixed 26.06.2026):** If `.entry-content` has horizontal padding (e.g. `padding: 2rem 1rem`), the `50%` in `calc(-50vw + 50%)` computes against the CONTENT BOX width (1168px), not the full 1200px parent. This causes a **40px overflow on each side** — blocks visually extend beyond the viewport boundary.

**Diagnosis tool:**
```javascript
// In browser console:
const ec = document.querySelector('.entry-content').getBoundingClientRect();
const af = document.querySelector('.alignfull').getBoundingClientRect();
console.log('Overflow L:', ec.left - af.left, 'Overflow R:', af.right - ec.right);
// Values of ±40px = horizontal padding issue
```

**Fix — remove horizontal padding from `.entry-content`, apply to non-fullwidth children:**

```css
/* BEFORE (broken) */
.entry-content {
    padding: 2rem 1rem;  /* ← 32px horizontal padding */
    max-width: 1200px;
    margin: 0 auto;
}

/* AFTER (correct) */
.entry-content {
    padding: 2rem 0;     /* ← no horizontal padding */
    max-width: 1200px;
    margin: 0 auto;
}

/* Non-fullwidth children get the horizontal padding */
.entry-content > *:not(.alignfull):not(.alignwide) {
    padding-left: 1rem;
    padding-right: 1rem;
    max-width: 100%;
}
```

#### 🚨 PITFALL: Scrollbar disrupts `50vw` calculation

Even after removing horizontal padding, `50vw` includes the scrollbar width (~15-17px) while `50%` doesn't. This causes a **~7-8px gap** on the right side of `alignfull` blocks.

**Two reliable fixes:**

**Option A — `transform` approach (handles scrollbar better):**
```css
.alignfull {
    max-width: none;
    width: 100vw;
    margin-left: 50%;
    transform: translateX(-50%);
}
```

**Option B — `scrollbar-gutter: stable` on `body`:**
```css
body {
    scrollbar-gutter: stable;  /* reserve space → consistent centering */
}
/* + standard alignfull formula */
.alignfull {
    margin-left: calc(-50vw + 50%);
    margin-right: calc(-50vw + 50%);
    max-width: 100vw;
    width: 100vw;
}
```

#### Browser cache busting for CSS changes

When editing CSS via Docker volumes, the browser may serve cached CSS. Force reload:
```javascript
// In browser console — update version param:
document.querySelectorAll('link[rel="stylesheet"]').forEach(el => {
    el.href = el.href.replace('ver=1.0.0', '');
    el.href = el.href + '?v=' + Date.now();
});
```

Or increment `$theme_version` / `BM_THEME_VERSION` in `functions.php`.

**Final verification:**
```javascript
const ec = document.querySelector('.entry-content').getBoundingClientRect();
const af = document.querySelector('.alignfull').getBoundingClientRect();
// Expected: overflow L ≈ 0 (or negative, clipped by overflow:hidden)
// Expected: overflow R ≈ 0 (or positive, shows gap)
// Acceptable: < 10px due to scrollbar
console.log('Alignfull check:', { 
    overflowLeft: Math.round(ec.left - af.left), 
    overflowRight: Math.round(af.right - ec.right),
    entryLeft: Math.round(ec.left), 
    entryRight: Math.round(ec.right),
    fullLeft: Math.round(af.left), 
    fullRight: Math.round(af.right),
    viewport: window.innerWidth 
});
```

The Cover block itself is full-viewport, but its internal padding ensures content doesn't touch edges.

## Font Loading (Performance-First)

**Option A: Google Fonts CDN** (simplest, ~100ms extra)
```php
function enqueue_fonts() {
    wp_enqueue_style('bm-theme-fonts', 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap', [], null);
}
add_action('wp_enqueue_scripts', 'enqueue_fonts');
```

**Option B: Local fonts** (zero external requests, best PageSpeed) — recommended
```php
function enqueue_fonts() {
    wp_enqueue_style('bm-theme-fonts', get_template_directory_uri() . '/assets/fonts/fonts.css', [], '1.0.0');
}
```
With `assets/fonts/fonts.css`:
```css
@font-face {
  font-family: 'Inter';
  src: url('Inter-Variable.woff2') format('woff2');
  font-weight: 100 900;
  font-display: swap;
}
```

**Download Inter locally:**
```bash
# 1. Get CSS from Google Fonts API
curl -sL "https://fonts.googleapis.com/css2?family=Inter:wght@400..700&display=swap" > /tmp/inter.css

# 2. Extract woff2 URLs, download each
grep -oP 'https://[^)]+\.woff2' /tmp/inter.css | while read url; do
  filename=$(basename "$url" | cut -d'?' -f1)
  echo "Downloading $filename..."
  curl -sL "$url" -o "assets/fonts/$filename"
done
```

## functions.php — Theme Setup

```php
<?php
// Theme setup
function bm_theme_setup() {
    // Gutenberg support
    add_theme_support('align-wide');
    add_theme_support('responsive-embeds');
    add_theme_support('wp-block-styles');
    add_theme_support('editor-styles');

    // Menus
    register_nav_menus(['primary' => 'Primary Menu']);

    // Post thumbnails
    add_theme_support('post-thumbnails');

    // Title tag
    add_theme_support('title-tag');

    // Custom logo
    add_theme_support('custom-logo');

    // HTML5
    add_theme_support('html5', ['search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'style', 'script']);
}
add_action('after_setup_theme', 'bm_theme_setup');

// Enqueue styles
function bm_theme_enqueue_styles() {
    $ver = '1.0.0';
    $css_files = [
        'variables'  => 'assets/css/variables.css',
        'general'    => 'assets/css/general.css',
        'header'     => 'assets/css/header.css',
        'sections'   => 'assets/css/sections.css',
        'cards'      => 'assets/css/cards.css',
        'buttons'    => 'assets/css/buttons.css',
        'slider'     => 'assets/css/slider.css',
    ];
    foreach ($css_files as $handle => $path) {
        wp_enqueue_style("bm-theme-{$handle}", get_template_directory_uri() . "/{$path}", [], $ver);
    }
}
add_action('wp_enqueue_scripts', 'bm_theme_enqueue_styles');

// Enqueue scripts
function bm_theme_enqueue_scripts() {
    $ver = '1.0.0';
    wp_enqueue_script('bm-theme-header', get_template_directory_uri() . '/assets/js/header.js', [], $ver, true);
    wp_enqueue_script('bm-theme-navigation', get_template_directory_uri() . '/assets/js/navigation.js', [], $ver, true);

    // Slider (only if Swiper is needed)
    wp_enqueue_script('swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/swiper.min.js', [], '11', true);
    wp_enqueue_style('swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/css/swiper.min.css', [], '11');
    wp_enqueue_script('bm-theme-slider', get_template_directory_uri() . '/assets/js/slider.js', ['swiper'], $ver, true);
}
add_action('wp_enqueue_scripts', 'bm_theme_enqueue_scripts');
```

## Caddy reverse_proxy for WordPress

After the WordPress Docker container is running with a mapped port (e.g. `8095:80`), add a Caddy block so the site is accessible via subdomain:

```bash
cat >> /etc/caddy/Caddyfile << 'EOF'
# BM WordPress
http://bm.91.132.57.16.nip.io {
    reverse_proxy localhost:8095
}
EOF
caddy fmt --overwrite /etc/caddy/Caddyfile
caddy reload --config /etc/caddy/Caddyfile
```

**nip.io:** Using `*.91.132.57.16.nip.io` avoids real DNS — resolves to the server's IP automatically. For production, use a real domain.

## Deployment & Activation

### Create theme on host
```bash
# Create directory
ssh host "mkdir -p /var/www/html/wp-content/themes/bm-theme"

# Copy files (write locally, pipe via SSH)
cat local-file.php | ssh host "cat > /var/www/html/wp-content/themes/bm-theme/filename.php"

# Fix permissions
ssh host "chown -R www-data:www-data /var/www/html/wp-content/themes/bm-theme && \
  find /var/www/html/wp-content/themes/bm-theme -type f -exec chmod 644 {} \; && \
  find /var/www/html/wp-content/themes/bm-theme -type d -exec chmod 755 {} \;"
```

### Activate theme
```bash
# Via wp-cli in Docker container:
ssh host "docker exec wp-demo wp theme activate bm-theme"

# Verify:
ssh host "docker exec wp-demo wp theme list --status=active"
```

## Page Template (Landing)

```php
<?php
/**
 * Template Name: Landing Page
 */
get_header(); ?>
<main id="primary" class="site-main">
  <?php
  while (have_posts()) : the_post();
    the_content(); // Gutenberg content with sections
  endwhile;
  ?>
</main>
<?php get_footer(); ?>
```

## Card Variants (Gutenberg + CSS Classes)

Add visual card variety using **standard Gutenberg blocks** with CSS class overrides. No custom blocks needed.

### Base `.card` class

**User preference:** cards are white with a `shadow-md` shadow, **no border**. On hover they lift (`translateY(-4px)`) and get `shadow-lg`.

```css
.wp-block-group.card,
.wp-block-column.card,
.card {
    background: var(--c-bg);
    border-radius: var(--radius-card);
    padding: 2rem;
    box-shadow: var(--shadow-md);
    transition: box-shadow var(--transition), transform var(--transition);
}
.wp-block-group.card:hover,
.wp-block-column.card:hover,
.card:hover {
    box-shadow: var(--shadow-lg);
    transform: translateY(-4px);
}
```

The same pattern applies to `archive-card` in archive listings.

### bm-card-stack — Image top, text below
```
Group (class: bm-card-stack) → Image + Group (class: card-body) → Heading + Paragraph + Buttons
```
```css
.bm-card-stack {
    border-radius: var(--radius-card);
    overflow: hidden;
    background: var(--c-bg);
    box-shadow: var(--shadow-sm);
    transition: box-shadow var(--transition), transform var(--transition);
}
.bm-card-stack:hover {
    box-shadow: var(--shadow-lg);
    transform: translateY(-4px);
}
.bm-card-stack .wp-block-image img {
    width: 100%;
    height: 220px;
    object-fit: cover;
    display: block;
}
.bm-card-stack .card-body {
    padding: 1.5rem;
    flex: 1;
    display: flex;
    flex-direction: column;
}
.bm-card-stack .card-body .wp-block-button {
    margin-top: auto;
}
```

### bm-card-split — Text left, image right
```
Group (class: bm-card-split) → Columns (50/50) → Column(text) + Column(image)
```
```css
.bm-card-split {
    border-radius: var(--radius-card);
    overflow: hidden;
    background: var(--c-bg);
    box-shadow: var(--shadow-sm);
}
.bm-card-split .wp-block-columns {
    margin: 0 !important;
    gap: 0 !important;
}
.bm-card-split .wp-block-column {
    padding: 2rem;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.bm-card-split .wp-block-column:last-child {
    padding: 0;
}
.bm-card-split .wp-block-column:last-child .wp-block-image {
    margin: 0 !important;
    height: 100%;
}
.bm-card-split .wp-block-column:last-child img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

/* Mobile: image ALWAYS first, text below — user preference */
@media (max-width: 781px) {
    .bm-card-split .wp-block-columns {
        flex-direction: column-reverse !important;
    }
    .bm-card-split .wp-block-column {
        padding: 1.5rem !important;
    }
}
```
```
```css
.bm-card-gradient {
    border-radius: var(--radius-card);
    overflow: hidden;
    min-height: 280px;
    display: flex;
    align-items: flex-end;
}
.bm-card-gradient .wp-block-cover__inner-container {
    padding: 2rem;
    width: 100%;
}
.bm-card-gradient .wp-block-cover__inner-container h3 {
    color: #fff;
    font-size: 1.5rem;
    font-weight: 700;
}
.bm-card-gradient .wp-block-cover__inner-container p {
    color: rgba(255,255,255,0.9);
}
```

### bm-card-hero — Full-bleed image + overlay + text
```
Cover block (class: bm-card-hero) with background image → Heading + Paragraph + Buttons
```
```css
.bm-card-hero {
    border-radius: var(--radius-card);
    overflow: hidden;
    min-height: 400px;
    display: flex;
    align-items: center;
}
.bm-card-hero .wp-block-cover__inner-container {
    padding: 3rem;
    max-width: 600px;
}
.bm-card-hero .wp-block-cover__inner-container h2 {
    color: #fff;
    font-size: 2.5rem;
    font-weight: 700;
    line-height: 1.2;
}
```

## Swiper + Gutenberg Integration Pitfalls

When using the GBM slider modes (`gbm-slider`, `gbm-slider-2`, etc.) with Gutenberg group blocks:

### 🚨 PITFALL 1: Theme overrides Swiper CSS
Twenty Twenty-Five (and other FSE themes) override Swiper defaults:
- `.swiper-wrapper` gets `display: block` instead of `flex`
- `.swiper-slide` gets `flex-shrink: 1` instead of `0`

**Fix:** High-specificity `!important` rules in frontend.css:
```css
.gbm-slider.swiper .swiper-wrapper {
    display: flex !important;
    width: 100% !important;
}
.gbm-slider.swiper .swiper-slide {
    flex-shrink: 0 !important;
    height: auto !important;
}
```

### 🚨 PITFALL 2: Gutenberg `wp-block-group__inner-container` wrapper
When a Gutenberg Group block contains nested blocks, Gutenberg wraps them in a `<div class="wp-block-group__inner-container">`. The Swiper JS's `prepareSwiperDOM()` takes `el.children` — which gives only this wrapper div, not the actual slides.

**Fix in frontend.js:** Check for `__inner-container` first:
```javascript
function prepareSwiperDOM(el) {
    var wrapper = document.createElement('div');
    wrapper.className = 'swiper-wrapper';
    wrapper.setAttribute('data-gbm','1');

    // Gutenberg wraps nested blocks in __inner-container
    var container = el.querySelector(':scope > .wp-block-group__inner-container');
    var children = container ? [].slice.call(container.children) : [].slice.call(el.children);

    children.forEach(function(child) {
        child.classList.add('swiper-slide');
        wrapper.appendChild(child);
    });

    if (container && container.children.length === 0) {
        container.remove();
    }

    el.appendChild(wrapper);
}
```

### 🚨 PITFALL 3: Heredoc strips quotes from JS/CSS
Writing JavaScript/CSS via SSH heredoc (`cat > file << 'EOF'`) inside double-escaped SSH commands strips single and double quotes. **Fix:** Write locally (`write_file`), then pipe via SSH, or use base64 encoding:
```bash
cat local-file.js | ssh host "cat > /remote/path/file.js"
```

### 🚨 PITFALL 4: Swiper `loop: true` causes infinite scroll (user rejection)

**User preference (Фёдор):** Sliders must NOT loop. When reaching the last slide, the user hits the end — no wrap-around.

**Fix in frontend.js `getSwiperConfig()`:**
```javascript
var base = { 
    loop: false,   // ← NEVER true. User explicitly rejected infinite scroll
    slidesPerGroup: 1,
    autoHeight: false,
    watchSlidesProgress: true,
    spaceBetween: 0
};
```

### 🚨 PITFALL 5: Mobile slider needs first/last slide spacing (`slidesOffsetBefore/After`)

On mobile, sliders span `100vw` (full viewport width). Without an offset, the first slide starts at the pixel edge — Фёдор: "слайд начинается у самого края экрана и смотрится некрасиво".

**Fix:** Add `slidesOffsetBefore` and `slidesOffsetAfter` to the mobile (base) Swiper config. Explicitly reset them to `0` in desktop breakpoints:

```javascript
if (el.classList.contains('gbm-slider')) {
    base.slidesPerView = 'auto';
    base.spaceBetween = 12;
    base.slidesOffsetBefore = 24;   // ← 1.5rem spacing from left edge
    base.slidesOffsetAfter = 24;    // ← spacing from right edge
    base.breakpoints = {};
    base.breakpoints[MOBILE_BREAKPOINT] = {
        slidesPerView: 1,
        spaceBetween: 0,
        slidesOffsetBefore: 0,      // ← reset on desktop
        slidesOffsetAfter: 0
    };
}
```

Apply to all slider modes: `gbm-slider`, `gbm-slider-2`, `gbm-slider-3`, `gbm-slider-mob`.

### 🚨 PITFALL 6: Slider container has CSS Grid from Gutenberg
Gutenberg Group blocks with `is-layout-grid` class force CSS Grid on the container, conflicting with Swiper's flex layout.

**Fix in CSS:**
```css
.gbm-slider.swiper {
    display: block !important;
    grid-template-columns: none !important;
}
```

## Mobile Partial Reveal Pattern

For sliders on mobile: show 75% of current slide + edge of next slide (proves it's a slider).

```javascript
// JS configuration
base.slidesPerView = 'auto';   // allow auto width
base.spaceBetween = 12;        // gap between slides
```

```css
/* CSS — slides 75% width on mobile */
@media (max-width: 781px) {
    .gbm-slider.swiper .swiper-slide {
        width: 75% !important;
    }
}

/* Desktop — full width for single slider */
@media (min-width: 782px) {
    .gbm-slider.swiper .swiper-slide {
        width: 100% !important;
    }
}
```

### Scroll blocks (non-swiper) — same 75% pattern
```css
@media (max-width: 781px) {
    .gbm-scroll > * {
        width: 75%;  /* partial reveal, regular scroll */
        flex: 0 0 auto;
        scroll-snap-align: start;
    }
    .gbm-scroll-sm > * {
        width: 40%;  /* mini scroll — more items visible */
        flex: 0 0 auto;
        scroll-snap-align: start;
    }
}
```

## Related Skills

### 🚨 PITFALL 5: Card content in sliders needs equal-height layout

When stack cards (`bm-card-stack`) are used inside sliders (`gbm-slider`, `gbm-slider-2`, etc.), cards may differ in height because content varies. Fix by forcing flex column with button at bottom:

```css
.gbm-slider .bm-card-stack,
.gbm-slider-2 .bm-card-stack,
.gbm-slider-3 .bm-card-stack,
.gbm-slider-mob .bm-card-stack {
    height: 100%;
    display: flex;
    flex-direction: column;
}
.gbm-slider .bm-card-stack .card-body,
.gbm-slider-2 .bm-card-stack .card-body,
.gbm-slider-3 .bm-card-stack .card-body,
.gbm-slider-mob .bm-card-stack .card-body {
    flex: 1;
    display: flex;
    flex-direction: column;
}
.gbm-slider .bm-card-stack .card-body .wp-block-button,
.gbm-slider-2 .bm-card-stack .card-body .wp-block-button,
.gbm-slider-3 .bm-card-stack .card-body .wp-block-button,
.gbm-slider-mob .bm-card-stack .card-body .wp-block-button {
    margin-top: auto;
}
```

### 🚨 PITFALL 6: wp-cli content update with complex HTML

WordPress post content (Gutenberg block markup) contains nested quotes, HTML, and special characters. Direct `wp post update --post_content="..."` via SSH shell will break.

**Fix — always write content to a file first:**

```bash
# Write content to file on host
cat > /tmp/content.html << 'HTML'
(complex Gutenberg HTML here)
HTML

# Copy to container and update
docker cp /tmp/content.html wp-demo:/tmp/
docker exec wp-demo wp post update <POST_ID> --post_content="$(cat /tmp/content.html)" --allow-root

# Or pipe directly:
cat /tmp/content.html | docker exec -i wp-demo wp post update <POST_ID> --allow-root
```

### 🚨 PITFALL 7: Image reuse — one image, multiple contexts

When building demo pages, upload ONE image to WordPress media library and reuse it everywhere:

```bash
# Download a suitable image
curl -sL -o /tmp/bg.jpg 'https://images.unsplash.com/photo-<ID>?w=1920&q=80'

# Copy to Docker container
docker cp /tmp/bg.jpg wp-demo:/tmp/

# Import into WordPress
docker exec wp-demo wp media import /tmp/bg.jpg --title="Title" --alt="Alt"

# Result: attachment ID (e.g. 90), URL: http://site/wp-content/uploads/2026/06/bg.jpg
```

Use the same image ID (e.g. `wp-image-90`) in Cover blocks, card images, galleries. This keeps the demo page lightweight.

### Archive Cards — match base card style

Archive listings (`archive.php`) should use the same card style: no border, shadow-md:

```css
.archive-card {
    background: var(--c-bg);
    border-radius: var(--radius-card);
    padding: 2rem;
    margin-bottom: 1.5rem;
    box-shadow: var(--shadow-md);
    transition: box-shadow var(--transition);
}
.archive-card:hover {
    box-shadow: var(--shadow-lg);
}
```

## Mobile: Sliders Full-Width (100vw)

Требование: на мобильном слайдеры должны идти на всю ширину экрана, а не только внутри контейнера.

Добавляется в файл слайдера (например, `gblocks-block-modes/assets/frontend.css`):

```css
@media (max-width: 781px) {
    .gbm-slider.swiper,
    .gbm-slider-2.swiper,
    .gbm-slider-3.swiper,
    .gbm-slider-mob.swiper {
        width: 100vw !important;
        margin-left: calc(-1 * (100vw - 100%) / 2) !important;
        border-radius: 0 !important;
    }
}
```

Формула сдвига: `margin-left: calc(-1 * (100vw - 100%) / 2)` — центрирует блок относительно viewport.

## Cover + Slider Combo

Pattern: Gutenberg Cover block containing a heading, paragraph, and a GBM slider. Three variants:
- **Light grey**: `customOverlayColor="#f1f5f9"`, `dimRatio=100` (subtle section bg)
- **Brand teal**: `customOverlayColor="#0d9488"`, `dimRatio=100` (accent section)
- **Dark**: `customOverlayColor="#0f172a"`, `dimRatio=100` (dark section, white text)
- **Image + blue overlay**: Cover with image URL + `customOverlayColor="#1e3a5f"`, `dimRatio=60`

All sliders work inside Cover blocks without extra JS — `prepareSwiperDOM` already handles `__inner-container` nesting.

## Scroll Blocks with Gutenberg (`gbm-scroll`, `gbm-scroll-sm`)

Проблема: Gutenberg wraps nested blocks in `.wp-block-group__inner-container`. CSS `.gbm-scroll > *` targets only this wrapper, not the cards.

Fix:
```css
@media (max-width: 781px) {
    .gbm-scroll > .wp-block-group__inner-container,
    .gbm-scroll-sm > .wp-block-group__inner-container {
        display: flex !important;
        flex-wrap: nowrap !important;
        gap: 1rem;
    }
    .gbm-scroll > * > * {
        flex: 0 0 auto;
        width: 75%;
        scroll-snap-align: start;
    }
    .gbm-scroll-sm > * > * {
        flex: 0 0 auto;
        width: 40%;
        scroll-snap-align: start;
    }
}
```

## Demo Page with All Variants

Create a comprehensive demo page to showcase all card types, sliders, and Gutenberg blocks:

1. **Hero** — Cover (bm-card-hero) with image, overlay, heading, CTA
2. **Stack card** — Image top, title, text, button
3. **Slider (gbm-slider)** — 3+ stack cards
4. **Slider (gbm-slider-2)** — 4+ cards, 2 on desktop
5. **Split card** — Text left, image right (bm-card-split)
6. **Grid 2-up** — gbm-grid-2-mob with stack cards
7. **Gradient card** — Cover with overlay (bm-card-gradient)
8. **Scroll (gbm-scroll)** — horizontal on mobile
9. **Mini-scroll** (gbm-scroll-sm)
10. **Quote accent** (gbm-quote-accent)
11. **Media & Text** — standard Gutenberg block
12. **Gallery** — 6 images in 3 columns
13. **Cover** — plain with CTA
14. **Hide on mobile** (gbm-hide-mob)
15. **Icon columns** — 3-column layout
16. **Mobile-only slider** (gbm-slider-mob)

## Image Upload & Reuse

Upload ONE image to WordPress media library and reuse everywhere (keeps demo page lightweight):

```bash
# 1. Download a suitable image to the host
curl -sL -o /tmp/bg.jpg 'https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=1920&q=80'

# 2. Copy into WordPress Docker container
docker cp /tmp/bg.jpg wp-demo:/tmp/

# 3. Import via wp-cli (capture attachment ID)
docker exec wp-demo wp media import /tmp/bg.jpg --title="Title" --alt="Alt" --allow-root

# 4. Get the image URL
docker exec wp-demo wp post get <ATTACHMENT_ID> --field=guid --allow-root
# → http://site/wp-content/uploads/2026/06/bg.jpg
```

Use the same image ID (e.g. `wp-image-90`) in all Cover blocks, card images, and galleries. All block content references the same attachment.

## Updating Page Content via wp-cli (PITFALL: quoting)

Gutenberg block markup contains nested quotes, HTML, and special characters. Direct `--post_content="..."` via SSH shell WILL break.

**Fix — always write content to a file first:**

```bash
# Method A: write on host, copy to container, update
scp -i ~/.ssh/id_ed25519 local-content.html root@HOST:/tmp/content.html
ssh root@HOST "docker cp /tmp/content.html wp-demo:/tmp/ && docker exec wp-demo wp post update <POST_ID> --post_content=\"\$(cat /tmp/content.html)\" --allow-root"

# Method B: write file locally (write_file), pipe via SSH
cat /tmp/content.html | ssh root@HOST "docker exec -i wp-demo wp post update <POST_ID> --allow-root"

# Method C (base64 for complex content, avoid shell escaping hell):
CONTENT_B64=$(base64 -w0 /tmp/content.html)
ssh root@HOST "echo '$CONTENT_B64' | base64 -d | docker exec -i wp-demo wp post update <POST_ID> --allow-root"
```

## Related Skills

- `gutenberg-block-development` — GBM block modes (slider, scroll, grid modes) including the `loop: false` requirement, `__inner-container` handling, and mobile partial-reveal patterns
- `wordpress-gutenberg-blocks` — Custom block development (block.json, render.php, JS)
- `design-quality-system` — Design standards, Golden Library reference
