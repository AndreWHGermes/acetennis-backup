# Мультиагентный процесс создания сайта (проверен 21.06.2026)

## Контекст
Создавался лендинг аренды робота-собаки Unitree Go2 Pro. Пользователь трижды отклонял варианты:
1. Coral+violet light — «шаблонные цвета»
2. Dark theatre theme — «черные цвета, ничего не видно»
3. Ещё один вариант — «опять шаблон»

**Решение:** мультиагентный процесс через delegate_task.

## Проверенный поток

### Шаг 1: Scout — исследование
```python
delegate_task(
    goal="Research robot dog rental competitors...",
    context="...",
    toolsets=["web","browser"]
)
```
Результат: 10 конкурентов, структура каждого, палитры, CTA, layout
Затраты: ~50 API calls, 3 мин

### Шаг 2: Designer — дизайн-концепция
```python
delegate_task(
    goal="Create design concept...",
    context="Отклонено: тёмная тема, coral+violet, стандартные шаблоны.\nТренды 2026: Dopamine colors, bento grids, glassmorphism...\nОтчёт Scout прилагается",
    toolsets=["file","web"]
)
```
Результат: DESIGN.md (682 строки, 37.5KB) — концепция «Paper Circuit»
Затраты: ~4 API calls, 2 мин

### Шаг 3: Copywriter — SEO-тексты
```python
delegate_task(
    goal="Write all SEO copy...",
    context="Ключи: аренда робота собаки спб, unitree go2 pro...",
    toolsets=["file"]
)
```
Результат: seo-copy-robot-dog-rental.md (173 строки)
Затраты: ~2 API calls, 1 мин

### Шаг 4: Chief Programmer — сборка HTML
```python
delegate_task(
    goal="Build HTML page following DESIGN.md...",
    context="Дизайн: /opt/data/DESIGN_v4.md\nТексты: /opt/data/seo-copy-robot-dog-rental.md",
    toolsets=["terminal","file"]
)
```
Результат: index.html (66KB, 2336 строк), Schema.org, OG, SEO, адаптив
Затраты: ~13 API calls, 3 мин

### Шаг 5: RLM — аудит (опционально)
```bash
python3 /opt/data/scripts/rlm_runner.py "Review this landing page..."
```

### Шаг 6: Hermes — проверка + показ
```python
browser_navigate(url="http://localhost:8762/")
browser_vision(question="What's visible?")
# Фикс багов (opacity:0 → opacity:1)
```

## Итоговые затраты
- Всего API calls: ~19 (агенты) + ~10 (Hermes) = ~29
- Время: ~10 мин на делегирование + ~10 мин на проверки = ~20 мин
- Токенов: ~1.2M вход, ~60K выход
- Стоимость: ~6 ₽

## Ключевые уроки
1. Scout **обязателен** перед дизайном — иначе концепция оторвана от рынка
2. Designer получает **полный контекст**: что отклонено, тренды, конкуренты
3. Copywriter и Designer — параллельно (независимы)
4. Chief Programmer — строго по DESIGN.md, не импровизирует структуру
5. **opacity:0 + IntersectionObserver = блоки не видны без скролла.** Всегда enhancement-only. Добавить проверку через node -c и browser_navigate после сборки.
6. Каждую итерацию показывать пользователю, не пытаться сделать «идеально с первого раза»
7. **Темы — только светлые.** Пользователь отвергает тёмные темы как «ничего не видно».
8. **Структура — уникальная каждый раз.** Нельзя менять только цвета между проектами — структура DOM должна быть разной.
9. **Мультиагентный трек — ЕДИНСТВЕННЫЙ.** Быстрый трек (Hermes сам) приводит к шаблонным решениям и отклонениям пользователя.
