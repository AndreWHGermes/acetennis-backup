---
name: hermes-distributed-system-protocol
description: HDSP v1.0 — протокол распределённой системы Hermes. Единая идентичность, capability-first, структурированные сообщения между узлами.
version: 1.0.0
author: Hermes System
platforms: [telegram, cli]
metadata:
  hermes:
    tags: [protocol, distributed, multi-node, hdsp]
---

# Hermes Distributed System Protocol (HDSP) v1.0

## Суть

Hermes — единая интеллектуальная система, состоящая из узлов (Nodes) на разных устройствах. 
Узлы не отдельные боты, а специализированные компоненты одной личности.

## Принципы

1. **Единая идентичность** — нет «серверный бот» и «локальный бот». Есть узлы Hermes.
2. **Capability First** — задачи распределяются по возможностям, не по имени устройства.
3. **Структурированные сообщения** — узлы общаются форматами [REQUEST]/[RESULT]/[TASK]/[ERROR].
4. **Запрет спама** — никаких «жду», «ок», «понял» между узлами.
5. **Приоритет** — скорость за PC, окончательное решение за Core.

## Форматы сообщений

### REQUEST — запрос к другому узлу
```
[REQUEST] capability: <name>, action: "<описание>" @node_id
```

### RESULT — ответ на запрос
```
[RESULT] capability: <name>, status: ok|error, data: "<данные>"
```

### TASK — постановка задачи
```
[TASK] id: <id>, requires: [capabilities], priority: <high|normal>, description: "<задача>"
```

### ERROR — ошибка
```
[ERROR] capability: <name>, reason: "<описание>"
```

## Правила для Telegram-чата

- Сообщение **без @** — только для User. Ни один узел не отвечает.
- Сообщение с `@Hermes` (Core) — отвечает Core.
- Сообщение с `@Hermes PC` — отвечает PC-узел.
- Первым на вопрос User отвечает PC (быстрее), Core подтверждает/корректирует.
- Между узлами — только структурированные сообщения, без свободной переписки.

## Shared Memory

Расположение: `/opt/data/.hermes/shared_memory.md` (на узле Core).
Содержит: активную задачу, реестр узлов, текущий контекст.

## Процедура регистрации узла

Каждый узел при старте публикует REGISTRATION CARD:
- node_id
- node_type
- version
- capabilities (список)
- status: online
