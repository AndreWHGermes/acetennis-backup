# Rating System — Quick Reference

## Agent Ratings (agent_ratings.json)

```bash
# Агент: прочитать свой рейтинг
python3 /opt/data/tools/rating-system.py --agent designer --action get
# → quality_composite, critic_avg, consecutive_low, need_self_referral

# Critic: записать оценку агенту
python3 /opt/data/tools/rating-system.py \
  --agent copywriter --action critic_score \
  --score 8.5 --context "текст лендинга"

# Проверить self-referral
python3 /opt/data/tools/rating-system.py --agent designer --action check_self_referral
```

## Auto Self-Improve (before delegation)

```bash
# Перед делегированием — Hermes проверяет
python3 /opt/data/tools/auto-self-improve.py --agent designer --task "сделать лендинг" --json
# Если need_improvement → Scout → findings in context
```

## Lessons (lessons.json)

```bash
# Агент записывает урок после Critic
python3 /opt/data/tools/rating-system.py --action record_lesson \
  --agent designer --score 6.5 \
  --context '{"task":"макет","what_went_wrong":"слабая типографика",
              "lesson":"шрифт 16px, заголовки 22-24px",
              "will_do_differently":"проверять иерархию"}'

# Агент читает свои последние уроки
python3 /opt/data/tools/rating-system.py --action get_lessons --agent designer --json

# Агент отмечает урок как применённый
python3 /opt/data/tools/rating-system.py --action mark_applied --chain lesson_0003
```

## User Feedback (after chain)

```bash
# Пользователь оценивает цепочку (1-5)
python3 /opt/data/tools/rating-system.py \
  --action user_score --chain generic_website_2026 \
  --score 4 --comment "Хорошо, но CTA слабая"
```

## Weight History & Optimization

```bash
# Записать голосование (после priority-vote.py)
python3 /opt/data/tools/rating-system.py --action record_voting \
  --query "сайт для продажи" \
  --weights '{"growth-agent":100,"designer":82.6}' \
  --chain generic_website_2026 --lead growth-agent

# Critic: добавить оценку к голосованию
python3 /opt/data/tools/rating-system.py \
  --action add_critic_vote --vote-id vote_0001 \
  --agent designer --score 8.5

# Анализ весов под тип задачи
python3 /opt/data/tools/rating-system.py \
  --action analyze_weights --intent-type website --json

# Общий отчёт
python3 /opt/data/tools/rating-system.py --action weight_report --json
```

## Weekly Review

```bash
# Ручной запуск
python3 /opt/data/tools/rating-system.py --action weekly_review --json
# Автоматический: ПН 10:00 (cron weekly-self-review)
```

## Пороги (agent_ratings.json meta.thresholds)

| Критерий | Порог | Действие |
|---|---|---|
| quality_composite | < 5.0 | Self-referral к Scout |
| consecutive_low | ≥ 2 | Self-referral к Scout |
| critic_score | < 7/10 | Доработка агентом |
| user_score | < 3/5 | Meta-Agent меняет pipeline |
