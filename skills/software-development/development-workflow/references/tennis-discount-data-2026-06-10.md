# Tennis Project — Discount Data (10 June 2026)

## Source

Appevent.ru booking system for ACE Tennis School (Школа тенниса «Эйс»).

**Login:** `https://appevent.ru/login` — `anres87@gmail.com` / `BuFadN`

## Tag IDs and Discounts

| Tag ID | Name | Effect |
|--------|------|--------|
| 21361 | NTRP 3.5+ | -100 руб/ч |
| 21364 | Индивидуальная -100 | -100 руб/ч |
| 21363 | Индивидуальная -200 | -200 руб/ч |
| 21365 | Индивидуальная -300 | -300 руб/ч |
| 10492 | VIP | -300 руб/ч |

## Current Data (as of 10.06.2026)

3 clients found:
- +7900****3299: NTRP 3.5+ (-100 руб/ч)
- +7921****5152: Индивидуальная -200 (-200 руб/ч)
- +7981****0657: NTRP 3.5+ (-100 руб/ч) + VIP (-300 руб/ч)

## Files

- `/opt/data/tennis/discounts_full.json` — real phones, secure
- `/opt/data/tennis/discounts.json` — masked phones, for calculator
- `/opt/data/tennis/fetch_discounts.py` — fetch script

## Server IP Block

The Hetzner server IP cannot reach appevent.ru API directly (empty JSON response). Workaround:
1. Log into appevent.ru in browser
2. Extract cookie from console
3. Update `fetch_discounts.py` with fresh cookie
4. Run from server

OR use browser console fetch (see `discount-data-pipeline` skill).
