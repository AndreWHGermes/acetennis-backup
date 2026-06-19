# Reg.ru Web Interface Access

Date: 10.06.2026

## Login
- URL: https://www.reg.ru/user/account/balance/
- Login: magilanss80@gmail.com
- Password: C5_2xKcU (main account password, NOT the alt API password)

## What the API Cannot Do (use web interface instead)
- Set up payment methods (card, SBP)
- View payment history
- Activate promo codes
- Configure alternative password for API
- Add IP to whitelist (needs to be done once)
- Order SSL certificates (AlphaSSL, DomainSSL, etc.)

## Payment Flow (for balance top-up)
1. Login at reg.ru
2. Click email (top-right) → Баланс
3. Click "Пополнить"
4. Enter amount (e.g. 600)
5. Choose payment method: card or SBP
6. PayMaster form opens — enter card details

## Browser Automation Notes
- The browser tool can log in and navigate the Reg.ru dashboard
- Login form is at https://www.reg.ru/user/account/balance/ when not logged in
- After login, the sidebar has links: Главная, Все услуги, Домены, SSL, etc.
- Balance page has "Пополнить" button
- Payment goes through PayMaster gateway
