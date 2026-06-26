# google-tools.py — ежедневный инструмент Google-доступа для агентов

## Описание

После настройки Google OAuth (см. SKILL.md → Слой 1), агент использует единый инструмент `/opt/data/tools/google-tools.py` для всех операций с Gmail, Drive, Calendar, Docs, Sheets.

## Команды

### Проверка статуса
```bash
python3 /opt/data/tools/google-tools.py status
```

### Gmail
```bash
# Последние письма (с отправителем, темой, датой)
python3 /opt/data/tools/google-tools.py gmail --action list --limit 5

# Отправить письмо
python3 /opt/data/tools/google-tools.py gmail --action send \
  --to "partner@example.com" \
  --subject "КП на лестницу" \
  --body "Текст письма"

# Прочитать письмо по ID
python3 /opt/data/tools/google-tools.py gmail --action read --id <message_id>
```

### Google Drive
```bash
# Список последних файлов
python3 /opt/data/tools/google-tools.py drive --action list --limit 10

# Загрузить файл на диск (автоопределение MIME)
python3 /opt/data/tools/google-tools.py drive --action upload --file /opt/data/project/index.html

# Скачать файл с диска (экспорт Docs/Sheets в TXT/CSV)
python3 /opt/data/tools/google-tools.py drive --action download --id <file_id>

# Прочитать файл (показать содержимое)
python3 /opt/data/tools/google-tools.py drive --action read --id <file_id>
```

### Google Docs
```bash
# Создать документ с содержимым
python3 /opt/data/tools/google-tools.py docs --action create \
  --name "КП клиенту" \
  --content "Уважаемый клиент, направляем коммерческое предложение..."

# Прочитать документ (экспорт в plain text)
python3 /opt/data/tools/google-tools.py docs --action read --id <doc_id>
```

### Google Sheets
```bash
# Создать таблицу с данными
# Формат --rows: строки через ; колонки через ,
python3 /opt/data/tools/google-tools.py sheets --action create \
  --name "Прайс-лист" \
  --rows "Товар,Цена,Количество;Лестница,150000,2;Перила,55000,5"

# Прочитать данные (всегда указывай --range A1:C10 или шире)
python3 /opt/data/tools/google-tools.py sheets --action values --id <sheet_id> --range "A1:C10"

# Обновить данные
python3 /opt/data/tools/google-tools.py sheets --action update \
  --id <sheet_id> --rows "Новые,данные;100,200" --range "A1"
```

### Google Calendar
```bash
# Ближайшие события (на 7 дней вперёд)
python3 /opt/data/tools/google-tools.py calendar --action list --limit 5

# Создать событие на весь день
python3 /opt/data/tools/google-tools.py calendar --action create --summary "Встреча" --date "2026-06-25"
```

## Формат данных для Sheets

Ключевое правило: `--rows` = строки через `;`, ячейки через `,`

```
--rows "Заголовок1,Заголовок2,Заголовок3;Знач1,Знач2,Знач3;ДанныеA,ДанныеB,ДанныеC"
```
→ 3 строки × 3 колонки

Всегда используй `--range "A1:C10"` или шире при чтении, иначе только A1 вернётся.

## Что работает / не работает

| Сервис | Статус | Примечание |
|---|---|---|
| Gmail | ✅ Чтение, отправка | 250 req/sec лимит |
| Google Drive | ✅ Чтение, загрузка, скачивание | Поддерживаются все MIME-типы |
| Google Docs | ✅ Создание, чтение, запись | Требуется включённый Docs API |
| Google Sheets | ✅ Создание, чтение, запись | Требуется включённый Sheets API |
| Google Calendar | ✅ Чтение, создание | Только primary calendar |
| Google Photos | ❌ Блокирован | Desktop app OAuth не даёт доступ даже после публикации приложения |

## Файлы

| Файл | Назначение |
|---|---|
| `/opt/data/tools/google-tools.py` | Основной инструмент (исполняемый) |
| `/opt/data/state/google_token.json` | Access + refresh token (автообновление) |
| `/opt/data/state/google_oauth.json` | Client ID + Client Secret |
| `/opt/data/scripts/google-oauth.py` | Генерация ссылки для OAuth |
| `/opt/data/scripts/google-exchange.py` | Обмен кода на токен + тестирование |

## Агенты с Google-доступом (SOUL.md)

| Агент | Gmail | Drive | Docs | Sheets |
|---|---|---|---|---|
| 🤵 Бизнес Ассистент | ✅ Отправлять КП | ✅ Файлы проектов | ✅ Планы | ✅ Бюджеты/сметы |
| ✍️ Copywriter | ✅ Отправлять тексты | ✅ Сохранять тексты | ✅ Писать | — |
| 🔬 RLM Analyst | — | ✅ Сохранять расчёты | ✅ Отчёты | ✅ Финмодели |
| 🔍 Scout | ✅ Мониторинг рассылок | ✅ Исследования | ✅ Заметки | — |
| 📈 Growth Agent | — | ✅ Артефакты | ✅ Отчёты | ✅ Воронки |
| 📜 Keeper | — | ✅ Бэкапы | — | — |
| 👨‍💻 Chief Programmer | — | ✅ Артефакты | — | — |
| 🧩 Synthesizer | — | ✅ Сборки | — | — |
