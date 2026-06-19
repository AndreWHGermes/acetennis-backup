# Reg.ru DNS API — pitfall для не-ресселлеров

## Проблема
`zone/add_alias` возвращает `NO_PARAM` с пустым `data` для не-ресселлерских аккаунтов. Проблема подтверждена на аккаунте `magilanss80@gmail.com` (июнь 2026).

## Что пробовали
1. `zone/clear_parking` — succeeded, but add_alias still fails
2. `zone/tune_parking` — succeeded (создаёт @ и www A-записи на парковочный IP 95.163.244.136)
3. `zone/clear_forwarding` + `zone/tune_forwarding` — succeeded, но не помогло с add_alias
4. Удаление записей через `zone/remove_record` (с `record_type=A`) — работает
5. Но добавить новую запись не удаётся ни через `add_alias`, ни через plain-формат

## Работает
- `zone/tune_parking` — создаёт A-записи для @ и www (на парковочный IP)
- `zone/remove_record` — удаляет записи (параметр `record_type`, не `rectype`)
- `zone/get_resource_records` — читает все записи (поле `rectype` в ответе)
- `zone/clear_parking`, `zone/clear_forwarding` — инициализируют зону

## Вывод
Для добавления A-записей на не-ресселлерском аккаунте Reg.ru — использовать веб-интерфейс (личный кабинет). API для записи заблокирован.

## Пример работающего remove_record
```bash
curl -s -X POST 'https://api.reg.ru/api/regru2/zone/remove_record' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=C5_2xKcU' \
  -d 'input_format=json' \
  -d 'input_data={"domain_name":"example.info","subdomain":"@","content":"95.163.244.136","record_type":"A"}'
```
