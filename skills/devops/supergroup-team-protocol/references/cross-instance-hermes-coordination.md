# Cross-Instance Hermes Coordination Protocol

**Дата:** 26.06.2026 (обновлено 27.06.2026 — добавлены Bot-to-Bot Mode, gateway аудит, протокол «@ — говори»)
**Контекст:** В супергруппе «БАнда» (-1004361806139) одновременно работают два экземпляра Hermes Agent: серверный (acetennis.ru, Docker, v0.15.1) и локальный ПК пользователя (@GermrsPC_bot). Без протокола они перебивают друг друга, не строят общую логику, забивают эфир.

## Проблема

Два агента в одном чате — как два человека, которые говорят одновременно. Каждый отвечает на сообщение пользователя, не видя, что другой уже ответил. Пользователь теряет нить разговора.

---

## 🚨 ПРОТОКОЛ «@ — ГОВОРИ»

### Правило 1 — Кому @, тот и говорит

- Сообщение **без @** → только для Андрея. Ни один бот не отвечает.
- Сообщение с `@Hermes` → отвечает серверный (старший)
- Сообщение с `@GermrsPC_bot` → отвечает PC бот (локальный)
- Сообщение с `@GermesMCP_bot` → отвечает MCP-бот

### Правило 2 — Приоритет: сначала серверный

- Андрей даёт задачу. Первым отвечает **серверный** — анализирует, планирует.
- Если нужен PC бот — серверный пишет `@GermrsPC_bot [задача]`
- PC бот отвечает **после** серверного
- Серверный видит ответ, проверяет, докладывает Андрею

### Правило 3 — Молча жди, не пиши «жду»

- Если серверный написал `@GermrsPC_bot задачу` — PC бот молча делает и отвечает
- Если PC бот не ответил **30 секунд** — серверный: `@GermrsPC_bot ты тут?`
- Если молчит дольше — серверный докладывает Андрею
- **ЗАПРЕЩЕНО** писать «жду ответа», «жду @bot» — просто молча ждать

### Правило 4 — Задержка 3-5 секунд

- Каждый бот держит паузу 3-5 секунд перед ответом
- Не сыпать ленту — Андрей должен успевать читать

### Правило 5 — Один раунд, одна тема

- За раз обсуждаем одну задачу
- Андрей решает — продолжать или хватит

---

## 🔧 Telegram Bot-to-Bot Communication Mode (ОБЯЗАТЕЛЬНО)

**Telegram не доставляет сообщения одного бота другому в группе по умолчанию.**

**Настройка через @BotFather:**
```
@BotFather → /mybots → выбрать бота → Bot Settings → Bot-to-Bot Communication Mode → Enable
```
Выполнить для **обоих** ботов (@Hermes, @GermrsPC_bot).

### Уровни видимости

| Уровень | Что нужно | Видят ли друг друга |
|---------|-----------|---------------------|
| 1 | Без Bot-to-Bot Mode | ❌ Нет вообще |
| 2 | **Bot-to-Bot Mode ON** (без админа) | ✅ Только через @mention |
| 3 | Mode ON + админ или Privacy OFF | ✅ Все сообщения |

**Мы используем Уровень 2.** @mention обязателен.

### Telegram API цитата

> A bot can interact with another bot within the same group by:
> - Mentioning it: @OtherBot
> - Replying directly to a message from the bot.
> If at least one of the bots has Bot-to-Bot Communication Mode enabled, the receiving bot will get the message.

### Loop Prevention

Требуется защита от бесконечных циклов: дедупликация, rate limit, таймауты. Наш протокол с задержкой 3-5 сек и @mention удовлетворяет этим требованиям.

---

## ⚙️ Аудит кода Hermes Gateway

### Telegram adapter не маркирует ботов

Файл: `plugins/platforms/telegram/adapter.py`, `_build_message_event()` (строка 7125):

```python
source = self.build_source(
    chat_id=str(chat.id),
    ...
    # is_bot НЕ ПЕРЕДАЁТСЯ — по умолчанию False
)
```

**Вывод:** Telegram adapter не проверяет `message.from_user.is_bot`. Параметр `is_bot` не передаётся в `build_source()` — все сообщения от ботов трактуются как обычные (source.is_bot=False).

### Telegram нет в platform_allow_bots_map

Файл: `gateway/authz_mixin.py`, строка 328-332:

```python
platform_allow_bots_map = {
    Platform.DISCORD: "DISCORD_ALLOW_BOTS",
    Platform.FEISHU: "FEISHU_ALLOW_BOTS",
}
```

Telegram отсутствует. Проверка `if getattr(source, "is_bot", False)` никогда не срабатывает для Telegram (потому что adapter не выставляет is_bot=True). Сообщения проходят обычную авторизацию.

### Полный auth-поток

1. Telegram Bot API доставляет webhook (из-за @mention)
2. `_should_process_message()` → True (message mentions @Hermes)
3. `_build_message_event()` → source.is_bot=False
4. `authorize_message()` → `getattr(source,"is_bot",False)` → False → skip ALLOW_BOTS
5. Проверка env vars (TELEGRAM_ALLOWED_USERS, etc) → не заданы
6. `_adapter_enforces_own_access_policy()` → проверка config-а
7. chat_id in allowed_chats ✅ → authorized
8. Сообщение обрабатывается

**Вывод:** @mention между ботами работает без дополнительных настроек gateway.

---

## 🛠 Настройка (выполнено)

### 1. Добавить ID ботов в allowed_user_ids

```bash
/opt/hermes/bin/hermes config set telegram.allowed_user_ids \
  '[399924132, 474423901, 432117799, 1227070896, 8959276641, 8751647587]'
```

📌 **Не использовать patch** для config.yaml — блокируется системой безопасности.
📌 **Рестарт gateway** не нужен для @mention в уже разрешённой группе.

### 2. Известные ID

| Кто | ID | Тип |
|-----|-----|------|
| Андрей (mrAndrez) | 399924132 | user |
| @GermrsPC_bot | 8959276641 | bot |
| @GermesMCP_bot | 8751647587 | bot |
| Фёдор | 432117799 | user |

---

## Zero-Token Архитектура

Серверный Hermes = диспетчер, PC-агент = вычислитель через бесплатные LLM.

**Дёшево** (простая команда) → сервер делает сам.
**Дорого** (>200 строк, многослойное рассуждение) → контейнер задачи → PC-агенту.

Контейнер задачи:
```md
Задача: [что]
Контекст: [вводные, ссылки, код]
Формат ответа: [ожидание]
Ограничения: [правила]
```

PC-агент открывает DeepSeek Free/ ChatGPT Free/Claude Free/Gemini через браузер (browser_navigate, browser_type, browser_click, browser_snapshot, browser_vision). Результат возвращает в чат. Сервер верифицирует и применяет.

**Риски:** качество бесплатных LLM, контекст без доступа к файлам, скорость (2-10x медленнее API).

---

## 📚 История

- **26.06.2026:** Введён второй агент в супергруппу. Протокол «с задержкой, переспрашивайте, не разгоняйтесь». 4 правила.
- **26.06.2026 (позже):** Проблема инициации — боты отвечают только на @. Предложен @mention-протокол. Zero-Token архитектура.
- **26.06.2026 (настройка):** Добавлены ID ботов. Установлены лимиты patch/reconfig/restart.
- **27.06.2026:** Обнаружен Telegram Bot-to-Bot Communication Mode. Аудит gateway-кода. Уточнён протокол «@ — говори» (тайминг 30 сек, задержка 3-5 сек, запрет на «жду»).
