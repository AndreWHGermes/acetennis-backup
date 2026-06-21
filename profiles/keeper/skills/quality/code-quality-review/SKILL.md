---
name: code-quality-review
description: "Проверка кода на качество: линтинг, безопасность, типизация, структура, актуальность методов. Quality Gate перед деплоем."
domain: quality
trigger: Перед любым git push / deploy. Запускает Главный Программист после завершения разработки.
---

# Проверка качества кода (Code Quality Gate)

## Что проверять

### 1. Python код
- **ruff** — быстрый линтер (PEP8, pyflakes, isort, pylint)
- **bandit** — безопасность (SQL injection, XSS, утечки ключей)
- **mypy** — статическая типизация (type hints)
- **pytest** — тесты (min coverage 80%)

### 2. JavaScript / TypeScript
- **eslint** — линтинг (стандартные правила + react/jsx)
- **prettier** — форматирование (если установлен)

### 3. Shell скрипты
- **shellcheck** — анализ bash-скриптов на ошибки
- **hadolint** — проверка Dockerfile

### 4. Общее
- Структура: модули/функции не гигантские (max 200 строк)
- DRY: нет повторяющегося кода
- Чистые комментарии (нет закомментированного кода)
- Актуальность: не используются deprecated API

## Команды

```bash
# Python
ruff check .
bandit -r . --skip B101
mypy . --ignore-missing-imports

# JS
eslint . --ext .js,.jsx,.ts,.tsx

# Shell
shellcheck *.sh

# Docker
hadolint Dockerfile
```

## Quality Gate pipeline
1. Линтинг (ruff/eslint) — fail on error
2. Безопасность (bandit) — fail на HIGH
3. Типизация (mypy) — warn
4. Shell/Docker (shellcheck/hadolint) — fail
5. Тесты (pytest) — min 80% coverage
6. Проверка API-ключей в коде

## Вердикт
- **🟢 ПРОПУСК** — код качественный, можно деплоить
- **🟡 ЗАМЕЧАНИЯ** — предупреждения
- **🔴 НА ДОРАБОТКУ** — критичные проблемы
