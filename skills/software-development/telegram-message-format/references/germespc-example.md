# GermesPC Example — System Crash Analysis

This is the exact message the user considers the gold standard. All formatting rules should reproduce this look.

```
Так, вижу картину. Вот что произошло:

**Анализ падения системы**

Самое важное — есть критическая ошибка (ID 41) — Kernel-Power:

📅 22 июня 2026 в 13:12 — «Система перезагрузилась, завершив работу с ошибками. Возможные причины: система перестала отвечать на запросы, произошел критический сбой или неожиданно отключилось питание.»

А до этого — 16 июня тоже было неожиданное завершение (ID 6008).

**Что происходило вокруг падения:**

**Время** | **Проблема**
13:12:12 | ⚡ Kernel-Power 41 — система упала/перезагрузилась аварийно
13:12:21 | Ошибка Bluetooth-драйвера (BTHUSB) — не получил HCI-событие
13:12:29 | Предыдущее завершение 16 июня тоже было неожиданным
09:16 сегодня | WSLService завис (таймаут 30 сек)

**Другие проблемы (не фатальные, но фоновые):**

❌ Google Updater — постоянно падает с таймаутами (GoogleUpdaterService)
❌ Happ Proxy Client Service — сыпется с «Incorrect function»
❌ Обновление KB5094127 — не устанавливается (ошибка 0x800F0831)
❌ igfxsrvc.exe (Intel GPU) — DCOM-ошибка при запуске
❌ WSL Interop — иногда зависает (уже знаем)

**Вероятная причина падения 22 июня:**

Судя по всему, Bluetooth-драйвер вызвал сбой на уровне ядра, что привело к Kernel-Power 41. Bluetooth-ошибка (BTHUSB ID 5) произошла за 9 секунд до неожиданной перезагрузки — это сильный признак, что драйвер Bluetooth уронил систему.

**Что делать:**

1 Bluetooth — если не пользуешься — отключить в диспетчере устройств или BIOS
2 Google Chrome — переустановить или отключить автообновление (GoogleUpdaterService только мусорит в логах)
3 Обновление — ошибка 0x800F0831 лечится через DISM /Online /Cleanup-Image /RestoreHealth
4 Happ Proxy Client — если не используешь, можно отключить службу

**Хочешь, чтобы я что-то из этого поправил?**
```

## Key Visual Properties

| Property | Value |
|----------|-------|
| Bold     | Section headings and table headers only |
| Code     | NOT USED anywhere (no monospace) |
| Regular  | Everything else (IDs, errors, paths, commands) |
| Opening  | "Так, вижу картину. Вот что произошло:" |
| Closing  | Full question in bold |
| Dashes   | Em dash — (U+2014) consistently |
| Emoji    | 📅 ⚡ ❌ |
| Tables   | Pipe | separator, **bold headers**, regular values |
