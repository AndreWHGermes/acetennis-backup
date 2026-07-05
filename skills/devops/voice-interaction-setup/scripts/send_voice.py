#!/usr/bin/env python3
"""
Send an OGG audio file as a Telegram voice message.

Usage:
  python3 send_voice.py <chat_id> <path/to/file.ogg>

Reads bot token from /opt/data/.env (TELEGRAM_BOT_TOKEN) or
/opt/data/lifeos-bot/.env (BOT_TOKEN), in that order.
"""
import sys
import os
import requests

def get_token():
    """Try to find bot token from various .env files."""
    candidates = [
        ("/opt/data/.env", "TELEGRAM_BOT_TOKEN"),
        ("/opt/data/lifeos-bot/.env", "BOT_TOKEN"),
    ]
    for env_path, var_name in candidates:
        if not os.path.exists(env_path):
            continue
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith(var_name + "="):
                    return line.split("=", 1)[1].strip()
    raise RuntimeError("Bot token not found in any .env file")

def main():
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <chat_id> <path/to.ogg>", file=sys.stderr)
        sys.exit(1)

    chat_id = sys.argv[1]
    ogg_path = sys.argv[2]

    if not os.path.exists(ogg_path):
        print(f"File not found: {ogg_path}", file=sys.stderr)
        sys.exit(1)

    token = get_token()
    url = f"https://api.telegram.org/bot{token}/sendVoice"

    with open(ogg_path, "rb") as f:
        files = {"voice": ("voice.ogg", f, "audio/ogg")}
        data = {"chat_id": chat_id}
        resp = requests.post(url, files=files, data=data, timeout=30)

    if resp.status_code == 200:
        result = resp.json()
        if result.get("ok"):
            print(f"Voice message sent! message_id={result['result']['message_id']}")
        else:
            print(f"Telegram API error: {result}", file=sys.stderr)
            sys.exit(1)
    else:
        print(f"HTTP {resp.status_code}: {resp.text}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
