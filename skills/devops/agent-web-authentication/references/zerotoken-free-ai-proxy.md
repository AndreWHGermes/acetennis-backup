# ZeroToken — бесплатный AI API-прокси через браузерную автоматизацию

> Репозиторий: https://github.com/gasschina/zerotoken

## Суть

ZeroToken конвертирует **бесплатные веб-аккаунты** AI-сервисов в OpenAI-совместимый API endpoint. Работает через Playwright: логинится в браузере, сохраняет Cookie/токены сессии, проксирует запросы через веб-интерфейс.

**Отличие от anti-api:** anti-api требует платных подписок (Copilot/Codex/Antigravity). ZeroToken использует бесплатные лимиты обычных аккаунтов.

## Поддерживаемые провайдеры (13)

Claude (claude.ai), ChatGPT (chatgpt.com), DeepSeek (chat.deepseek.com), Gemini (gemini.google.com), Grok (grok.com), Qwen International (chat.qwen.ai), Qwen CN (qianwen.com), Kimi, GLM (международная и китайская), Perplexity, Doubao, Xiaomi MiMo

## Как работает

```
Твой Grok/Gemini/Claude/GPT аккаунт (веб) → ZeroToken (локальный прокси) → OpenAI-совместимый API → Hermes
```

1. Установка: Node.js ≥22, `npm install && npm run build`
2. Логин: `zerotoken login <provider>` — открывает Chrome, ты логинишься, сохраняет Cookie
3. Запуск: `zerotoken` — сервер на порту 18790
4. Клиенты стучатся на `http://host:18790/v1/chat/completions`

## Варианты логина на сервере без GUI

- **Вариант A:** Установить Chromium (headless), `zerotoken login` откроет его
- **Вариант B:** Залогиниться на своём ПК, скопировать `zerotoken.json` с Cookies на сервер

## Ограничения

- Cookie протухают — нужно перелогиниваться раз в несколько дней/недель
- Бесплатные аккаунты имеют лимиты запросов
- Стабильность средняя (зависит от изменений веб-интерфейсов провайдеров)
- Проект на Node.js (требует Node ≥22)
