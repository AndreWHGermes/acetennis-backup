import sqlite3, json, os

conn = sqlite3.connect('/opt/data/bachli_products.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Export all data as JSON for the HTML page
c.execute("SELECT * FROM products WHERE is_large_format = 0 ORDER BY rating DESC")
rows = [dict(row) for row in c.fetchall()]
conn.close()

# Save as JSON
with open('/opt/data/bachli_all_data.json', 'w', encoding='utf-8') as f:
    json.dump(rows, f, ensure_ascii=False, default=str)

print(f"Exported {len(rows)} products to JSON")
print(f"File: /opt/data/bachli_all_data.json")

# Summary stats
cats = {}
for r in rows:
    cat = r['category'].split('(')[0].strip() if r['category'] else 'Other'
    if cat not in cats:
        cats[cat] = {'count': 0, 'ratings': [], 'margins': []}
    cats[cat]['count'] += 1
    if r['rating']:
        cats[cat]['ratings'].append(r['rating'])
    if r['net_margin_wb_pct']:
        cats[cat]['margins'].append(r['net_margin_wb_pct'])

print("\n=== DATA SUMMARY ===")
for cat, data in cats.items():
    avg_r = sum(data['ratings'])/len(data['ratings']) if data['ratings'] else 0
    avg_m = sum(data['margins'])/len(data['margins']) if data['margins'] else 0
    print(f"  {cat:35s} | {data['count']:3d} шт | рейтинг {avg_r:.1f} | маржа {avg_m:.1f}%")
