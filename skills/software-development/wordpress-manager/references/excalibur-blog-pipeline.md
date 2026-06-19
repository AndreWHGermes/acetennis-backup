# EXCALIBUR Blog Pipeline — анализ

Источник: https://github.com/Horosheff/EXCALIBUR
Дата анализа: 2026-06-16

## Что это

Автономный контент-завод на Cursor Cloud Agents. Пишет SEO/GEO статьи без участия человека и публикует в WordPress.

## Архитектура: оркестратор + 8 субагентов

```
Scout (темы) → Research → Writer → GEO QA → Cover ∥ Schema → Indexer → Publish
```

| Агент | Роль | Артефакт |
|---|---|---|
| Scout | Поиск трендов, Wordstat, защита от каннибализации | blog-topics.md |
| Research | SERP-анализ, факты, LSI-ключи | research-notes.md |
| Writer | Longread 8500-9500 зн., режим B (how-to/чеклист) | article.html |
| GEO QA | 5 скриптов проверки (score ≥80) | *-report.json |
| Cover | 1 MCP-вызов → холст 2×2 → 4 картинки | cover.png + inline-*.png |
| Schema | JSON-LD (BlogPosting + FAQPage) | schema.jsonld |
| Indexer | Перелинковка, llms.txt | обновлённый article.html |
| Publish | FTP/XML-RPC в WordPress | wp-publish-result.json |

## Ключевые стандарты

- **Utility-only:** только how-to, чеклисты, comparisons. Никаких новостей.
- **Anti-haltura:** 58 блокеров (выдуманные факты, вода, placeholder'ы, фейковые отзывы).
- **RSS/Дзен-совместимость:** чистый HTML без JS, без custom-тегов, без оглавлений.
- **E-E-A-T:** schema с авторами, sameAs-ссылками, факт-чекингом.
- **Quad Canvas:** одна MCP-генерация → холст 2048×1152 (2×2) → авто-нарезка.

## Адаптация под Hermes

| Компонент EXCALIBUR | Аналог в Hermes |
|---|---|
| Cursor Cloud Agent | Hermes + delegate_task |
| Cloud Tasks | delegate_task (субагенты) |
| Cloud Secrets | Vault |
| Automation schedule | cronjob |
| MCP gpt-image-2 | ComfyUI (skill comfyui) |
| FTP publish | XML-RPC / WP REST API (wordpress-manager) |
| Cursor handoff | session_search / файлы в /opt/data |

## 19 Python-скриптов

Все скрипты — чистый Python, переносимы без изменений:
- `excalibur_blog_today.py` — дата + topic_id
- `excalibur_blog_research_start.py` — инициализация research
- `excalibur_blog_html_linter.py` — проверка HTML
- `excalibur_blog_slop_detector.py` — детектор воды/штампов
- `excalibur_blog_cannibalization_guard.py` — защита от каннибализации
- `excalibur_blog_utility_gate.py` — проверка полезности
- `excalibur_blog_interlinker.py` — перелинковка
- `excalibur_blog_wp_publish.py` — публикация (FTP, нужно адаптировать под XML-RPC)
- и др.

## Результаты (mayai.ru)

5 статей создано, 4 опубликовано:
- B02: Автоматизация n8n + AI-агенты
- B03: Подключение MCP в Cursor
- B04: GEO-оптимизация сайта 2026
- B05: Автономный контент-завод и нейросети
