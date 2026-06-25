#!/opt/hermes/.venv/bin/python3
"""
weekly-audit.py — еженедельный аудит системы для Meta-Agent.

Запускается раз в неделю (ПН 10:00).
Формирует отчёт для владельца системы.

Структура отчёта:
- Лучшие проекты недели
- Худшие проекты недели
- Лучшие цепочки
- Проблемные агенты (деградация)
- Устаревшие знания
- Learning Tasks
- Рекомендуемые улучшения
- Новые технологии от Scout
"""

import json
import os
from datetime import datetime, timedelta

CHAINS_FILE = "/opt/data/chains.json"
RATINGS_FILE = "/opt/data/state/agent_ratings.json"
LESSONS_FILE = "/opt/data/state/lessons.json"
LEARNING_TASKS_FILE = "/opt/data/state/learning_tasks.json"
WEIGHT_HISTORY = "/opt/data/state/weight_history.json"

WEEK_AGO = (datetime.now() - timedelta(days=7)).isoformat()


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except:
        return {}


def fmt_score(val):
    if isinstance(val, float):
        return f"{val:.1f}"
    return str(val)


def generate_report():
    lines = []
    lines.append("🏛️ **Еженедельный аудит системы**")
    lines.append(f"┄ {datetime.now().strftime('%d.%m.%Y %H:%M')}")
    lines.append("")

    # ── 1. Лучшие цепочки ──
    chains = load_json(CHAINS_FILE)
    if isinstance(chains, list):
        sorted_chains = sorted(chains, key=lambda c: c.get("rating", 0), reverse=True)[:5]
        lines.append("**🏆 Лучшие цепочки:**")
        for c in sorted_chains:
            name = c.get("name", c.get("id", "?"))
            rating = c.get("rating", 0)
            uses = c.get("uses", 0)
            stars = "⭐" * min(5, max(1, round(rating)))
            lines.append(f"  • {stars} `{name[:60]}` — {fmt_score(rating)} ({uses} запусков)")
        lines.append("")

    # ── 2. Проблемные агенты ──
    ratings = load_json(RATINGS_FILE)
    if ratings:
        low_agents = []
        for agent_id, data in ratings.items():
            qc = data.get("quality_composite", 5.0)
            scores = data.get("scores", [])
            if qc < 5.0 and len(scores) > 0:
                low_agents.append((agent_id, qc))
        
        if low_agents:
            lines.append("**⚠️ Проблемные агенты (деградация):**")
            for agent_id, qc in sorted(low_agents, key=lambda x: x[1]):
                lines.append(f"  • {agent_id} — качество {fmt_score(qc)}")
            lines.append("")

    # ── 3. Learning Tasks ──
    tasks = load_json(LEARNING_TASKS_FILE)
    open_tasks = [t for t in tasks.get("tasks", []) if t.get("status") == "open"]
    if open_tasks:
        lines.append(f"**🔄 Открытые Learning Tasks ({len(open_tasks)}):**")
        for t in open_tasks:
            lines.append(f"  • {t['id']} | {t['agent']} | {t['reason'][:60]}")
        lines.append("")

    # ── 4. Устаревшие знания ──
    lessons = load_json(LESSONS_FILE)
    lesson_count = len(lessons) if isinstance(lessons, list) else 0
    lines.append(f"**📚 База знаний:** {lesson_count} уроков в lessons.json")
    
    # Golden Library
    golden_dirs = []
    for root, dirs, files in os.walk("/opt/data/golden-library/"):
        for d in dirs:
            path = os.path.join(root, d)
            file_count = len([f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))])
            golden_dirs.append((d, file_count))
    if golden_dirs:
        lines.append("**📂 Golden Reference Library:**")
        for d, count in golden_dirs:
            lines.append(f"  • {d}/ — {count} записей")
    lines.append("")

    # ── 5. Рекомендации ──
    lines.append("**💡 Рекомендации:**")
    recommendations = []
    
    if low_agents:
        for agent_id, qc in low_agents:
            recommendations.append(f"Создать Learning Task для {agent_id} (качество {fmt_score(qc)})")
    
    if golden_dirs:
        for d, count in golden_dirs:
            if count == 0:
                recommendations.append(f"Пополнить Golden Library: {d}/ пуст")
    
    if not recommendations:
        recommendations.append("Система стабильна. Продолжать мониторинг.")
    
    for r in recommendations:
        lines.append(f"  • {r}")
    lines.append("")

    # ── 6. Новые технологии ──
    lines.append("**🔍 Новые технологии (от Scout):**")
    lines.append("  • (ожидается Scout — запросить при необходимости)")
    lines.append("")

    lines.append("┄ Аудит завершён. Система продолжает обучение.")

    return "\n".join(lines)


def main():
    report = generate_report()
    print(report)
    
    # Save report
    report_dir = "/opt/data/reports/"
    os.makedirs(report_dir, exist_ok=True)
    filename = f"audit_{datetime.now().strftime('%Y-%m-%d')}.md"
    with open(os.path.join(report_dir, filename), "w") as f:
        f.write(report)
    print(f"\n📄 Отчёт сохранён: {report_dir}{filename}")


if __name__ == "__main__":
    main()
