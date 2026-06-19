---
name: regru-domain-management
description: Полное управление доменами, DNS-зонами, услугами и аккаунтом через Reg.ru API. Использовать для регистрации домена, проверки цен, настройки DNS (A, CNAME, MX, TXT), управления NS-серверами, продления услуг, проверки баланса.
aliases: [regru-domain-registration]
---

# Reg.ru API — полное управление

## Доступ к API

- **URL (POST):** `https://api.reg.ru/api/regru2/<категория>/<функция>`
- **Метод:** ТОЛЬКО POST (GET deprecated)
- **Аутентификация:** параметры `username` + `password` в form-data
- **Аккаунт:** `magilanss80@gmail.com` / пароль `C5_2xKcU`
- **IP в белом списке:** `91.132.57.16`

### Форматы запроса

**PLAIN (простой):**
```
curl -X POST 'https://api.reg.ru/api/regru2/nop' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU'
```

**JSON (с input_data):**
```
curl -X POST 'https://api.reg.ru/api/regru2/domain/create' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU' \
  -d 'input_format=json' \
  -d 'input_data={...}'
```

### Параметры
- `output_content_type=plain` — упрощённый ответ
- `show_input_params=1` — показать переданные параметры в ответе (отладка)
- `lang=ru` — ошибки на русском
- `io_encoding=utf8` — кодировка (по умолчанию)

---

## 1. Функции общего назначения

### 1.1. nop — проверка доступности API (ничегонеделание)
```
curl -s -X POST 'https://api.reg.ru/api/regru2/nop' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU'
```
**Ответ:** `{"result":"success","answer":{"login":"...","user_id":N}}`

### 1.2. get_user_id — получение ID пользователя
### 1.3. get_service_id — получение ID домена или услуги

---

## 2. Функции для работы с учётной записью

### 2.1. user/nop — проверка доступности
### 2.2. user/get_balance — просмотр баланса
```
curl -s -X POST 'https://api.reg.ru/api/regru2/user/get_balance' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU'
```
### 2.3. user/get_statistics — получение статистики
### 2.4. user/get_persons — получение персон со статусом идентифицированности

---

## 3. Функции для работы со счетами (bill)

### 3.1. bill/nop — проверка доступности
### 3.2. bill/get_not_payed — список неоплаченных счетов
### 3.3. bill/get_for_period — список счетов за период
### 3.4. bill/change_pay_type — изменение способа оплаты
### 3.5. bill/delete — удаление счета

---

## 4. Функции для работы с услугами (service)

### 4.1. service/nop — проверка доступности
### 4.2. service/get_prices — получение цен на активацию/продление
### 4.3. service/get_info — получение информации об услугах
### 4.4. service/get_list — список активных услуг
### 4.5. service/get_details — общая информация по услуге
### 4.6. service/get_bills — счета, связанные с услугами
### 4.7. service/renew — продление домена или услуги
```
input_data={"service_id":12345,"period":1,"pay_type":"prepay"}
```
### 4.8. service/set_autorenew_flag — управление автопродлением
### 4.9. service/create — заказ новой услуги
### 4.10. service/check_create — валидация параметров заказа
### 4.11. service/delete — удаление услуги
### 4.12. service/suspend — приостановить услугу
### 4.13. service/resume — возобновить услугу
### 4.14. service/update — настройка услуги
### 4.15. service/upgrade — повышение тарифа
### 4.16. service/check_readonly
### 4.17. service/get_depreciated_period
### 4.18. service/partcontrol_grant — передать в частичное управление
### 4.19. service/partcontrol_revoke — отозвать частичное управление
### 4.20. service/resend_mail — повторить email
### 4.21. service/refill — пополнить счёт услуги
### 4.22. service/get_balance — баланс внешней услуги
### 4.23. service/get_servtype_details — цена и данные услуги
### 4.24. service/get_folders — папки сервиса
### 4.25. service/get_dedicated_server_list — выделенные серверы
### 4.26. service/seowizard_manage_link
### 4.27. service/get_websitebuilder_link

---

