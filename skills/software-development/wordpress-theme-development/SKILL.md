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

### Three cover alignment modes (None / Wide / Full)

**User preference (Фёдор):** Cover blocks on landing pages must support three distinct alignment modes:

| Mode | Block (bg) | Inner content | Gutenberg setting | CSS applied |
|------|------------|---------------|-------------------|-------------|
| **None** | inside `.entry-content` container | inside `.entry-content` container | `""` (no align) or `"center"` | **NO special CSS** — natural flow within `.entry-content` |
| **Wide** | full viewport (100vw) | constrained to `--site-shell-max` (1180px) | `"wide"` | bg breaks out (+negative margins), inner-container constrained |
| **Full** | full viewport (100vw) | full viewport (100vw) | `"full"` | bg breaks out, inner-container unrestricted (`max-width: none`) |

### 🚨 PITFALL: WP core `overflow: clip` clips cover background on full/wide

WordPress core CSS sets `overflow: clip` on `.wp-block-cover`. When wide/full mode uses negative margins to break out of the parent container, the absolutely-positioned background elements (`.wp-block-cover__background`, `.has-background-dim`) get clipped.

**Symptom:** Cover background color/gradient cuts off at the parent container boundary. User says "фон обрывается".

**Fix:** Add `overflow: visible` to `.wp-block-cover.alignwide` and `.wp-block-cover.alignfull`.

**CRITICAL — None mode:** Do NOT set `max-width` or margin on `.wp-block-cover:not(.alignfull):not(.alignwide)`. None must have NO custom CSS — just inherit `.entry-content` width naturally. Setting `max-width: 720px` on None shrinks it when the user wants natural container width (Фёдор explicitly rejected narrowing None).

**Required CSS (place in an ENQUEUED CSS file — style.css is safe):**

```css
/* Prerequisite: constrain entry-content on landing pages */
.landing-page .entry-content {
    max-width: var(--site-shell-max);
    margin: 0 auto;
    padding: 0 var(--site-shell-pad);
}

/* Mode 2: Wide — bg full-width, content in container */
.wp-block-cover.alignwide {
    width: 100vw;
    max-width: 1920px;
    margin-left: calc(50% - 50vw);
    margin-right: calc(50% - 50vw);
    overflow: visible;              /* override WP core overflow:clip that clips background */
}
.wp-block-cover.alignwide .wp-block-cover__inner-container {
    max-width: var(--site-shell-max);
    margin: 0 auto;
    padding: 0 var(--site-shell-pad);
}

/* Mode 3: Full — everything full-width (capped at 1920px) */
.wp-block-cover.alignfull {
    width: 100vw;
    max-width: 1920px;
    margin-left: calc(50% - 50vw);
    margin-right: calc(50% - 50vw);
    overflow: visible;              /* override WP core overflow:clip that clips background */
}
.wp-block-cover.alignfull .wp-block-cover__inner-container {
    max-width: none;
    padding: 0;
}

/* @media (max-width: 1920px): .alignwide/.alignfull naturally fill viewport (100vw < 1920px) */
/* @media (min-width: 1921px): both cap at 1920px + negative-margin centering keeps bg full-width */
```

**Critical preconditions:**
1. Theme must have `add_theme_support('align-wide')` in `functions.php`
2. `.entry-content` wrapper (from `the_content()`) must have a defined `max-width` — otherwise all modes appear full-width
3. The variables `--site-shell-max`, `--site-shell-pad`, `--entry-default-max` must be defined in `:root`
4. `.entry-content` parent must NOT have `overflow: hidden` (prevents negative-margin breakout)
5. **The CSS file being edited must be ENQUEUED** via `wp_enqueue_style()` in `functions.php`. Editing `css/content.css` through the theme editor is useless if it's loaded via @import in `style.css` — @import is just documentation, not the actual loading mechanism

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

### 🚨 PITFALL: Editing WP theme CSS via admin — @import != enqueue

When editing theme CSS through `Внешний вид → Редактор тем`, the file browser shows ALL theme files including `css/content.css`. But **the file being visible in the editor does NOT mean it's loaded on the page**.

