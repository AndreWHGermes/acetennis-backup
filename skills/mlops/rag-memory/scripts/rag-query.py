#!/usr/bin/env python3
"""RAG Query Tool — semantic search across project knowledge.
Usage:
  python3 rag-query.py "your query"
  python3 rag-query.py "your query" --json      # raw JSON output
  python3 rag-query.py "your query" --top 3      # top N results
"""
import json, sys, urllib.request, urllib.parse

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
        print("Usage: python3 rag-query.py <query> [--json] [--top N]")
        sys.exit(1)

    query_parts, top_n, raw_json = [], 5, False
    i = 0
    while i < len(args):
        if args[i] == "--json":
            raw_json = True
        elif args[i] == "--top" and i + 1 < len(args):
            try: top_n = int(args[i+1]); i += 1
            except ValueError: query_parts.append(args[i])
        else:
            query_parts.append(args[i])
        i += 1

    query = " ".join(query_parts)
    result = search(query, top_n)

    if raw_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if "error" in result:
        print(f"RAG error: {result['error']}")
        return

    hits = result.get("results", [])
    total = result.get("total", 0)

    if not hits:
        print(f"RAG: nothing found ({total} chunks total)")
        return

    print(f"RAG: {len(hits)} results (from {total} chunks):\n")
    for i, hit in enumerate(hits, 1):
        source = hit.get("source", "?")
        score = hit.get("score", 0)
        text = hit.get("text", "")
        print(f"  {i}. [{source}] (relevance: {score:.2f})")
        print(f"     {text[:300]}...\n")

if __name__ == "__main__":
    main()
