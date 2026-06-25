# priority-vote.py — Голосование Приоритета
#
# Полный протокол:
#   Intent Detection → Vector Weighting → Chain Selection → EMA Update
#
# Использование:
#   /opt/hermes/.venv/bin/python3 /opt/data/tools/priority-vote.py --topic ID "текст"
#   --topic ID = thread_id из супергруппы (опционально, для Topic Context)
#   --json     = вывод в JSON (для машинной обработки)
#
# Зависимости:
#   scikit-learn (установлен в /opt/hermes/.venv/)
#
# База цепочек:
#   /opt/data/chains.json — хранит цепочки с рейтингами
#   Обновляется автоматически при оценке пользователя
#
# База знаний агентов:
#   /opt/data/profiles/<agent>/SOUL.md — загружается в TF-IDF корпус
#
# Лимиты:
#   - Без LLM, бесплатно, 0.02 секунды
#   - TF-IDF max_features=1000, ngram_range=(1,2)
#   - α = 0.1 для EMA-обновления рейтинга
#   - Exploration 10% / Exploitation 90%