## 5. Функции для работы с доменами (domain) — ОСНОВНЫЕ

### 5.1. domain/nop — тестовая функция
```
input_data={"domain_name":"example.info"}
```

### 5.2. domain/get_prices — цены на все доменные зоны ✅
```
# Все цены (ответ ~150KB)
curl -s -X POST 'https://api.reg.ru/api/regru2/domain/get_prices' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU' \
  -d 'output_content_type=plain'

# Цены на конкретные зоны
input_data={"domains":[{"dname":"example.info"},{"dname":"example.com"}]}
```

### 5.3. domain/create — РЕГИСТРАЦИЯ ДОМЕНА ✅

Контакты ОБЯЗАТЕЛЬНЫ — требуется 4 копии (a/admin, b/billing, o/org, t/tech). Все поля на латинице. Company >= 5 символов (для физлиц "Private"). City/State без дефисов и спецсимволов.

```bash
curl -s -X POST 'https://api.reg.ru/api/regru2/domain/create' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU' \
  -d 'output_content_type=plain' \
  -d 'input_format=json' \
  -d 'input_data={
    "domain_name":"example.info",
    "period":1,
    "nss":{"ns0":"ns1.reg.ru","ns1":"ns2.reg.ru"},
    "pay_type":"prepay",
    "ok_if_no_money":1,
    "contacts":{
      "a_first_name":"Andrey",
      "a_last_name":"Vishnyakov",
      "a_email":"magilanss80@gmail.com",
      "a_phone":"+7.9214089990",
      "a_country_code":"RU",
      "a_city":"Saint Petersburg",
      "a_state":"Saint Petersburg",
      "a_addr":"Fontanka river emb 1",
      "a_postcode":"190000",
      "a_company":"Private",
      "b_first_name":"Andrey",
      "b_last_name":"Vishnyakov",
      "b_email":"magilanss80@gmail.com",
      "b_phone":"+7.9214089990",
      "b_country_code":"RU",
      "b_city":"Saint Petersburg",
      "b_state":"Saint Petersburg",
      "b_addr":"Fontanka river emb 1",
      "b_postcode":"190000",
      "b_company":"Private",
      "t_first_name":"Andrey",
      "t_last_name":"Vishnyakov",
      "t_email":"magilanss80@gmail.com",
      "t_phone":"+7.9214089990",
      "t_country_code":"RU",
      "t_city":"Saint Petersburg",
      "t_state":"Saint Petersburg",
      "t_addr":"Fontanka river emb 1",
      "t_postcode":"190000",
      "t_company":"Private",
      "o_first_name":"Andrey",
      "o_last_name":"Vishnyakov",
      "o_email":"magilanss80@gmail.com",
      "o_phone":"+7.9214089990",
      "o_country_code":"RU",
      "o_city":"Saint Petersburg",
      "o_state":"Saint Petersburg",
      "o_addr":"Fontanka river emb 1",
      "o_postcode":"190000",
      "o_company":"Private"
    }
  }'
```
⚠️ Если баланс 0, регистрация не пройдёт — даже с ok_if_no_money=1. Нужно сначала пополнить баланс через веб-интерфейс.

### 5.4. domain/get_nss — получение DNS-серверов для домена
```
input_data={"domain_name":"example.info"}
```

### 5.5. domain/update_nss — изменение DNS-серверов домена
```
input_data={"domain_name":"example.info","nss":[{"ns":"ns1.reg.ru"},{"ns":"ns2.reg.ru"}]}
```

### 5.6. domain/delegate — делегирование домена
### 5.7. domain/undelegate — снятие делегирования
### 5.8. domain/update_contacts — изменение контактных данных
```
input_data={"domain_name":"example.info","contacts":{...}}
```

### 5.9. domain/update_private_person_flag — скрытие контактов в whois
### 5.10. domain/get_tld_info — информация о доменной зоне
### 5.11. domain/download_certificate — скачать сертификат
### 5.12. domain/register_ns — внесение домена в NSI-registry
### 5.13. domain/delete_ns — удаление из NSI-registry
### 5.14. domain/transfer_to_another_account — передача домена
### 5.15. domain/order_trustee — заказ услуги "администратор"
### 5.16. domain/send_email_verification_letter

