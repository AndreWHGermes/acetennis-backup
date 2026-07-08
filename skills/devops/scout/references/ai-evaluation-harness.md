# AI Evaluation Harness — обзор и применимость в Бизнес-Машине

## Что такое Harness в контексте нейросетей

**Harness** — это фреймворк для стандартизированного тестирования и оценки языковых моделей (LLM). Вместо ручного написания промптов и подсчёта accuracy, Harness даёт единый pipeline:

```
Модель → Harness → Бенчмарки (MMLU, GSM8K, HellaSwag...) → Оценки
```

## Основные проекты

### EleutherAI/lm-evaluation-harness
⭐ 13.2k stars · 4 034 commits · Python · Лицензия MIT

Самый известный и зрелый проект. Позволяет:
- Прогонять модель через **сотни бенчмарков** (MMLU, ARC, GSM8K, HellaSwag, TruthfulQA, WinoGrande, BBH и др.)
- Автоматически форматировать few-shot промпты под каждый бенчмарк
- Считать метрики: accuracy, F1, bleu, perplexity
- Поддерживает провайдеров: OpenAI API, Anthropic, HuggingFace Transformers, vLLM, TensorRT-LLM, DeepSeek API
- Конфигурация через YAML-файлы (не надо писать код для каждого теста)

Пример YAML-таски:
```yaml
task: mmlu_ru
dataset_path: "json"
dataset_name: mmlu_ru.json
output_type: multiple_choice
metrics: [acc]
```

### Strands-agents/harness-sdk
⭐ 6.4k stars · SDK для создания и контроля AI-агентов. Python + TypeScript.

### Pat-jj/harness-1
⭐ 860 stars · Тренировка long-horizon search agents.

## Применимость в Бизнес-Машине

### Вариант 1: Внедрить lm-evaluation-harness напрямую
- Прогонять DeepSeek Flash (и другие модели) через стандартные бенчмарки
- Сравнивать: DeepSeek Flash vs Qwen vs Claude vs GPT
- **Минус:** оцениваем модель, а не качество работы агентов. Не отвечает на вопрос «стал ли Critic лучше проверять?»

### Вариант 2: Свой Agent Evaluation Harness (рекомендуется)
Сделать систему, которая:
- Берёт историю диалогов (реальные кейсы из Бизнес-Машины)
- Прогоняет их через агентов
- Сравнивает ответы с эталонными (golden-library)
- Выдаёт метрики: accuracy, полнота, галлюцинации, время ответа

### Уже есть частичная реализация
| Наш компонент | Аналог Harness |
|---|---|
| Critic-агент (3-слойная проверка) | Самооценка модели |
| golden-library | Эталонные ответы |
| RLM Analyst | Анализ метрик |

## Ссылки
- https://github.com/EleutherAI/lm-evaluation-harness
- https://github.com/strands-agents/harness-sdk
