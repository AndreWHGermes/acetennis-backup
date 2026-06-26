#!//opt/data/rag/.venv/bin/python3
"""
vector-vote.py — Векторное голосование агентов v2.0
===================================================
Запрос пользователя → вектор (fastembed, 384 dim)
→ сравнивается с векторами агентов (из их SOUL.md)
→ рейтинг 0-100 по косинусной близости

Без LLM, бесплатно, за миллисекунды.
Использует ту же модель, что и RAG-память.

Использование:
  python3 /opt/data/tools/vector-vote.py "текст задачи"
  python3 /opt/data/tools/vector-vote.py "текст задачи" --json
  python3 /opt/data/tools/vector-vote.py "текст задачи" --top 5
"""

import json, sys, os, pickle, re
from pathlib import Path
import numpy as np

def cosine_similarity(a, b):
    """Косинусная близость между матрицами."""
    a_norm = a / np.linalg.norm(a, axis=1, keepdims=True)
    b_norm = b / np.linalg.norm(b, axis=1, keepdims=True)
    return np.dot(a_norm, b_norm.T)

# === ПУТИ ===
PROFILES_DIR = "/opt/data/profiles"
CACHE_FILE = "/opt/data/tools/.agent_vectors_cache.pkl"
RAG_VENV = "/opt/data/rag/.venv/bin/python3"

# === АГЕНТЫ ===
AGENTS = {
    "business-assistant": {"name": "Бизнес Ассистент", "emoji": "🤵"},
    "scout": {"name": "Scout", "emoji": "🔍"},
    "rlm-analyst": {"name": "RLM Analyst", "emoji": "🔬"},
    "designer": {"name": "Designer", "emoji": "🎨"},
    "copywriter": {"name": "Copywriter", "emoji": "✍️"},
    "chief-programmer": {"name": "Chief Programmer", "emoji": "👨‍💻"},
    "critic": {"name": "Critic", "emoji": "🎯"},
    "synthesizer": {"name": "Synthesizer", "emoji": "🧩"},
    "keeper": {"name": "Keeper", "emoji": "📜"},
    "master-keys": {"name": "Master Keys", "emoji": "🔑"},
    "meta-agent": {"name": "Meta-Agent", "emoji": "🤖"},
    "growth-agent": {"name": "Growth Agent", "emoji": "📈"},
    "architect-agent": {"name": "Architect Agent", "emoji": "🏗️"},
    "image-artist": {"name": "Image Artist", "emoji": "🎭"},
}

def preprocess(text):
    """Очистка текста для лучшего эмбеддинга."""
    text = text.lower()
    text = re.sub(r'[^\w\s\nа-яё\-]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text[:10000]  # ограничение

def load_agent_texts():
    """Загружает тексты компетенций агентов из agent-vectors.json (чистые векторы навыков)."""
    vectors_file = os.path.join(os.path.dirname(__file__), "agent-vectors.json")
    with open(vectors_file) as f:
        profiles = json.load(f)
    
    texts = {}
    for agent_id, profile in profiles.items():
        if agent_id.startswith("_"):
            continue
        # Склеиваем все expertise в один текст + имя агента
        expertise_text = " ".join(profile.get("expertise", []))
        name = profile["name"]
        full_text = f"{name}: {expertise_text}"
        texts[agent_id] = preprocess(full_text)
    
    return texts

def get_embeddings(texts):
    """Вычисляет векторы через fastembed (та же модель, что в RAG)."""
    import subprocess
    import tempfile
    
    # Сохраняем тексты во временный JSON
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(texts, f, ensure_ascii=False)
        tmp_path = f.name
    
    # Вызываем fastembed через подпроцесс (изолированно)
    script = f"""
import json, sys
sys.path.insert(0, '/opt/data/rag/.venv/lib/python3.13/site-packages')
from fastembed import TextEmbedding
import numpy as np

with open('{tmp_path}') as f:
    texts = json.load(f)

embedder = TextEmbedding(model_name='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

result = {{}}
for agent_id, text in texts.items():
    if not text.strip():
        result[agent_id] = [0.0] * 384
    else:
        vec = list(embedder.embed([text]))[0]
        result[agent_id] = [float(x) for x in vec]

print(json.dumps(result))
"""
    
    proc = subprocess.run(
        [RAG_VENV, "-c", script],
        capture_output=True, text=True, timeout=120
    )
    
    # Чистим временный файл
    os.unlink(tmp_path)
    
    if proc.returncode != 0:
        raise RuntimeError(f"Embedding failed: {proc.stderr[:500]}")
    
    return json.loads(proc.stdout)

def get_cached_vectors():
    """Загружает/кэширует векторы агентов."""
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'rb') as f:
            cache = pickle.load(f)
        # Проверяем, не изменились ли SOUL.md
        cache_valid = True
        for agent_id in AGENTS:
            soul_path = os.path.join(PROFILES_DIR, agent_id, "SOUL.md")
            mtime = os.path.getmtime(soul_path) if os.path.exists(soul_path) else 0
            if cache.get("_mtimes", {}).get(agent_id) != mtime:
                cache_valid = False
                break
        if cache_valid:
            return cache["vectors"]
    
    # Кэш устарел — пересчитываем
    print("⚙️ Пересчитываю векторы агентов...", file=sys.stderr)
    texts = load_agent_texts()
    vectors = get_embeddings(texts)
    
    # Сохраняем mtime для инвалидации кэша
    mtimes = {}
    for agent_id in AGENTS:
        soul_path = os.path.join(PROFILES_DIR, agent_id, "SOUL.md")
        mtimes[agent_id] = os.path.getmtime(soul_path) if os.path.exists(soul_path) else 0
    
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, 'wb') as f:
        pickle.dump({"vectors": vectors, "_mtimes": mtimes}, f)
    
    return vectors

