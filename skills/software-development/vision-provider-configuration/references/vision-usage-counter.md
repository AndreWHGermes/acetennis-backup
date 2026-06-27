# Vision Usage Tracker (local counter)

**Проблема:** Gemini free tier НЕ отдаёт остаток по квоте через API. Нельзя запросить "сколько ещё можно сделать запросов сегодня".

**Решение:** Локальный файловый счётчик `/opt/data/state/vision-counter.json`.

## Как работает

- При каждом успешном `vision_analyze` — вызов `python3 /opt/data/scripts/vision-counter.py use`
- Дата в файле сравнивается с текущей — при смене дня счётчик сбрасывается
- Лимит: 30 запросов/день (консервативная оценка для Gemini 2.5 Flash free tier)

## Почему не через cron

- Cron-проверка квоты не имеет смысла — API не отдаёт остаток
- Только ручной подсчёт вызовов
- Точность ±1 (некоторые фейлы могут не дойти до Google API и не считаться)

## Как расширить

При добавлении новых Gemini-аккаунтов:
- Каждый аккаунт = отдельный `scripts/vision-counter.py` с отдельным файлом
- Или один файл с лимитом = 30 * N (суммарный)

## Команды

```bash
python3 /opt/data/scripts/vision-counter.py check   # остаток
python3 /opt/data/scripts/vision-counter.py use     # +1 запрос
python3 /opt/data/scripts/vision-counter.py reset   # принудительный сброс
```
