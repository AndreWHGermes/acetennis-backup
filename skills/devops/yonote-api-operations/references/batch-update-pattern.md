# Batch update pattern: write JSON files, curl with token-file

A proven workflow for updating multiple Yonote docs with Russian markdown content, avoiding all shell escaping and secret redactor issues.

## Workflow

```
1. Write token to a separate file (bash terminal)
2. Write each JSON payload to its own file (write_file)
3. Iterate via TOK=$(cat /opt/data/.yontok) && curl ... -d @file
4. Verify via verify script that reads token from file
5. Clean up temporary files
```

## Step 1: Token file

```bash
echo -n 'raw-token-string-here' > /opt/data/.yontok
```

Use a standalone `terminal()` call — don't mix with other commands. The token never appears in Python code strings, so the secret redactor can't touch it.

## Step 2: JSON payload files

Use `write_file` to create one JSON file per document:

```json
{"id": "<document-uuid>", "text": "markdown content with\n\nRussian text and tables\n\n| col1 | col2 |\n|---|---|\n| val | val |", "publish": true}
```

Note: `"publish": true` is required — without it updates become invisible drafts.

## Step 3: Update via curl

```bash
TOK=$(cat /opt/data/.yontok) && \
curl -s -X POST "https://expobaza.yonote.ru/api/documents.update" \
  -H "Authorization: Bearer $TOK" \
  -H "Content-Type: application/json" \
  -d @/opt/data/update_doc1.json | head -c 200
```

The `head -c 200` gives a quick sanity check without needing Python pipe escaping. Success looks like `{"data":{"id":"uuid-here",...}}`.

## Step 4: Verify

Write a small Python script that reads the token from the token file and checks revision/updatedAt:

```python
import json, urllib.request

API = "https://expobaza.yonote.ru/api"
with open("/opt/data/.yontok") as f:
    TOK = f.read().strip()
AUTH=*** {TOK}"

doc_ids = ["uuid1", "uuid2"]
for did in doc_ids:
    req = urllib.request.Request(f"{API}/documents.info",
        data=json.dumps({"id": did}).encode(),
        headers={"Authorization": AUTH, "Content-Type": "application/json"})
    d = json.loads(urllib.request.urlopen(req).read()).get("data", {})
    print(f"rev={d.get('revision')} updated={d.get('updatedAt','')[:10]}")
```

Only check revision count and `updatedAt` date here — `documents.info` (even POST) may return empty text. For text content verification, use `documents.search` instead.

## Step 5: Cleanup

```bash
rm -f /opt/data/.yontok /opt/data/update_doc*.json /opt/data/verify_*.py
```

## Pitfalls

- **Do NOT** write the token string literally in `write_file` or `execute_code` — the redactor corrupts it.
- **Do NOT** pipe curl to inline Python with f-strings in bash — the nested escaping produces syntax errors. Use a standalone `.py` file or `write_file` for verification scripts.
- **`documents.info` via POST is unreliable for text** — always use `documents.search` if you need to confirm content.
- **Document titles with emoji prefixes** create duplicates in search results. Always pick the plain title (no emoji) with the highest revision number — that's the actively maintained version.
- **Revision tracking**: expect `revision` to increment by exactly 1 on each successful update. If it stays the same, the update was silently ignored (check `"publish": true`).
