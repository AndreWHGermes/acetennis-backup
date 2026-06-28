---
name: vector-agent-weighting
description: |
  Weight agents by vector (fastembed) cosine similarity against the user's message —
  zero LLM cost, pure vector math. Each agent has a clean expertise vector
  (from agent-vectors.json — 8 expertises per agent, no noise from rules).
  The user's message is vectorized, compared to each agent, and weights 0-100
  are computed. Results feed into pipeline-builder.py which constructs a
  parallel DAG from the active agents (>70 weight).
  Stage Lead = max weight. Critic + Synthesizer = сквозные (×1.2).
tags: [multi-agent, weighting, voting, vector, fastembed, routing, dag, pipeline]
---

# Vector Agent Weighting — взвешивание агентов

**Текущий метод:** векторное голосование через fastembed (384 dim, paraphrase-multilingual-MiniLM-L12-v2).
**Устаревший метод:** TF-IDF — отключён (см. раздел «Архив» внизу).

Архитектура в два этапа: **(1) Vector Vote** → определяет команду агентов и веса,
**(2) Pipeline Builder** → строит DAG (Directed Acyclic Graph) из активных агентов.

## Когда использовать

- Нужно решить какой агент сейчас главный (Stage Lead)
- Нужно построить pipeline/цепочку/граф агентов под конкретную задачу
- Хочешь избежать LLM-вызовов для каждого взвешивания (бесплатно, миллисекунды)
- Нужно перевзвесить агентов при смене фазы проекта
- Нужно построить параллельный pipeline (агенты на одном этапе работают одновременно)

## Этап 1: Векторное голосование (vector-vote.py)

Использует **ту же модель**, что и RAG-память — `paraphrase-multilingual-MiniLM-L12-v2` (384 dim, 50+ языков, понимает русский).

### Откуда берутся векторы агентов — agent-vectors.json

Векторы НЕ из SOUL.md — SOUL.md содержит правила, запреты, рейтинги,
чеклисты и мета-инструкции, которые зашумляют вектор.

Вместо этого используется **`/opt/data/tools/agent-vectors.json`** — пул чистых
компетенций. Каждый агент имеет 8 кратких описаний своих навыков (без правил,
запретов, уроков):

```json
{
  "designer": {
    "name": "🎨 Designer",
    "expertise": [
      "Conversion-driven web design based on Nielsen heuristics, Baymard UX research, CXL principles",
      "UI/UX with bento grid, oversized typography, warm light themes, minimalism",
      "Design systems — Design DNA (colors, typography, spacing, grid)",
      "Mobile-first responsive design, accessibility, WCAG contrast",
      "Visual hierarchy, attention flow, cognitive load optimization",
      "Wireframing, prototyping, iterative design with self-critique",
      "Reference-based design: learns from Stripe, Linear, Vercel, Apple, Premium tiers",
      "SVG icons (Lucide), no emoji icons, no stock photos"
    ]
  },
  \"image-artist\": {
    \"name\": \"🎭 Image Artist\",
    \"expertise\": [
      \"AI image generation: Pollinations, HuggingFace Flux, Kie.ai\",
      \"Stock photo sourcing: Wikimedia Commons, Picsum\",
      \"Prompt engineering for 6 styles: photorealistic, premium, minimal, illustration, icon, background\",
      \"Free-to-paid chain: free stock first, free AI second, paid AI last\",
      \"Hero images, product cards, backgrounds, icons, blog illustrations\",
      \"Vision-based quality check against prompt\",
      \"Style library management — saving and reusing effective prompts\",
      \"Cost-aware source selection — economical, uses Kie.ai keys sparingly\"
    ]
  },
  // ... 13 more agents
}
```

**Преимущества agent-vectors.json перед SOUL.md:**

| Аспект | SOUL.md | agent-vectors.json |
|--------|---------|--------------------|
| Размер | 5-15KB на агента | ~500 байт на агента |
| Шум | Правила, запреты, списки | Только навыки |
| Точность | Размытая | Чёткая |
| Обновление | Редко | При изменении роли |

### Принцип

```
Каждый агент → agent-vectors.json → fastembed → вектор (384 чисел)
Твой запрос → fastembed → тот же тип вектора
             ↓
Косинусная близость между вектором запроса и каждым агентом
             ↓
Вес 0-100 (нормализован от макс)
Critic + Synthesizer = ×1.2 сквозные
```

