# Server Cleanup Script

Скрипт ежедневной уборки сервера. Запускается cron'ом в 04:00 UTC.

## Что чистит
1. /tmp — всё старше 1 дня
2. ~/.cache/pip/
3. ~/.cache/uv/
4. ~/.npm/
5. journalctl — оставить 3 дня
6. apt-get clean
7. /opt/data/image_cache, /opt/data/cache — старше 7 дней

## Файл
`/opt/data/.hermes/scripts/cleanup.sh` (или `~/.hermes/scripts/cleanup.sh`)

## Cron job
Создан через cronjob(action='create'):
- schedule: 0 4 * * * (каждый день в 04:00 UTC)
- script: cleanup.sh
- no_agent: false (LLM-driven, может отчитаться о результате)
