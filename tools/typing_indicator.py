#!/usr/bin/env python3
"""Показывает точечки набора в Telegram топике."""
import subprocess, sys, json, time

with open('/opt/data/.env') as f:
    for line in f:
        if 'TELEGRAM_BOT_TOKEN' in line:
            TOKEN = line.strip().split('=', 1)[1]
            break

chat_id = sys.argv[1] if len(sys.argv) > 1 else '-1003989457196'
thread_id = sys.argv[2] if len(sys.argv) > 2 else None

duration = 0
if len(sys.argv) > 3:
    duration = int(sys.argv[3])

data = f'chat_id={chat_id}&action=typing'
if thread_id:
    data += f'&message_thread_id={thread_id}'

# Первый вызов сразу
subprocess.run(['curl', '-s', '-X', 'POST',
    f'https://api.telegram.org/bot{TOKEN}/sendChatAction',
    '-d', data], capture_output=True, timeout=5)

# Если указана длительность — пульсируем каждые 4 секунды
if duration > 0:
    end = time.time() + duration
    while time.time() < end:
        time.sleep(4)
        subprocess.run(['curl', '-s', '-X', 'POST',
            f'https://api.telegram.org/bot{TOKEN}/sendChatAction',
            '-d', data], capture_output=True, timeout=5)

print('OK')
