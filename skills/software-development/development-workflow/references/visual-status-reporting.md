# Visual Status Reporting Format

Added 2026-06-14 based on user feedback: "Давай в процессе работы включим этот функционал чтобы я видел тот или иной этап работы конкретно кто его делает и какую модель использует."

## Icon+Color Combination

Every status/report/plan message must be prefixed with:

```
{who_icon}{model_color} {Agent Name + Model}: {message}
```

## Who Icons

| Icon | Agent | When to use |
|---|---|---|
| 🤖 | Hermes | Default — whenever I do the work myself |
| 🧠 | Cloud Code | When delegating to or reporting results from Cloud Code (Claude Code) |

## Model Colors

| Color | Provider + Model | Cost Tier | Typical Use |
|---|---|---|---|
| 🟢 | DeepSeek Chat | Economy | Simple Q&A, data gathering, routine, status checks |
| 🔵 | DeepSeek Coder | Economy | Programming, backend/frontend code, scripts |
| 🟡 | DeepSeek Chat → Coder | Economy | Code review — first pass with Chat, escalate to Coder if needed |
| 🟠 | Claude Opus 4.8 (via OpenRouter) | Planning | Architecture recommendations, tech stack analysis, planning |
| 🔴 | Claude Opus 4.7-fast (via OpenRouter) | Flagship | Final verification, complex bug fixes, critical decisions |

## Examples

```
🤖🟢 Hermes + DeepSeek Chat: Собрал бриф, структурировал требования
🧠🟠 Cloud Code + Claude Opus 4.8: Анализирую рекомендованный стек
🤖🔵 Hermes + DeepSeek Coder: Пишу каркас страницы админа
🤖🟡 Hermes + проверка DeepSeek: Код прошёл, ошибок нет
🧠🔴 Cloud Code + Claude Opus 4.7-fast: Финальная верификация
```

## Rules

1. Always use the prefix — never skip it
2. Be truthful about which model is actually being used
3. When switching models mid-task, update the prefix accordingly
4. When the user sees "слабо" / "не справляешься" — escalate to 🔴 and include explicit context handoff