The `@import url("css/content.css")` in `style.css` is for **organization only** — WordPress themes load CSS via individual `wp_enqueue_style()` calls in `functions.php`. In gbm-template, files like `css/gutenberg-styles.css` and `css/layout.css` are enqueued directly, while `css/content.css` via @import is **not loaded**.

**Diagnosis — check which CSS files are actually loaded:**
```javascript
// In browser console:
Array.from(document.querySelectorAll('link[rel=stylesheet]')).map(l=>l.href)
```

**Fix:** Always edit a file that IS enqueued — check `functions.php` for `wp_enqueue_style()` calls first. Common loaded files: `style.css`, `css/gutenberg-styles.css`, `css/layout.css`, individual `css/blocks/*.css` files.

**Nonce for theme editor curl:** The theme editor uses `<input type="hidden" id="nonce" name="nonce" value="..." />` (NOT `_wpnonce` like other WP admin pages). Extract it with:
```bash
grep -oP 'name="nonce" value="\K[^"]+' /path/to/saved-page.html
```

### 🚨 PITFALL: Browser cache — CSS edit doesn't appear on frontend

After editing `style.css` via the theme editor, the browser still shows the OLD styles. The file on the server has the new CSS, but `style.css?ver=1.0.0` (with the enqueued version from `_S_VERSION` in `functions.php`) is cached.

**Root cause:** The WordPress enqueue version (`_S_VERSION = '1.0.0'` in `functions.php`) hasn't changed, so the browser loads the cached file even though the server file has new content.

**Fix options:**
1. **Hard refresh** — `Ctrl+Shift+R` / `Cmd+Shift+R` forces browser to bypass cache
2. **Bump `_S_VERSION`** — change to `'1.0.1'` in `functions.php` to change the `?ver=` param
3. **Changing `Version:` in style.css header** — does NOT affect the enqueued version. The version comes ONLY from `_S_VERSION` in `functions.php` (or the `$ver` parameter passed to `wp_enqueue_style()`)
4. **Additional CSS via customizer** — saved in DB, not cached as aggressively

**Verification:**
```javascript
// Check what version the browser loaded
Array.from(document.querySelectorAll('link[rel=stylesheet]'))
  .filter(l => l.href.includes('style.css'))
  .map(l => l.href)
// Should show updated ?ver= param

// Check if server file has the new CSS (ignoring cache)
fetch('/wp-content/themes/gbm-template/style.css?bust='+Date.now())
  .then(r=>r.text()).then(t=>t.includes('alignwide'))
```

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

### 🚨 PITFALL 4: Swiper v11 CDN — must use `swiper-bundle.min.js`, not `swiper.min.js`

**🚨 CRITICAL:** Swiper v11 CDN has TWO build variants:
- `swiper.min.js` — **core only** (no Pagination, Navigation, or other modules)
- `swiper-bundle.min.js` — **full bundle** (includes all modules)

If the page loads `swiper.min.js`, the Pagination and Navigation JavaScript modules are NOT available — `Swiper.Pagination === undefined`. The DOM elements (`.swiper-pagination`, `.swiper-button-next`) exist in the DOM, but Swiper cannot initialize them. The `swiper.pagination` property is `undefined`, and pagination bullets never render.

**Symptom in browser console:**
```javascript
// Pagination is not initialized
var sw = document.querySelector('.swiper')?.swiper;
console.log(sw.params.pagination?.type);  // "none" even when type:'bullets' is set
console.log(sw.pagination?.el);            // undefined — no pagination module
console.log(typeof Swiper.Pagination);      // undefined — module not loaded
```

**Fix — enqueue `swiper-bundle.min.js` instead of `swiper.min.js`:**
```php
// ❌ WRONG — core-only, no pagination/navigation
wp_enqueue_script('swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/swiper.min.js', [], '11', true);

// ✅ CORRECT — full bundle with all modules
wp_enqueue_script('swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.js', [], '11', true);
```

**IMPORTANT:** If both the theme AND a plugin enqueue Swiper, the LAST one to load wins. Check both files — the later one may reload a core-only version over the bundle.

