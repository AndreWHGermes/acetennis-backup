---
name: website-creation
description: "Полный цикл создания качественного сайта: от брифа до деплоя. Два режима — быстрый трек и полный цикл. Уровень дизайна 2026."
version: 1.0.0
metadata:
  hermes:
    tags: [website, landing, design, development, playbook, pipeline]
    agents: [hermes, scout, copywriter, designer, chief-programmer]
    related_skills: [claude-design, popular-web-designs, rlm-integration, excalibur-blog]
---

# 🌐 Website Creation

Два режима: быстрый трек (3 шага) и полный цикл (11 шагов).

## Быстрый трек (~1 час)

Брифинг → Генерация (Cloud Code) → RLM-аудит → Деплой

## Полный цикл (~10 часов)

1. БРИФИНГ (Гермес, 30 мин)
2. РАЗВЕДКА (Скаут, 1.5ч) — конкуренты + семантика + фото
3. ТЕКСТЫ (Копирайтер, 1ч) — SEO + humanizer
4. ДИЗАЙН (Дизайнер, 1ч) — мокапы + токены
5. ТЗ (Программист, 1ч) — каркас + мета-теги + favicon
6. КОД (Cloud Code, 3-4ч) — 2-3 итерации
7. ПРОМЕЖУТОЧНЫЙ АУДИТ (quality-supervisor, 30 мин)
8. ФИНАЛЬНЫЙ АУДИТ (RLM + browser_vision + Lighthouse, 1.5ч)
9. ПОКАЗ АНДРЕЮ (Гермес, 30 мин)
10. ПРЕДДЕПЛОЙ (Мастер Ключей + Хранитель, 20 мин)
11. ДЕПЛОЙ + МЕТРИКА (Гермес, 30 мин)

## Дизайн-правила

- Светлая тема по умолчанию. Тёмная — для dev-tools/gaming
- Уникальная структура для каждого сайта
- 3-5 конкурентов изучены ДО макета
- Реальные фото (Wikimedia, Unsplash). НЕ AI для реальных мест
- Whisper-тени (max 0.04), 1-2 шрифта, hit-targets ≥ 44px

## Чек-лист качества

Lighthouse ≥ 90, HTML валиден, адаптив (375-1440px), все img с alt, мета-теги, WCAG AA, тексты без AI-штампов, бэкап создан.

## Деплой

```bash
sshpass scp → /var/www/<dir>/ → chmod 644 → caddy reload
```
Временные: nip.io + порт 8085.

## Связанные документы

- Полный playbook: `/opt/data/office-design/website-creation-playbook-2026.md`
- GitHub research (35+ проектов): `/opt/data/github_website_agents_research.md`
- Апгрейды до 2026: `/opt/data/office-design/architecture-audit-2026-06-20.md`

## Pitfalls

- Не монолитный HTML для многостраничников
- Не AI-картинки для реальных мест
- Не повторять один скелет с разными цветами
- Не деплоить без бэкапа
- Не пропускать Копирайтера
- При быстром треке — всегда RLM-аудит перед деплоем
