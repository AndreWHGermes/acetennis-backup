#!/opt/hermes/.venv/bin/python3
"""
typing-indicator.py — отправка промежуточного статуса при длительных операциях.

Использование (из Hermes):
  1. Перед долгой операцией (>20 секунд):
     python3 /opt/data/tools/typing-indicator.py send "<сообщение>"
     
     Примеры:
     python3 typing-indicator.py send "⏳ Настраиваю порт на сервере через SSH..."
     python3 typing-indicator.py send "⏳ Копирую файлы на хост, поднимаю Caddy..."
     python3 typing-indicator.py send "⏳ Деплою сайт, проверяю доступность..."

  2. После завершения — ничего делать не надо, следующий ответ Hermes заменит статус.

Этот скрипт НЕ вызывает LLM — просто выводит текст, который Hermes отправляет
как промежуточный статус в текущий чат.
"""

import sys


def main():
    if len(sys.argv) < 3:
        print("Использование: typing-indicator.py send <текст>", file=sys.stderr)
        sys.exit(1)

    action = sys.argv[1]
    message = " ".join(sys.argv[2:])

    if action == "send":
        print(message)
    else:
        print(f"Неизвестное действие: {action}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