def vector_vote(query, top_n=None):
    """Главная функция: запрос → вектор → сравнение с агентами → рейтинг."""
    # Получаем векторы агентов
    agent_vectors = get_cached_vectors()
    
    # Вектор запроса
    query_clean = preprocess(query)
    query_vectors = get_embeddings({"__query__": query_clean})
    query_vec = np.array([query_vectors["__query__"]])
    
    # Сравниваем с каждым агентом
    agent_ids = list(AGENTS.keys())
    agent_vecs = np.array([agent_vectors[aid] for aid in agent_ids])
    
    similarities = cosine_similarity(query_vec, agent_vecs).flatten()
    
    # Нормализация 0-100
    max_sim = similarities.max()
    if max_sim > 0:
        weights = (similarities / max_sim * 100).round(1)
    else:
        weights = np.zeros_like(similarities)
    
    # Результат
    result = []
    for i, agent_id in enumerate(agent_ids):
        info = AGENTS[agent_id]
        weight = float(weights[i])
        sim = float(similarities[i])
        
        # Определяем роль
        if agent_id in ["critic", "synthesizer"]:
            weight = round(weight * 1.2, 1)  # сквозной бонус
            role = "сквозной"
        elif weight >= 70:
            role = "активный"
        elif weight >= 40:
            role = "ожидает"
        else:
            role = "спит"
        
        result.append({
            "id": agent_id,
            "name": info["name"],
            "emoji": info["emoji"],
            "weight": weight,
            "similarity": sim,
            "role": role,
        })
    
    # Сортируем по весу
    result.sort(key=lambda x: -x["weight"])
    
    # Топ-N если нужно
    if top_n:
        result = result[:top_n]
    
    return result

def format_output(results, query):
    """Форматирует вывод для Telegram."""
    lines = [
        f"📊 Векторное голосование",
        f"┄ Запрос: {query[:100]}",
        f"┄ Модель: paraphrase-multilingual-MiniLM-L12-v2 (384 dim)",
        "",
    ]
    
    for r in results:
        bar = "█" * int(r["weight"] / 10) + "░" * (10 - int(r["weight"] / 10))
        lines.append(
            f"{r['emoji']} {r['name']:20s} {bar} {r['weight']:5.1f} ({r['role']})"
        )
    
    # Определяем лидера и pipeline
    if results:
        active = [r for r in results if r["weight"] >= 40 or r["role"] == "сквозной"]
        if active:
            leader = active[0]
            lines.append("")
            lines.append(f"🏆 Лидер: {leader['emoji']} {leader['name']} ({leader['weight']})")
            pipeline = " → ".join([f"{r['emoji']}{r['name'][:10]}" for r in active[:5]])
            lines.append(f"📋 Pipeline: {pipeline}...")
    
    return "\n".join(lines)

if __name__ == "__main__":
    args = sys.argv[1:]
    
    raw_json = "--json" in args
    top_n = None
    if "--top" in args:
        idx = args.index("--top")
        if idx + 1 < len(args):
            try:
                top_n = int(args[idx + 1])
            except ValueError:
                pass
    
    # Фильтруем флаги из запроса
    query_parts = [a for a in args if not a.startswith("--")]
    query = " ".join(query_parts)
    
    if not query:
        print("Использование: python3 vector-vote.py <запрос> [--json] [--top N]")
        sys.exit(1)
    
    results = vector_vote(query, top_n)
    
    if raw_json:
        print(json.dumps({"query": query, "results": results}, ensure_ascii=False, indent=2))
    else:
        print(format_output(results, query))
