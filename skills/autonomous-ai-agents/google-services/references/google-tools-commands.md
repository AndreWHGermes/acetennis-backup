# google-tools.py — полная справка

Единый интерфейс для Gmail, Google Drive, Calendar, Docs, Sheets.

## Статус
```
python3 /opt/data/tools/google-tools.py status
```

## Gmail
| Команда | Что делает |
|---|---|
| `gmail --action list --limit 5` | Последние письма |
| `gmail --action send --to user@x.com --subject "Тема" --body "Текст"` | Отправить письмо |
| `gmail --action read --id <id>` | Прочитать письмо с содержимым |

## Drive
| Команда | Что делает |
|---|---|
| `drive --action list --limit 10` | Последние файлы на диске |
| `drive --action upload --file /path` | Загрузить файл на диск |
| `drive --action read --id <id>` | Информация + содержимое (для текстовых/доков/таблиц) |
| `drive --action download --id <id>` | Скачать/экспортировать файл на сервер |
| `drive --action create-doc --name "Doc" --content "Text"` | Создать Google Doc (содержимое — если Docs API включён) |
| `drive --action create-sheet --name "Sheet" --rows "h1,h2;v1,v2"` | Создать Google Sheet (данные — если Sheets API включён) |

## Docs
| Команда | Что делает |
|---|---|
| `docs --action create --name "Doc" --content "..."` | Создать Google Doc с текстом |
| `docs --action read --id <id>` | Прочитать документ (через Docs API) |

## Sheets
| Команда | Что делает |
|---|---|
| `sheets --action create --name "Sheet" --rows "h1,h2;v1,v2"` | Создать таблицу с данными |
| `sheets --action values --id <id>` | Прочитать данные из таблицы |
| `sheets --action update --id <id> --rows "a,b;c,d" --range "A1"` | Обновить данные в таблице |

## Calendar
| Команда | Что делает |
|---|---|
| `calendar --action list --limit 5` | Ближайшие события |
| `calendar --action create --summary "Event" --date "2026-06-25"` | Создать событие на весь день |

## Формат данных для --rows
- `;` = разделитель строк (новая строка)
- `,` = разделитель колонок в строке
- Пример: `"Имя,Возраст;Иван,30;Мария,25"` → таблица 3×2

## Важно
- Для записи содержимого Docs и Sheets — нужно включить соответствующие API в Google Cloud Console
- Без API — файлы создаются пустыми на диске, содержимое не записывается
- Photos не работает с Desktop App OAuth — даже если scope есть в токене
