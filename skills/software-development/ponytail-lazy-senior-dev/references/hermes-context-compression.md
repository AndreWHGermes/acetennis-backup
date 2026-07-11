# Hermes Context Compression — дополнительный механизм экономии токенов

Ponytail снижает **output-токены** (меньше генерируемого кода/текста).  
Hermes Context Compression снижает **input-токены** на длинных сессиях.

## Как работает

Когда сессия разрастается и контекст переваливает за `threshold` (по умолчанию 50% лимита модели), Hermes сжимает старые сообщения в краткое саммари, сохраняя последние `protect_last_n` сообщений (по умолчанию 20) нетронутыми.

## Конфиг (из `/opt/data/config.yaml`)

```yaml
compression:
  enabled: true              # включено
  threshold: 0.5             # сжимать при заполнении на 50%
  target_ratio: 0.2          # сжимать до 20% объёма
  protect_last_n: 20         # не трогать последние 20 сообщений
  protect_first_n: 3         # не трогать первые 3 сообщения
  hygiene_hard_message_limit: 400
  abort_on_summary_failure: false
  in_place: true             # заменять сжатое на месте
```

## Статус (проверено July 2026)

- `enabled: true` ✅
- Внешний `auxiliary: compression:` не подключён (пустой) — используется встроенный механизм
- Vision ходит через `https://token.eastai.com/v1` (прокси для Claude Haiku)

## Когда проверять

- При жалобах на высокий расход токенов
- На длинных диалогах (>100 сообщений)
- После обновления Hermes
