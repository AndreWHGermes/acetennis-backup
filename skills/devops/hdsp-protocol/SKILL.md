---
name: hdsp-protocol
description: |
  Hermes Distributed System Protocol v1.0.
  Единая распределённая система из узлов (Core + PC).
  Capability First — задачи по возможностям, не по устройству.
---

# HDSP v1.0 — Hermes Distributed System Protocol

## Архитектура

Hermes — единая распределённая интеллектуальная система.
Узлы — специализированные компоненты, не отдельные личности.

## Узлы

| Узел | Роль | Capabilities |
|---|---|---|
| Hermes Core | Планирование, анализ, LLM, генерация, интернет | planning, analysis, llm, internet, generation, server, docker, caddy, wordpress |
| Hermes PC | Файловая система, Windows, запуск приложений | filesystem, windows, keyboard, mouse, ocr, screenshots, apps |

## Протокол общения

Типы сообщений: COMMAND, REQUEST, RESULT, ERROR, STATUS, HEARTBEAT, EVENT

Запрещено:
- Свободная переписка без задачи
- Споры между узлами
- Дублирование ответов
- Самостоятельная инициация диалога

## Task Queue

Task ID → Required Capability → Priority → Status → Result
Статусы: Waiting → Running → Completed / Failed / Cancelled

## Heartbeat

Каждые 30 секунд. Offline после 3 пропусков.

## Регистрация узла

node_id, node_type, version, capabilities, services, uptime, status, priority

## Shared Memory

Проект, клиент, задача, открытые документы, промежуточные результаты.
