#!/usr/bin/env python3
"""
weekly-self-review.py — Еженедельный отчёт «Чему научились агенты»
===============================================================
Запускается по cron раз в неделю (ПН 10:00).
Собирает уроки всех агентов, формирует отчёт и отправляет в Telegram.
"""

import json, subprocess, sys
from datetime import datetime

RATING_TOOL = "/opt/data/tools/rating-system.py"

def run_rating(args_list):
    result = subprocess.run(
        [RATING_TOOL] + args_list,
        capture_output=True, text=True, timeout=30
    )
    return json.loads(result.stdout)

def main():
    # Получаем weekly review
    review = run_rating(["--action", "weekly_review", "--json"])
    report = review.get("report", [])
    
    if not report:
        print("ℹ️ На этой неделе уроков нет. Все молодцы!")
        return
    
    # Формируем отчёт
    lines = []
    lines.append("📚 **Weekly Self-Review**")
    lines.append(f"Агенты отчитались: {len(report)}\n")
    
    for agent in sorted(report, key=lambda a: a.get("quality_composite", 0)):
        name = agent["name"]
        quality = agent.get("quality_composite", "—")
        total = agent["total_lessons"]
        applied = agent["applied"]
        pending = agent["pending"]
        
        lines.append(f"**{name}**")
        lines.append(f"  Quality: {quality} | Уроков: {total} | Применено: {applied} | В очереди: {pending}")
        
        for lesson in agent.get("lessons", []):
            score = lesson.get("critic_score", "—")
            task = lesson.get("task", "—")
            lesson_text = lesson.get("lesson", "—")
            applied_icon = "✅" if lesson.get("applied_next_time") else "⏳"
            lines.append(f"  {applied_icon} «{lesson_text}» (задача: {task}, оценка: {score})")
        
        lines.append("")
    
    # Добавляем рекомендацию если есть нерешённые уроки
    all_pending = sum(a.get("pending", 0) for a in report)
    if all_pending > 0:
        lines.append(f"⚠️ {all_pending} уроков ещё не применены. Обратитесь к Keeper для консультации.")
    
    # Выводим для отправки в Telegram
    output = "\n".join(lines)
    print(output)
    
    # Сохраняем в файл для cron
    with open(f"/opt/data/logs/weekly-review-{datetime.now().strftime('%Y-%m-%d')}.md", 'w') as f:
        f.write(output)
    
    print(f"\n📁 Отчёт сохранён: weekly-review-{datetime.now().strftime('%Y-%m-%d')}.md")

if __name__ == "__main__":
    main()
