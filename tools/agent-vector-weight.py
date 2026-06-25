#!/usr/bin/env python3
"""
agent-vector-weight.py — Взвешивание агентов через TF-IDF вектора
Без LLM, бесплатно, за миллисекунды.

Алгоритм:
1. Каждый агент → его «вектор компетенций» из SOUL.md + название + роли
2. Сообщение пользователя → векторизуется через TF-IDF
3. Косинусная близость между сообщением и каждым агентом = вес
4. Stage Lead = агент с максимальным весом
5. Critic + Synthesizer = сквозные (×1.2)
"""

import json, sys, os, re, math
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# === КОНФИГУРАЦИЯ ===
PROFILES_DIR = "/opt/data/profiles"
TOPICS_DIR = "/opt/data/topics"

# === АГЕНТЫ И ИХ ОПИСАНИЯ ===
# Ключевые слова для каждого агента (из SOUL.md + роли + ответственность)
AGENTS = {
    "business-assistant": {
        "name": "🤵 Бизнес Ассистент",
        "emoji": "🤵",
        "keywords": [
            "бизнес", "план", "стратегия", "целевая аудитория", "ЦА", "продукт",
            "качество", "стандарт", "планирование", "project management", "PM",
            "бизнес-цель", "требования", "бизнес-план", "контент-стратегия",
            "маркетинг", "продажи", "конверсия", "воронка", "лидогенерация",
            "заработок", "деньги", "прибыль", "окупаемость", "ROI",
            "клиент", "потребности", "ниша", "рынок", "исследование рынка"
        ]
    },
    "scout": {
        "name": "🔍 Scout",
        "emoji": "🔍",
        "keywords": [
            "исследование", "поиск", "найти", "конкуренты", "анализ конкурентов",
            "данные", "информация", "инструменты", "технологии", "обзор",
            "сравнение", "цены", "стоимость", "референсы", "примеры",
            "browser", "web", "сайты", "ссылки", "источники",
            "мониторинг", "скаут", "разведка", "recon", "discovery",
            "собрать", "найди", "посмотри", "изучи"
        ]
    },
    "rlm-analyst": {
        "name": "🔬 RLM Analyst",
        "emoji": "🔬",
        "keywords": [
            "анализ", "аналитика", "RLM", "структура", "архитектура",
            "данные", "статистика", "экономика", "расчёт", "метрики",
            "KPI", "показатели", "числа", "цифры", "бюджет",
            "дашборд", "отчёт", "risk", "риски", "оценка",
            "системный", "процесс", "логика", "схема", "модель"
        ]
    },
    "designer": {
        "name": "🎨 Designer",
        "emoji": "🎨",
        "keywords": [
            "дизайн", "макет", "прототип", "UI", "UX", "интерфейс",
            "стиль", "цвет", "шрифт", "типографика", "bento",
            "grid", "сетка", "адаптив", "mobile", "responsive",
            "визуал", "графика", "иконка", "изображение", "картинка",
            "layout", "wireframe", "moodboard", "композиция",
            "красиво", "современно", "минимализм", "тёмная тема",
            "светлая", "акцент", "палитра", "цветовая схема",
            "дизайн лендинга", "дизайн сайта", "внешний вид",
            "современный дизайн", "мокап"
        ]
    },
    "copywriter": {
        "name": "✍️ Copywriter",
        "emoji": "✍️",
        "keywords": [
            "текст", "копирайтинг", "контент", "статья", "написать",
            "заголовок", "CTA", "описание", "SEO", "ключевые слова",
            "blog", "блог", "пост", "райтинг", "редактура",
            "tone of voice", "ToV", "стилистика", "язык",
            "лендинг", "продающий", "убеждение", "тексты для сайта",
            "слово", "фраза", "слоган", "message"
        ]
    },
    "chief-programmer": {
        "name": "👨‍Chief Programmer",
        "emoji": "👨‍💻",
        "keywords": [
            "код", "программирование", "разработка", "вёрстка кода", "frontend",
            "backend", "HTML", "CSS", "JavaScript", "Python", "PHP",
            "реализация", "сделать сайт", "сверстать",
            "баг", "фикс", "исправить", "починить", "отладка",
            "функция", "модуль", "API", "интеграция", "деплой",
            "github", "git", "репозиторий", "Cloud Code",
            "кнопка", "форма", "отправка", "валидация", "скрипт",
            "запрограммировать", "написать код", "запустить"
        ]
    },
    "critic": {
        "name": "🎯 Critic",
        "emoji": "🎯",
        "keywords": [
            "ревью", "проверка", "качество", "критика", "оценка",
            "баги", "ошибки", "проблемы", "недостатки", "улучшение",
            "тест", "QA", "контроль", "валидация", "стандарты",
            "10 баллов", "скриншот", "консоль", "ошибки в консоли",
            "адаптивность", "доступность", "читаемость", "контраст",
            "доработка", "исправление"
        ]
    },
    "synthesizer": {
        "name": "🧩 Synthesizer",
        "emoji": "🧩",
        "keywords": [
            "сборка", "синтез", "объединить", "интеграция", "свести",
            "собрать", "финальный", "результат", "итог", "резюме",
            "документ", "отчёт", "сводка", "гармонизация", "целостность",
            "пайплайн", "конвейер", "процесс", "этап", "последовательность",
            "модерация", "консенсус", "голосование", "мнение"
        ]
    },
    "keeper": {
        "name": "📜 Keeper",
        "emoji": "📜",
        "keywords": [
            "бэкап", "backup", "сохранение", "архив", "хранитель",
            "лог", "логирование", "мониторинг", "отчёт", "дашборд",
            "восстановление", "recovery", "snapshot", "копия",
            "безопасность", "состояние", "state", "проверка"
        ]
    },
    "master-keys": {
        "name": "🔑 Master Keys",
        "emoji": "🔑",
        "keywords": [
            "ключ", "key", "token", "API", "пароль", "доступ",
            "авторизация", "auth", "credentials", "vault",
            "шифрование", "безопасность", "verify", "верификация"
        ]
    }
}


