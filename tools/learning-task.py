#!/opt/hermes/.venv/bin/python3
"""
learning-task.py — создание и управление Learning Tasks для Meta-Agent.

Learning Task = задание на переобучение/улучшение агента.

Использование:
  learning-task.py create --agent <id> --reason "<причина>" --action "<действие>"
  learning-task.py list
  learning-task.py resolve <id>
  learning-task.py status
"""

import argparse
import json
import os
from datetime import datetime

TASKS_FILE = "/opt/data/state/learning_tasks.json"

def load_tasks():
    try:
        with open(TASKS_FILE) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"tasks": [], "counter": 0}

def save_tasks(data):
    os.makedirs(os.path.dirname(TASKS_FILE), exist_ok=True)
    with open(TASKS_FILE, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def create(agent, reason, action, source="meta-agent"):
    data = load_tasks()
    data["counter"] += 1
    task = {
        "id": f"LT-{data['counter']:04d}",
        "agent": agent,
        "reason": reason,
        "action": action,
        "source": source,
        "status": "open",
        "created": datetime.now().isoformat(),
        "resolved": None,
    }
    data["tasks"].append(task)
    save_tasks(data)
    print(f"✅ Learning Task {task['id']} создана для {agent}")
    print(f"   Причина: {reason}")
    print(f"   Действие: {action}")
    return task


def list_tasks(status=None):
    data = load_tasks()
    tasks = data["tasks"]
    if status:
        tasks = [t for t in tasks if t["status"] == status]
    
    if not tasks:
        print("📋 Нет Learning Tasks")
        return
    
    print(f"📋 Learning Tasks ({len(tasks)}):")
    print()
    for t in tasks:
        icon = "🔄" if t["status"] == "open" else "✅"
        print(f"  {icon} {t['id']} | {t['agent']} | {t['status']}")
        print(f"     Причина: {t['reason']}")
        print(f"     Действие: {t['action']}")
        print(f"     Создан: {t['created'][:19]}")
        if t["resolved"]:
            print(f"     resolved: {t['resolved'][:19]}")
        print()


def resolve(task_id):
    data = load_tasks()
    for t in data["tasks"]:
        if t["id"] == task_id:
            t["status"] = "resolved"
            t["resolved"] = datetime.now().isoformat()
            save_tasks(data)
            print(f"✅ Learning Task {task_id} закрыта")
            return
    print(f"❌ Learning Task {task_id} не найдена")


def status():
    data = load_tasks()
    tasks = data["tasks"]
    open_tasks = [t for t in tasks if t["status"] == "open"]
    resolved_tasks = [t for t in tasks if t["status"] == "resolved"]
    
    print(f"📊 Статус Learning Tasks:")
    print(f"   Всего: {len(tasks)}")
    print(f"   Открыто: {len(open_tasks)}")
    print(f"   Закрыто: {len(resolved_tasks)}")
    
    if open_tasks:
        print(f"\n   🔄 Открытые:")
        for t in open_tasks:
            print(f"      {t['id']} | {t['agent']} | {t['reason'][:50]}")


def main():
    parser = argparse.ArgumentParser(description="Learning Task Manager")
    subparsers = parser.add_subparsers(dest="action", required=True)
    
    # create
    p_create = subparsers.add_parser("create")
    p_create.add_argument("--agent", required=True)
    p_create.add_argument("--reason", required=True)
    p_create.add_argument("--action", required=True)
    p_create.add_argument("--source", default="meta-agent")
    
    # list
    p_list = subparsers.add_parser("list")
    p_list.add_argument("--status", choices=["open", "resolved"])
    
    # resolve
    p_resolve = subparsers.add_parser("resolve")
    p_resolve.add_argument("id")
    
    # status
    subparsers.add_parser("status")
    
    args = parser.parse_args()
    
    if args.action == "create":
        create(args.agent, args.reason, args.action, args.source)
    elif args.action == "list":
        list_tasks(args.status)
    elif args.action == "resolve":
        resolve(args.id)
    elif args.action == "status":
        status()


if __name__ == "__main__":
    main()
