# Wikimedia Commons — Photo Search with Cyrillic Encoding

Finding free-license photos for Russian-language locations on Wikimedia Commons.

## Direct File Lookup

When you know the exact file name (from Yandex Images, Wikipedia, etc.):

```python
import urllib.parse, json, subprocess

title = "File:Графский склон и вход в пещеру.jpg"
encoded = urllib.parse.quote(title, safe='')
r = subprocess.run(['curl', '-s',
    f'https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&titles={encoded}&prop=imageinfo&iiprop=url'],
    capture_output=True, text=True)
d = json.loads(r.stdout)
for p in d['query']['pages'].values():
    url = p.get('imageinfo',[{}])[0].get('url')
    if url: print(url)
```

**⚠️ Critical:** Do NOT use shell escaping for Cyrillic titles — it fails silently with
empty results. Always use Python's `urllib.parse.quote()` for proper URL-encoding of
Unicode characters.

## Searching for Photos

```python
import urllib.parse, json, urllib.request

query = "Саблинские пещеры"
sq = urllib.parse.quote(query)
url = f"https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&list=search&srsearch={sq}&srnamespace=6&srlimit=10"
req = urllib.request.Request(url, headers={'User-Agent': 'Hermes/1.0'})
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read())
    for f in data['query']['search']:
        print(f['title'])
```

## Rate Limiting

Wikimedia returns HTTP 429 after ~10 rapid requests. Space calls by 1+ second.
For batch lookups, use a single search query rather than many individual file lookups.

## Finding Photos via Yandex Images

When Commons search returns nothing, search Yandex Images for results that include
Wikimedia Commons files (they'll be marked "File:... - Wikimedia Commons" in results).
Open the Commons file page, then use `action=query&prop=imageinfo&iiprop=url` to get
the direct `upload.wikimedia.org/...` URL — this URL is stable and hotlinkable.

## Common Pitfall

Shell-based approaches fail for Cyrillic:
```bash
# WRONG — silently returns nothing
curl -s "https://commons.wikimedia.org/...?titles=File:Графский_склон.jpg"
```
The `Г` etc. are not properly percent-encoded by bash. Use Python.
