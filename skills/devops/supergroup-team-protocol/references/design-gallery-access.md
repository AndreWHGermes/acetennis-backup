# Доступность дизайн-галерей для Scout (24 June 2026)

## Текущее состояние галерей

| Галерея | URL | Доступность для браузера | Примечание |
|---------|-----|------------------------|------------|
| **SiteInspire** | siteinspire.com | ⚠️ Блокирует скрапинг | Vercel Security Checkpoint. Фильтрация через JS. Вручную можно, автоматически — нет. |
| **Godly** | godly.com | ⚠️ Блокирует | Переехал на recent.design (платная подписка) |
| **Recent.design** | recent.design | ⚠️ Блокирует | Требует подписки |
| **Land-book** | land-book.com | ❌ Cloudflare | Полная блокировка ботам |
| **Lapa Ninja** | lapa.ninja | ⚠️ | Частично доступен |
| **One Page Love** | onepagelove.com | ✅ Надёжный | Есть теги: construction, industrial, manufacturing, corporate, commercial, cleaning, packaging |
| **One Page Love (gallery)** | onepagelove.com/gallery | ✅ | Лучший вариант для автоматического сбора |
| **HTTP Archive** | httparchive.org | ✅ | Аналитика, не галерея |

## Лучшая стратегия Scout

1. **One Page Love** — самый надёжный источник. Использовать теги под нишу:
   - Промышленность: `construction`, `industrial`, `manufacturing`
   - Услуги: `service`, `corporate`, `business`
   - B2B: `commercial`

2. **Прямой поиск конкурентов** через Google/web_search — надёжнее галерей:
   - Искать «best B2B website design 2026»
   - Искать «best [ниша] website»
   - Искать реальные сайты конкурентов

3. **Изучение эталонов из Golden Library**:
   - `/opt/data/golden-library/sites/stripe-reference.md`
   - `/opt/data/golden-library/sites/linear-reference.md`
   - `/opt/data/golden-library/sites/vercel-reference.md`
   - Эти файлы доступны всегда и не требуют браузера.

4. **Обход блокировок**: если галерея не открывается в браузере, не трать время на обход — переходи к прямому поиску.

## Что НЕ работает
- SiteInspire — Vercel Security не пропускает автоматические запросы
- Godly/Recent.design — paywall
- Land-book — Cloudflare
- Awwwards, Dribbble, Behance — запрещены дизайн-стандартами (эти галереи награждают «красивый» дизайн, который плохо конвертирует)
