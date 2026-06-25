# Collector Pattern: Cron-Driven + SCP Sync

Когда дашборд работает на статическом хостинге (Caddy file_server) и **нельзя/не нужно** ставить Python HTTP API сервер на хосте.

## Сравнение подходов

| Характеристика | On-Demand API (server-dashboard) | Cron Collector (этот) |
|---|---|---|
| Ресурсы | Python процесс висит постоянно | Нет постоянного процесса |
| Актуальность | При каждом заходе на страницу | Каждые 5 минут (настраивается) |
| Сложность | systemd + порт + Caddy reverse_proxy | collector.py + cron + SCP |
| Зависимости | Python на хосте | SSH доступ на хост |
| Когда выбирать | Когда данных много, API нужен часто | Когда хостинг статический (Caddy file_server) |

## Архитектура

```
Браузер → Caddy (:8085) file_server
             ↑
         /var/www/dashboard/
             ↑ SCP (каждые 5 мин)
         Container: collector.py
             ↑ cron (Hermes cronjob, no_agent)
```

## Collector.py — структура

```python
# Разделы сбора:
def gather_server():    # free, df, uptime, /proc/loadavg, nproc — внутри контейнера
def gather_host():      # SSH на хост: docker ps, docker stats, free, df
def gather_hermes():    # ps aux — только значимые процессы (python3, node, chrome)
def gather_state():     # opportunities.json, failed_tasks.json, agent_performance, system_events.log
def sync_to_host():     # SCP index.html + data.json на хост
```

## Статусные индикаторы health-row

8 показателей с цветовой индикацией (зелёный/жёлтый/красный):

1. **CPU** — Load Average / cores * 100 (красный > 90%, жёлтый > 70%)
2. **Хост CPU** — то же самое, но с хоста
3. **RAM** — сколько занято (зелёный всегда, если не oom)
4. **Диск** — процент занятого места (красный > 90%, жёлтый > 75%)
5. **Docker** — running/total (жёлтый если 0 running)
6. **Opportunity** — количество идей в pipeline
7. **Задачи упало** — красный если > 0
8. **События** — количество system events за сегодня

## Бизнес-конвейер (Pipeline)

Три ключевые метрики в grid-3:
- **Всего идей** — opportunities.json length
- **Принято** — approved count
- **Avg Score** — средний Opportunity Score

Под ними — список последних opportunities (кликабельные карточки с модалками).

## Docker — группировка по проектам

```javascript
const byGroup = {};
containers.forEach(c => {
  const name = c.name;
  const group = name.startsWith('traefik') ? '🌐 Traefik' :
                name.startsWith('acetennis') ? '🎾 Теннис' :
                name.startsWith('stairs') ? '🪜 Лестницы' :
                name === 'hermes' ? '🧠 Hermes' : '📦 Прочее';
  if (!byGroup[group]) byGroup[group] = [];
  byGroup[group].push(c);
});
```

## SCP синхронизация

```python
def sync_to_host():
    host = 'root@172.17.0.1'
    key = '/opt/data/home/.ssh/id_ed25519'
    dst = '/var/www/dashboard/'
    scp_opts = '-o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -i %s -q' % key
    for fname in ['index.html', 'data.json']:
        subprocess.run('scp %s %s %s:%s%s' % (scp_opts, src, host, dst, fname),
                      shell=True, timeout=20)
    # Fix permissions — SCP from root sends 600, Caddy needs 644
    subprocess.run('ssh %s %s "chmod 644 %s*"' % (scp_opts, host, dst),
                  shell=True, timeout=10)

if __name__ == '__main__':
    main()
    sync_to_host()
```

## Права доступа к файлам на хосте

Файлы на хосте после SCP имеют владельца root:root и права **600** (-rw-------), т.к. SCP идёт от root@host. 
Caddy (`file_server`) читает файлы от пользователя caddy — нужны права **644** (-rw-r--r--).

**Критично:** без chmod дашборд в браузере будет показывать пустую страницу или старую версию, потому что Caddy не может прочитать файлы.

Добавьте `chmod` сразу после SCP в `sync_to_host()`, как показано выше.

## Cron job (Hermes)

```bash
hermes cron create \
  --name "📊 Dashboard collector" \
  --schedule "every 5m" \
  --script /opt/data/dashboard/collector.py \
  --no-agent \
  --deliver local
```

Скрипт должен лежать в `~/.hermes/scripts/`. Можно сделать симлинк:

```bash
mkdir -p ~/.hermes/scripts
ln -sf /opt/data/dashboard/collector.py ~/.hermes/scripts/dashboard-collector.py
```

## Client-side автообновление

```javascript
// В браузере
setInterval(() => fetch('data.json?'+Date.now()).then(r=>r.json()).then(render), 300000);
```
