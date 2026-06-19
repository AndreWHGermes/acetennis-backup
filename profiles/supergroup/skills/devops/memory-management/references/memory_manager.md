# memory_manager.py — ChromaDB Memory Manager

## Location

`/opt/data/memory_manager.py`

## Python Environment

Must use: `/opt/data/silero-env/bin/python3` (ChromaDB installed there)

## Commands

```bash
# Search all collections
/opt/data/silero-env/bin/python3 /opt/data/memory_manager.py search "query text"

# Search specific collection
/opt/data/silero-env/bin/python3 /opt/data/memory_manager.py search tennis "booking bot"

# Save to collection
/opt/data/silero-env/bin/python3 /opt/data/memory_manager.py save tennis "New fact about tennis CRM"

# List all entries in a collection
/opt/data/silero-env/bin/python3 /opt/data/memory_manager.py list tennis

# List all collections
/opt/data/silero-env/bin/python3 /opt/data/memory_manager.py list
```

## Direct Python API (for execute_code)

```python
import chromadb

client = chromadb.PersistentClient(path="/opt/data/chroma_db")

# Get or create collection
col = client.get_or_create_collection("tennis")

# Add entry
col.add(
    documents=["Client booked court 3 for Tuesday 18:00"],
    ids=["tennis_001"],
    metadatas={"type": "booking", "date": "2026-05-31"}
)

# Search
results = col.query(query_texts=["Tuesday booking"], n_results=5)
for doc, dist in zip(results['documents'][0], results['distances'][0]):
    print(f"[{dist:.3f}] {doc}")

# Count entries
print(col.count())

# Delete by ID
col.delete(ids=["tennis_001"])
```

## Collections

| Collection | Domain |
|-----------|--------|
| `general` | User profile, server config, API keys |
| `ladders` | Staircase sales business |
| `marketplace` | WB/Ozon marketplace automation |
| `tennis` | Tennis club CRM and booking |
| `websites` | MVP site builder / campaigns |
| `china` | Chinese supplier partnerships |

## DB Disk Location

`/opt/data/chroma_db/` — persistent, survives container restarts.

## Embedding Model

ChromaDB uses a built-in default embedding function (no separate model download needed).
