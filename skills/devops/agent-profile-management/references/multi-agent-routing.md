# Multi-Agent Routing Matrix

> Справочник: какой агент срабатывает на какой тип запроса.
> Приоритет: сначала проверяем точное совпадение, затем категорию, затем fallback на main Hermes.

## Routing Table (Primary → Fallback)

| Тип запроса пользователя | Primary Agent | Fallback | Mode | Инструмент | Описание |
|---|---|---|---|---|---|
| **«напиши код» / «сделай фичу» / «реализуй»** | chief-programmer | (none) | always-on | Cloud Code (codex) + terminal | GP пишет ТЗ, запускает Codex на DeepSeek, принимает код |
| **«исправь баг» / «почини»** | chief-programmer | critic | always-on → on-demand | Cloud Code → review | GP фиксит, critic проверяет |
| **«проверь код» / «сделай ревью»** | critic | chief-programmer | on-demand → always-on | code review | Критик находит проблемы, GP исправляет |
| **«найди библиотеку/инструмент»** | scout | (none) | on-demand | web_search + GitHub API | Ищет, оценивает применимость, докладывает |
| **«проанализируй данные/риски»** | rlm-analyst | (none) | on-demand | Python + RLM engine | Юнит-экономика, Risk Score, расчёты |
| **«посчитай юнит-экономику»** | rlm-analyst | (none) | on-demand | Python скрипты | CAC, LTV, маржинальность |
| **«напиши текст/статью»** | copywriter | (none) | on-demand | browser + humanizer | SEO, Wordstat, авторский голос |
| **«сделай дизайн/макет»** | designer | (none) | on-demand | impeccable + sketch | Цвета, шрифты, компоненты |
| **«оцени идею / сделай SWOT»** | critic (×3) | synthesizer | on-demand chain | 3 параллельных критика → синтез | Каждый по 10-балльной шкале |
| **«проверь ключи/безопасность»** | master-keys | (none) | cron (daily 3:00) | vault.py + SSH | Аудит Vault, dead key detection |
| **«сделай бэкап/отчёт»** | keeper | (none) | cron (daily 4:00) | backup + state JSON | GitHub push, метрики, летопись |
| **«собери новости/новинки»** | scout | (none) | cron (9:00, 18:00) | web search | Мониторинг инструментов |
| **«настрой сервер» / «установи»** | main Hermes | (none) | always-on | terminal + Docker | Администрирование, конфиги |
| **«что нового?» / «статус»** | main Hermes | keeper | always-on | session_search + state | Чтение логов и метрик |
| **общий вопрос / болтовня** | main Hermes | (none) | always-on | — | Прямой ответ |

## Priority Rules

1. **Exact match wins** — если запрос явно про кодинг → chief-programmer. Не надо гадать.
2. **Ambiguous → main Hermes** — я сам разбираюсь и вызываю нужного агента.
3. **Multi-domain → decompose** — «напиши код и проанализируй риски» → 2 параллельных delegate_task.
4. **Always-on agents have priority** — если chief-programmer свободен, он берёт задачу сразу. Если занят — ставится в очередь.
5. **Memory matters** — при MemAvailable < 1.5 ГБ не запускать on-demand агентов, только всегда-on.

## Agent Chaining Patterns

```
User → main Hermes (routing)
  ├── «код» → Chief Programmer → Cloud Code → вернуть результат
  ├── «код + ревью» → Chief Programmer → Cloud Code → Critic → исправления → GP
  ├── «идея» → Critic ×3 (parallel) → Synthesizer → итоговое решение
  ├── «исследуй + сделай» → Scout (research) ─┐
  │                                           ├→ Chief Programmer (implement)
  └── «дизайн + вёрстка» → Designer → Chief Programmer
```

## Capacity Rules

| Ресурс | Лимит | Действие при превышении |
|---|---|---|
| Always-on gateways | ≤ 4 (вкл. main Hermes) | Не стартовать новый gateway. Использовать on-demand delegate_task |
| Concurrent on-demand agents | ≤ 3 | Ставить в очередь. Уведомить пользователя о задержке |
| MemAvailable | ≥ 1.5 ГБ | При < 1.5 ГБ: остановить некритичные агенты, предупредить |
| Swap | ≤ 500 МБ | При > 500 МБ: отложить on-demand задачи, предложить очистку памяти |
| Load average | ≤ 4.0 | При > 4.0: отложить on-demand, дождаться спада |

## Model Selection by Complexity

| Complexity | Model | Use Case |
|---|---|---|
| 1 — trivial | v3 | Key checks, status, simple confirmations |
| 2 — normal | v4-flash | Coding, text, design briefs (primary work model) |
| 3 — complex | v4-pro | Architecture, deep analysis, risk assessment |
| 4 — extreme | r1 | RLM recursion, migration, critical decisions |

## Opportunity Pipeline

```mermaid
flowchart TD
    Scout -->|Score > 60| opp[(opportunities.json\nstatus: proposed)]
    opp --> RLM[RLM Analyst]
    RLM -->|Risk Score < 50| approve[status: approved]
    RLM -->|Risk Score > 50| reject[status: rejected]
    approve --> HITL{System update?}
    HITL -->|Yes| buttons[Telegram ✅/❌]
    HITL -->|No| auto[Auto-approve]
```

## Two-Mode Operation

The bot determines operation mode from chat context (no keywords needed):

- **Personal chat with creator** → **Orchestrator mode**: full access to configs, SOUL.md, profiles, system files.
- **Supergroup with team** → **Gateway mode**: route tasks to agents, record team decisions to state files. No config/profile access.

Key difference: in gateway mode, important decisions by team members (e.g. developer changing architecture) are written to `/opt/data/state/project_state.json` so agents pick them up on next invocation.

```bash
# Добавить always-on gateway
rm /run/service/gateway-<name>/down        # активировать
s6-svc -u /run/service/gateway-<name>      # запустить (если не стартанул сам)

# Остановить always-on gateway
touch /run/service/gateway-<name>/down      # деактивировать
s6-svc -d /run/service/gateway-<name>      # остановить

# Проверить статус всех gateway
for svc in /run/service/gateway-*; do
  name=$(basename $svc)
  down=$( [ -f "$svc/down" ] && echo "DOWN" || echo "UP" )
  pid=$(cat "$svc/supervise/pid" 2>/dev/null || echo "-")
  echo "$name: $down (pid=$pid)"
done

# Вызвать on-demand агента
delegate_task(goal="...", context="...", toolsets=[...])
# или через профиль крона:
cronjob(action='create', name='...', profile='<name>', ...)
```
