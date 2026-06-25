# Bento-Box Website Pipeline — Case Study (Updated)

## Context

Real session: building a bento-box landing page for robot dog rental (Unitree Go2).
Multi-agent workflow with a **Business Assistant content phase**, **Critic quality gate** and **rejection recovery**.

## Agents Used

| Agent | Phase | Parallel? |
|-------|-------|-----------|
| Scout | Research | ✅ Phase 1 |
| RLM Analyst | Business analysis | ✅ Phase 1 |
| **Business Assistant** | **ЦА analysis + content brief** | **❌ Sequential (Phase 2)** |
| Chief Programmer | Tech plan + HTML scaffold | ✅ Phase 3 |
| Designer | Excalidraw mockup | ✅ Phase 3 |
| Critic | Quality review | ❌ Sequential (Phase 4) |
| Designer (v2) | Redesign after critique | ✅ Phase 5 |
| Chief Programmer (v2) | Fix HTML per Critic | ✅ Phase 5 |

## The Proven Sequence

### Phase 1 — Research (parallel)
```
Scout (research market: competitors, prices, models, audience)
  +
RLM Analyst (business model: pricing tiers, ROI, target segments, risks)
```

### Phase 2 — ЦА Analysis & Content Brief (sequential — needs Phase 1 data)
```
🤵 Business Assistant receives Scout + RLM reports
  • Synthesises research into 3-4 target audience segments
  • Defines tone of voice (techno-daring / business / friendly)
  • Writes pain-driven content per site section
  • Produces CTA strategy, SEO keywords, objections handling
  • Output: content brief that Designer + CP must follow
```

**Business Assistant checklist for content brief:**
- [ ] 3-4 distinct ЦА segments with their pains and gains
- [ ] Tone of Voice defined with examples and anti-examples
- [ ] Section-by-section content: what text goes in Hero, Benefits, Pricing, FAQ etc.
- [ ] Key objections and how to address them on the page
- [ ] SEO keywords (primary + secondary)
- [ ] CTA hierarchy: primary CTA → secondary → micro-CTA
- [ ] Each section must answer "почему это для меня" for at least one ЦА segment
- [ ] Gap analysis: which ЦА segments are currently underserved by the content

### Phase 3 — Build artifacts (parallel)
```
Chief Programmer (tech stack, HTML scaffold with Tailwind/CSS Grid)
  +
Designer (Excalidraw JSON mockup of all sections)
```
Both MUST follow the content brief from Business Assistant.

### Phase 4 — Critic quality gate (sequential — before presenting)
```
Critic reviews BOTH artifacts:
  • Excalidraw JSON — bento grid quality, layout, colours, readability
  • HTML file — open in browser, screenshot, review UI/UX, data accuracy, mobile, a11y
  • Cross-check: does content match the ЦА brief from Business Assistant?
  • Compare against best-in-class references (Stripe, Linear, Raycast, Notion, Supabase)
  • Return concrete numbered fix list
```

### Phase 4b — If Critic score < 7/10, rework before presenting
```
Critic findings → Designer (fix Excalidraw) + Chief Programmer (fix HTML) — parallel
  → Critic re-verifies (optional)
  → Present to user
```

### Phase 5 — Present to user
```
Show:
  1. Screenshot of HTML in browser (MEDIA: path)
  2. Excalidraw file path ("open at excalidraw.com → Import")
  3. Summary of research + content brief + what was built
```

### Phase 6 — User feedback loop
```
User accepts → deploy
User rejects → return to Critic for diagnosis → Designer + CP fix → present again
```

## Critic's 16-Point Checklist for Website Reviews

### 🔴 Critical
1. Is it a **real bento grid** (4-column asymmetric mosaic) or a 1-column stack?
2. Are there **real images** (not just Font Awesome icons)?
3. Are **data points accurate**? Verify against research from Phase 1
4. Does the **form actually submit** data? (not setTimeout fake)
5. Is there a **calculator** or interactive pricing tool? (if in design)
6. Does **mobile menu** have aria-label, aria-expanded, Escape-to-close, outside-click-close?
7. Does the **pricing** use cards (not tables) on mobile?

### 🟡 High
8. Contradictions between design mockup and HTML implementation
9. Hero layout efficiency (2×1 not 2×2 if content is vertical)
10. `prefers-reduced-motion` for accessibility
11. Working external links (no dead `#` anchors)
12. Font sizes readable on mobile (≥0.75rem for stats, text-sm minimum for descriptions)
13. **Content aligns with Business Assistant's ЦА brief** — does each section speak to at least one segment?

### 🟢 Medium
14. Color contrast meets WCAG AA
15. Gradient usage for accent blocks
16. Smooth scroll offset for sticky header
17. `loading="lazy"` on images

## Common Bento-Box Pitfalls

