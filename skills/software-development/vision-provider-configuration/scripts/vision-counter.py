#!/usr/bin/env python3
"""Vision counter: track Gemini API vision requests usage.

Limitation: Gemini free tier does NOT expose remaining quota via API.
This local counter tracks successful vision_analyze calls and alerts
when the estimated daily limit (30) is reached.

Usage:
  python3 /opt/data/scripts/vision-counter.py check   # show remaining
  python3 /opt/data/scripts/vision-counter.py use     # increment + show remaining
  python3 /opt/data/scripts/vision-counter.py reset   # force reset counter
"""
import json, sys
from datetime import date

COUNTER_FILE = "/opt/data/state/vision-counter.json"
DAILY_LIMIT = 30

def load():
    try:
        with open(COUNTER_FILE) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"date": "", "count": 0, "limit": DAILY_LIMIT}

def save(data):
    with open(COUNTER_FILE, "w") as f:
        json.dump(data, f)

def check():
    data = load()
    today = str(date.today())
    if data.get("date") != today:
        data["date"] = today
        data["count"] = 0
        data["limit"] = DAILY_LIMIT
        save(data)
    remaining = data["limit"] - data["count"]
    return remaining, data

def use():
    remaining, data = check()
    data["count"] += 1
    save(data)
    new_remaining = data["limit"] - data["count"]
    return new_remaining, data

def reset():
    data = {"date": str(date.today()), "count": 0, "limit": DAILY_LIMIT}
    save(data)
    return data["limit"], data

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "check"

    if action == "use":
        remaining, data = use()
        print(f"USED {data['count']}/{data['limit']} — {remaining} remaining today")
    elif action == "reset":
        remaining, data = reset()
        print(f"RESET — {remaining} remaining today")
    else:
        remaining, data = check()
        print(f"{data['count']}/{data['limit']} used — {remaining} remaining today")

    sys.exit(0 if remaining > 0 else 1)
