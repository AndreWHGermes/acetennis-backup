#!/opt/hermes/.venv/bin/python3
"""
system-report.py — Генератор системного отчёта для ЛЮБОГО сообщения в супергруппе.

Вызывается ДО того, как я даю ответ. Всегда показывает:
- Классификацию сообщения
- Кто обрабатывает
- Какой pipeline активен (или не активен)
- Внутреннюю кухню для отладки

Использование:
  system-report.py <action> <topic_id> "<текст>" [--pipeline_status <json>]
"""

import argparse
import json
import sys
import os
from datetime import datetime

GATE_SCRIPT = "/opt/data/tools/reporting-gate.py"
TOPICS_DIR = "/opt/data/topics"

AGENT_EMOJI = {
    "meta-agent": "🤖", "business-assistant": "🤵", "growth-agent": "📈",
    "architect-agent": "🏗", "scout": "🔍", "rlm-analyst": "🔬",
    "designer": "🎨", "copywriter": "✍️", "chief-programmer": "👨‍💻",
    "synthesizer": "🧩", "critic": "🎯", "keeper": "📜", "master-keys": "🔑",
}

AGENT_NAMES = {
    "meta-agent": "Meta-Agent", "business-assistant": "Бизнес Ассистент",
    "growth-agent": "Growth Agent", "architect-agent": "Architect Agent",
    "scout": "Scout", "rlm-analyst": "RLM Analyst", "designer": "Designer",
    "copywriter": "Copywriter", "chief-programmer": "Chief Programmer",
    "synthesizer": "Synthesizer", "critic": "Critic", "keeper": "Keeper",
    "master-keys": "Master Keys",
}


def load_context(topic_id):
    """Загружает контекст топика, если есть."""
    ctx_file = os.path.join(TOPICS_DIR, str(topic_id), "context.yaml")
    if os.path.exists(ctx_file):
        with open(ctx_file) as f:
            content = f.read()
            # Простой парсинг YAML без библиотек
            lines = content.split("\n")
            for line in lines:
                if line.startswith("stage:"):
                    return line.split(":", 1)[1].strip()
                if line.startswith("project:"):
                    project = line.split(":", 1)[1].strip()
                    if project != "null" and project != "":
                        return project
    return None


def fmt_time():
    return datetime.now().strftime("%H:%M:%S")


def generate_report(action, topic_id, text, pipeline_status=None):
    """Генерирует системный отчёт."""
    lines = []
    lines.append("📋 **Системный отчёт**")
    lines.append(f"┄ ⏱ {fmt_time()} | Топик #{topic_id}")
    lines.append("")

    # 1. Классификация сообщения
    gate_result = classify_message(text)
    lines.append(f"📌 **Классификация:** `{gate_result['reason']}`")
    lines.append(f"📝 Сообщение: «{text[:80]}{'...' if len(text) > 80 else ''}»")
    lines.append("")

    # 2. Кто обрабатывает
    if gate_result['action'] == 'pipeline':
        # Запускаем priority-vote
        vote_data = run_vote(text, topic_id)
        if vote_data:
            intent = vote_data.get('intent', {})
            itype = intent.get('type', 'unknown')
            idomain = intent.get('domain', 'any')
            
            lines.append(f"🔧 **Обработчик:** 🤖 Hermes → poll агентов")
            lines.append(f"📂 Тип задачи: `{itype.upper()}` | Домен: `{idomain}`")
            lines.append("")
            
            # Pipeline
            pipeline = vote_data.get('pipeline', [])
            if pipeline:
                pipeline_str = " → ".join(
                    f"{AGENT_EMOJI.get(a, '❓')} {AGENT_NAMES.get(a, a)}"
                    for a in pipeline
                )
                lines.append(f"🏗️ **Pipeline:** {pipeline_str}")
            
            lead = vote_data.get('lead', '')
            if lead:
                lines.append(f"🏆 **Lead:** {AGENT_EMOJI.get(lead, '❓')} {AGENT_NAMES.get(lead, lead)}")
            
            lines.append("")
            lines.append(f"⚙️ **Режим:** полный pipeline (Фазы 0→1→2/3→4)")
            lines.append(f"📊 **Агентов в цепочке:** {len(pipeline)}")
        else:
            lines.append(f"🔧 **Обработчик:** 🤖 Hermes → pipeline")
            lines.append(f"⚙️ **Режим:** полный pipeline")
    else:
        lines.append(f"🔧 **Обработчик:** 🤖 Hermes (секретарь)")
        lines.append(f"⚙️ **Режим:** прямой ответ, без агентов")
        lines.append("")
        lines.append(f"💬 **Тип ответа:** {gate_result['reason']}")
        
        # Показываем, почему не запущен pipeline
        reason_map = {
            "meta-question": "вопрос о системе, не требующий агентов",
            "response_or_clarification": "ответ/уточнение, не новая задача",
            "system_command": "системная команда (/reset и т.д.)",
            "too_short": "слишком короткое сообщение",
        }
        lines.append(f"📋 Причина: {reason_map.get(gate_result['reason'], gate_result['reason'])}")

    lines.append("")
    lines.append(f"┄ **Контекст топика:** {load_context(topic_id) or 'новый/не задан'}")

    return "\n".join(lines)


def classify_message(text):
    """Классификация сообщения (упрощённая версия reporting-gate)."""
    text_lower = text.lower().strip()
    
    if text_lower in ["/reset", "/new", "/start", "/help"]:
        return {"action": "direct", "reason": "system_command"}
    
    meta_markers = ["почему", "объясни", "расскажи", "что случилось", "доложи статус"]
    for m in meta_markers:
        if m in text_lower:
            return {"action": "direct", "reason": "meta-question"}
    
    task_kw = ["сделай", "напиши", "создай", "сайт", "код", "дизайн", "текст", "исследуй"]
    for kw in task_kw:
        if kw in text_lower:
            return {"action": "pipeline", "reason": "task_detected"}
    
    return {"action": "direct", "reason": "response_or_clarification"}


def run_vote(text, topic_id):
    """Запускает priority-vote и возвращает JSON результат."""
    try:
        import subprocess
        result = subprocess.run(
            ['/opt/hermes/.venv/bin/python3', GATE_SCRIPT, 'check', text, '--topic', str(topic_id)],
            capture_output=True, text=True, timeout=10
        )
        # На самом деле запустим priority-vote через JSON
        result2 = subprocess.run(
            ['/opt/hermes/.venv/bin/python3', '/opt/data/tools/priority-vote.py', '--json', text],
            capture_output=True, text=True, timeout=10
        )
        if result2.returncode == 0:
            data = json.loads(result2.stdout)
            return data
    except Exception:
        pass
    return None


def main():
    parser = argparse.ArgumentParser(description="System report generator")
    parser.add_argument("topic_id", type=int, help="Topic ID")
    parser.add_argument("text", type=str, help="Message text")
    
    args = parser.parse_args()
    
    report = generate_report("check", args.topic_id, args.text)
    print(report)


if __name__ == "__main__":
    main()
