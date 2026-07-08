# settings.json — Club configuration format

Full template for a single-club booking system:

```json
{
  "equipment": [
    {"id": "1", "name": "Качель №1"},
    {"id": "2", "name": "Качель №2"},
    {"id": "3", "name": "Батут"}
  ],
  "passes": [
    {"name": "Пробное", "days": 1, "sessions": 1, "price": 0},
    {"name": "4 занятия", "days": 30, "sessions": 4, "price": 6000},
    {"name": "8 занятий", "days": 30, "sessions": 8, "price": 10000},
    {"name": "12 занятий", "days": 45, "sessions": 12, "price": 14000}
  ],
  "workStart": "09:00",
  "workEnd": "21:00",
  "slotDuration": 60,
  "maxDays": 14,
  "trialNoReg": true,
  "trialSms": true,
  "trialConfirmText": "Спасибо! Вы записаны!",
  "closedDays": [],
  "clubPhone": "+7 931-630-3020",
  "clubAddress": "ул. Типанова 25 к1"
}
```

**Fields:**
- `equipment` — array of {id, name}. Each piece of equipment can be booked independently.
- `passes` — array of abonement types: {name, days (validity period), sessions (count), price (in RUB, 0=free)}.
- `workStart`/`workEnd` — operating hours in HH:MM format.
- `slotDuration` — booking slot length in minutes (typically 60).
- `maxDays` — how far in the future bookings are allowed (typically 14).
- `trialNoReg` — allow trial booking without registration.
- `trialSms` — send SMS on trial booking (stub, not implemented).
- `trialConfirmText` — confirmation message shown after trial booking.
- `closedDays` — array of dates when the club is closed (YYYY-MM-DD format).
- `clubPhone` — displayed in client contacts tab.
- `clubAddress` — displayed in client contacts tab.
