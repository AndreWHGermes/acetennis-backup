# План выхода на стартовую готовность системы

> **Дата:** 23 июня 2026
> **Цель:** Полная работоспособность всех сервисов сервера acetennis.ru (91.132.57.16)
> **Статус:** План (ожидает утверждения)

---

## Результаты инвентаризации

### ✅ Что уже работает
| Компонент | Статус |
|-----------|--------|
| Docker Swarm (1 нода, Leader) | ✅ |
| PostgreSQL (теннис) — БД `business_machine`, 7 таблиц | ✅ |
| MySQL (лестницы) — БД `stairs_crm`, 4 таблицы | ✅ |
| Redis (теннис) | ✅ PONG |
| acetennis-backend (Python, Swarm) | ✅ Up 3ч |
| acetennis-hasura (Hasura GraphQL, Swarm) | ✅ Up 3ч |
| acetennis-postgres (PG 16, Swarm) | ✅ Up 3ч |
| acetennis-app (Next.js, Swarm) | ✅ Up 3ч |
| acetennis-frontend (nginx, Swarm) | ✅ Up 3ч |
| acetennis-redis (Swarm) | ✅ Up 3ч |
| stairs-frontend (nginx CRM, порт 8760) | ✅ Up 3ч |
| stairs-php (Apache+PHP, порт 8081) | ✅ Up 3ч |
| stairs-mysql (MySQL, порт 3307) | ✅ Up 3ч |
| Hermes Agent (Docker) | ✅ Up |
| Caddy (reverse proxy host) | ✅ порты 80/443 |
| DNS: acetennis.ru, cms.*, app.* → 91.132.57.16 | ✅ |
| DNS: app.spbstairs.info → 91.132.57.16 | ✅ |
| Traefik (Swarm, после починки acme.json) | ⚠️ Running, но с ошибками |

### ❌ Критические проблемы
| # | Проблема | Влияние | Тип |
|---|----------|---------|-----|
| P1 | Caddy не маршрутизирует теннисные домены (cms.acetennis.ru, app.acetennis.ru) | Сайты тенниса недоступны извне | **БЛОКЕР** |
| P2 | acetennis-frontend — nginx с пустой директорией html | Фронтенд тенниса не отдаётся | **БЛОКЕР** |
| P3 | Traefik: Docker API version mismatch (v1.24, нужно ≥1.40) | Не видит Swarm-сервисы, SSL не работает | **БЛОКЕР** |
| P4 | 172.17.0.4 не существует, но Caddy проксирует на него (spbstairs.info, crm.spbstairs.info) | Мёртвые ссылки, 000/504 | **БЛОКЕР** |
| P5 | CRM v4 (новый, FastAPI+React) — контейнеры не запущены | Новая CRM недоступна | **БЛОКЕР** |
| P6 | Port conflict: Caddy (хост) vs Traefik (Swarm ingress) на 80/443 | Нестабильность, конфликт iptables | **БЛОКЕР** |
| P7 | spbstairs.info → 95.163.244.136 (другой сервер) | Основной домен лестниц не на этом сервере | **БЛОКЕР** |

### ⚠️ Второстепенные проблемы
| # | Проблема | Влияние |
|---|----------|---------|
| P8 | Caddy возвращает 404 на app.spbstairs.info и crm.spbstairs.info, хотя бэкенды отвечают | Кеширование/несовпадение портов |
| P9 | Traefik v2.4 — старая версия, использует deprecated API | Риск при обновлении Docker |
| P10 | Нет мониторинга/alerta о падении сервисов | Реактивный, а не проактивный режим |

---

## Архитектурное решение: Caddy вместо Traefik

Анализ показал, что на сервере работают **два reverse proxy**:
- **Caddy** (на хосте, порты 80/443) — стабилен, прост в конфигурации, уже обслуживает spbstairs.info
- **Traefik** (в Swarm, те же порты через ingress) — версия 2.4, проблемы с Docker API, конфликтует с Caddy

**Решение:** Оставляем **Caddy** как единый reverse proxy, Traefik отключаем.
- Caddy проще настраивать (один Caddyfile)
- Caddy стабильно работает (PID 770, Uptime с 12:00)
- Caddy умеет автоматический LetsEncrypt SSL
- Traefik v2.4 устарел и несовместим с текущим Docker Engine

---

## Пошаговый план (7 этапов)

### 🔴 Этап 1: Базовая инфраструктура и Traefik → Caddy migration
**Цель:** Устранить конфликт прокси, подготовить Caddy для всех доменов

