# Skills Optimizer

Скрипт `/opt/data/scripts/skills-optimizer.py` анализирует `use_count` из `.usage.json` и отключает неиспользуемые скиллы через `config.yaml`.

## Команды

```bash
# Отчёт: что активно, что новое, что мёртвое
/opt/hermes/.venv/bin/python3 /opt/data/scripts/skills-optimizer.py

# Применить: отключить мёртвые скиллы
/opt/hermes/.venv/bin/python3 /opt/data/scripts/skills-optimizer.py --apply

# Рейтинг использования 🔥🔥🔥→⚪
/opt/hermes/.venv/bin/python3 /opt/data/scripts/skills-optimizer.py --ratings
```

## Рейтинг использования

| Визуал | Use count | Значение |
|--------|-----------|----------|
| 🔥🔥🔥 | 50+ | Супер-активные |
| 🔥🔥 | 20-49 | Активные |
| 🔥 | 10-19 | Регулярные |
| ⭐ | 5-9 | Периодические |
| 🔸 | 1-4 | Редкие |
| ⚪ | 0 | Не использованы |

## Как работает

1. Читает `/opt/data/skills/.usage.json` — статистику по каждому скиллу
2. Сканирует каталог скиллов
3. Если скилл ни разу не использован (use_count=0) И старше 7 дней — предлагает отключить
4. Отключённые скиллы не в каталоге промпта, но доступны по имени через `skill_view()`

## Защищённые (никогда не отключаются)
`hermes-agent`, `memory-hygiene`, `supergroup-team-protocol`, `agent-routing`, `multi-agent-system`, `system-audit`, `fixic`, `agent-profile-management`, соцсети: `xurl`, `yuanbao`, `youtube-content`, `gif-search`, `dogfood`, `openhue`

## Cron
Каждый ПН в 5:00 (job: skills-optimizer).
