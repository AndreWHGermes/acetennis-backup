---
name: domain-seo-setup-guide
description: >-
  Полный гайд по настройке домена, DNS, SSL и SEO-требований для сайта.
  Когда нужен платный SSL, какие DNS-записи обязательны, как подготовить
  сайт к индексации. Два сценария: публичный SEO-сайт и внутренний Mini App.
related_skills: [domain-registration, regru-domain-management]
---

# Настройка сайта: домен, DNS, SSL, SEO — гайд

## Актуальное состояние (10.06.2026)

| Что | Статус |
|-----|--------|
| Сервер 91.132.57.16 | ✅ Работает |
| Caddy + HTTPS | ✅ Работает |
| Let's Encrypt (бесплатный SSL) | ✅ Caddy управляет |
| Reg.ru API | ✅ Работает |
| Reg.ru DNS-зона | ✅ Готово |
| Домен для сайта | ❌ Нужно зарегистрировать |
| Баланс Reg.ru | 0 руб |

---

## 1. DNS-записи

| Тип | Назначение | Нужна когда |
|-----|------------|-------------|
| **A** | IPv4 сервера | Всегда |
| **CNAME** | Поддомен → домен | Для www, поддоменов |
| **MX** | Почтовый сервер | Только для почты на домене |
| **TXT** | Текст (верификация) | Для Яндекс/Google вебмастер |
| **CAA** | Кто выпускает SSL | Опционально |

**Минимум:** A-запись (@ → IP) + www (CNAME или A).

---

## 2. SSL — выбор

### Бесплатно (Let's Encrypt + Caddy)
- Тип: DV. Срок: 90 дней. Цена: 0 руб.
- Включение: указать домен в Caddyfile
- Для: любого сайта, блога, CRM, Mini App

### Платно (AlphaSSL от 2114 руб/год)
- Когда нужно: Wildcard, OV/EV для платежей, SLA, срок >1 года
- **Для 90% сайтов Let's Encrypt достаточно**

---

## 3. SEO-требования

### DNS/хостинг
- TXT-запись для Яндекс.Вебмастер
- TXT-запись для Google Search Console
- HTTPS обязателен (фактор ранжирования)

### Сайт
- robots.txt, sitemap.xml
- Мета-теги (title, description)
- ЧПУ, скорость загрузки, Open Graph, Schema.org

---

## 4. Сценарий А: публичный SEO-сайт

### Чеклист

**Домен:** Зарегистрировать (.info = 559 руб или .com = 1792 руб)

**DNS:** A (@ → IP), www (CNAME), TXT (верификация ПС)

**SSL:** Caddy + Let's Encrypt (бесплатно)

**Сайт:** WordPress, robots.txt, sitemap, Яндекс/Google вебмастер, SEO-плагин

**Не нужно:** MX, платный SSL, выделенный IP, DNSSEC

---

## 5. Сценарий Б: Mini App / CRM (Telegram)

**Нужно:** HTTPS (обязательно для Telegram), поддомен app.domain.info, A-запись, Let's Encrypt

**Не нужно:** Индексация (Disallow в robots.txt), sitemap, верификация, SEO-мета, платный SSL, MX

**Telegram Mini App:** BotFather → Menu → Mini App URL → https://app.domain.info

---

## 6. Добавление домена в Caddy (на хосте)

При root-доступе к серверу новый домен добавляется в Caddyfile и перезагружается Caddy.

**Первоначальная настройка: переключение Caddy с порта 8080 на 80/443**

Caddy может быть настроен на работу только через порт 8080 (HTTP). Чтобы HTTPS работал для реальных доменов, нужно переключить на стандартные порты:

```bash
# SSH на хост
DISPLAY=none SSH_ASKPASS=/tmp/ssh_askpass.sh SSH_ASKPASS_REQUIRE=force setsid ssh ...
# Меняем порты
sed -i "s/http_port 8080/http_port 80/" /etc/caddy/Caddyfile
sed -i "s/https_port 8080/https_port 443/" /etc/caddy/Caddyfile
# Проверяем и перезагружаем
caddy validate --config /etc/caddy/Caddyfile
systemctl reload caddy
# Проверяем что порты заняты
ss -tlnp | grep -E ":(80|443) "
```

❗Перед переключением убедиться, что порты 80/443 свободны: `ss -tlnp | grep -E ":(80|443) "` должно быть пусто.