### ⛔ НЕДОСТУПНЫ (только для реселлеров):
- `domain/check` — проверка занятости (RESELLER_AUTH_FAILED)
- `domain/get_suggest` — подбор имени (RESELLER_AUTH_FAILED)
- `domain/get_deleted` — освобождённые домены
- `domain/get_rereg_data` — освобождающиеся домены
- `domain/set_rereg_bids` — ставки на освобождающиеся
- `domain/get_premium_prices`
- `domain/get_docs_upload_uri`
- **`zone/update_records`** — массовое добавление/удаление (RESELLER_AUTH_FAILED). For non-reseller accounts, must use individual `zone/add_alias`, `zone/remove_record`, etc.

---

## 6. Управление DNS-зоной (zone)

### 6.1. zone/nop — проверка доступности
### 6.2. zone/add_alias — A-запись (поддомен → IPv4)

```bash
curl -s -X POST 'https://api.reg.ru/api/regru2/zone/add_alias' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU' \
  -d 'input_format=json' \
  -d 'input_data={"domain_name":"example.info","subdomain":"www","ip_address":"91.132.57.16"}'
```

⚠️ **CRITICAL: `add_alias` — PERSISTENT BUG for non-reseller accounts.** After zone operations (clear_parking, tune_parking, tune_forwarding, remove_record), `add_alias` returns `NO_PARAM` (empty data) for any subdomain. This is a Reg.ru API defect — the zone enters a state where new A-records cannot be added via API.

**Confirmed behavior (tested 16.06.2026 on spbstairs.info):**
- `tune_parking` creates `@` and `www` A records, but IGNORES the `parking_ip` parameter — always points to `95.163.244.136`
- After `remove_record` deletes those records, `add_alias` fails with `NO_PARAM` for any subdomain
- `clear_parking` + `tune_parking` re-initialization does NOT fix it
- `tune_forwarding` + `clear_forwarding` does NOT fix it
- `get_resource_records` and `remove_record` continue to work — only adding new records is broken

**Verdict: for non-reseller accounts, DNS A-records MUST be added via the Reg.ru web panel.** The API can read and delete records, but cannot add them after any zone mutation. The user adds records at reg.ru → DNS-зона → Добавить запись, then the agent can verify with `get_resource_records`. This is a 2-minute manual step.

### 6.3. zone/add_aaaa — AAAA-запись (поддомен → IPv6)
### 6.4. zone/add_cname — CNAME (поддомен → другой домен)
### 6.5. zone/add_mx — MX-запись (почтовый сервер)
### 6.6. zone/add_txt — TXT-запись
### 6.7. zone/add_ns — NS-запись
### 6.8. zone/add_srv — SRV-запись
### 6.9. zone/add_caa — CAA (правила выпуска SSL)
### 6.10. zone/add_https — HTTPS-запись
### 6.11. zone/get_resource_records — просмотр всех записей зоны ✅
```
input_data={"domain_name":"example.info"}
```
### 6.12. zone/update_records — массовое добавление/удаление записей
### 6.13. zone/remove_record — удаление одной записи

```bash
# Use record_type (NOT rectype) parameter!
curl -s -X POST 'https://api.reg.ru/api/regru2/zone/remove_record' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU' \
  -d 'input_format=json' \
  -d 'input_data={"domain_name":"example.info","subdomain":"@","content":"95.163.244.138","record_type":"A"}'
```

⚠️ **CRITICAL:** The parameter is `record_type` (NOT `rectype`). Using `rectype` returns `PARAMETER_MISSING` error. Root domain uses `subdomain=@`.
### 6.14. zone/clear — очистка всей зоны
### 6.15. zone/update_soa — TTL зоны
### 6.16. zone/tune_forwarding — web-форвардинг
### 6.17. zone/clear_forwarding — удалить форвардинг
### 6.18. zone/tune_parking — настройка парковки
### 6.19. zone/clear_parking — отключить парковку

---

