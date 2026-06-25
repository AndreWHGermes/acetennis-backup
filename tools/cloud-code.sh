#!/bin/bash
# Cloud Code — генератор кода через DeepSeek
# Использование: cloud-code <промпт> [--exec]
# Пример: cloud-code "напиши парсер цен на Python" --exec

exec python3 /opt/data/tools/cloud-code.py "$@"