**Преимущества перед старым TF-IDF:**
- Понимает смысл, а не просто ключевые слова
- Мультиязычный (русский + английский + 50 языков)
- Чистые векторы без шума от правил/запретов
- Не требует ручного обновления keyword-списков
- Точность выше: слово «лендинг» и «дизайн сайта» — это разные смыслы

### Использование

```bash
# Прямой вызов
python3 /opt/data/tools/vector-vote.py "сделай лендинг для продажи лестниц"

# JSON для pipeline-builder.py
python3 /opt/data/tools/vector-vote.py "текст" --json

# Топ-5 агентов
python3 /opt/data/tools/vector-vote.py "текст" --top 5
```

### Пример вывода

```text
📊 Векторное голосование
┄ Запрос: сделай лендинг для продажи лестниц с формой заявки
┄ Модель: paraphrase-multilingual-MiniLM-L12-v2 (384 dim)

🧩 Synthesizer          ██████████ 105.6 (сквозной)
✍️ Copywriter           ██████████ 100.0 (активный)
🤵 Бизнес Ассистент     █████████░  95.2 (активный)
📈 Growth Agent         █████████░  91.3 (активный)
🎨 Designer             ████████░░  88.1 (активный)
...
🔑 Master Keys          █░░░░░░░░░  16.2 (спит)

🏆 Лидер: 🧩 Synthesizer (105.6)
🏗 DAG этапы: Исследование → Проектирование → Реализация → Контроль
```

### Как это работает (внутри)

Скрипт `/opt/data/tools/vector-vote.py`:

1. **Загружает agent-vectors.json** — 13 агентов × 8 expertise
2. **Кэширует их векторы** в `.agent_vectors_cache.pkl` (пересчитывает при изменении JSON)
3. **На запрос:** очищает текст → fastembed → 384 числа
4. **Сравнивает** с каждым агентом через косинусную близость
5. **Нормализует** 0-100 (макс = 100)
6. **Применяет сквозной бонус** Critic/Synthesizer ×1.2
7. **Сортирует** по весу

**Стоимость:** 0 ₽, 20-50 мс на CPU (с кэшированными векторами).

### Пороги

| Вес | Статус | Действие |
|---|---|---|
| > 70 | ✅ Активный | Участвует в DAG pipeline |
| 40-70 | ⚡ Ожидает | Подключится на следующей фазе |
| < 40 | 💤 Спит | Не нужен сейчас |
| Critic/Synth | 🧩🎯 Сквозной | Всегда в конце, ×1.2 |

### Кэширование векторов

Векторы агентов кэшируются после первого расчёта. Инвалидация кэша:
- Автоматическая: при изменении `mtime` файла `agent-vectors.json`
- Ручная: удалить `/opt/data/tools/.agent_vectors_cache.pkl`

## Этап 2: Pipeline Builder (pipeline-builder.py)

После того как vector-vote.py определил веса — `pipeline-builder.py` строит
**DAG (Directed Acyclic Graph)** — граф выполнения агентов с параллельными этапами.

### КЛЮЧЕВОЕ: Адаптивные этапы (по количеству активных агентов)

Количество этапов и гейтов зависит от числа активных агентов (вес > 40):

| Активных агентов | Режим | Этапы | HITL-гейты |
|---|---|---|---|
| **1-3** | ➡ Прямой запуск | Без этапов, сразу выполнение | Нет |
| **4-5** | ⚡ Упрощённый DAG | 1-2 этапа (основные семантические группы) | 1 гейт (после исследования перед реализацией) |
| **6+** | 🔀➡🔀 Полный DAG | 3-4 этапа | 3 гейта (после исследования, после дизайна, финал) |

**Почему это важно:** Маленькие задачи (2-3 агента) не должны строить многоэтапные pipeline с отчётами — это создаёт шум и замедляет работу. Большие задачи (6+ агентов) наоборот — требуют контроля на каждом этапе.

**Логика pipeline-builder.py (приоритет):**
```python
active_count = len([a for a in weights if a['weight'] >= 40])

if active_count <= 3:
    # Прямой запуск — без этапов, без гейтов
    build_direct_pipeline(weights)
elif active_count <= 5:
    # Упрощённый DAG — 1-2 семантические группы
    build_simple_dag(weights, gates=1)
else:
    # Полный DAG — 3-4 этапа с HITL
    build_full_dag(weights, gates=3)
```

### Критерии: когда параллель, когда последовательность

Главный принцип: **нет зависимости по данным → параллельно, есть зависимость → последовательно.**

