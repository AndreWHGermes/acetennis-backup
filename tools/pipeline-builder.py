#!/opt/data/rag/.venv/bin/python3
"""
pipeline-builder.py — Построитель пайплайна из результатов векторного голосования
========================================================
Принимает результаты vector-vote.py, строит DAG (граф) выполнения:
- Независимые агенты работают параллельно
- Зависимые — последовательно
- После каждого параллельного блока — Synthesizer собирает результаты

Использование:
  python3 pipeline-builder.py --vote "результат vector-vote.py --json"
  python3 pipeline-builder.py "текст задачи" --json
"""

import json, sys, subprocess, os

# Логический порядок и параллельные группы
# Каждая группа выполняется параллельно, результат синтезируется перед следующей
PIPELINE_DAG = {
    "stages": [
        {
            "name": "Исследование",
            "parallel": ["business-assistant", "scout", "growth-agent", "rlm-analyst"],
            "description": "Стратегия + референсы + воронка + анализ — всё параллельно",
            "synthesize": True
        },
        {
            "name": "Проектирование",
            "parallel": ["architect-agent", "designer", "copywriter"],
            "description": "Архитектура + дизайн + тексты — параллельно",
            "synthesize": True
        },
        {
            "name": "Изображения",
            "parallel": ["image-artist"],
            "description": "Художник создаёт изображения по заданию дизайнера",
            "synthesize": True
        },
        {
            "name": "Реализация",
            "parallel": ["chief-programmer"],
            "description": "Вёрстка и деплой с готовыми изображениями",
            "synthesize": False
        },
        {
            "name": "Контроль качества",
            "parallel": ["critic", "master-keys"],
            "description": "Critic смотрит глазами + Master Keys проверяет безопасность",
            "synthesize": True
        }
    ],
    # Сквозные агенты (всегда в конце)
    "always_last": ["synthesizer"],
    # Минимальный вес для участия
    "min_weight": 40,
    # Всегда активные (даже если вес < min_weight)
    "always_active": ["critic", "synthesizer"]
}

def load_vector_vote(query):
    """Вызывает vector-vote.py и парсит результат."""
    result = subprocess.run(
        ["/opt/data/tools/vector-vote.py", query, "--json"],
        capture_output=True, text=True, timeout=120
    )
    if result.returncode != 0:
        print(f"❌ Ошибка vector-vote: {result.stderr[:200]}", file=sys.stderr)
        return []
    try:
        data = json.loads(result.stdout)
        return data.get("results", [])
    except json.JSONDecodeError:
        return []

def build_pipeline(weights):
    """Строит DAG-пайплайн из весов агентов."""
    # Определяем какие агенты активны
    active = set()
    skipped = []
    
    for w in weights:
        aid = w["id"]
        if aid in PIPELINE_DAG["always_active"]:
            active.add(aid)
        elif w["weight"] >= PIPELINE_DAG["min_weight"]:
            active.add(aid)
        else:
            skipped.append(w)
    
    # Строим стадии
    stages = []
    for stage_def in PIPELINE_DAG["stages"]:
        stage_agents = []
        for agent_id in stage_def["parallel"]:
            if agent_id in active:
                # Находим вес агента
                for w in weights:
                    if w["id"] == agent_id:
                        stage_agents.append(w)
                        break
        
        if stage_agents:
            stages.append({
                "name": stage_def["name"],
                "agents": stage_agents,
                "synthesize": stage_def["synthesize"],
                "description": stage_def["description"]
            })
            # Убираем из active чтобы не попали повторно
            for a in stage_agents:
                active.discard(a["id"])
    
    # Оставшиеся активные агенты (исключая сквозных)
    remaining = [w for w in weights if w["id"] in active]
    if remaining:
        stages.append({
            "name": "Дополнительно",
            "agents": remaining,
            "synthesize": True,
            "description": "Остальные активные агенты"
        })
    
    # Синтезатор всегда финальный
    final_synth = True
    
    return {
        "stages": stages,
        "skipped": skipped,
        "pipeline_summary": [s["name"] for s in stages]
    }

def format_pipeline(pipeline, query, weights):
    """Форматирует DAG для показа пользователю."""
    lines = [
        "📊 Векторное голосование — сбор команды",
        f"┄ Запрос: {query[:80]}",
        "",
    ]
    
    # Показываем приоритет агентов
    lines.append("🏆 Приоритет агентов (по весу):")
    for w in weights[:7]:
        bar = "█" * int(w["weight"] / 10) + "░" * (10 - int(w["weight"] / 10))
        lines.append(f"  {w['emoji']} {w['name']:20s} {bar} {w['weight']:5.1f}")
    
    lines.append("")
    lines.append("📋 План выполнения:")
    
    for i, stage in enumerate(pipeline["stages"], 1):
        agents_str = " + ".join([f"{a['emoji']}{a['name']}" for a in stage["agents"]])
        parallel_str = " ⚡ Параллельно" if len(stage["agents"]) > 1 else ""
        
        lines.append(f"  ╔═ Этап {i}: {stage['name']}{parallel_str}")
        lines.append(f"  ║  {stage['description']}")
        lines.append(f"  ║  Участники: {agents_str}")
        
        if stage["synthesize"]:
            lines.append(f"  ╚═ ▶ 🧩 Синтезатор собирает результаты")
        else:
            lines.append(f"  ╚═ ▶ → 다음 этап")
    
    # Кто не участвует
    if pipeline["skipped"]:
        skipped_str = ", ".join([f"{s['emoji']}{s['name']}({s['weight']})" for s in pipeline["skipped"]])
        lines.append(f"\n⏭ Пропущены (вес < {PIPELINE_DAG['min_weight']}): {skipped_str}")
    
    # Синтезатор в конце
    lines.append(f"\n🏁 Финальная сборка: 🧩 Synthesizer")
    
    return "\n".join(lines)

if __name__ == "__main__":
    args = sys.argv[1:]
    
    if not args:
        print("Использование:")
        print("  pipeline-builder.py <текст запроса>")
        print("  pipeline-builder.py --json <текст запроса>")
        sys.exit(1)
    
    raw_json = "--json" in args
    query_parts = [a for a in args if not a.startswith("--")]
    query = " ".join(query_parts)
    
    # Получаем веса
    weights = load_vector_vote(query)
    if not weights:
        print("❌ Не удалось получить веса агентов")
        sys.exit(1)
    
    # Строим пайплайн
    pipeline = build_pipeline(weights)
    
    if raw_json:
        print(json.dumps(pipeline, ensure_ascii=False, indent=2))
    else:
        print(format_pipeline(pipeline, query, weights))