## 7. Управление DNSSEC (dnssec)

### 7.1. dnssec/nop — проверка доступности
### 7.2. dnssec/get_status — статус DNSSEC домена
### 7.3. dnssec/enable — включение DNSSEC
### 7.4. dnssec/disable — отключение DNSSEC
### 7.5. dnssec/get_records — список DNSSEC записей
### 7.6. dnssec/add_keys — передача KSK ключей
### 7.7. dnssec/renew_ksk — обновление KSK
### 7.8. dnssec/renew_zsk — обновление ZSK

---

## 8. Работа с хостингом (hosting)

### 8.1. hosting/nop — проверка доступности

---

## 9. Работа с папками (folder)

### 9.1. folder/nop — тестирование
### 9.2. folder/create — создание папки
### 9.3. folder/remove — удаление папки
### 9.4. folder/rename — переименование
### 9.5. folder/get_services — список услуг в папке
### 9.6. folder/add_services — добавление услуг
### 9.7. folder/remove_services — удаление из папки
### 9.8. folder/replace_services — перезаписать услуги
### 9.9. folder/move_services — перенос между папками

---

## 10. Магазин доменов (shop)

### 10.1. shop/nop — проверка
### 10.2. shop/get_info — инфо о лоте
### 10.3. shop/get_lot_list — список лотов
### 10.4. shop/get_category_list — категории
### 10.5. shop/get_suggested_tags — ключевые слова
### 10.6. shop/delete_lot — удаление лота

---

## 11. SSL-сертификаты — что это и как работает

### Что такое SSL-сертификат?

SSL-сертификат — это цифровая подпись сайта, которая обеспечивает **зашифрованное соединение HTTPS** между сервером и браузером пользователя.

**Зачем нужен:**
- 🔒 **Шифрование данных** — пароли, формы, платежи передаются в зашифрованном виде
- ✅ **Доверие пользователей** — браузер показывает значок замка вместо «Не защищено»
- 📈 **SEO** — Google и Яндекс учитывают HTTPS в ранжировании
- 🚫 **Без него** — браузеры показывают предупреждение «Сайт небезопасен»

### Типы SSL-сертификатов (по уровню проверки)

| Тип | Проверка | Для кого | Время | Цена (от) |
|-----|----------|----------|-------|-----------|
| **DV** (Domain Validation) | Только домен | Физлица | Мгновенно | от **2 114 ₽**/год |
| **OV** (Organization Validation) | Домен + организация | Юрлица | до 72 ч | от **6 475 ₽**/год |
| **EV** (Extended Validation) | Расширенная проверка орг. | Юрлица | до 72 ч | от **15 595 ₽**/год |

### Что можно докупить к сертификату

- **Wildcard** — защита домена + ВСЕХ поддоменов (*.example.info). Дороже, но один сертификат на всё.
- **SAN** (Multi-Domain) — защита нескольких разных доменов одним сертификатом.

### Какие SSL-сертификаты продаёт Reg.ru

#### Для физических лиц (DV — Domain Validation)
Подходят для наших проектов — личных сайтов, лендингов, CRM:

| Название | Цена | Особенность |
|----------|------|-------------|
| **AlphaSSL** (Sectigo) | **2 114 ₽**/год | Самый дешёвый, моментальное подтверждение |
| **PositiveSSL** (Sectigo) | ~**1 500 ₽**/год | Бюджетный вариант |
| **DomainSSL** (GlobalSign) | **3 832 ₽**/год | Для физ. и юр. лиц, **бесплатно 6 мес** при заказе домена |

🔥 **Лучший вариант для нас:** **AlphaSSL** за 2 114 ₽ — быстро, дёшево, для любого сайта.

#### Для юридических лиц (OV — Organization Validation)
- **OrganizationSSL** (GlobalSign) — **6 475 ₽**/год
- **TrustSSL** — аналогично

#### Максимальный уровень (EV — Extended Validation)
- **ExtendedSSL** (GlobalSign) — **15 595 ₽**/год
- Показывает название организации в зелёной строке браузера

### Как заказать SSL-сертификат через Reg.ru