| Шаг | Действие | Команда/Детали |
|-----|----------|----------------|
| 1.1 | Сделать бэкап всех конфигов и compose-файлов | `tar czf /root/backup-pre-migration-$(date +%Y%m%d).tar.gz /root/acetennis-* /root/stairs-docker /root/.hermes/stairs-crm /etc/caddy/` |
| 1.2 | Остановить Traefik Swarm сервис | `docker service rm traefik_traefik` |
| 1.3 | Удалить Traefik compose из стеков (метки в Swarm-сервисах останутся — они не вредят) | `docker stack rm traefik` |
| 1.4 | Настроить Caddy для теннисных доменов | Добавить в Caddyfile блоки для `cms.acetennis.ru` и `app.acetennis.ru` |
| 1.5 | Рестарт Caddy | `systemctl restart caddy` |
| 1.6 | Проверить, что порты 80/443 теперь только у Caddy | `ss -tlnp \| grep -E ':80 |:443 '` |

### 🟠 Этап 2: Теннис — сборка и деплой фронтенда
**Цель:** Наполнить nginx frontend собранным кодом

| Шаг | Действие | Команда/Детали |
|-----|----------|----------------|
| 2.1 | Проверить исходники фронтенда в acetennis-app (Next.js) или отдельно | См. `/root/acetennis-frontend/` и `/root/acetennis-app/` |
| 2.2 | Собрать фронтенд (Next.js build) | `cd /root/acetennis-frontend && docker build -t acetennis-frontend:latest .` |
| 2.3 | Обновить Swarm-сервис frontend | `docker service update --image acetennis-frontend:latest acetennis-frontend_acetennis-frontend` |
| 2.4 | Проверить, что nginx теперь отдаёт контент | `curl -s http://10.0.2.10/ \| head -5` |

### 🟡 Этап 3: Теннис — настройка Caddy-маршрутизации
**Цель:** Сделать cms.acetennis.ru и app.acetennis.ru доступными извне

| Шаг | Действие | Команда/Детали |
|-----|----------|----------------|
| 3.1 | Определить IP Swarm-сервисов в overlay сети | `docker inspect $(docker ps --filter name=acetennis-frontend --format '{{.ID}}')` → 10.0.2.10 |
| 3.2 | Добавить Caddy-правило для `app.acetennis.ru` | proxy → `10.0.2.4:80` (acetennis-app) |
| 3.3 | Добавить Caddy-правило для `cms.acetennis.ru` | proxy → `10.0.2.10:80` (frontend) + `/v1/graphql` → `10.0.2.6:8080` (hasura) |
| 3.4 | Рестарт Caddy | `systemctl restart caddy` |
| 3.5 | Проверить доступность извне | `curl -s -o /dev/null -w '%{http_code}' http://app.acetennis.ru/` |

### 🟢 Этап 4: Hasura — настройка Caddy-маршрутизации (если нужен прямой доступ)
**Цель:** Hasura GraphQL endpoint должен быть доступен для бэкенда и внешних запросов

| Шаг | Действие | Команда/Детали |
|-----|----------|----------------|
| 4.1 | Hasura уже доступен внутри Swarm по `http://acetennis-hasura:8080/v1/graphql` | ✅ |
| 4.2 | Если нужен внешний доступ — добавить в Caddy: `cms.acetennis.ru/v1/graphql` → `10.0.2.6:8080` | ⚡️ On demand |
| 4.3 | Проверить Hasura health | `curl -X POST -H "Content-Type: application/json" -d '{"query":"{ __schema { queryType { name } } }"}' http://10.0.2.6:8080/v1/graphql` |

### 🔵 Этап 5: CRM v4 (новий) — запуск
**Цель:** Запустить новый CRM на FastAPI + React

| Шаг | Действие | Команда/Детали |
|-----|----------|----------------|
| 5.1 | Проанализировать код бэкенда (FastAPI, SQLite/PostgreSQL) | `/root/.hermes/stairs-crm/backend/` |
| 5.2 | Проанализировать код фронтенда (Vite+React, уже есть `dist/`) | `/root/.hermes/stairs-crm/frontend/` |
| 5.3 | Решить: использовать существующую MySQL с лестницами или поднять PostgreSQL из compose | В compose уже есть postgres |
| 5.4 | Запустить CRM v4: `cd /root/.hermes/stairs-crm && docker-compose up -d` | Поднимется postgres + backend + frontend |
| 5.5 | Проверить, что контейнеры запущены | `docker ps \| grep stairs-crm` |
| 5.6 | Настроить Caddy: `app.spbstairs.info` → `localhost:3000` (frontend) | Обновить Caddyfile |
| 5.7 | Проверить доступность: `curl -s -o /dev/null -w '%{http_code}' http://app.spbstairs.info/` | |

