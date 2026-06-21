# execute_code read_file → write_file Corruption Patterns

## Pattern 1: Line Number Prefix Embedding

### The Bug

When `read_file()` is called inside `execute_code`, the returned content includes **line number prefixes**:

```
1|<!DOCTYPE html>
2|<html lang="ru">
3|<head>
...
```

If you write this content back with `write_file()`, the line numbers become **part of the file**:

```html
1|<!DOCTYPE html>
2|<html lang="ru">
```

### Consequences

- **HTML**: Browser receives `1|<!DOCTYPE html>` — not a valid doctype. Renders as **plain text** (user sees raw source code with line numbers).
- **JavaScript**: `node --check` fails with syntax errors. All JS on the page dies silently — timer freezes at `--:--:--`, `onclick` handlers stop, Leaflet map never initialises.
- **Any structured format** (JSON, YAML, TOML): corrupted.

### Detection

```bash
# Check first bytes of file
head -1 /path/to/file | xxd | head -1
# If output starts with '00000000: 317c...' (ASCII '1|'), file is corrupted

# Check HTTP response
curl -s http://server/path | head -1
# Should be '<!DOCTYPE html>', NOT '1|<!DOCTYPE html>'
```

### Fix

```bash
# Strip line number prefixes
sed 's/^[0-9]*|//' corrupted.html > clean.html
```

Or in execute_code:
```python
import re
html = re.sub(r'^\d+\|', '', html, flags=re.MULTILINE)
html = html.lstrip('\n')
```

---

## Pattern 2: Silent Truncation (limit < actual lines)

### The Bug

`read_file(path, limit=N)` returns at most N lines. If the file has MORE than N lines, the extra lines are **silently dropped**. The `total_lines` field tells the truth, but if you don't check it, you write back a truncated file.

```python
r = read_file('/opt/data/file.html', limit=600)
# r['total_lines'] = 677 ← FILE HAS 677 LINES
# r['content'] has only 600 lines ← 77 LINES SILENTLY DROPPED
write_file('/opt/data/file.html', r['content'])
# File is now 77 lines shorter. JS at the end is gone.
```

### Consequences

- The end of the file is lost — often the closing `</script>`, `</body>`, `</html>` tags
- Inline JS blocks are cut off mid-function → `node --check` reports "Unexpected end of input"
- All JS on page fails silently

### Detection

```python
r = read_file('/path/to/file', limit=600)
if r['total_lines'] > 600:
    print(f"WARNING: File has {r['total_lines']} lines, only read 600!")
```

### Fix

Always check `total_lines` and use a limit large enough for the whole file:

```python
r = read_file('/path/to/file', limit=9999)  # Safe limit
```

---

## Pattern 3: Long Array/Data Truncation

### The Bug

When `read_file` returns content with very long lines (e.g., a JS array with 122 coordinate pairs), the long lines may be **silently truncated** in the returned content. There's no warning — the data just ends mid-array.

Example: `var driveCoords = [[59.671907,30.800409], ... [59.644105,30.803876]];` (~8800 chars on one line) gets truncated to ~8000 chars, dropping the last few coordinate pairs and the closing `];`.

### Consequences

- JS syntax errors from unbalanced brackets: `[` count ≠ `]` count
- `node --check` reports "Unexpected token" at the next statement
- All JS on page fails

### Detection

Count brackets after the read→write cycle:
```bash
python3 -c "
js = open('file.js').read()
print(f'[ {js.count(\"[\")} ] {js.count(\"]\")} diff={js.count(\"[\")-js.count(\"]\")}')
# Non-zero diff = truncated array
"
```

### Prevention

- Avoid putting large data arrays inline in JS. Fetch them via API or compute them.
- If you must inline, verify bracket balance after writing.
- Use `terminal()` to write large data blocks, not `write_file()` from execute_code.

---

## Preferred Approach: Avoid execute_code for file I/O

| Task | Better Tool |
|---|---|
| Read file | `read_file` (direct tool, no line numbers) |
| Edit file | `patch` (targeted, safe) |
| Write file | `write_file` (direct tool, no line numbers) |
| Transform content | `terminal` with `sed`/`python3 -c` |
| Complex logic with file ops | `terminal` running a Python script that reads/writes files itself |

Only use `execute_code` when you need 3+ tool calls WITH processing logic between them. For file transformations, `terminal` with a Python one-liner is safer than `execute_code` + `read_file` + `write_file`.
