# Domain Name Research — Stairs Project (СПб)

Date: 10.06.2026

## Winner
**spbstairs.info** (9.3/10) — 9 chars, no hyphen, contains "spb"+"stairs", 559 ₽/year

## Alternatives
- stairs-spb.info (8.9/10) — if spbstairs.info taken
- stairs-spb.com (8.6/10) — if .info feels insufficient
- andrey-stairs.info (7.6/10) — personal brand, weak local SEO

## Criteria
1. SEO-potential (keywords in domain) — HIGH weight
2. Memorability (short, easy to say on phone) — HIGH
3. Professional look — HIGH
4. Subdomain readability (app., blog., calc.) — MEDIUM
5. Price (.info 559 vs .com 1792) — MEDIUM
6. Regional tie (spb) — MEDIUM
7. Length (under 15 chars) — MEDIUM

## Planned Subdomains
- app.spbstairs.info — Mini App CRM
- blog.spbstairs.info — SEO blog
- calc.spbstairs.info — staircase calculator
- portfolio.spbstairs.info — portfolio/gallery
- www.spbstairs.info — redirect to main

## How to Register
1. Populate Reg.ru balance (600 ₽ minimum)
2. Reg.ru API: domain/create with contacts
3. Reg.ru API: zone/add_alias for @ → 91.132.57.16
4. Reg.ru API: zone/add_alias for www → 91.132.57.16
5. SSH to host: add to /etc/caddy/Caddyfile
6. caddy reload → SSL auto
7. Create /var/www/spbstairs/ with site files
