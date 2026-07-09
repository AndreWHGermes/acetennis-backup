#!/usr/bin/env python3
"""Ozon data collector (deprecated) — используйте ozon_collector_v2.py.

Теперь cron использует ozon_collector_v2.py напрямую.
Этот файл оставлен для обратной совместимости.
"""
import subprocess
import sys
import os

v2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ozon_collector_v2.py")
print("⚠️  Перенаправление на ozon_collector_v2.py...", flush=True)
sys.exit(subprocess.call([sys.executable, v2]))