| Условие | Режим | Пример |
|---|---|---|
| Агенты работают с **разными источниками** | 🔀 Параллельно | Scout ищет референсы, RLM анализирует ЦА, BA изучает боли клиентов |
| Агенты создают **разные артефакты** | 🔀 Параллельно | Designer рисует макет, Copywriter пишет текст, Architect проектирует структуру |
| Агенты проверяют **разные аспекты** | 🔀 Параллельно | Critic проверяет вёрстку, Master Keys проверяет порты |
| Агенту **нужен результат** другого | ➡ Последовательно | Chief не может верстать без макета Designer |
| **Вход одного = выход другого** | ➡ Последовательно | Copywriter нужен tone of voice от BA |
| **Один исправляет ошибки** другого | ➡ Последовательно | Critic нашёл баги → Chief фиксит → Critic перепроверяет |

### Естественные семантические группы (этапы)

Этапы определяются не по весу, а по **смыслу задачи**. Это естественные границы:

```
┌─────────────────────────────────────┐
│ ЭТАП 1: ИССЛЕДОВАНИЕ 🔀 Параллельно │
│ 🤵БА — кто ЦА, какие боли           │
│ 🔍Scout — кто конкуренты, тренды    │ ← РАЗНЫЕ ВХОДЫ
│ 📈Growth — воронка, каналы          │
│ 🔬RLM — риски, бюджет               │
├─────────────────────────────────────┤
│ 🛑 ГЕЙТ 1: Утверждение плана        │
├─────────────────────────────────────┤
│ ЭТАП 2: ПРОЕКТИРОВАНИЕ 🔀 Парал.   │
│ 🏗️Architect — структура             │
│ 🎨Designer — визуал                 │ ← РАЗНЫЕ АРТЕФАКТЫ
│ ✍️Copywriter — тексты               │
├─────────────────────────────────────┤
│ 🛑 ГЕЙТ 2: Утверждение макета       │
├─────────────────────────────────────┤
│ ЭТАП 3: РЕАЛИЗАЦИЯ ➡ Послед.      │
│ 👨‍💻 Chief — вёрстка                  │ ← ЖДЁТ МАКЕТ
├─────────────────────────────────────┤
│ ЭТАП 4: КОНТРОЛЬ 🔀 Параллельно    │
│ 🎯Critic — QA                       │
│ 🔑Master Keys — порты/деплой       │ ← РАЗНЫЕ ПРОВЕРКИ
├─────────────────────────────────────┤
│ 🛑 ГЕЙТ 3: Утверждение готового     │
└─────────────────────────────────────┘
```

### HITL-гейты: что показывать пользователю

При 4+ активных агентах — обязательные контрольные точки. Формат отчёта на каждом гейте:

```
🛑 ГЕЙТ N/M — [название]

📋 ЧТО СДЕЛАНО:
✅ [агент]: [краткий результат]
✅ [агент]: [краткий результат]

📋 ПЛАН ДАЛЬШЕ:
→ [следующий этап]: [что будет сделано]

❓ Утверждаешь? (да/правки)
```

Если пользователь сказал «правки» — вернуть на доработку соответствующего агента → повтор гейта.  
Если «да» — перейти к следующему этапу.

**Правила гейтов:**
- При **1-3 агентах** — гейтов нет, сразу ответ пользователю
- При **4-5 агентах** — 1 гейт (после исследования, перед реализацией)
- При **6+ агентах** — 3 гейта (план → макет → финал)
- Гейт **обязателен** при: деплое, удалении данных, изменении конфигурации
- Гейт **не нужен** при: простом ответе, одном агенте, диагностике

### Логика построения (адаптивная)

```
Вход: JSON от vector-vote.py (веса всех агентов)
                ↓
1. Отфильтровать: только агенты с весом > 40
                ↓
2. Определить режим по количеству:
   1-3 агента → прямой запуск (без этапов)
   4-5 агентов → 1-2 этапа + 1 гейт
   6+ агентов → полный DAG + 3 гейта
                ↓
3. Если полный DAG — распределить по семантическим группам:
     Исследование:   БА + Scout + Growth + RLM   (параллельно! ↓)
                     → Synthesizer (собирает) → ГЕЙТ 1
     Проектирование: Architect + Designer + Copywriter (параллельно! ↓)
                     → Synthesizer (собирает) → ГЕЙТ 2
     Реализация:     Chief Programmer              (последовательно)
     Контроль:       Critic + Master Keys          (параллельно! ↓)
                     → Synthesizer (финальная сборка) → ГЕЙТ 3
                ↓
4. Построить DAG: узлы = агенты, рёбра = передачи контекста
                ↓
Выход: готовый план выполнения с отсечками
```

