#!/opt/hermes/.venv/bin/python3
"""
auto-init-topic.py — авто-конфигурация новых топиков супергруппы.

Запускается при первом обращении к топику:
- Создаёт директорию /opt/data/topics/<id>/
- Добавляет топик в reporting-config.yaml
- Создаёт начальный context.yaml (если нужно)

Использование:
  auto-init-topic.py <topic_id> [--name "Название"]
  auto-init-topic.py --list
"""

import argparse
import json
import os
import sys
from datetime import datetime

CONFIG_FILE = "/opt/data/config/reporting-config.yaml"
TOPICS_DIR = "/opt/data/topics"

GROUP_ID = -1003989457196


def load_config():
    """Загружает конфиг в формате YAML (ручной парсинг, без библиотек)."""
    if not os.path.exists(CONFIG_FILE):
        return None
    
    with open(CONFIG_FILE) as f:
        return f.read()


def save_config(content):
    """Сохраняет конфиг."""
    os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        f.write(content)


def topic_exists_in_config(topic_id, config_text):
    """Проверяет, есть ли топик в конфиге."""
    return f"id: {topic_id}" in config_text


def add_topic_to_config(topic_id, name=None):
    """Добавляет новый топик в reporting-config.yaml."""
    config = load_config()
    if config is None:
        print("❌ Config file not found", file=sys.stderr)
        return False
    
    if topic_exists_in_config(topic_id, config):
        print(f"ℹ️ Topic {topic_id} already in config")
        return True
    
    # Find the insert point — after the last topic or before defaults
    if name is None:
        name = f"Топик {topic_id}"
    
    new_entry = f"""  - id: {topic_id}
    name: "{name}"
    reporting: true
"""
    
    # Insert before "defaults:" section
    if "defaults:" in config:
        config = config.replace("defaults:", f"{new_entry}\ndefaults:")
    else:
        config += f"\n{new_entry}"
    
    save_config(config)
    print(f"✅ Topic {topic_id} ({name}) added to config with reporting=true")
    return True


def create_topic_dir(topic_id):
    """Создаёт директорию топика."""
    topic_dir = os.path.join(TOPICS_DIR, str(topic_id))
    os.makedirs(topic_dir, exist_ok=True)
    
    # Create empty artifacts dir
    artifacts_dir = os.path.join(topic_dir, "artifacts")
    os.makedirs(artifacts_dir, exist_ok=True)
    
    # Create context.yaml if doesn't exist
    ctx_file = os.path.join(topic_dir, "context.yaml")
    if not os.path.exists(ctx_file):
        ctx = {
            "topic_id": topic_id,
            "project": None,
            "stage": "new",
            "work_type": None,
            "goal": None,
            "created": datetime.now().isoformat(),
            "history": [],
            "artifacts": [],
        }
        with open(ctx_file, "w") as f:
            import yaml
            # If yaml is not available, write manually
            try:
                yaml.dump(ctx, f, default_flow_style=False, allow_unicode=True)
            except ImportError:
                f.write(f"# Topic {topic_id} context\n")
                f.write(f"# Created: {ctx['created']}\n")
                f.write(f"topic_id: {topic_id}\n")
                f.write("project: null\n")
                f.write("stage: new\n")
                f.write("work_type: null\n")
                f.write("goal: null\n")
                f.write("history: []\n")
                f.write("artifacts: []\n")
        print(f"📁 Topic directory created: {topic_dir}")
    
    return True


def init_topic(topic_id, name=None):
    """Полная инициализация нового топика."""
    add_topic_to_config(topic_id, name)
    create_topic_dir(topic_id)
    
    print(f"""
✅ Топик {topic_id} готов к работе:
   • reporting=true (прозрачная отчётность включена)
   • директория: {TOPICS_DIR}/{topic_id}/
   • конфиг: {CONFIG_FILE}

При первом запросе в этот топик:
   1. ⏳ Отправляется промежуточный статус
   2. Если задача — запускается голосование (priority-vote)
   3. Показываются веса, pipeline, Lead
   4. После каждого агента — статус + оценка Critic
   5. В конце — финальный отчёт + запрос оценки
""")


def list_topics():
    """Показывает все топики из конфига."""
    config = load_config()
    if config is None:
        print("Config not found")
        return
    
    lines = config.split("\n")
    current_id = None
    current_name = None
    
    print("📋 Топики супергруппы Бизнес-Машина:")
    print()
    
    for line in lines:
        line = line.strip()
        if line.startswith("- id:"):
            current_id = line.split(":")[1].strip()
        elif line.startswith("name:") and current_id:
            current_name = line.split('"')[1] if '"' in line else line.split(":")[1].strip()
            reporting = "✅"  # all are true by default
            topic_dir = os.path.join(TOPICS_DIR, current_id)
            has_context = "📁" if os.path.exists(os.path.join(topic_dir, "context.yaml")) else "  "
            print(f"  {reporting} #{current_id:<4} {current_name:<20} {has_context}")
            current_id = None
            current_name = None


def main():
    parser = argparse.ArgumentParser(description="Auto-init new topics")
    parser.add_argument("topic_id", nargs="?", type=int, help="Topic ID to initialize")
    parser.add_argument("--name", "-n", type=str, help="Topic name")
    parser.add_argument("--list", "-l", action="store_true", help="List all topics")
    
    args = parser.parse_args()
    
    if args.list:
        list_topics()
        return
    
    if args.topic_id:
        init_topic(args.topic_id, args.name)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
