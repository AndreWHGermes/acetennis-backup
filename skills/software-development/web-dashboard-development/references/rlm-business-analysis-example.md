# RLM Business Analysis — Dashboard Metrics (Example)

**Date:** 23 June 2026  
**Analyst:** RLM Analyst  
**Context:** Dashboard redesign for Бизнес-Машина — multi-agent orchestration system

## Purpose

This reference shows the format and depth expected when deploying RLM to analyze what metrics a dashboard should track. Before any design work, run RLM with full business context and ask for this level of analysis.

## Required Context to Provide RLM

When calling RLM for business analysis, include:
- Server specs (RAM, CPU, disk, uptime)
- All agents with roles and modes (always-on vs on-demand)
- All business projects with progress
- Pipeline/opportunities data
- Finances
- Cron tasks
- System mechanisms (pipeline, HITL, event sourcing, recovery, sandbox, RAG)
- Current metrics already collected

## Analysis Structure RLM Should Produce

### 1. Business Goals (prioritized)

| Priority | Goal | Category |
|----------|------|----------|
| 🔴 Critical | Окупаемость и прибыль | Finance |
| 🔴 Critical | Завершение проектов | Projects |
| 🟡 High | Эффективность агентов | Agents |
| 🟡 High | Поток новых возможностей | Pipeline |
| 🟢 Baseline | Надёжность системы | Health |

### 2. Metric Categories

#### A: FINANCE
| Metric | Type | Status |
|--------|------|--------|
| Расходы за день/неделю/месяц | Number/chart | ✅ Partial |
| Расходы по проектам | Number/chart | ❌ Missing |
| ROI проектов | Percent | ❌ Missing |
| Прогноз расходов на месяц | Number/trend | ❌ Missing |
| Стоимость запуска агента | Number | ❌ Missing |

#### B: PROJECTS
| Metric | Type | Status |
|--------|------|--------|
| Прогресс (done/total) | Percent/bar | ✅ Has |
| Бизнес-статус (доход/разработка/пауза) | Status tag | ❌ Missing |
| Дней без активности | Number/alert | ❌ Missing |
| Блокеры (>3д без движения) | List | ❌ Missing |
| Статус доходности | Yes/No | ❌ Missing |

#### C: AGENTS
| Metric | Type | Status |
|--------|------|--------|
| Загрузка за сегодня/неделю | Number/histogram | ✅ Partial |
| Успешность | Percent | ✅ Partial |
| Среднее время выполнения | Minutes | ❌ Missing |
| Простаивающие on-demand (>7д) | List | ❌ Missing |
| Утилизация always-on | Percent time | ❌ Missing |

#### D: PIPELINE
| Metric | Type | Status |
|--------|------|--------|
| Этапы: Scout → RLM → Approve | Number/funnel | ✅ Partial |
| Конверсия этапов | Percent | ❌ Missing |
| Скорость прохода (дни) | Number | ❌ Missing |
| Средний Score по месяцам | Number/trend | ✅ Partial |
| Топ-3 причины reject | List/chart | ❌ Missing |

#### E: HEALTH (Baseline)
| Metric | Type | Status |
|--------|------|--------|
| Uptime за неделю/месяц | Percent | ❌ Missing |
| Состояние бэкапов | Status | ❌ Missing |
| Failed tasks за 24ч | Number/list | ✅ Has |
| Recovery rate | Percent | ❌ Missing |
| Критические события | Number/trend | ✅ Partial |

#### F: ACTIVITY
| Metric | Type | Status |
|--------|------|--------|
| DAU системы | Number | ❌ Missing |
| HITL-запросы | Number/trend | ❌ Missing |
| Cron success rate | Percent | ✅ Partial |
| Событий в час | Chart | ❌ Missing |
| Heatmap активности агентов | Heatmap | ❌ Missing |

### 3. 3-Layer Dashboard Structure

```
Layer 1 — Strategic (Главная)   "Бизнес здоров?"   5-10 sec
Layer 2 — Tactical (Детали)     "Что требует внимания?"  1-2 min
Layer 3 — Operational (Техника) "Что сломалось?"  On demand
```

### 4. Gap Analysis — What to Add First

| # | What | Why | Complexity |
|---|------|-----|------------|
| 1 | Расходы по проектам | ROI calculation | Medium |
| 2 | Загрузка агентов за период | Trend visibility | Low |
| 3 | Конверсия Pipeline | Process efficiency | Low |
| 4 | Бизнес-статус проектов | Business reality | Low |
| 5 | Общий статус OK/ALERT | Quick health check | Medium |
| 6 | Прогнозы (расходов, диск) | Proactive mgmt | High |

### 5. Critical Alerts (should auto-notify via Telegram)

1. Расходы >$1/день — budget exceeded
2. Проект не двигается >7 дней — project stall
3. Failed tasks >5/час — system problem
4. Бэкап не выполнен — data loss risk
5. Диск <10% или RAM >85% — technical risk
6. Pipeline пуст >14 дней — idea drought

### 6. Health Score Formula

```
Health Score = Σ(weight × normalized_metric)
Components:
- Finance (0.25): расходы в пределах бюджета
- Projects (0.25): средний прогресс >= 50%
- Agents (0.20): успешность >= 80%
- Pipeline (0.15): есть активные идеи
- Tech (0.15): все контейнеры green, uptime >99%

Green: 80-100 | Yellow: 50-79 | Red: <50
```

## How to Call RLM for This

```
delegate_task(
  goal="Ты — RLM Аналитик (бизнес-аналитик). Проведи бизнес-анализ...",
  context="Полное описание системы: сервер, агенты, проекты...",
  toolsets=["web"]
)
```

Key: give RLM the FULL context dump. Don't summarize — the more detail, the better the analysis.