```bash
# Find ALL swiper CDN references in your WordPress
grep -rn 'swiper.*cdn\|swiper\.min\.js\|swiper-bundle' /var/www/html/wp-content/plugins/ /var/www/html/wp-content/themes/
```

### 🚨 PITFALL 5: Swiper v11 — pagination needs explicit `type: 'bullets'`

In Swiper v11, passing `pagination: { el: pag, clickable: true }` without an explicit `type` can result in `type: 'none'`. The default type "bullets" is not always assumed.

**Fix in frontend.js:**
```javascript
// ❌ WRONG — type defaults to 'none' in some v11 builds
config.pagination = { el: pag, clickable: true };

// ✅ CORRECT — explicitly set type
config.pagination = { el: pag, clickable: true, type: 'bullets' };
```

**Also fix after Swiper is initialized — verify pagination is working:**
```javascript
// In browser console, check rendered bullets
document.querySelectorAll('.swiper-pagination-bullet').length;
```

### 🚨 PITFALL 6: Navigation buttons white circles — misdiagnosed as pagination

When a user reports "two white circles with a border at the bottom-left of the slider", the most likely culprit is **Swiper navigation buttons** (`.swiper-button-prev` / `.swiper-button-next`), not pagination bullets. Key differences:

| Feature | Navigation buttons | Pagination bullets |
|---------|-------------------|-------------------|
| Quantity | Always **exactly 2** (prev + next) | Variable (3 for 3 slides) |
| Arrangement | **Stacked vertically** on mobile (bottom-left) | **Horizontal row** at the bottom |
| Size | 40×40px circles | 8×8px small dots |
| Style | White bg + shadow | Dark/barely visible |
| CSS class | `.swiper-button-prev`, `.swiper-button-next` | `.swiper-pagination-bullet` |

**Diagnosis:**
```javascript
// Is it navigation buttons? (two white circles)
var navBtns = document.querySelectorAll('.swiper-button-prev, .swiper-button-next');
console.log('Navigation buttons:', navBtns.length, '(expected 2 per slider)');
if (navBtns[0]) {
  var s = getComputedStyle(navBtns[0]);
  console.log('Style:', 'bg=' + s.backgroundColor, 'radius=' + s.borderRadius, 'shadow=' + s.boxShadow);
}

// Is it pagination bullets?
console.log('Pagination bullets:', document.querySelectorAll('.swiper-pagination-bullet').length);
```

**Fix — hide navigation buttons (if not needed):**
```css
.gbm-slider.swiper .swiper-button-next,
.gbm-slider.swiper .swiper-button-prev {
    display: none !important;
}
```

**Fix — keep navigation buttons but restyle (teal circles):**
```css
.gbm-slider.swiper .swiper-button-next,
.gbm-slider.swiper .swiper-button-prev {
    width: 32px;
    height: 32px;
    background: var(--c-primary, #0d9488) !important;
    border-radius: 50%;
    box-shadow: 0 2px 6px rgba(0,0,0,0.15);
    color: #fff !important;
}
```

### 🚨 PITFALL 7: Swiper pagination — default circles → Dzen-style bars

**User preference (Фёдор):** Пагинация как в Яндекс.Дзене — тонкие горизонтальные полоски, не круги.

**Dzen-style pagination CSS (thin bars with width transition):**

```css
/* Пагинация — полоски (стиль Яндекс.Дзен) */
.gbm-slider.swiper .swiper-pagination,
.gbm-slider-2.swiper .swiper-pagination,
.gbm-slider-3.swiper .swiper-pagination,
.gbm-slider-mob.swiper .swiper-pagination {
    position: relative;
    margin-top: 1rem;
    display: flex;
    justify-content: center;
    gap: 6px;
}

.gbm-slider.swiper .swiper-pagination-bullet,
.gbm-slider-2.swiper .swiper-pagination-bullet,
.gbm-slider-3.swiper .swiper-pagination-bullet,
.gbm-slider-mob.swiper .swiper-pagination-bullet {
    width: 24px;
    height: 3px;
    border-radius: 2px;
    background: var(--wp--preset--color--accent, #0d9488);
    opacity: 0.3;
    transition: width 0.3s ease, opacity 0.3s ease;
    border: none;
}

.gbm-slider.swiper .swiper-pagination-bullet-active,
.gbm-slider-2.swiper .swiper-pagination-bullet-active,
.gbm-slider-3.swiper .swiper-pagination-bullet-active,
.gbm-slider-mob.swiper .swiper-pagination-bullet-active {
    width: 40px;
    opacity: 1;
}
```

