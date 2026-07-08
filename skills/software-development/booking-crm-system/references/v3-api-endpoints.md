# v3 API Endpoints — Booking CRM System

Base: `http://localhost:8110/api/v1`

## Auth (public)

- `GET /auth/status` → `{first_run: bool}`
- `POST /auth/first-setup` → `{phone, password: "7777"}` → `{token, role, user, must_change_password}`
- `POST /auth/login` → `{phone, password}` → `{token, role, user}`
- `POST /auth/change-password` → `{old_password, new_password}` (auth required)

## Director (auth: director)

- `GET /director/admins` → list of administrators
- `POST /director/admins` → `{name, phone, password}` → add admin
- `DELETE /director/admins/{id}` → fire admin (set is_active=0)
- `POST /director/admins/{id}/reset-password` → `{password}`

## Admin (auth: admin, director)

- `GET /admin/settings` → full club settings
- `POST /admin/settings` → save settings
- `GET /admin/stats` → dashboard statistics
- `GET /admin/calendar?date=YYYY-MM-DD` → bookings on date
- `POST /admin/booking/{id}/cancel` → cancel booking
- `GET /admin/clients?filter=&search=` → client list
- `POST /admin/clients` → `{name, phone, birthday, notes}` → add client
- `GET /admin/clients/{id}` → full client card (user + abonement + history + bookings)
- `POST /admin/clients/{id}/abonement` → `{abonement_type, sessions_total, days}`
- `POST /admin/clients/{id}/trial` → add trial session
- `POST /admin/clients/{id}/decrement` → spend one session
- `POST /admin/clients/{id}/reset-password` → reset to last 2 digits
- `GET /admin/teachers` → list teachers with profiles
- `POST /admin/teachers/{id}/profile` → `{photo_url, description}`
- `GET /admin/shifts?date=` → shifts on date
- `POST /admin/shifts` → `{admin_id, date, time_start, time_end}` (director only)
- `DELETE /admin/shifts/{id}` (director only)

## Client (auth: client)

- `GET /client/bookings` → my bookings
- `GET /client/abonement` → `{current, history}`
- `GET /client/teachers` → teacher list
- `GET /client/settings` → public club info (phone, address, hours, passes)
- `POST /client/book` → `{date, time, equip_id, equip_name}`
- `POST /client/cancel/{id}` → cancel booking (checks 24h rule)

## Public

- `GET /settings` → public settings (hours, phone, address, passes, equipment)
- `GET /calendar?date=YYYY-MM-DD` → `{date, bookings, closed}`
- `GET /health` → `{status, database}`