**Важно:** Synthesizer всегда собирает результаты между этапами, но гейт ставится ПОСЛЕ синтезатора — пользователь видит собранный результат этапа, а не сырой вывод агентов.

### Пример DAG

```text
ЗАПРОС: "сделай лендинг лестниц"
         │
         ▼
┌────────────────────────────────────────────────────────────────┐
│   ЭТАП 1 — ИССЛЕДОВАНИЕ (параллельно)                         │
│                                                               │
│  ┌──────┐  ┌──────┐  ┌─────────┐  ┌───────────┐              │
│  │  БА  │  │Scout │  │ Growth  │  │  RLM     │              │
│  └──┬───┘  └──┬───┘  └────┬────┘  └─────┬─────┘              │
│     │         │           │             │                     │
│     └─────────┴───────────┴─────────────┘                     │
│                       │                                       │
│                       ▼                                       │
│              ┌──────────────┐                                  │
│              │ Synthesizer  │ ← собирает 4 результата         │
│              └──────┬───────┘                                  │
├─────────────────────┼──────────────────────────────────────────┤
│   ЭТАП 2 — ПРОЕКТИРОВАНИЕ (параллельно)                       │
│                     │                                           │
│  ┌───────────┐ ┌────────────┐                                  │
│  │ Architect │ │  Designer  │  ← получает референсы Scout      │
│  └─────┬─────┘ └─────┬──────┘                                  │
│        │             │                                           │
│        └─────────────┘                                           │
│              │                                                   │
│              ▼                                                   │
│       ┌──────────────┐                                          │
│       │Synthesizer   │ ← собирает архитектуру + дизайн          │
│       └──────┬───────┘                                          │
├──────────────┼──────────────────────────────────────────────────┤
│   ЭТАП 3 — РЕАЛИЗАЦИЯ (последовательно)                         │
│              ▼                                                   │
│       ┌──────────────────────┐                                  │
│       │  Chief Programmer   │ ← пишет код по дизайну            │
│       └──────────┬───────────┘                                  │
├──────────────────┼──────────────────────────────────────────────┤
│   ЭТАП 4 — КОНТРОЛЬ (параллельно)                              │
│                  ▼                                               │
│  ┌──────────────┐  ┌──────────────┐                             │
│  │   Critic     │  │ Master Keys  │                             │
│  └──────┬───────┘  └──────┬───────┘                             │
│         │                 │                                      │
│         └─────────────────┘                                      │
│                   │                                              │
│                   ▼                                              │
│          ┌───────────────┐                                       │
│          │  Synthesizer  │ ← финальная сборка + отчёт           │
│          └───────┬───────┘                                       │
└──────────────────┼──────────────────────────────────────────────┘
                   ▼
           ПОЛЬЗОВАТЕЛЮ
```

### Использование

```bash
# Построить DAG из JSON vector-vote
python3 /opt/data/tools/pipeline-builder.py --vote '<JSON от vector-vote>'

# Отобразить DAG в терминале
python3 /opt/data/tools/pipeline-builder.py --vote '<JSON>' --display

# Сохранить DAG в файл
python3 /opt/data/tools/pipeline-builder.py --vote '<JSON>' --save /opt/data/topics/dag.json
```

### Output format pipeline-builder.py

```json
{
  "dag": {
    "Исследование": {
      "parallel": ["business-assistant", "scout", "growth-agent", "rlm-analyst"],
      "synthesize_after": true,
      "synthesizer": "synthesizer"
    },
    "Проектирование": {
      "parallel": ["architect-agent", "designer", "copywriter"],
      "synthesize_after": true,
      "synthesizer": "synthesizer"
    },
    "Реализация": {
      "sequential": ["chief-programmer"],
      "synthesize_after": false
    },
    "Контроль": {
      "parallel": ["critic", "master-keys"],
      "synthesize_after": true,
      "synthesizer": "synthesizer"
    }
  },
  "skipped": ["keeper"],
  "info": {
    "total_agents": 6,
    "parallel_groups": 3,
    "sequential": 1,
    "estimated_speedup": "2.4x"
  }
}
```

## Полный цикл: Vector Vote → Pipeline DAG → Execution → Rating

