# HTML Dashboard Generation for Product Analysis

When you have a SQLite database of 300+ products and need to present it visually:

## Architecture

1. Export data from SQLite → JSON
2. Generate self-contained HTML page with: filters, grouping, color-coded ratings, sortable columns
3. Serve via Apache at port 8094 (copy to host, fix permissions)

## Key Patterns

### Data Export
```python
conn = sqlite3.connect('products.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()
c.execute('SELECT * FROM products ORDER BY rating DESC')
rows = [dict(r) for r in c.fetchall()]
with open('data.json', 'w') as f:
    json.dump(rows, f, ensure_ascii=False, default=str)
```

### HTML Structure
- Single `index.html` with inline CSS + JS
- Loads data via `fetch('data.json')`
- Group by category with collapsible sections
- Sort by rating within each category
- Filters: category dropdown, priority selector, text search

### Visual Design (Dark Theme)

For maximum readability with 300+ products, use a dark theme with color-coded indicators:

```css
:root {
  --bg: #0f0f1a;
  --card: #1a1a2e;
  --border: #2a2a4a;
  --text: #e0e0f0;
  --green: #00e676;
  --teal: #00bcd4;
  --amber: #ffc107;
  --orange: #ff9100;
  --red: #ff1744;
  --blue: #448aff;
}
```

### Required Features
- **Dashboard cards** at top: total products, avg rating, avg margin, recommendations breakdown
- **Color-coded priority badges** (⭐ 8.5 = green, ⭐ 7.0 = teal, ⭐ 6.0 = amber, ⭐ 4.0 = orange, <4 = red)
- **Recommendation badges**: `★ Выводить` (green), `✓ Выводить` (teal), `⚠ Осторожно` (amber), `✗ Не выводить` (red)
- **Visual score bars**: small progress bars (60px) for competition_score and roi_score
- **Margin percentages**: green >33%, amber 28-33%, red <28%
- **Competitor counts**: green <3K, amber 3K-10K, red >10K
- **Filter by recommendation**: 4 levels (Выводить ★ / Выводить / С осторожностью / Не выводить)
- **Sort options**: by rating ↓↑, by margin, by competition, by ROI
- **Category grouping** with collapsible headers showing avg rating badge
- **Search** by model number, name, subcategory

### Data Columns to Include
| Column | Display | Notes |
|--------|---------|-------|
| model | Monospace font, blue color | Use with color suffix decode (see SKILL.md) |
| category/subcategory | Grouped | Sort categories by avg rating desc |
| cost_price_rub | Formatted currency | — |
| total_costs_wb_rub | Formatted currency | Полные затраты |
| target_price_wb | Bold, formatted currency | Целевая цена |
| net_margin_wb_pct | Color-coded percentage | >33% green, 28-33% amber, <28% red |
| net_margin_ozon_pct | Color-coded percentage | Same scheme |
| competitors_wb_count | Formatted integer | Color: <3K green, 3K-10K amber, >10K red |
| competition_score | Visual bar (0-10) | 60px progress bar + value |
| roi_score | Visual bar (0-10) | 60px progress bar + value |
| demand_score | Integer (0-10) | Optional in tooltip |
| rating | Star badge with color | 0-10 scale, color-coded |
| recommendation | Colored text badge | ★ Выводить / ✓ Выводить / ⚠ Осторожно / ✗ Не выводить |

### Serving

**Target: `builder` Docker container** (nginx, port 8094, web root `/var/www/html/`):

Files must be deployed to the `builder` Docker container on the host machine.

```bash
# Step 1: SSH to host
ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@172.17.0.1

# Step 2: Copy files via base64 (preferred for large files)
# From the Hermes container, pipe base64-encoded content to the host
cat index.html | base64 -w0 | ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 "
cat > /tmp/file_b64.txt
base64 -d /tmp/file_b64.txt | docker exec -i builder sh -c 'cat > /var/www/html/index.html'
echo 'Done:'
docker exec builder stat -c '%s %y' /var/www/html/index.html
rm -f /tmp/file_b64.txt
"
```

The URL will be: `http://91.132.57.16:8094/filename`

**Legacy path (Apache on host, now deprecated):**
```bash
scp -i ~/.ssh/id_ed25519 data.json index.html root@91.132.57.16:/opt/data/builder/
ssh root@91.132.57.16 "chown www-data:www-data /opt/data/builder/*.html /opt/data/builder/*.json && chmod 644 /opt/data/builder/*.html /opt/data/builder/*.json"
```

### Rating System Weaknesses (from BACHLI analysis)
- Using only 40% of scale (4.8-6.8 out of 10) — needs normalization
- No competition weighting — categories with 0 sellers get same score as saturated ones
- No absolute margin (₽) — 30% of 8,000₽ ≠ 30% of 1,000₽
- Opaque formula — weights not documented
- Volume/weight (48% empty) skews logistics scores