**Через личный кабинет (пока нет API для заказа SSL):**
1. Зайти на reg.ru → SSL-сертификаты
2. Выбрать AlphaSSL (DV, 2 114 ₽)
3. Указать домен (например, `andrey-stairs.info`)
4. Подтвердить право на домен (через email на домене или DNS-запись)
5. Скачать сертификат и установить на сервер

**Через API — как будет работать:**
Сам SSL-сертификат заказывается через `service/create` (как услуга).
После получения сертификата:
- `domain/download_certificate` — скачать сертификат домена
- `service/renew` — продлить сертификат
- `service/set_autorenew_flag` — включить автопродление

### Как установить SSL на наш сервер (Caddy)

У нас на сервере 91.132.57.16 стоит **Caddy** — он умеет **автоматически получать и обновлять Let's Encrypt SSL**. Это бесплатно!

**Варианты:**
1. **Бесплатно (Let's Encrypt / Caddy):** Caddy сам получает сертификат при настройке домена. Работает 90 дней, автообновление. **Идеально для нас.**
2. **Платный (AlphaSSL от Reg.ru):** Если нужен более высокий уровень доверия или продвинутые опции.

**Для Caddy достаточно просто указать домен в конфиге:**
```caddy
andrey-stairs.info {
    reverse_proxy 172.17.0.5:8080
}
```
Caddy сам получит Let's Encrypt сертификат и настроит HTTPS.

**Когда может понадобиться платный SSL от Reg.ru:**
- Если сайт обрабатывает платежи и нужен OV/EV уровень
- Если нужно гарантированное время работы (SLA)
- Если клиенты требуют определённого центра сертификации

---

## Цены на домены (актуально на 10.06.2026)

| Зона | Регистрация |
|------|------------|
| .info | **559 ₽**/год |
| .com | **1 792 ₽**/год |
| .ru | **169 ₽**/год |
| .рф | **169 ₽**/год |
| .su | **669 ₽**/год |
| .site | **199 ₽**/год |
| .online | **499 ₽**/год |
| .top | **876 ₽**/год |
| .xyz | **305 ₽**/год |
| .space | **199 ₽**/год |
| .website | **199 ₽**/год |
| .store | **249 ₽**/год |
| .tech | **299 ₽**/год |
| .today | **409 ₽**/год |
| .world | **499 ₽**/год |

**Важно:** .ru, .рф, .su с 01.09.2026 требуют верификацию через Госуслуги. Использовать .info или .com.

---

## Типовые сценарии

### А. Регистрация нового домена
1. Проверить цены `domain/get_prices`
2. Вызвать `domain/create` с контактами
3. Настроить DNS-зону: `zone/add_alias` (A-запись на IP сервера)

### Б. Создание поддомена
1. `zone/get_resource_records` — проверить существующие записи
2. `zone/add_alias` — добавить A-запись: `subdomain.domain.info → 91.132.57.16`
3. Или `zone/add_cname` — если нужно перенаправить на другой домен

### В. Настройка почты для домена
1. `zone/add_mx` — добавить MX-запись
2. `zone/add_txt` — SPF/DKIM записи

### Г. Продление домена
1. `service/get_list` — найти service_id домена
2. `service/renew` — продлить

### Д. Переезд на другие NS
1. `domain/update_nss` — сменить DNS-сервера
2. `domain/delegate` — делегировать

---

## Замечания и ограничения

- **Лимит:** 1200 запросов в час на аккаунт/IP
- **На балансе:** нужно пополнить перед регистрацией домена (сейчас 0 ₽)
- **Параллельные запросы:** только нефинансовые (nop, get_*, zone/*)
- **Для domain/create нужны контакты** — данные владельца домена
- **Ограничение payment:** при оплате `pay_type=prepay` и `ok_if_no_money=1` создаётся счёт без списания
- **zone/remove_record** requires `record_type` parameter (not `rectype`). For root domain, use `subdomain=@` and `record_type=A`
- **IDN (интернациональные домены):** поддерживаются не для всех зон (см. `idn` в get_prices)
