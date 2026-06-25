#!/bin/bash
# RAG server watchdog — запускает сервер если он не отвечает
# Используется как no_agent cron для автостарта

if curl -sf http://localhost:8769/status >/dev/null 2>&1; then
    # RAG работает — тишина
    exit 0
fi

# Не работает — запускаем
cd /opt/data/rag
nohup .venv/bin/python rag_server.py > /opt/data/logs/rag-server.log 2>&1 &
echo "RAG server started (PID $!)"
