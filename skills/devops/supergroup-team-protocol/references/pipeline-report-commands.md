# pipeline-report.py — Справочник команд

Инструмент прозрачной отчётности для мультиагентного конвейера.

## Команды

### vote — Отчёт о голосовании
```bash
# Из JSON-строки
pipeline-report.py vote --data '{"query":"...", "weights":{...}, "chains":[...], "pipeline":[...]}'

# Из файла
pipeline-report.py vote --file /path/to/result.json
```
Поля `--data`:
- `query` (str) — исходный запрос пользователя
- `intent.type` (str) — website/research/design/copy/code/mixed
- `intent.domain` (str) — indonesia-visa/stairs/tennis/etc
- `intent.goal` (str) — sales/prototype/research/seo_text/etc
- `weights` (dict) — `{"agent_id": weight_float, ...}` — веса агентов
- `chains` (list) — `[{id, agents[], rating}, ...]` — найденные цепочки
- `selected_chain` (str) — ID выбранной цепочки
- `pipeline` (list) — `["agent_id", ...]` — итоговый pipeline
- `lead` (str) — ID лида
- `stage_lead` (str) — ID stage lead
- `timing` (float) — время выполнения в секундах

### status — Текущий статус Pipeline
```bash
pipeline-report.py status --data '{"steps":[...], "elapsed": N}'
```
Поля `--data`:
- `steps` (list) — массив объектов:
  - `agent` (str) — ID агента
  - `status` (str) — completed/running/pending/error
  - `description` (str) — что делает агент
  - `timing` (float) — время выполнения в секундах
- `elapsed` (float) — общее время с начала pipeline

### progress — Отчёт после завершения агента
```bash
pipeline-report.py progress --data '{"agent":"...", "status":"completed", ...}'
```
Поля `--data`:
- `agent` (str) — ID агента
- `status` (str) — completed/error/running
- `description` (str) — что делал агент
- `result` (str) — что получилось
- `timing` (float) — время выполнения
- `critic_score` (int, optional) — оценка Critic 0-10
- `handed_to` (str, optional) — кому передано

### summary — Финальный отчёт
```bash
pipeline-report.py summary --data '{"pipeline":[...], "steps":[...], ...}'
```
Поля `--data`:
- `pipeline` (list) — полный pipeline
- `lead` (str) — ID лида
- `total_time` (float) — общее время
- `steps` (list) — массив:
  - `agent` (str), `timing` (float), `critic_score` (int, optional)
- `result` (str, optional) — итоговый результат
- `deliverables` (list, optional) — список сделанного

## Agent ID mapping

| ID | Эмодзи | Имя |
|---|---|---|
| meta-agent | 🤖 | Meta-Agent |
| business-assistant | 🤵 | Бизнес Ассистент |
| growth-agent | 📈 | Growth Agent |
| architect-agent | 🏗 | Architect Agent |
| scout | 🔍 | Scout |
| rlm-analyst | 🔬 | RLM Analyst |
| designer | 🎨 | Designer |
| copywriter | ✍️ | Copywriter |
| chief-programmer | 👨‍💻 | Chief Programmer |
| synthesizer | 🧩 | Synthesizer |
| critic | 🎯 | Critic |
| keeper | 📜 | Keeper |
| master-keys | 🔑 | Master Keys |