**Where to apply this CSS:**
1. ✅ **Additional CSS (customizer)** — `Внешний вид → Настроить → Дополнительные стили`. Работает всегда, даже при `DISALLOW_FILE_EDIT`. Сохраняется в БД (theme_mods).
2. ❌ **Plugin file editor** — не работает при `DISALLOW_FILE_EDIT` в wp-config.php. Для правки `frontend.css` плагина нужен `docker cp` или SSH.

**🚨 Если Additional CSS не перебивает frontend.css — добавь `!important`:**
Additional CSS и `frontend.css` плагина имеют одинаковую специфичность селекторов (`.gbm-slider.swiper .swiper-pagination-bullet`). Additional CSS подгружается ПОСЛЕ frontend.css, но WordPress может изменить порядок. Если на мобильном телефоне пагинация всё ещё круги, а не полоски — добавь `!important`:
```css
.gbm-slider.swiper .swiper-pagination-bullet {
    width: 24px !important;
    height: 3px !important;
    border-radius: 2px !important;
    background: var(--wp--preset--color--accent, #0d9488) !important;
    opacity: 0.3 !important;
    border: none !important;
}
```

**Опубликовать через кастомайзер:**
1. Открыть `Внешний вид → Настроить → Дополнительные стили`
2. Вставить CSS (лучше через `browser_type`, а не через JS — текстовое поле CodeMirror не отслеживает JS-изменения)
3. Нажать `Опубликовать` (кнопка активируется только при реальном вводе текста с клавиатуры)

**Why pagination may not appear in desktop browser testing:**
- Slider JS (`frontend.js` `getSwiperConfig`) sets `slidesPerView: 'auto'` on desktop (>781px)
- All slides may fit side-by-side → Swiper shows no pagination (nothing to paginate)
- Pagination only renders in mobile viewport (<781px) where `slidesPerView: 1`
- To test: switch browser to mobile viewport emulation (<781px width)

### 🚨 PITFALL 5: Swiper `loop: true` causes infinite scroll (user rejection)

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

### 🚨 PITFALL 6: Mobile slider needs first/last slide spacing (`slidesOffsetBefore/After`)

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

### Free‑слайдер (freeMode) — Swiper как Scroll

Альтернатива CSS scroll-блокам: Swiper с `freeMode: true` ведёт себя как плавный горизонтальный скролл, но с возможностью тонкой кастомизации (отступы, breakpoints):

```javascript
// frontend.js config
base.slidesPerView = 'auto';
base.spaceBetween = 12;
base.slidesOffsetBefore = 16;
base.freeMode = true;
base.freeModeMomentum = true;
```

**Когда использовать:**
- Нужен отступ первого слайда (`slidesOffsetBefore`)
- Нужны breakpoints (мобила 75%, десктоп другая ширина)
- Нужна инерция/физика листания (momentum)
- Не нужна пагинация/навигация

**Когда НЕ использовать:**
- Нужен принудительный snap к слайдам (тогда обычный Swiper без freeMode)
- Нужна пагинация (freeMode не сочетается с точной позицией слайда)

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

### 🚨 PITFALL 7: Card content in sliders needs equal-height layout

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

### 🚨 PITFALL 15: `height: 100%` in flex-row has cyclic dependency — use CSS Grid

**Problem:** In `display: flex; flex-direction: row`, setting `height: 100%` on children creates a cyclic dependency — child's height references container's height, but container's height is determined by tallest child. Browser resolves `100%` to `auto`. `align-items: stretch` also fails without explicit container height.