| Pitfall | Fix |
|---------|-----|
| Single-column layout called "bento" | Use CSS Grid `repeat(4, 1fr)` with asymmetric spans |
| No real product images | Use picsum.photos/seed/... placeholders + reference real URLs |
| Wrong specs/data for the product | Verify against research from Phase 1 |
| Design and HTML are different sites | Run Critic on BOTH before presenting to user |
| Form has fake submission | Connect to Formspree / Web3Forms / serverless function |
| Mobile just collapses to 1 column | Linear.app shows mobile retains visual rhythm — mimic that |
| No hover micro-interactions | Add scale(1.015), pulse for CTA, rotate for icons |
| No accessibility considerations | Add aria labels, prefers-reduced-motion, keyboard nav |
| **No ЦА targeting in content** | **Run Business Assistant between Phase 1 and Phase 3** |

## Self-Contained HTML Technique

When the site renders as blank/white in a headless browser or loads without styles:

**Root cause:** Tailwind CDN (`cdn.tailwindcss.com`) and Font Awesome CDN require external network access. If the headless browser has no internet (no proxies configured), these CDNs never load, and the page appears as unstyled text on a white background.

**Fix — inline everything:**

1. Replace Tailwind utility classes with hand-written inline CSS (about 80-100 lines for a landing page)
2. Replace Font Awesome icons with Unicode emoji or inline SVG
3. Replace `picsum.photos` image URLs with colored `<div>` blocks or emoji placeholders
4. No `<script src="...">`, no `<link href="...">` — zero external dependencies

**Cache busting:** When iterating on the HTML via `scp`, the browser may cache the old version. Add `?v=N` to the URL: `http://site.com/?v=2` to force a fresh load. Alternatively, the user can hard-reload (Ctrl+F5).

## Presenting Screenshots in Telegram

When sending screenshots of the site via MEDIA: in Telegram:

- `browser_vision()` captures only the **viewport** (visible area), not the full page
- **Workaround:** Call `browser_scroll(direction='down')` between screenshot calls, then send all parts separately
- Label each part: "Часть 1 — Верх", "Часть 2 — Середина", "Часть 3 — Низ"
- Always send the live URL alongside screenshots so the user can scroll themselves

## Key Lessons

1. **Business Assistant is not optional for site work.** Without БА, the site risks being "сайт по приколу" — looking nice but not converting. БА ensures every section answers "почему это для меня" for a specific ЦА segment.

2. **Critic before user.** Never present visual work to the user without Critic reviewing it first. The user's first impression should be of polished work, not v1-quality rough draft.

3. **Rejection recovery = Critic → parallel fix.** When user rejects, Critic produces diagnosis, then Designer + Chief Programmer fix in parallel.

4. **Present artifacts, not descriptions.** Send the actual HTML path, the actual Excalidraw file, the actual screenshot. The user should see the work, not read about it.

5. **Sync mockup and code.** Excalidraw and HTML must match. If they diverge >20%, run Critic early and align them.

6. **Report intermediate progress.** After each phase, tell the user who did what, what they produced, and who received it. Use the format: agent → "взял в работу: X" → "передал: Y".

## Business Assistant Output Format

Business Assistant saves a content report at `/opt/data/go2-ca-content-report.md` with:

```
# Content Brief: [Project Name]

## ЦА Segments
1. [Segment name] — pain, gain, price sensitivity
2. [Segment name] — pain, gain, price sensitivity
3. [Segment name] — pain, gain, price sensitivity
4. [Segment name] — pain, gain, price sensitivity

## Tone of Voice
[description with examples and anti-examples]

## Section-by-Section Content
| Section | Content | Speaks to |
|---------|---------|-----------|
| Hero | ... | Segment 1, 2 |
| Benefits | ... | All |
| Pricing | ... | Segment 3 |
| FAQ | ... | All |
| CTA | ... | Segment 1 |

## Objections & Responses
| Objection | Response to put on page |
|-----------|------------------------|
| "дорого" | ... |
| "сложно управлять" | ... |

## SEO Keywords
[primary, secondary, long-tail]

## CTA Hierarchy
1. Primary CTA
2. Secondary CTA
3. Micro-CTA
```

## Deployment After Approval

Once user approves, deploy to production:

| Step | Action | Verification |
|------|--------|--------------|
| 1 | Copy HTML to server webroot | `scp index.html root@server:/var/www/<project>/index.html` |
| 2 | Reload Caddy | `ssh server "caddy reload --config /etc/caddy/Caddyfile"` |
| 3 | **Verify externally** | `curl -s http://<domain>/ -w '%{http_code}'` — MUST return 200 |
| 4 | **Verify with Host header** | `curl -s -D- http://<server-ip>/ -H 'Host: <domain>' \| head -5` |
| 5 | Present URL | Send the live URL to user |

**CRITICAL:** deploy = copy → reload → verify. Never stop at "скопировал и перезагрузил". The user WILL call you out: "ты не сделал проверку это плохо".

### Port 80 troubleshooting checklist

If Caddy/nginx is listening on port 80 but `curl` hangs:
1. `ss -tlnp | grep 80` — confirm the right process owns the port
2. `nc -zv 127.0.0.1 80` — TCP connection should succeed
3. If yes but curl hangs → `nft list ruleset | grep 'tcp dport 80'` — check for Docker DNAT rules hijacking port 80
4. Old Traefik / docker swarm · docker-proxy · nftables DNAT rules are common culprits
5. Fix: `docker service rm <traefik_service>` or clean up nftables/iptables rules
