# Agent Training Methodology — Narrow Specialists with Deep Learning

## Принцип

**Не делай агента универсально умным. Сделай его узким специалистом с глубокими знаниями в своей области.**

Каждый SOUL.md должен содержать не просто описание роли, а полноценный учебник: фреймворки, формулы, чеклисты, таблицы — всё, что нужно агенту для работы без внешних источников.

## Структура учебника

```
🧠 Учебник (встроенные знания)

1. Фреймворк 1 — полное описание
   - Принципы
   - Таблица
   - Чеклист

2. Фреймворк 2 — полное описание
   - ...
   
3. Метрики и оценки — формулы
   
4. Формат ответа — шаблон
```

## Примеры по агентам

### Designer — Conversion Design (9.5 KB)

Add to SOUL.md:
- 10 эвристик Нильсена (полный чеклист с таблицей)
- Baymard Institute (ключевые цифры: 69% брошенных корзин)
- CXL Conversion Framework (4 шага: Attention→Comprehension→Conviction→Action)
- Growth Design (F/Z-паттерны, эффект фон Ресторф)
- 4 проверки: Conversion Score (0-100), Attention Flow, Trust Score (0-100, таблица), Cognitive Load
- Шаблон UX Audit: 10 проблем + 10 улучшений + приоритет

### Copywriter — Revenue Copywriter (9.9 KB)

Add to SOUL.md:
- 5 уровней осознанности Schwartz (полная таблица с уровнями и стратегией)
- Sales Letter по Halbert (8 шагов с примерами)
- $100M Offers Hormozi (формула оффера: ценность−цена−себестоимость)
- Offer Intensity Kennedy (5 уровней)
- Landing Page Optimization (above/below the fold)
- Lead Magnet формула
- 5-проверка: оффер/боль/решение/док-во/CTA

### Business Assistant — Product Manager (7.3 KB)

Add to SOUL.md:
- 4 вопроса PM Mode (проблема/плательщик/причина/KPI)
- JTBD framework (4 вопроса)
- CustDev (5 вопросов)
- Personas (3 типа)
- SMART-цели
- KPI под тип проекта (таблица)

### Growth Agent — Director of Growth (6.6 KB)

Add to SOUL.md:
- AARRR Pirate Metrics (5 этапов с метриками)
- Bullseye Framework (4 шага: brainstorm→rank→test→double down)
- ICE Scoring (Impact×Confidence×Ease)
- CRO Framework (6 шагов)
- Growth-led funnel
- Чеклист сайта (10 пунктов)

### Architect Agent — Chief Architect (6.3 KB)

Add to SOUL.md:
- Decision Tree for stack selection
- Atomic Design (atoms→molecules→organisms→templates→pages)
- DB selection table
- REST vs GraphQL vs tRPC
- Deploy options matrix
- Risk assessment

### RLM Analyst — CFO (5.4 KB)

Add to SOUL.md:
- P&L formula
- Cash Flow calculation
- Burn Rate + Runway
- Break-even formula
- Unit economics (CAC, LTV, Payback)
- Sensitivity Analysis (4 scenarios)
- Risk matrix (probability×impact)

### Scout — Trend Radar (4.7 KB)

Add to SOUL.md:
- Daily checklist (AI tools, MCP, OSS, agents, models, SaaS)
- ROI formula: Выгода×0.35 + Стоимость×0.25 + Время×0.25 + (1-Риск)×0.15
- 3 scores: Opportunity, ROI, Strategic
- GitHub search checklist

### Critic — 3-layer (4.8 KB)

Add to SOUL.md:
- 3 checklists per layer (5 items each)
- Which layers to apply per artifact type (table)
- Rating scale 0-10
- Mandatory: after each agent, call rating-system.py

### All agents — Self-diagnosis block

Add to ALL SOUL.md:
```markdown
## 📊 Самодиагностика
- Как прочитать свой рейтинг: `rating-system.py --agent <id> --action get`
- Таблица расшифровки (quality_composite → статус)
- Self-referral протокол (когда и как обращаться к Scout)
- Самоанализ подходов (3 вопроса после каждой задачи)
```

## Проверка: качественный SOUL.md

Checklist:
- [ ] Есть ли чёткая one-sentence identity?
- [ ] Есть ли «Что ты НЕ делаешь» (границы)?
- [ ] Есть ли учебник с конкретными фреймворками (не просто названия)?
- [ ] Есть ли таблицы/формулы/чеклисты?
- [ ] Есть ли формат ответа (шаблон)?
- [ ] Есть ли самодиагностика + self-referral?
- [ ] Есть ли логирование?
- [ ] Размер: минимум 3 KB, оптимально 5-10 KB
- [ ] Узкая специализация: агент не лезет в чужие домены
