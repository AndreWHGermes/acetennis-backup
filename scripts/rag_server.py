#!/usr/bin/env python3
"""RAG Memory Server для Бизнес-Машины.
HTTP API для добавления документов и поиска по смыслу.
Хранит векторную БД в /opt/data/rag/chroma_db
Использует paraphrase-multilingual-MiniLM-L12-v2 (понимает русский, 384 вектора)
"""

import json
import os
import sys
import uuid
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import urllib.parse

RAG_DIR = Path("/opt/data/rag")
CHROMA_DIR = RAG_DIR / "chroma_db"
DOCUMENTS_DIR = RAG_DIR / "documents"
HOST = "0.0.0.0"
PORT = 8769

# Глобальные объекты
collection = None
model = None


def init_rag():
    """Поднять sentence_transformers + ChromaDB."""
    global collection, model

    from sentence_transformers import SentenceTransformer
    print(f"[rag] Loading model: paraphrase-multilingual-MiniLM-L12-v2 ...")
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    print(f"[rag] Model dimension: {model.get_embedding_dimension()}")

    import chromadb
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(
        name="business_machine",
        metadata={"hnsw:space": "cosine"}
    )
    print(f"[rag] Ready! Collection has {collection.count()} chunks.")


def chunk_text(text, chunk_size=512, overlap=64):
    """Разбить текст на куски с перекрытием."""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk:
            chunks.append(chunk)
        i += chunk_size - overlap
    return chunks


def add_document(filepath):
    """Загрузить файл и добавить его куски в векторную БД."""
    path = Path(filepath)
    if not path.exists():
        return {"error": f"File not found: {filepath}"}

    text = path.read_text(encoding="utf-8", errors="replace")
    chunks = chunk_text(text)
    doc_name = path.name

    # Удалим старые чанки этого документа
    existing = collection.get(where={"source": doc_name})
    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    batch_size = 100
    added = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        ids = [f"{doc_name}_{i + j}" for j in range(len(batch))]
        metadatas = [{"source": doc_name, "chunk": i + j} for j in range(len(batch))]
        embeddings = model.encode(batch, show_progress_bar=False).tolist()
        collection.add(
            ids=ids,
            documents=batch,
            embeddings=embeddings,
            metadatas=metadatas
        )
        added += len(batch)

    print(f"[rag] Added {added} chunks from {doc_name}")
    return {"added": added, "source": doc_name, "total": collection.count()}


def add_directory(dirpath):
    """Загрузить все текстовые файлы из папки."""
    path = Path(dirpath)
    results = []
    for f in sorted(path.glob("*")):
        if f.suffix in (".txt", ".md", ".json", ".html", ".py", ".sh",
                       ".yaml", ".yml", ".toml", ".cfg", ".conf",
                       ".csv", ".xml", ".log"):
            res = add_document(f)
            results.append(res)
    return results


def search_documents(query, n_results=5):
    """Поиск по смыслу."""
    if collection.count() == 0:
        return {"results": [], "total": 0}

    query_emb = model.encode([query], show_progress_bar=False).tolist()
    results = collection.query(query_embeddings=query_emb, n_results=n_results)

    hits = []
    for i in range(len(results["ids"][0])):
        hits.append({
            "id": results["ids"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "score": round(1 - results["distances"][0][i], 3),
            "text": results["documents"][0][i][:300] + "..."
        })

    return {"results": hits, "total": collection.count()}


def status():
    """Статус хранилища."""
    return {
        "total_chunks": collection.count(),
        "model": "paraphrase-multilingual-MiniLM-L12-v2",
        "dimension": model.get_embedding_dimension(),
        "chroma_dir": str(CHROMA_DIR),
        "documents_dir": str(DOCUMENTS_DIR)
    }


class RAGHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/status":
            self.send_json(status())
        elif self.path.startswith("/search?q="):
            query = self.path.split("?q=", 1)[1]
            query = urllib.parse.unquote(query)
            self.send_json(search_documents(query))
        else:
            self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        try:
            data = json.loads(body)
        except:
            data = {}

        if self.path == "/add":
            if "file" in data:
                res = add_document(data["file"])
                self.send_json(res)
            elif "directory" in data:
                res = add_directory(data["directory"])
                self.send_json({"results": res})
            elif "text" in data:
                doc_name = data.get("name", f"inline_{uuid.uuid4().hex[:8]}.txt")
                tmp_path = DOCUMENTS_DIR / doc_name
                DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
                tmp_path.write_text(data["text"], encoding="utf-8")
                res = add_document(tmp_path)
                self.send_json(res)
            else:
                self.send_json({"error": "need 'file', 'directory' or 'text'"}, 400)
        elif self.path == "/delete":
            if "source" in data:
                existing = collection.get(where={"source": data["source"]})
                if existing["ids"]:
                    collection.delete(ids=existing["ids"])
                self.send_json({"deleted": len(existing["ids"]), "source": data["source"]})
            else:
                self.send_json({"error": "need 'source'"}, 400)
        else:
            self.send_json({"error": "not found"}, 404)

    def send_json(self, data, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))

    def log_message(self, format, *args):
        print(f"[rag] {self.client_address[0]} - {format % args}")


def main():
    print(f"[rag] Starting RAG Memory Server on {HOST}:{PORT}")
    print(f"[rag] Documents dir: {DOCUMENTS_DIR}")
    print(f"[rag] ChromaDB dir: {CHROMA_DIR}")
    init_rag()
    server = HTTPServer((HOST, PORT), RAGHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("[rag] Stopped.")


if __name__ == "__main__":
    main()