### 🟣 Этап 6: Исправление мёртвых маршрутов в Caddy
**Цель:** Убрать ссылки на 172.17.0.4, исправить маршрутизацию для spbstairs.info

| Шаг | Действие | Команда/Детали |
|-----|----------|----------------|
| 6.1 | Определить, что должно быть на `spbstairs.info` (основной сайт) | Выяснить у Андрея |
| 6.2 | Настроить правильную маршрутизацию для `spbstairs.info` | Если сайт нужен → развернуть его |
| 6.3 | Исправить Caddy: `crm.spbstairs.info` → `localhost:3000` (новый CRM) или `localhost:8760` (старый) | Выяснить у Андрея |
| 6.4 | Исправить Caddy: удалить или перенаправить robodog | Выяснить актуальность |
| 6.5 | Рестарт Caddy | `systemctl restart caddy` |

### ⚪ Этап 7: Финализация и мониторинг
**Цель:** Система полностью работоспособна, настроен базовый мониторинг

| Шаг | Действие | Команда/Детали |
|-----|----------|----------------|
| 7.1 | Проверить все домены end-to-end | `for d in acetennis.ru cms.acetennis.ru app.acetennis.ru app.spbstairs.info crm.spbstairs.info crm-old.spbstairs.info; do curl -s -o /dev/null -w "$d: %{http_code}\n" http://$d/; done` |
| 7.2 | Настроить ежедневый бэкап баз данных | `pg_dump` для PostgreSQL, `mysqldump` для MySQL |
| 7.3 | Настроить cron-мониторинг ключевых сервисов (Hermes cron) | Каждые 5 мин проверять, что все контейнеры Up |
| 7.4 | Обновить ВСЕ email-адреса в Caddy (сейчас your-email@example.com) | `sed -i 's/your-email@example.com/your-real-email@domain.com/' /etc/caddy/Caddyfile` |
| 7.5 | Очистить неиспользуемые Docker-образы | `docker system prune -f` |

---

## Неопределённости (требуют решения от Андрея)

| Вопрос | Варианты |
|--------|----------|
| **Где должен быть spbstairs.info?** | (а) На этом сервере (91.132.57.16) — перенастроить DNS; (б) На том сервере (95.163.244.136) — тогда удалить из Caddy |
| **Что должно быть на crm.spbstairs.info?** | (а) Старая PHP CRM; (б) Новый CRM v4; (в) Оба, но по разным путям |
| **Нужен ли robodog.91.132.57.16.nip.io?** | (а) Да, починить; (б) Удалить |
| **Нужен ли внешний доступ к Hasura (GraphQL playground)?** | (а) Только внутренний (через бэкенд); (б) Внешний через cms.acetennis.ru/v1/graphql |
| **Нужен ли Traefik для чего-то, кроме тенниса?** | (а) Нет, заменяем Caddy; (б) Оставить для конкретной задачи |

---

## Риски и оффрампы

| Риск | Вероятность | Последствие | Mitigation |
|------|-------------|-------------|------------|
| Caddy не может проксировать в Swarm overlay сеть | Низкая | Теннис недоступен | Использовать `docker inspect` для точного IP |
| При сборке frontend не хватает зависимостей | Средняя | Фронтенд не соберётся | Собирать в Docker-образе с полным Node.js |
| CRM v4 использует SQLite, а нужно PostgreSQL | Средняя | Данные не синхронизируются | Мигрировать SQLite → PostgreSQL через alembic |
| После остановки Traefik Swarm перестанет балансировать | Низкая | Swarm остаётся, ingress уходит | Caddy будет точкой входа |

---

## Оценка времени

| Этап | Время | Зависимости |
|------|-------|-------------|
| 1. Базовая инфраструктура | 15 мин | Нет |
| 2. Сборка фронтенда тенниса | 30-60 мин | Этап 1 |
| 3. Caddy-маршрутизация тенниса | 15 мин | Этап 2 |
| 4. Hasura | 10 мин | Этап 3 |
| 5. CRM v4 | 30 мин | Нет |
| 6. Мёртвые маршруты | 15 мин | После решений по вопросам |
| 7. Финализация | 20 мин | Все предыдущие |

**Итого:** ~2-3 часа чистой работы.