**Fix — use CSS Grid instead of flex for desktop:**
```css
@media (min-width: 782px) {
    .gbm-scroll, .gbm-scroll-sm {
        display: grid !important;
        grid-auto-flow: column !important;
        grid-auto-columns: 1fr !important;
        gap: var(--wp--style--block-gap, 1rem) !important;
    }
    .gbm-scroll > *, .gbm-scroll-sm > * {
        height: 100% !important;
    }
}
```

CSS Grid always makes all cells in same row same height — no cyclic dependency.

### 🚨 PITFALL 16: Cover blocks in sliders — need `min-height: 100%`

`wp-block-cover` with inline `min-height: 250px` won't stretch in taller grid/flex row:
```css
.gbm-slider .wp-block-cover,
.gbm-slider-2 .wp-block-cover,
.gbm-slider-3 .wp-block-cover,
.gbm-slider-mob .wp-block-cover,
.gbm-scroll .wp-block-cover,
.gbm-scroll-sm .wp-block-cover {
    min-height: 100% !important;
    height: 100% !important;
}
```

### 🚨 PITFALL 17: gbm-scroll/scroll-sm needs `display` on desktop

Mobile-only media query sets `display: flex`, but desktop reverts to Gutenberg default. `align-items: stretch` alone does nothing:
```css
/* ❌ DOES NOTHING — no display property */
@media (min-width: 782px) {
    .gbm-scroll, .gbm-scroll-sm { align-items: stretch !important; }
}
```
Fix — always pair with explicit `display: grid; grid-auto-flow: column`.

### 🚨 PITFALL 18: Mobile Swiper needs separate equal-height CSS

On mobile (< 782px), frontend.js transforms DOM into Swiper structure. Desktop grid rules don't apply. Add separate mobile rules:

```css
@media (max-width: 781px) {
    /* swiper-slides are flex containers */
    .gbm-slider .swiper-slide,
    .gbm-slider-2 .swiper-slide,
    .gbm-slider-3 .swiper-slide,
    .gbm-slider-mob .swiper-slide {
        display: flex !important;
        flex-direction: column !important;
        height: auto !important;
    }
    /* children fill slide height */
    .gbm-slider .swiper-slide > *,
    .gbm-slider-2 .swiper-slide > *,
    .gbm-slider-3 .swiper-slide > *,
    .gbm-slider-mob .swiper-slide > * {
        flex: 1 1 auto !important;
        height: 100% !important;
        min-height: 100% !important;
    }
    /* Cover blocks stretch in mobile swiper */
    .gbm-slider .wp-block-cover,
    .gbm-slider-2 .wp-block-cover,
    .gbm-slider-3 .wp-block-cover,
    .gbm-slider-mob .wp-block-cover {
        min-height: 100% !important;
        height: 100% !important;
    }
    /* bm-card-stack stretch in mobile swiper */
    .gbm-slider .bm-card-stack,
    .gbm-slider-2 .bm-card-stack,
    .gbm-slider-3 .bm-card-stack,
    .gbm-slider-mob .bm-card-stack {
        height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
    }
}
```

**Diagnosis — check swiper instance heights:**
```javascript
var sw = document.querySelector('.gbm-slider-mob.swiper')?.swiper;
if (sw) sw.slides.forEach(function(s,i){console.log(i,Math.round(s.getBoundingClientRect().height))});
```

### Verification protocol for equal-height fixes

Фёдор requires **visual + console verification** — NEVER rely on console alone:

1. **Console check** — `browser_console` to measure all slider child heights
2. **Visual check** — `browser_vision` screenshot at both desktop (≥782px) and mobile (<782px)
3. **Both modes** — grid/flex desktop mode AND Swiper mobile mode need separate CSS
4. **Verify delegation results** — if delegating to a subagent, manually re-verify with browser tools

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

### 🚨 PITFALL 9: is-style-outline--1 button inherits body text color instead of accent/primary

**Symptom:** An `is-style-outline--1` button appears with gray/dark outline instead of teal/accent color. The button text and border are `#1e293b` (body text) instead of `#0d9488` (primary).

**Root cause:** WordPress' built-in CSS for `is-style-outline--1` uses `color: currentColor`, which inherits from the nearest ancestor with an explicit `color`. If no ancestor sets `color`, it falls through to `body` → `var(--c-text, #1e293b)`, not the primary/accent color.

