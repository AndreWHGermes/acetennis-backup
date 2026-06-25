#!/usr/bin/env python3
"""Показывает точечки набора в Telegram топике.

Использование:
    python3 typing_indicator.py <chat_id> [thread_id] [duration_sec]

    <chat_id>    — ID чата (обязательно)
    thread_id    — ID топика (опционально)
    duration_sec — сколько секунд пульсировать (опционально, по умолчанию 1 раз)

Пример:
    python3 typing_indicator.py -1003989457196 452 120
    → показывает точечки в топике 452 группы -1003989457196 на 2 минуты

Механизм:
    1. Вызывает Telegram Bot API sendChatAction с action=typing
    2. Telegram показывает точечки ~5-6 секунд
    3. Если указана duration — повторяет вызов каждые 4 секунды
    4. Скрипт завершается сам по истечении duration
"""
import subprocess
import sys
import time

# Читаем токен из .env Hermes
with open('/opt/data/.env') as f:
    for line in f:
        if 'TELEGRAM_BOT_TOKEN' in line:
            TOKEN = line.strip().split('=', 1)[1]
            break
else:
    print('ERROR: TELEGRAM_BOT_TOKEN not found in /opt/data/.env')
    sys.exit(1)

chat_id = sys.argv[1] if len(sys.argv) > 1 else '-1003989457196'
thread_id = sys.argv[2] if len(sys.argv) > 2 else None
duration = int(sys.argv[3]) if len(sys.argv) > 3 else 0

data = f'chat_id={chat_id}&action=typing'
if thread_id:
    data += f'&message_thread_id={thread_id}'

# Первый вызов сразу
subprocess.run(
    ['curl', '-s', '-X', 'POST',
     f'https://api.telegram.org/bot{TOKEN}/sendChatAction',
     '-d', data],
    capture_output=True, timeout=5
)

# Если указана длительность — пульсируем каждые 4 секунды
if duration > 0:
    end = time.time() + duration
    while time.time() < end:
        time.sleep(4)
        subprocess.run(
            ['curl', '-s', '-X', 'POST',
             f'https://api.telegram.org/bot{TOKEN}/sendChatAction',
             '-d', data],
            capture_output=True, timeout=5
        )

print('OK')
