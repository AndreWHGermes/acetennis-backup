#!/opt/hermes/.venv/bin/python3
"""
pipeline-report.py — Генератор прозрачных отчётов для мультиагентного конвейера.

Режимы (action):
  vote       — отчёт о голосовании (priority-vote результаты)
  status     — текущий статус pipeline
  progress   — промежуточный отчёт после завершения агента
  summary    — финальный отчёт после завершения pipeline

Формат вывода: чистый текст для Telegram (без pipe-таблиц).
"""

import argparse
import json
import os
import sys
from datetime import datetime

# ── Пути ──────────────────────────────────────────────────
CHAINS_FILE = "/opt/data/chains.json"
RATINGS_FILE = "/opt/data/state/agent_ratings.json"
WEIGHT_HISTORY_FILE = "/opt/data/state/weight_history.json"
LESSONS_FILE = "/opt/data/state/lessons.json"

# ── Эмодзи агентов ────────────────────────────────────────
AGENT_EMOJI = {
    "meta-agent": "🤖",
    "business-assistant": "🤵",
    "growth-agent": "📈",
    "architect-agent": "🏗",
    "scout": "🔍",
    "rlm-analyst": "🔬",
    "designer": "🎨",
    "copywriter": "✍️",
    "chief-programmer": "👨‍💻",
    "synthesizer": "🧩",
    "critic": "🎯",
    "keeper": "📜",
    "master-keys": "🔑",
}

AGENT_NAMES = {
    "meta-agent": "Meta-Agent",
    "business-assistant": "Бизнес Ассистент",
    "growth-agent": "Growth Agent",
    "architect-agent": "Architect Agent",
    "scout": "Scout",
    "rlm-analyst": "RLM Analyst",
    "designer": "Designer",
    "copywriter": "Copywriter",
    "chief-programmer": "Chief Programmer",
    "synthesizer": "Synthesizer",
    "critic": "Critic",
    "keeper": "Keeper",
    "master-keys": "Master Keys",
}

