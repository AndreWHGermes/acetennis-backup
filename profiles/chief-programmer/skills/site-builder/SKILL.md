---
name: site-builder
description: "Полный протокол создания сайтов: быстрый трек (3 шага) и стандартный (11 шагов). Интеграция shadcn/ui. Уровень 2026."
version: 2.0.0
author: Hermes + RLM
metadata:
  hermes:
    tags: [website, landing, design, builder, shadcn, fast-track, agent-workflow]
    agents: [hermes, scout, copywriter, designer, chief-programmer, rlm-analyst, keeper]
    tools: [shadcn/ui, cloud-code, caddy, yandex-wordstat, humanizer, lighthouse]
---

# 🏗️ Site Builder — протокол создания сайтов v2.0

Два режима: **быстрый трек** (3 шага) и **стандартный** (11 шагов). Выбор режима — по сложности задачи.

---

## ВЫБОР РЕЖИМА

| Критерий | Быстрый трек | Стандартный |
|----------|-------------|-------------|
| Тип сайта | Лендинг, визитка, страница услуги | Многостраничный, CRM, приложение |
| Сложность | 1-2 экрана, без логики | Роутинг, формы, бэкенд |
| Дизайн | Из 54 дизайн-систем | Уникальный, с исследованием |
| Конкуренты | Не изучаем | 3-5 конкурентов |
| Тексты | Готовый шаблон | Копирайтер + SEO |
| Время | 30-60 мин | 8-10 часов |
| Стек | HTML+CSS (один файл) | Next.js + Tailwind + shadcn/ui |

---

## 🚀 БЫСТРЫЙ ТРЕК (3 шага)

Шаг 1 · БРИФИНГ (🟢 Гермес, 10 мин) — продукт, ЦА, выбор стиля из 54
Шаг 2 · ГЕНЕРАЦИЯ (🛠️ Cloud Code, 20-30 мин) — HTML+CSS по шаблону + мета-теги
Шаг 3 · АУДИТ + ДЕПЛОЙ (🧠 RLM + 🟢 Гермес, 15 мин) — impeccable + scp → Caddy

---

## 🏛️ СТАНДАРТНЫЙ ТРЕК (11 шагов)

Стек: HTML+CSS (лендинги) или Next.js+Tailwind+shadcn/ui (сложные).
Инструменты: claude-design, popular-web-designs, sketch, impeccable, shadcn/ui, excalibur-blog, yandex-wordstat, humanizer, Cloud Code, Lighthouse, browser_vision, RLM.

Шаги: Брифинг → Разведка → Тексты → Дизайн → Стек+ТЗ → Код(3 итерации) → Промежуточный аудит → Финальный аудит → Показ → Преддеплой → Деплой+Метрика.

## 🎨 SHADCN/UI

Установлен v4.11.0. Команды: `npx shadcn@latest init -d` (инициализация), `npx shadcn add button card form dialog` (добавление компонентов).

## ЧЕК-ЛИСТ

Lighthouse≥90, HTML валиден, адаптив, alt-тексты, мета-теги, favicon, WCAG AA, hit-targets≥44px, светлая тема, humanizer, бэкап, Метрика.

## ОГРАНИЧЕНИЯ

DeepSeek без зрения → нет screenshot-to-code. RAM 185-380MB → агенты последовательно.