### 🚨 PITFALL 10: `--wp--preset--color--accent` not defined in theme

**Symptom:** Gutenberg blocks and plugins that reference `var(--wp--preset--color--accent)` render with a fallback color instead of the expected teal (#0d9488). The SWiper pagination bullets may show the wrong color.

**Root cause:** WordPress FSE themes define `--wp--preset--color--accent` as part of `theme.json`. Custom themes (like BM Theme) define colors in `variables.css` but may forget to also set the `--wp--preset--` prefixed variables.

**Fix — add to `variables.css`:**  
```css
:root {
  /* ... existing variables ... */
  --wp--preset--color--accent: #0d9488;  /* ← add this */
}
```

### 🚨 PITFALL 11: Double padding — slider inherits section padding + Swiper offset

**Symptom:** First slide in a slider has ~40-48px of left padding instead of the expected 24px. User says \"отступ слишком большой\" despite `slidesOffsetBefore` being set to 24 or 16.

**Root cause:** Slider blocks are rendered as Gutenberg Group blocks (`<div class=\"wp-block-group gbm-slider swiper\">`). The theme's `sections.css` applies:  
```css
.entry-content > .wp-block-group {
    padding: 4rem 2rem;        /* desktop */
}
@media (max-width: 768px) {
    .entry-content > .wp-block-group {
        padding: 2rem 1.5rem;  /* mobile — 24px */
    }
}
```

The slider is a `.wp-block-group`, so it inherits this `padding-left: 1.5rem` (24px). Then `slidesOffsetBefore: 24` from Swiper adds ANOTHER 24px. **Total = 48px.** The user sees a huge left gap.

**Fix — reset padding on slider groups:**  
```css
.gbm-slider.swiper,
.gbm-slider-2.swiper,
.gbm-slider-3.swiper,
.gbm-slider-mob.swiper {
    padding-left: 0 !important;
    padding-right: 0 !important;
}
```

After resetting CSS padding, the only left offset is `slidesOffsetBefore` from Swiper config. Set it to match the text padding of the surrounding sections (typically 24px = 1.5rem).

**Always check BOTH sources of offset when debugging first-slide padding issues:**
1. CSS `padding-left` on the slider container (from `.entry-content > .wp-block-group`)
2. Swiper `slidesOffsetBefore` in frontend.js

### 🚨 PITFALL 12: Additional CSS in customizer — JS-assigned values not saved

**Problem:** You paste CSS into the customizer's textarea via `browser_console` JS (e.g. `document.querySelector('textarea').value = '...'`), but the changes don't appear on the site. The customizer's CodeMirror editor doesn't detect programmatic value changes.

**Symptom:**  
1. You set `textarea.value` via JS  
2. The Publish button stays disabled (\"Опубликовано\" instead of \"Опубликовать\")  
3. You click \"Закрыть\" instead — changes are lost  
4. Even if you manually trigger `new Event('input', {bubbles: true})`, the customizer may not respond  

**Fix — always type via `browser_type`:**  
```javascript
// ❌ WON'T WORK — CodeMirror ignores JS value changes
var ta = document.querySelector('textarea');
ta.value = 'my css';
ta.dispatchEvent(new Event('input', {bubbles: true}));

// ✅ WORKS — browser_type triggers CodeMirror properly
// First clear the field: click the textarea ref
// Then type:
browser_type(ref='@e11', text='/* комментарий */\\n.my-class { color: red; }');
// Or type a space at the end to trigger the change event:
browser_type(ref='@e11', text=' ');
```

**Verification workflow after editing via JS:**  
1. Set `textarea.value` via JS  
2. Type ONE character via `browser_type` (a space is enough)  
3. Check if Publish button is now active (\"Опубликовать\")  
4. Click Publish  
5. Verify on the frontend: `document.querySelector('#wp-custom-css')?.textContent`

### 🚨 PITFALL 11: Editing plugin CSS through the admin is blocked — use Docker SSH

**Problem:** `DISALLOW_FILE_EDIT` in `wp-config.php` blocks both the Plugin Editor and Theme Editor in the WordPress admin. You cannot edit `frontend.css` through the web interface.

**Option A — Direct Docker edit via SSH (preferred):**  
```bash
# 1. Read current file
ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@HOST_IP "docker exec wp-demo cat /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css"

# 2. Write fix locally (execute_code with replace), upload via SCP
scp -i ~/.ssh/id_ed25519 /tmp/fixed-file.css root@HOST_IP:/tmp/fixed-file.css

# 3. Copy into container and fix permissions
ssh root@HOST_IP "docker cp /tmp/fixed-file.css wp-demo:/tmp/fixed-file.css && docker exec wp-demo sh -c 'cp /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css.bak && cp /tmp/fixed-file.css /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css && chown www-data:www-data /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css && chmod 644 /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css'"
```

**Option B — WordPress Customizer Additional CSS (for quick fixes):**  
1. Navigate to `http://SITE/wp-admin/customize.php`  
2. Click `Дополнительные стили`  
3. Enter CSS  
4. **Important:** Type CSS via `browser_type` (not JS) to trigger the CodeMirror change event. JS-assigned textarea.value changes are NOT detected by the customizer  
5. Click `Опубликовать`

**Why Additional CSS may not override plugin frontend.css:**  
Both have IDENTICAL selector specificity (e.g. `.gbm-slider.swiper .swiper-pagination-bullet`). The plugin's CSS is loaded before `wp-custom-css`, so in theory the later one wins. But if WordPress changes the enqueue order or the plugin uses `!important`, Additional CSS loses. **Fix:** use `!important` in Additional CSS, or edit the plugin file directly via Docker.

### 🚨 PITFALL 13: Scroll blocks — images not full width on mobile

**Symptom:** In horizontal scroll blocks (`gbm-scroll`, `gbm-scroll-sm`) on mobile, images inside cards appear cropped or not filling the card width. The image may be smaller than the card container.

**Root cause:** The scroll CSS sets width on the card containers (75% or 40%), but images inside inherits their natural width or a fixed width from theme CSS. Without explicit `width: 100%`, images overflow or underflow.

**Fix — add to `frontend.css`:**
```css
@media (max-width: 781px) {
    .gbm-scroll img,
    .gbm-scroll-sm img {
        width: 100% !important;
        height: 220px !important;
        object-fit: cover !important;
        display: block;
    }
}
```

### 🚨 PITFALL 14: slidesOffsetBefore/After causes inconsistent spacing

**Symptom:** First slide in a slider has extra padding/offset on the left side compared to other slides. User reports "первый слайд имеет отступ слева лишний".

**Root cause:** `getSwiperConfig()` in `frontend.js` sets `slidesOffsetBefore: 24` and `slidesOffsetAfter: 24` for all sliders. While this provides a nice 1.5rem inset on mobile, if breakpoints don't properly reset them, desktop views inherit the offset.

**Fix — reset offsets in desktop breakpoints:**
```javascript
base.breakpoints[MOBILE_BREAKPOINT] = {
    slidesPerView: 1,
    spaceBetween: 0,
    slidesOffsetBefore: 0,   // ← critical: reset!
    slidesOffsetAfter: 0     // ← critical: reset!
};
```

**If the offset is unwanted on ALL viewports:** set to 0 entirely:
```javascript
base.slidesOffsetBefore = 0;  // ← was 24
base.slidesOffsetAfter = 0;   // ← was 24
```

**Diagnosis:**
```javascript
var sw = document.querySelector('.gbm-slider.swiper')?.swiper;
console.log('Offsets:', 'before=' + sw.params.slidesOffsetBefore, 'after=' + sw.params.slidesOffsetAfter);
```

## Related Skills
- `wordpress-gutenberg-blocks` — Custom block development (block.json, render.php, JS)
- `gutenberg-block-development` — GBM block modes, Swiper integration
- `design-quality-system` — Design standards, Golden Library reference

### Reference: Cover alignment modes
See `references/cover-alignment-css.md` for the complete CSS setup for None/Wide/Full cover alignment, including the `overflow: visible` fix for background clipping and `max-width: 1920px` cap.
