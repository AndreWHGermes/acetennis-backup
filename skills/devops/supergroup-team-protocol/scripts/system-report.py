#!/opt/hermes/.venv/bin/python3
"""system-report.py — системный отчёт для ЛЮБОГО сообщения в супергруппе.

Запускается ПЕРЕД каждым ответом. Показывает классификацию (задача/мета/ответ),
кто обрабатывает, pipeline (если есть), контекст топика.

Usage:
  system-report.py <topic_id> "<text>"
"""
import sys, json, subprocess, os
from datetime import datetime

TOPICS_DIR = "/opt/data/topics"
GATE = "/opt/data/tools/reporting-gate.py"
VOTE = "/opt/data/tools/priority-vote.py"

AGENT_EMOJI = {"meta-agent":"🤖","business-assistant":"🤵","growth-agent":"📈","architect-agent":"🏗","scout":"🔍","rlm-analyst":"🔬","designer":"🎨","copywriter":"✍️","chief-programmer":"👨‍💻","synthesizer":"🧩","critic":"🎯","keeper":"📜","master-keys":"🔑"}
AGENT_NAMES = {"meta-agent":"Meta-Agent","business-assistant":"БА","growth-agent":"Growth","architect-agent":"Architect","scout":"Scout","rlm-analyst":"RLM","designer":"Designer","copywriter":"Copywriter","chief-programmer":"Chief","synthesizer":"Synth","critic":"Critic","keeper":"Keeper","master-keys":"Master Keys"}

topic_id = sys.argv[1]; text = sys.argv[2]
t = datetime.now().strftime("%H:%M")
ctx_file = os.path.join(TOPICS_DIR, str(topic_id), "context.yaml")
ctx = "новый"
if os.path.exists(ctx_file):
    for line in open(ctx_file):
        if line.startswith("project:"): ctx = line.split(":",1)[1].strip().strip('"').strip("'")

result = subprocess.run([sys.executable, GATE, "check", text, "--topic", str(topic_id)], capture_output=True, text=True, timeout=10)
try: gate = json.loads(result.stdout)
except: gate = {"action":"direct","reason":"error"}

lines = [f"📋 **Системный отчёт**", f"┄ ⏱ {t} | Топик #{topic_id}", "",
         f"📌 **Классификация:** `{gate.get('reason','unknown')}`",
         f"📝 Сообщение: «{text[:80]}{'…' if len(text)>80 else ''}»", ""]

if gate.get("action") == "pipeline":
    lines.append("🔧 **Обработчик:** 🤖 Hermes → poll агентов")
    vote_res = subprocess.run([sys.executable, VOTE, "--json", text], capture_output=True, text=True, timeout=10)
    if vote_res.returncode == 0:
        try:
            vd = json.loads(vote_res.stdout)
            intent = vd.get("intent", {})
            lines.append(f"📂 Тип задачи: `{intent.get('type','?').upper()}` | Домен: `{intent.get('domain','?')}`")
            pipe = []
            if isinstance(vd.get("pipeline"), dict): pipe = vd["pipeline"].get("pipeline", [])
            if pipe:
                ps = " → ".join(f"{AGENT_EMOJI.get(a,'❓')} {AGENT_NAMES.get(a,a)}" for a in pipe)
                lines.append(f"🏗️ **Pipeline:** {ps}")
            lead = vd.get("pipeline",{}).get("lead","") if isinstance(vd.get("pipeline"), dict) else ""
            if lead: lines.append(f"🏆 **Lead:** {AGENT_EMOJI.get(lead,'❓')} {AGENT_NAMES.get(lead,lead)}")
            lines.append(f"📊 **Агентов:** {len(pipe)}")
        except: pass
    lines.append("⚙️ **Режим:** полный pipeline (Фазы 0→1→2/3→4)")
else:
    lines.append("🔧 **Обработчик:** 🤖 Hermes (секретарь)")
    lines.append("⚙️ **Режим:** прямой ответ, без агентов")
    reasons = {"meta-question":"вопрос о системе","response_or_clarification":"ответ/уточнение","system_command":"команда","too_short":"короткое сообщение"}
    lines.append(f"💬 Причина: {reasons.get(gate.get('reason',''), gate.get('reason',''))}")

lines.append(f"┄ **Контекст:** {ctx}")
print("\n".join(lines))
