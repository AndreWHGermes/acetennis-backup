# Landing Scout — Source Status Matrix

Last updated: 2026-07-06

## Source reliability

### ✅ Reliable (use every run)

| Source | URL | Best filter/path | What you get |
|--------|-----|------------------|--------------|
| Awwwards SOTD | https://www.awwwards.com/websites/sites_of_the_day/ | DEV tag + SOTD badge | Score, palette (hex), tech stack, design elements |
| OnePageLove | https://onepagelove.com/inspiration | ?genre=saas&style=3d or ?genre=landing-page&tech=gsap | Genre, style, typeface, platform, tech |
| Cruip | https://cruip.com/ | Homepage shows all templates | Template name, price, description, demo link |
| Siteinspire | https://www.siteinspire.com/ | categories=use-of-animation | Site names, agencies, dates |

### ❌ Permanently blocked

| Source | Blocker | Confirmed dates |
|--------|---------|-----------------|
| land-book.com | Cloudflare | 2026-06-19, 2026-07-06 |
| themeforest.net | Cloudflare | 2026-06-19, 2026-07-06 |

### ⚠️ Unstable (try but have fallback)

| Source | Issue | Last tested |
|--------|-------|-------------|
| godly.website | Redirects to recent.design | 2026-07-06 |
| htmlrev.com | 404 on most subpages; homepage OK | 2026-07-06 |
| dribbble.com | Empty page in headless browser (JS-only) | 2026-07-06 |
| recent.design | JS-heavy, subscribe dialog popup | 2026-07-06 |

## Yonote collection

- **Name:** 🔍 Landing Scout
- **ID:** `d5f02fa8-072b-46bf-a35c-1db5751b7373`
- **API:** `mcp_yonote_documents_list(collectionId="d5f02fa8-072b-46bf-a35c-1db5751b7373")` — list existing docs
- **Create:** `mcp_yonote_documents_create(collectionId="d5f02fa8-072b-46bf-a35c-1db5751b7373", title="...", text="...", publish=true)`

## Past reports (for deduplication)

| Date | Doc ID | Sites found |
|------|--------|-------------|
| 2026-06-19 | `6aa052d2-60e5-4771-8ada-91bffe48e091` | MONOGRID, Lazarev., Linear, Framer, Cruip Neon, Shadcn LP, Brutalist |
| 2026-07-06 | `59902348-25fa-4257-bda7-4ec88f23fcb0` | MONOLOG, Radian, BlockJoy, Razorpay Sprint, Resend, Streamline, Plasma, Stellar |
