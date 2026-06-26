---
name: fixic
title: Fixic — Система самолечения
description: Self-healing system doctor. Level 1 (bash every 10min) + Level 2 (Python on trigger).
category: devops
---

# Fixic — Система самолечения

Двухуровневая архитектура для автоматического исправления поломок без участия пользователя.

## Уровень 1: Шустрый Fixic

**Файл:** `/opt/data/scripts/fixic.sh` (симлинк в `~/.hermes/scripts/fixic.sh`)
**Cron:** `fixic-level1` — каждые 10 мин, no_agent=true
**Стоимость:** 0 LLM, чистый bash

### Проверяет (11 чеков):

| # | Проверка | Действие при ошибке |
|---|---|---|
| 1 | Gateway — PID жив? | s6-svc -u restart |
| 2 | RAG — порт 8769 отвечает? | pkill + перезапуск |
| 3 | Yonote MCP — PID жив? | node restart |
| 4 | Dashboard — PID жив? | node restart |
| 5 | s6 gateways (4 шт) | s6-svc -u |
| 6 | vault.py существует? | — |
| 7 | SSH хост доступен? | ssh-keyscan |
| 8 | Диск < 90%? | чистка /tmp |
| 9 | Память < 90%? | — |
| 10 | DeepSeek API коннект? | — |
| 11 | Лог ошибок не завал? | — |

**Триггер Level 2:** При >=3 FAIL → запускает fixic-level2.py.

## Уровень 2: Умный Fixic

**Файл:** `/opt/data/scripts/fixic-level2.py`
**Запуск:** Автоматически при >=3 ошибок Level 1, или вручную: `python3 /opt/data/scripts/fixic-level2.py`

### Алгоритм:
1. **Сбор контекста** — 7 источников:
   - Последние 50 ошибок из errors.log
   - Последние 20 gateway ошибок (grep error/broken/fail/timeout)
   - TOP-20 процессов по памяти
   - Ресурсы: df -h, free -h, uptime
   - s6 состояние (какие сервисы в down)
   - Последнее состояние fixic_state.json
   - Статус RAG сервера (curl /status)
2. **Эвристический анализ** (без LLM) — поиск паттернов:
   - Gateway не отвечает → s6 restart
   - Диск >90% → чистка /tmp + старых логов
   - RAG DOWN → pkill + перезапуск
   - Память >90% → sync + drop_caches
   - DeepSeek DNS не резолвится → сброс DNS кэша
   - SSH host key verification failed → ssh-keyscan
   - vault.py не найден → поиск по /opt/data
3. **Применение лечения** — каждый fix выполняется с verify-шагом
4. **Логирование** — результат в system_events.log + fixic_events.json

### Что НЕ делает:
- Не оценивает качество (это Critic)
- Не меняет SOUL.md агентов
- Не принимает бизнес-решения (HITL)
- Не перезапускает сервисы в цикле (одна попытка на тик)
- Не трогает работающие сервисы без причины

### Pitfalls
- **Restart loop:** Если сервис падает сразу после restart — fixic не должен перезапускать его повторно в том же тике. Каждый тик = одна попытка.
- **False positives:** DeepSeek API может быть недоступен из-за Cloudflare/сети — не считать это системной ошибкой.
- **Race conditions:** Если fixic проверяет сервис в момент его нормального restart (s6 поднимает) — false alarm. Решение: 2 последовательных FAIL прежде чем чинить.
- **Файлы от root:** vault.py принадлежит root — fixic не может chmod. Только проверка существования.
- **Cron без LLM:** fixic-level1 работает в `no_agent=true` режиме — никакие LLM-инструменты недоступны, только terminal/file.
- **🚨 Gateway профили НЕ должны быть permanent daemons:** `check_s6_gateways()` перезапускает gateway-rlm-analyst, gateway-business-assistant, gateway-growth-agent, gateway-chief-programmer как постоянные сервисы. Это **ошибка дизайна**. Эти профили — on-demand, вызываются через `delegate_task`. Запуск их как постоянных шлюзов жрёт ~210% CPU и ~420MB RAM без пользы. **Решение:** или отключить `check_s6_gateways()` полностью, или проверять не нормальную работу, а только сбой при экстренном восстановлении (когда пользователь явно запустил gateway и он упал). Не восстанавливать то, что намеренно остановлено.

## Файлы

- `fixic.sh` — Level 1 (bash, 11 checkpoints)
- `fixic-level2.py` — Level 2 (Python эвристики)
- `~/logs/fixic.log` — лог Level 1
- `~/logs/fixic-level2.log` — лог Level 2
- `~/state/fixic_state.json` — последнее состояние {ok, fixed, failed}
- `~/state/fixic_alert.json` — триггер Level 2 (создаётся при >=3 FAIL)
- `~/state/fixic_events.json` — события Level 2
- `~/state/system_events.log` — история событий системы

## Формат лога

```
[2026-06-25T06:06:01Z] === FIXIC LEVEL 1 START ===
[2026-06-25T06:06:01Z] [OK] Gateway: PID 17, 0.0 0.0
[2026-06-25T06:06:01Z] [OK] RAG: порт 8769 отвечает
[2026-06-25T06:06:01Z] [WARN] gateway-rlm-analyst: не в состоянии run
[2026-06-25T06:06:01Z] [FIX] s6 gateways: 4 перезапущены
[2026-06-25T06:06:01Z] [FAIL] DeepSeek API: недоступен
[2026-06-25T06:06:01Z] === FIXIC LEVEL 1 END: OK=8 FIXED=4 FAIL=2 ===
```

**OK** = всё работает. **FIX** = проблема найдена и исправлена. **FAIL** = проблема не исправлена.
Если FAIL >= 3 → Level 2 триггерится.

## Команды

```bash
# Level 1
bash /opt/data/scripts/fixic.sh
# Level 2
python3 /opt/data/scripts/fixic-level2.py
# Просмотр
tail -30 /opt/data/logs/fixic.log
```

## История
- **25.06.2026:** Создан. Level 1 (bash, 11 checkpoints) + Level 2 (Python эвристики). Cron каждые 10 мин.
- **25.06.2026 (v2):** `check_s6_gateways()` отключена — 4 gateway профиля (chief-programmer, rlm-analyst, business-assistant, growth-agent) работали как постоянные демоны и жрали ~210% CPU. Функция заменена на пустышку `ok "s6 gateways: фоновые отключены"`. Профили вызываются через delegate_task, не должны быть перманентными. s6 run-скрипты заменены на `sleep 86400` для предотвращения авто-перезапуска.
- **Инспирация:** Carouselka fixic — их подход с самоисправлением встроен в архитектуру (см. `vector-agent-weighting` → `references/caruselka-design-comparison.md`).

## Связи
- `vector-agent-weighting` — анализ Carouselka fixic как прототипа
- `supergroup-team-protocol` — общий протокол командной работы
