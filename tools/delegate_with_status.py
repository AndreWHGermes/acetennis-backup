#!/usr/bin/env python3
"""
Хелпер для делегирования с живым статусом.
Используется из агента при каждой делегации.

Пример:
    python3 /opt/data/tools/delegate_with_status.py start --chat -1003989457196 --thread 1189 --subagent abc123 --label "Программисту" --emoji "👨‍💻"
    
    python3 /opt/data/tools/delegate_with_status.py complete --delegation abc123def456 --elapsed 10
    
    python3 /opt/data/tools/delegate_with_status.py cancel --subagent abc123
"""

import sys, json, time, argparse
sys.path.insert(0, "/opt/data/tools")
from delegation_watcher import DelegationWatcher, get_watcher

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["start", "complete", "cancel", "test"])
    parser.add_argument("--chat", type=int, default=None)
    parser.add_argument("--thread", type=int, default=None)
    parser.add_argument("--subagent", type=str, default=None)
    parser.add_argument("--delegation", type=str, default=None)
    parser.add_argument("--label", type=str, default="Агенту")
    parser.add_argument("--emoji", type=str, default="👨‍💻")
    parser.add_argument("--elapsed", type=int, default=0)

    args = parser.parse_args()
    w = get_watcher()

    if args.action == "start":
        if not args.chat or not args.subagent:
            print("ERROR: --chat and --subagent required for start")
            sys.exit(1)
        info = w.start(
            chat_id=args.chat,
            subagent_id=args.subagent,
            agent_label=args.label,
            agent_emoji=args.emoji,
            thread_id=args.thread,
        )
        print(f"OK:{info['delegation_id']}:{info['message_id']}")

    elif args.action == "complete":
        if not args.delegation:
            print("ERROR: --delegation required for complete")
            sys.exit(1)
        w.complete(args.delegation, args.elapsed)
        print("OK")

    elif args.action == "cancel":
        if args.subagent:
            found = w.get_by_subagent(args.subagent)
            if found:
                w.cancel(found["delegation_id"])
                print("OK")
            else:
                print("NOT_FOUND")
        elif args.delegation:
            w.cancel(args.delegation)
            print("OK")
        else:
            print("ERROR: --subagent or --delegation required")
            sys.exit(1)

    elif args.action == "test":
        sid = args.subagent or "test_helper"
        info = w.start(
            chat_id=args.chat or -1003989457196,
            subagent_id=sid,
            agent_label=args.label,
            agent_emoji=args.emoji,
            thread_id=args.thread or 1189,
        )
        print(f"TEST_OK:{info['delegation_id']}:{info['message_id']}")
        time.sleep(4)
        w.complete(info["delegation_id"])
        print("TEST_COMPLETE")

if __name__ == "__main__":
    main()