**SSH из контейнера (sshpass нет, используем SSH_ASKPASS):**
```bash
# Создаём скрипт для пароля
cat > /tmp/ssh_askpass.sh << 'EOF'
#!/bin/bash
echo '@ceTenn1s'
EOF
chmod +x /tmp/ssh_askpass.sh

# Заходим на хост
DISPLAY=none SSH_ASKPASS=/tmp/ssh_askpass.sh SSH_ASKPASS_REQUIRE=force setsid ssh \
  -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@91.132.57.16 'hostname'
```

**Добавление домена в Caddyfile:**
```bash
DISPLAY=none SSH_ASKPASS=/tmp/ssh_askpass.sh SSH_ASKPASS_REQUIRE=force setsid ssh \
  root@91.132.57.16 "echo 'spbstairs.info {
    root * /var/www/spbstairs
    file_server
}' >> /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile"
```

**Для прокси к контейнеру (например Mini App):**
```caddy
app.spbstairs.info {
    reverse_proxy 172.17.0.5:8080
}
```

**Важно:** Caddy сам выдаёт Let's Encrypt при наличии домена. `tls internal` — только для самоподписанных (nip.io). Для реального домена TLS не указывать или опустить.

## 7. Готовность

### Есть
- Caddy + Let's Encrypt
- Reg.ru API (домены + DNS)
- zone/add_alias (A-записи)
- zone/get_resource_records
- Сервер + WordPress
- Root-доступ к хосту (SSH через SSH_ASKPASS)
- Caddy конфиг /etc/caddy/Caddyfile
- Навык regru-domain-management

### Нужно для запуска
- Зарегистрировать домен (пополнить Reg.ru)
- Добавить домен в Caddyfile на хосте (через SSH_ASKPASS)
- Подключить Яндекс/Google вебмастер

### Быстрый процесс запуска нового домена
1. Reg.ru API: регистрация домена + A-запись (@ и www)
2. SSH на хост: добавить блок в Caddyfile
3. Caddy reload → SSL автоматически
4. Залить файлы сайта в /var/www/<domain>/

---

## 8. Почта на домене (Яндекс 360)

Бесплатный способ получить почтовые ящики на своём домене — **Яндекс 360 для бизнеса** (до 20 ящиков бесплатно).

### Чеклист

1. **Зарегистрировать Яндекс.ID** (нужен номер телефона)
2. **Зайти в admin.yandex.ru** → «Подключить домен»
3. **Ввести домен** (например, spbstairs.info)
4. **Подтвердить владение** — Яндекс даёт TXT-запись, её нужно добавить в DNS-зону на Reg.ru
5. **Добавить MX-запись** — Яндекс даёт адрес MX-сервера для почты
6. **Создать ящик** — например, `hermes@spbstairs.info`

### Команды Reg.ru API для DNS

```bash
# TXT-запись для подтверждения домена
curl -s -X POST 'https://api.reg.ru/api/regru2/zone/add_txt' \
  -d 'binary_format=plain' \
  -d 'username=<regru_login>' \
  -d 'password=<regru_password>' \
  -d 'domain_name=spbstairs.info' \
  -d 'input_data={"subdomain":"@","text":"<yandex_verification_string>"}'

# MX-запись для почты
curl -s -X POST 'https://api.reg.ru/api/regru2/zone/add_mx' \
  -d 'binary_format=plain' \
  -d 'username=<regru_login>' \
  -d 'password=<regru_password>' \
  -d 'domain_name=spbstairs.info' \
  -d 'input_data={"mx":[{"priority":10,"server":"mx.yandex.net."}]}'
```

### Проблемы и решения

- **Яндекс просит телефон при регистрации** — нужен российский номер (или номер через VPN)
- **VK OAuth вместо телефона** — если есть VK аккаунт, можно войти через него
- **Google блокирует этот браузер** — если нужно подтверждение через Google, придётся делать это вручную с телефона
- **DNS-изменения** применяются не сразу (до 24 часов, обычно 5-15 минут)
- **Яндекс проверяет MX+регулярно** — если MX-запись исчезнет, почта перестанет работать

### Рабочий процесс (когда всё готово)

1. Пользователь даёт номер телефона (или VK) для создания Яндекс.ID
2. Я регистрирую Яндекс.ID → захожу в admin.yandex.ru
3. Добавляю домен → получаю TXT-верификацию
4. Добавляю TXT через Reg.ru API
5. Яндекс подтверждает домен
6. Создаю почтовый ящик (например `hermes@spbstairs.info`)
7. Добавляю MX-запись через Reg.ru API
8. Всё готово — почта работает

---

## Связанные файлы

- `references/server-inventory.md` — полная инвентаризация сервера 91.132.57.16
- `references/domain-name-research.md` — исследование доменных имён для проекта лестниц