```text
1. Сообщение пользователя
        ↓
2. vector-vote.py → веса агентов (fastembed, agent-vectors.json)
        ↓
3. pipeline-builder.py → DAG с параллельными этапами
        ↓
4. Выполнение: агенты по DAG (параллельно где можно)
   Каждый этап:
     ⏳ Запуск агентов
     ✅ Завершение → Synthesizer собирает
        ↓
5. Critic оценивает финальный результат (0-10)
        ↓
6. rating-system.py — запись оценок
        ↓
7. Пользователь оценивает (1-5) → EMA chain
        ↓
8. auto-self-improve.py — если quality < 5.0
```

## Инструменты

| Инструмент | Назначение | Статус |
|---|---|---|
| `vector-vote.py` | Векторное голосование (fastembed, agent-vectors.json) | ✅ Текущий |
| `pipeline-builder.py` | Построение DAG из весов | ✅ Текущий |
| `agent-vectors.json` | Пул чистых компетенций 13 агентов | ✅ Источник |
| `rating-system.py` | Оценки, self-referral, уроки | ✅ Дополнение |
| `auto-self-improve.py` | Проверка рейтинга перед делегированием | ✅ Дополнение |
| `priority-vote.py` | Старое TF-IDF голосование | 🗑 Архив |

См. также: `references/caruselka-design-comparison.md` — сравнительный анализ с Carouselka (12 агентов для генерации Instagram-каруселей). Оттуда рекомендуется перенять: Image Prompter (агент для генерации фотореалистичных элементов через нейросеть), Motion Director (агент анимаций) и Fixic (самолечение при сбоях).

### Как обновить agent-vectors.json

При изменении роли агента (новый SOUL.md, новая специализация):

```bash
# Открыть agent-vectors.json
nano /opt/data/tools/agent-vectors.json

# Удалить кэш (пересчитается при следующем вызове vector-vote)
rm -f /opt/data/tools/.agent_vectors_cache.pkl

# Проверить что голосование корректно
python3 /opt/data/tools/vector-vote.py "тестовый запрос для этого агента" --top 3
```

### Периодичность: когда что запускать

| Ситуация | Что запускать |
|---|---|
| Поступила задача | `vector-vote.py` → `pipeline-builder.py` |
| Смена фазы (new_phase) | `vector-vote.py` заново |
| После завершения агента | вручную передать контекст следующему |
| Весь pipeline завершён | `rating-system.py` запись оценок |
| Quality < 5.0 | `auto-self-improve.py` |

## Ограничения

- **Точность зависит от agent-vectors.json** — если у агента криво подобраны экспертизы, вес будет неточным
- **Не заменяет LLM-аргументацию** — только начальный фильтр + определение Lead
- Для глубокого анализа — RAG Memory (семантический поиск по документам)
- При добавлении нового агента — добавить его в agent-vectors.json и удалить кэш

## Pitfalls

- **numpy ModuleNotFoundError** — `vector-vote.py` импортирует numpy. Если он не установлен: создай временное venv, установи numpy, запускай через него:
  ```bash
  rm -rf /tmp/myvenv && uv venv --python 3.13 /tmp/myvenv && uv pip install --python /tmp/myvenv/bin/python numpy
  /tmp/myvenv/bin/python /opt/data/tools/vector-vote.py "запрос"
  ```
  Также можно использовать для pipeline-builder.py.

- **Все агенты < 40** → возможно тема вне компетенции. Проверить, не нужен ли новый агент.
- **Stage Lead = Critic/Synthesizer** — они сквозные, Lead назначается следующему по весу (>70).
- **agent-vectors.json зашумлён** → удалить кэш, проверить экспертизы.
- **DAG с пустым этапом** → если ни один агент не прошёл порог на этапе, этап пропускается.
- **После добавления нового агента** — добавить в agent-vectors.json, удалить кэш, протестировать.

## Архив: устаревший TF-IDF (отключён)

Старый подход через `priority-vote.py` (TF-IDF на списках ключевых слов) заменён
на векторное голосование 25.06.2026. Причина замены:

1. TF-IDF не понимает синонимы и контекст
2. «лендинг лестниц» и «дизайн интерьера» — близкие по смыслу, но TF-IDF видел разные слова
3. TF-IDF требовал ручного обновления keyword-списков при изменении SOUL.md
4. vector-vote.py использует ту же модель fastembed, что и RAG — единый стек эмбеддингов

`priority-vote.py` сохранён для совместимости, но не рекомендуется к использованию.
Все новые pipeline должны использовать `vector-vote.py` → `pipeline-builder.py`.
