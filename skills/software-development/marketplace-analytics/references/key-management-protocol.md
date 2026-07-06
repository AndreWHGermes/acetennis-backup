# Key Management Protocol for Marketplace APIs

## Где искать ключи

Приоритет поиска:
1. **Vault** — `/opt/data/vault/keys.json`
2. **Docker хост** — SSH `root@172.17.0.1` → `/opt/bormostats/.env`
3. **История чата** — только если vault пуст и хост недоступен

## Маппинг магазинов

| account_id | Название | Платформа | Ozon Client ID | WB Token |
|------------|----------|-----------|----------------|----------|
| ozon_aimo | Аймо (Ozon) | Ozon | `2404214` | — |
| ozon_ip | ИП (Ozon) | Ozon | `4413392` | — |
| wb_aimo | Аймо (WB) | WB | — | `eyJh...7HIg` |
| wb_ip | ИП (WB) | WB | — | `eyJh...SNrQ` |

## Структура env-переменных на Docker хосте

```ini
# Ozon Account 1: ООО Аймо
OZON_ACCOUNT_1_ID=ozon_aimo
OZON_ACCOUNT_1_TITLE=Аймо (Ozon)
OZON_ACCOUNT_1_CLIENT_ID=2404214
OZON_ACCOUNT_1_API_KEY=<key>
OZON_ACCOUNT_1_PERF_CLIENT_ID=94624668
OZON_ACCOUNT_1_PERF_API_KEY=<key>

# Ozon Account 2: ИП
OZON_ACCOUNT_2_ID=ozon_ip
OZON_ACCOUNT_2_TITLE=ИП HomeAssist (Ozon)
OZON_ACCOUNT_2_CLIENT_ID=4413392
OZON_ACCOUNT_2_API_KEY=<key>
OZON_ACCOUNT_2_PERF_CLIENT_ID=96511273
OZON_ACCOUNT_2_PERF_API_KEY=<key>

# WB Account 1: ООО Аймо
WB_ACCOUNT_1_ID=wb_aimo
WB_ACCOUNT_1_TITLE=Аймо (WB)
WB_ACCOUNT_1_TOKEN=<jwt>

# WB Account 2: ИП
WB_ACCOUNT_2_ID=wb_ip
WB_ACCOUNT_2_TITLE=ИП (WB)
WB_ACCOUNT_2_TOKEN=<jwt>
```

## Vault entry format

```json
{
  "ozon_aimo_client_id": {
    "value": "2404214",
    "owner": "andrey",
    "meta": {
      "description": "Ozon Client ID — ООО Аймо (основной магазин)",
      "type": "api_key",
      "marketplace": "ozon",
      "company": "ООО Аймо",
      "created_by": "Андрей"
    },
    "status": "active"
  }
}
```

## Полные значения (не хранить в агентах)

Полные значения ключей НЕ ДОЛЖНЫ попадать в:
- Контекст агента (сообщения чата)
- Этот reference-файл
- Любые другие файлы, доступные через read_file

Единственное место хранения — vault (`keys.json`) и `.env` на Docker хосте (root-only).
