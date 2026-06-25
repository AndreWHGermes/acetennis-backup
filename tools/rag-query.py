#!/usr/bin/env python3
"""RAG Query Tool — поиск знаний по смыслу.
Использование:
  python3 rag-query.py "текст запроса"
  python3 rag-query.py "текст запроса" --json   # сырой JSON
  python3 rag-query.py "текст запроса" --top 3   # топ-N результатов

Пример:
  python3 rag-query.py "как проверять дизайн сайта"
  python3 rag-query.py "стандарт качества для Critic"
"""

import json
import sys
import urllib.request
import urllib.parse

RAG_URL = "http://localhost:8769"

def search(query: str, top_n: int = 5):
    url = f"{RAG_URL}/search?q={urllib.parse.quote(query)}&n_results={top_n}"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        return {"error": str(e), "results": []}

def main():
    args = sys.argv[1:]
    if not args:
        print("Использование: python3 rag-query.py <запрос> [--json] [--top N]")
        sys.exit(1)

    # Парсим аргументы
    query_parts = []
    top_n = 5
    raw_json = False

    i = 0
    while i < len(args):
        if args[i] == "--json":
            raw_json = True
        elif args[i] == "--top" and i + 1 < len(args):
            try:
                top_n = int(args[i + 1])
                i += 1
            except ValueError:
                query_parts.append(args[i])
        else:
            query_parts.append(args[i])
        i += 1

    query = " ".join(query_parts)
    result = search(query, top_n)

    if raw_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if "error" in result:
        print(f"❌ Ошибка RAG: {result['error']}")
        return

    hits = result.get("results", [])
    total = result.get("total", 0)

    if not hits:
        print(f"📖 RAG: ничего не найдено (всего {total} чанков)")
        return

    print(f"📖 RAG: найдено {len(hits)} результатов (всего {total} чанков):")
    print()
    for i, hit in enumerate(hits, 1):
        source = hit.get("source", "?")
        score = hit.get("score", 0)
        text = hit.get("text", "")
        print(f"  {i}. [{source}] (сходство: {score:.2f})")
        print(f"     {text[:300]}...")
        print()

if __name__ == "__main__":
    main()