INTENT_EMOJI = {
    "website": "🌐",
    "research": "🔬",
    "design": "🎨",
    "copy": "✍️",
    "code": "👨‍💻",
    "mixed": "📦",
    "strategy": "🧠",
    "sales": "💰",
    "seo_lead_gen": "📈",
}


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def fmt_time(seconds):
    """Форматировать секунды в ЧЧ:ММ:СС или ММ:СС."""
    if seconds >= 3600:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        return f"{h}ч {m}м {s}с"
    elif seconds >= 60:
        m = int(seconds // 60)
        s = int(seconds % 60)
        return f"{m}м {s}с"
    else:
        return f"{int(seconds)}с"


def agent_label(agent_id):
    """Агент: 🤵 Бизнес Ассистент"""
    emoji = AGENT_EMOJI.get(agent_id, "❓")
    name = AGENT_NAMES.get(agent_id, agent_id)
    return f"{emoji} {name}"


def intent_label(intent_type):
    emoji = INTENT_EMOJI.get(intent_type, "📋")
    return f"{emoji} {intent_type.upper()}"


# ── Отчёт о голосовании ─────────────────────────────────
def report_vote(vote_result):
    """Генерирует отчёт о голосовании из результатов priority-vote.py."""
    lines = []
    lines.append("⚖️ **Голосование Приоритета**")
    lines.append("")

    # Intent
    intent = vote_result.get("intent", {})
    if intent:
        itype = intent.get("type", "unknown")
        domain = intent.get("domain", "any")
        goal = intent.get("goal", "any")
        lines.append(f"📌 **Запрос:** «{vote_result.get('query', '—')}»")
        lines.append(f"   Тип: {intent_label(itype)} | Домен: {domain} | Цель: {goal}")
        lines.append("")

    # Top chains
    chains = vote_result.get("chains", [])
    selected = vote_result.get("selected_chain", "")
    if chains:
        lines.append("**📋 Подходящие цепочки:**")
        for i, c in enumerate(chains, 1):
            agents_str = " → ".join(agent_label(a) for a in c.get("agents", []))
            rating = c.get("rating", 0)
            marker = "◀ **ВЫБРАНА**" if c.get("id") == selected else ""
            stars = "⭐" * min(5, max(1, round(rating)))
            lines.append(f"  {i}. {agents_str}")
            lines.append(f"     Рейтинг: {rating:.1f} {stars} {marker}")
        lines.append("")

    # Full weights table (as code block)
    weights = vote_result.get("weights", {})
    if weights:
        lines.append("**📊 Веса агентов:**")
        lines.append("```")
        lines.append(f"{'Агент':<28} {'Вес':>6} {'Статус':<12}")
        lines.append("-" * 48)
        # Sort by weight descending
        sorted_weights = sorted(weights.items(), key=lambda x: x[1], reverse=True)
        for agent_id, weight in sorted_weights:
            label = agent_label(agent_id)
            if weight >= 70:
                status = "✅ активный"
            elif weight >= 40:
                status = "⚡ ожидает"
            else:
                status = "💤 спит"
            lines.append(f"{label:<28} {weight:>6.1f} {status:<12}")
        lines.append("```")
        lines.append("")

    # Pipeline
    pipeline = vote_result.get("pipeline", [])
    if pipeline:
        lines.append("**🏗️ Pipeline:**")
        pipeline_line = " → ".join(agent_label(a) for a in pipeline)
        lines.append(f"```\n{pipeline_line}\n```")
        lead = vote_result.get("lead", "")
        if lead:
            lines.append(f"🏆 **Lead:** {agent_label(lead)}")
        lines.append("")

    # Stage Lead info
    stage_lead = vote_result.get("stage_lead", "")
    if stage_lead:
        lines.append(f"🎯 **Stage Lead (×2.0):** {agent_label(stage_lead)}")
        lines.append("")

    lines.append(f"⏱ Время голосования: {fmt_time(vote_result.get('timing', 0))}")
    lines.append("")

    return "\n".join(lines)


# ── Статус pipeline ─────────────────────────────────────
def report_status(status_data):
    """Генерирует текущий статус pipeline."""
    lines = []
    lines.append("📊 **Статус Pipeline**")
    lines.append("")

    steps = status_data.get("steps", [])
    total = len(steps)

    # Progress bar
    completed = sum(1 for s in steps if s.get("status") == "completed")
    in_progress = sum(1 for s in steps if s.get("status") == "running")
    bar_len = 20
    filled = int(bar_len * completed / max(total, 1))
    prog = int(bar_len * (completed + in_progress) / max(total, 1))
    bar = "█" * filled + "▒" * (prog - filled) + "░" * (bar_len - prog)
    lines.append(f"[{bar}] {completed}/{total} завершено")
    lines.append("")

    # Step by step
    lines.append(f"**Этапы ({total}):**")
    lines.append("")
    for i, step in enumerate(steps, 1):
        agent_id = step.get("agent", "?")
        status = step.get("status", "pending")
        label = agent_label(agent_id)
        desc = step.get("description", "")
        timing = step.get("timing", 0)

        if status == "completed":
            icon = "✅"
            tail = f"({fmt_time(timing)})" if timing else "(готово)"
        elif status == "running":
            icon = "⏳"
            tail = f"({fmt_time(timing)} в работе...)"
        elif status == "error":
            icon = "❌"
            tail = f"— {step.get('error', 'ошибка')}"
        else:
            icon = "⏹"
            tail = "(ожидает)"

        lines.append(f"  {icon} **{i}/{total}** {label}")
        if desc:
            lines.append(f"     {desc}")
        lines.append(f"     {tail}")
        lines.append("")

    # Elapsed time
    elapsed = status_data.get("elapsed", 0)
    if elapsed:
        lines.append(f"⏱ Прошло: {fmt_time(elapsed)}")
        lines.append("")

    return "\n".join(lines)


# ── Прогресс (после агента) ─────────────────────────────
def report_progress(progress_data):
    """Генерирует отчёт после завершения одного агента."""
    lines = []

    agent_id = progress_data.get("agent", "?")
    status = progress_data.get("status", "completed")
    desc = progress_data.get("description", "")
    result_summary = progress_data.get("result", "")
    timing = progress_data.get("timing", 0)
    critic_score = progress_data.get("critic_score", None)
    handed_to = progress_data.get("handed_to", "")

    if status == "completed":
        lines.append(f"✅ **{agent_label(agent_id)} — завершён**")
    elif status == "error":
        lines.append(f"❌ **{agent_label(agent_id)} — ошибка**")
    else:
        lines.append(f"⏳ **{agent_label(agent_id)} — {status}**")

    if desc:
        lines.append(f"📋 Задача: {desc}")
    if timing:
        lines.append(f"⏱ Время: {fmt_time(timing)}")
    if result_summary:
        lines.append(f"📦 Результат: {result_summary}")
    if critic_score is not None:
        stars = "⭐" * min(5, max(1, round(critic_score / 2)))
        lines.append(f"🎯 Оценка Critic: {critic_score}/10 {stars}")
        # Save to agent_ratings
        _save_critic_score(agent_id, critic_score)
    if handed_to:
        lines.append(f"➡️ Передано: {agent_label(handed_to)}")

    lines.append("")
    return "\n".join(lines)


def _save_critic_score(agent_id, score):
    """Сохраняет оценку Critic в agent_ratings.json."""
    ratings = load_json(RATINGS_FILE)
    if agent_id not in ratings:
        ratings[agent_id] = {"scores": [], "quality_composite": 5.0}
    ratings[agent_id]["scores"].append({
        "score": score,
        "timestamp": datetime.now().isoformat(),
    })
    # EMA update
    old_qc = ratings[agent_id].get("quality_composite", 5.0)
    new_qc = old_qc + 0.2 * ((score / 2) - old_qc)  # Normalize 0-10 to 0-5 scale
    ratings[agent_id]["quality_composite"] = round(new_qc, 2)

    os.makedirs(os.path.dirname(RATINGS_FILE), exist_ok=True)
    with open(RATINGS_FILE, "w") as f:
        json.dump(ratings, f, indent=2, ensure_ascii=False)


# ── Финальный отчёт ─────────────────────────────────────
def report_summary(summary_data):
    """Генерирует финальный отчёт о выполненном pipeline."""
    lines = []
    lines.append("🏁 **Pipeline завершён!**")
    lines.append("")

    # Overview
    pipeline = summary_data.get("pipeline", [])
    if pipeline:
        pipeline_str = " → ".join(agent_label(a) for a in pipeline)
        lines.append(f"**Pipeline:** {pipeline_str}")
        lines.append("")

    lead = summary_data.get("lead", "")
    if lead:
        lines.append(f"🏆 **Lead:** {agent_label(lead)}")
        lines.append("")

    total_time = summary_data.get("total_time", 0)
    if total_time:
        lines.append(f"⏱ **Общее время:** {fmt_time(total_time)}")
        lines.append("")

    # Summary table
    steps = summary_data.get("steps", [])
    if steps:
        lines.append("**📋 Этапы:**")
        lines.append("```")
        lines.append(f"{'#':<3} {'Агент':<22} {'Время':<8} {'Оценка':<8}")
        lines.append("-" * 42)
        for i, s in enumerate(steps, 1):
            a = AGENT_NAMES.get(s.get("agent", ""), s.get("agent", "?"))
            t = fmt_time(s.get("timing", 0))
            cs = s.get("critic_score", "-")
            if cs != "-":
                cs = f"{cs}/10"
            lines.append(f"{i:<3} {a:<22} {t:<8} {cs:<8}")
        lines.append("```")
        lines.append("")

    # Agent ratings
    ratings = load_json(RATINGS_FILE)
    if ratings:
        lines.append("**📊 Рейтинги агентов (после обновления):**")
        lines.append("```")
        lines.append(f"{'Агент':<24} {'Качество':<10} {'Оценок':<8}")
        lines.append("-" * 42)
        for agent_id in sorted(ratings.keys()):
            r = ratings[agent_id]
            qc = r.get("quality_composite", 5.0)
            count = len(r.get("scores", []))
            label = AGENT_NAMES.get(agent_id, agent_id)[:22]
            lines.append(f"{label:<24} {qc:<10.1f} {count:<8}")
        lines.append("```")
        lines.append("")

    # Final result
    final_result = summary_data.get("result", "")
    if final_result:
        lines.append(f"📦 **Результат:** {final_result}")
        lines.append("")

    # Deliverables
    deliverables = summary_data.get("deliverables", [])
    if deliverables:
        lines.append("**📎 Что сделано:**")
        for d in deliverables:
            lines.append(f"  • {d}")
        lines.append("")

    lines.append("💬 **Оцени результат от 1 до 5**")
    lines.append("")

    return "\n".join(lines)


# ── CLI ──────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="pipeline-report — генератор отчётов")
    parser.add_argument("action", choices=["vote", "status", "progress", "summary"],
                        help="Тип отчёта")
    parser.add_argument("--data", "-d", type=str, default="{}",
                        help="JSON-данные для отчёта")
    parser.add_argument("--file", "-f", type=str,
                        help="Читать данные из файла (вместо --data)")

    args = parser.parse_args()

    # Load input data
    if args.file:
        with open(args.file) as f:
            data = json.load(f)
    else:
        data = json.loads(args.data)

    # Generate report
    if args.action == "vote":
        output = report_vote(data)
    elif args.action == "status":
        output = report_status(data)
    elif args.action == "progress":
        output = report_progress(data)
    elif args.action == "summary":
        output = report_summary(data)

    print(output)


if __name__ == "__main__":
    main()