def preprocess_text(text):
    """Очистка текста: нижний регистр, удаление спецсимволов."""
    text = text.lower()
    text = re.sub(r'[^а-яёa-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def load_agent_keywords():
    """Загружает ключевые слова агентов + расширяет из SOUL.md если доступно."""
    documents = []
    agent_names = []
    
    for agent_id, info in AGENTS.items():
        # Основные ключевые слова
        text = " ".join(info["keywords"])
        
        # Пытаемся загрузить SOUL.md для дополнительного контекста
        soul_path = os.path.join(PROFILES_DIR, agent_id, "SOUL.md")
        if os.path.exists(soul_path):
            with open(soul_path) as f:
                soul_text = f.read()
                text += " " + preprocess_text(soul_text)
        
        documents.append(text)
        agent_names.append(agent_id)
    
    return agent_names, documents


def compute_weights(user_message, agent_names, documents, vectorizer=None):
    """
    Вычисляет веса агентов на основе TF-IDF косинусной близости.
    
    Returns: dict {agent_id: {name, emoji, weight, role}}
    """
    # Предобработка сообщения
    processed_msg = preprocess_text(user_message)
    
    # TF-IDF векторизация
    if vectorizer is None:
        # Добавляем стоп-слова
        stop_words = ['это', 'что', 'как', 'для', 'все', 'или', 'на', 'по', 'не', 
                       'да', 'нет', 'уже', 'ещё', 'быть', 'иметь', 'мочь', 'если',
                       'то', 'от', 'об', 'из', 'к', 'с', 'за', 'о', 'до', 'при',
                       'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'of', 'and']
        vectorizer = TfidfVectorizer(stop_words=stop_words, max_features=1000)
    
    # Все документы + сообщение пользователя
    all_texts = documents + [processed_msg]
    tfidf_matrix = vectorizer.fit_transform(all_texts)
    
    # Векторы агентов и вектор сообщения
    agent_vectors = tfidf_matrix[:-1]
    msg_vector = tfidf_matrix[-1]
    
    # Косинусная близость
    similarities = cosine_similarity(msg_vector, agent_vectors).flatten()
    
    # Нормализация весов 0-100
    max_sim = similarities.max()
    if max_sim > 0:
        weights = (similarities / max_sim * 100).round(1)
    else:
        weights = np.zeros_like(similarities)
    
    # Сборка результата
    result = {}
    for i, agent_id in enumerate(agent_names):
        weight = float(weights[i])
        info = AGENTS[agent_id]
        
        # Сквозной бонус: Critic + Synthesizer всегда ×1.2
        base_weight = weight
        bonus = 1.0
        if agent_id in ["critic", "synthesizer"]:
            bonus = 1.2
            weight = round(weight * bonus, 1)
        
        # Определяем роль
        role = "участник"
        if agent_id in ["critic", "synthesizer"]:
            if weight >= 30:
                role = "сквозной"
            else:
                role = "сквозной(ожидает)"
        elif weight >= 70:
            role = "активный"
        elif weight >= 40:
            role = "ожидает"
        else:
            role = "спит"
        
        result[agent_id] = {
            "name": info["name"],
            "emoji": info["emoji"],
            "weight": weight,
            "base_weight": base_weight,
            "bonus": bonus,
            "role": role,
            "similarity": float(similarities[i])
        }
    
    return result, vectorizer


def build_pipeline(result):
    """
    Строит pipeline на основе весов.
    Stage Lead = агент с макс весом (> 70).
    Critic + Synthesizer = сквозные.
    """
    # Сортируем по весу
    sorted_agents = sorted(result.items(), key=lambda x: x[1]["weight"], reverse=True)
    
    # Stage Lead
    lead = None
    lead_weight = 0
    for agent_id, info in sorted_agents:
        if info["role"] == "активный" and info["weight"] > lead_weight:
            if agent_id not in ["critic", "synthesizer"]:
                lead = agent_id
                lead_weight = info["weight"]
    
    # Определяем тип работы по Lead
    work_type = "mixed"
    if lead:
        work_type = {
            "scout": "research",
            "rlm-analyst": "analysis",
            "designer": "design",
            "copywriter": "copy",
            "chief-programmer": "code",
            "business-assistant": "planning"
        }.get(lead, "mixed")
    
    # Сквозные агенты — всегда в pipeline
    always_on = ["critic", "synthesizer"]
    
    pipeline = []
    
    # Типовые pipelines по типу работы
    pipeline_map = {
        "research": ["business-assistant", "scout", "rlm-analyst"],
        "analysis": ["rlm-analyst"],
        "design": ["business-assistant", "designer"],
        "copy": ["business-assistant", "copywriter"],
        "code": ["chief-programmer"],
        "planning": ["business-assistant", "scout", "rlm-analyst"],
        "mixed": ["business-assistant", "scout", "rlm-analyst", "designer", "copywriter", "chief-programmer"]
    }
    
    # Получаем базовый pipeline
    base_pipeline = pipeline_map.get(work_type, pipeline_map["mixed"])
    
    # Добавляем только активных/ожидающих агентов в порядке их pipeline
    ordered_pipeline = [a for a in base_pipeline if a in [x[0] for x in sorted_agents if x[1]["role"] in ["активный", "ожидает", "сквозной", "сквозной(ожидает)"]]]
    
    # Добавляем сквозных в конец
    for a in always_on:
        if a not in ordered_pipeline and a in result:
            ordered_pipeline.append(a)
    
    return {
        "lead": lead,
        "lead_weight": lead_weight,
        "work_type": work_type,
        "pipeline": pipeline_map.get(work_type, pipeline_map["mixed"]),
        "active": [a for a, i in result.items() if i["role"] in ["активный", "ожидает"]],
        "sleeping": [a for a, i in result.items() if i["role"] == "спит"]
    }


def main():
    """Точка входа: берёт сообщение из аргумента или stdin."""
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
    else:
        message = sys.stdin.read().strip()
    
    if not message:
        print(json.dumps({"error": "Нет сообщения"}, ensure_ascii=False))
        sys.exit(1)
    
    # Загружаем ключевые слова агентов
    agent_names, documents = load_agent_keywords()
    
    # Вычисляем веса (без LLM, только TF-IDF + cosine)
    result, vectorizer = compute_weights(message, agent_names, documents)
    
    # Строим pipeline
    pipeline = build_pipeline(result)
    
    # Собираем вывод
    output = {
        "message": message,
        "weights": result,
        "pipeline": pipeline
    }
    
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
