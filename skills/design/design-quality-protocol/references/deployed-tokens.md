# Deployed design-tokens.css locations

## CMS (GrapesJS)
- **Server path:** `/opt/data/cms-php/css/design-tokens.css`
- **Public URL:** `http://91.132.57.16:8093/css/design-tokens.css`
- **Deployed to:** `/var/www/html/css/design-tokens.css` inside cms-php container
- **Loaded via:** `<link>` in `templates/head.html`
- **Build trigger:** `GET /api/build.php` (re-generates `output/index.html`)

## WordPress (gbm-template)
- **Local path:** `/opt/data/cache/wp-deploy/themes/themes/gbm-template/css/design-tokens.css`
- **Public URL:** `http://91.132.57.16:8095/wp-content/themes/gbm-template/css/design-tokens.css`
- **Deployed to:** `/var/www/html/wp-content/themes/gbm-template/css/design-tokens.css` inside wp-demo container
- **Loaded via:** `wp_enqueue_style('gbm-design-tokens', ...)` in `functions.php` (line ~827)

## What it contains

| Section | Tokens |
|---------|--------|
| Colors | `--md-primary`, `--md-secondary`, `--md-tertiary`, `--md-error`, `--md-surface`, `--md-background`, `--md-outline` + `-on-*`, `-container`, `-variant` variants |
| Typography | `--md-display-*`, `--md-headline-*`, `--md-title-*`, `--md-body-*`, `--md-label-*` (4-scale: large/medium/small) |
| Spacing | `--md-space-0` through `--md-space-24` (4px grid) |
| Shape | `--md-shape-none` through `--md-shape-full` (4px→9999px) |
| Elevation | `--md-elevation-0` through `--md-elevation-5` + green/blue glow |
| Transitions | `--md-duration-short/medium/long`, `--md-easing-*` (4 cubic-bezier curves) |
| Backward compat | All old `--brand-*`, `--green-*`, `--surface-*`, `--shadow-*`, `--radius-*` → mapped to `--md-*` |

## Design Principle

Quality comes from **consistency**, not from individual pixel values. The tokens enforce:
- All spacing is multiples of 4px
- All colors come from a 5-color system (primary/secondary/tertiary/error/surface)
- All shapes follow 6 preset radii
- All shadows follow 6 elevation levels
- Typography follows a 4-level hierarchy
