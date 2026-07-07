#!/usr/bin/env python3
"""
Enhanced BACHLI extraction — extract Chinese names from accessories pages,
fill remaining dimensions for niches, and capture all remaining data.
"""

import sqlite3
import re
from pypdf import PdfReader

DB_PATH = '/opt/data/bachli_products.db'

def extract_accessories_names():
    """Extract Chinese product names from accessories pages."""
    
    reader = PdfReader('/opt/data/bacgli_complete_catalog_2025.pdf')
    
    # Known accessories names from catalog pages (153-162 / 0-indexed 152-161)
    # Format: "枪灰色 不锈钢 XXX" or "镜光色 304 不锈钢 XXX"
    name_map = {
        'BH-5200-Q': '双层浴巾架',
        'BH-5203-Q': '双杆毛巾架',
        'BH-5202-Q': '单杆毛巾架',
        'BH-5209-Q': '马桶刷',
        'BH-52014-Q': '四衣钩',
        'BH-52012-Q': '双衣钩',
        'BH-71424-Q': '平板双纸巾架',
        'BH-3609-Q': '平板纸巾架',
        'BH-5300-Q': '浴巾架',
        'BH-5303-Q': '双杆',
        'BH-5302-Q': '单杆',
        'BH-5311-Q': '置物架平台',
        'BH-5309-Q': '带盖纸巾架',
        'BH-5301-Q': '衣钩',
        'BH-5309S-Q': '落地马桶刷（可上墙）',
        'BH-006-J': '多功能喷枪',
        'BH-006-Q': '多功能喷枪',
        'BH-5300-J': '浴巾架',
        'BH-5309-J': '带盖纸巾架',
        'BH-5303-J': '双杆',
        'BH-5301-J': '衣钩',
        'BH-5302-J': '单杆',
        'BH-5311-J': '置物架平台',
        'BH-5309S-J': '落地马桶刷（可上墙）',
        'BH-4600-H': '毛巾架',
        'BH-71328-H': '双纸巾架',
        'BH-4603-H': '双杆',
        'BH-70803-H': '网篮',
        'BH-4602-H': '单杆',
        'BH-4601-H': '衣钩',
        'BH-4609-H': '落地马桶刷（可上墙）',
        'BH-58021-Q': '单杆毛巾架',
        'BH-58022-Q': '双杆毛巾架',
        'BH-58032-Q': '双层浴巾架',
        'BH-58023-Q': '置物架',
        'BH-58024-Q': '平板纸巾架',
        'BH-58011-Q': '单衣钩',
        'BH-58025-Q': '马桶刷',
        'BH-58026-Q': '单层转角网篮',
        'BH-58021-G': '单杆毛巾架',
        'BH-58022-G': '双杆毛巾架',
        'BH-58032-G': '双层浴巾架',
        'BH-58023-G': '置物架',
        'BH-58024-G': '平板纸巾架',
        'BH-58011-G': '单衣钩',
        'BH-58025-G': '马桶刷',
        'BH-58026-G': '单层转角网篮',
        'BH-58021-J': '单杆毛巾架',
        'BH-58022-J': '双杆毛巾架',
        'BH-58032-J': '双层浴巾架',
        'BH-58023-J': '置物架',
        'BH-58024-J': '平板纸巾架',
        'BH-58011-J': '单衣钩',
        'BH-58025-J': '马桶刷',
        'BH-58026-J': '单层转角网篮',
    }
    
    # Extract from PDF as well to catch any we missed
    for page_idx in range(152, 163):
        text = reader.pages[page_idx].extract_text()
        lines = text.split('\n')
        for i, line in enumerate(lines):
            # Find model numbers
            model_match = re.search(r'(BH-\d+[\w-]*)', line)
            if not model_match:
                continue
            model = model_match.group(1)
            if model in name_map:
                continue
            
            # Look for Chinese name after the model or on the next line
            # Pattern: "颜色 材料 名称" or "名称"
            name_line = line
            name_match = re.search(r'(?:不锈钢|铜|304)\s+(.+?)$', name_line)
            if name_match:
                cn_name = name_match.group(1).strip()
                if cn_name and len(cn_name) < 30 and not re.match(r'^[\d\s\W]+$', cn_name):
                    name_map[model] = cn_name
    
    return name_map


def extract_drain_towel_names():
    """Extract Chinese names for towel racks and drains from PDF."""
    
    reader = PdfReader('/opt/data/bacgli_complete_catalog_2025.pdf')
    
    names = {}
    
    # Towel rack pages (96-118 / 0-indexed 95-117)
    for page_idx in range(95, 118):
        text = reader.pages[page_idx].extract_text()
        
        # Look for Chinese names in patterns like "极简电热毛巾架（3+1）" or "Minimalist Electric towel rack (3+1)"
        cn_names = re.findall(r'([\u4e00-\u9fff][\u4e00-\u9fff\s（\(）\)\d\+\-]+?)[\n\r]', text)
        
        # Look for known product Chinese name patterns
        known_names = [
            (r'极简电热毛巾架[（(]?\d+\+?\d*[）)]?', '极简电热毛巾架'),
            (r'单边电热毛巾架', '单边电热毛巾架'),
            (r'旋转电热毛巾架', '旋转电热毛巾架'),
            (r'智能电热毛巾架', '智能电热毛巾架'),
            (r'灵动线型地漏', '灵动线型地漏'),
            (r'自由切割线型地漏', '自由切割线型地漏'),
            (r'条形线型地漏', '条形线型地漏'),
            (r'灵动隐形地漏[（(]正反两用[）)]', '灵动隐形地漏'),
            (r'格栅灵动地漏', '格栅灵动地漏'),
            (r'隐形地漏[（(]正反两用[）)]', '隐形地漏'),
            (r'洗衣机地漏', '洗衣机地漏'),
            (r'灵动地漏', '灵动地漏'),
            (r'格栅无障碍地漏', '格栅无障碍地漏'),
            (r'灵动格栅地漏', '灵动格栅地漏'),
            (r'置物壁龛[（(]带双挂钩[）)]?', '置物壁龛'),
            (r'纸巾架置物壁龛', '纸巾架置物壁龛'),
            (r'多层置物壁龛[（(]带灯[）)]?', '多层置物壁龛'),
            (r'LED\s*置物壁龛', 'LED置物壁龛'),
            (r'纸巾壁龛[（(]带垃圾桶[）)]', '纸巾壁龛'),
            (r'明装置物壁龛', '明装置物壁龛'),
        ]
        
        for pattern, name_suffix in known_names:
            if re.search(pattern, text):
                models = re.findall(r'(?:BH-\d+[\w-]*|BK-\d+[\w-]*)', text)
                for m in models:
                    if m not in names:
                        names[m] = name_suffix
    
    return names


def update_name_cn(conn, c, name_map):
    """Update Chinese names in database."""
    count = 0
    for model, cn_name in name_map.items():
        c.execute("SELECT id, name_cn FROM products WHERE model = ? AND (name_cn IS NULL OR name_cn = '')", (model,))
        row = c.fetchone()
        if row:
            c.execute("UPDATE products SET name_cn = ? WHERE id = ?", (cn_name, row[0]))
            print(f"  [{model}] name_cn: -> '{cn_name}'")
            count += 1
    return count


def update_dimensions_v2(conn, c):
    """Fill remaining dimensions for niches that were missed (BK-002 variants)."""
    
    reader = PdfReader('/opt/data/bacgli_complete_catalog_2025.pdf')
    
    # BK-002 dimensions on page 139 (0-indexed 138)
    # The text says: 产品尺寸 : 220×720×120mm for BK-002
    # But DB has BK-002-GD and BK-002-N, not just BK-002-GB
    
    updates = {}
    
    # Known mappings for niche models with same base but different color suffixes
    niche_dims = {
        'BK-002': '220×720×120mm',
        'BK-003': '220×900×120mm',
        'BK-004': '170×600×120mm',
        'BK-005': '300×1260×120mm',
        'BK-006': '1210×296×120mm',
        'BK-007': '2208×250×120mm',
        'BK-008': '600×230×125mm',
        'BK-010': '600×100×60mm',
        'BK-011': '600×100×60mm',
    }
    
    count = 0
    for model_base, dim in niche_dims.items():
        # Find all variants in DB with empty dimensions
        c.execute("SELECT id, model FROM products WHERE model LIKE ? AND (dimensions IS NULL OR dimensions = '')",
                  (model_base + '%',))
        rows = c.fetchall()
        for prod_id, model in rows:
            c.execute("UPDATE products SET dimensions = ? WHERE id = ?", (dim, prod_id))
            print(f"  [{model}] dimensions: -> '{dim}'")
            count += 1
    
    return count


def update_material_for_niches_and_smart_toilets(conn, c):
    """Fill remaining materials for niches and smart toilets."""
    count = 0
    
    # Niches still empty
    c.execute("""
        UPDATE products SET material = 'SUS304 нержавеющая сталь с PVD покрытием'
        WHERE category LIKE '%Ниши%' AND (material IS NULL OR material = '')
    """)
    count += c.rowcount
    print(f"  Niches material update: {c.rowcount}")
    
    # Smart toilets  
    c.execute("""
        UPDATE products SET material = 'керамика с электронными компонентами'
        WHERE category LIKE '%Умные унитазы%' AND (material IS NULL OR material = '')
    """)
    count += c.rowcount
    print(f"  Smart toilets material update: {c.rowcount}")
    
    return count


def extract_accessory_dimensions():
    """Extract dimensions for accessories from PDF page numbers."""
    # The dimensions are embedded in images, but we can derive from context
    # Catalog page analysis gives us these dimensions from the numbers on pages
    
    # Series 52 (page 153-154)
    dims = {
        # BH-5200: 600×210×210mm (towel rack)
        # BH-5203: 600×120×30mm (double bar)
        # BH-5202: 600×85×30mm (single bar)
        # BH-5209: 336×106×104mm (toilet brush)
        # BH-52014: 100×30×92mm (4 hooks)
        # BH-52012: 260×100×30mm (2 hooks)
        # BH-71424: 290×110×60mm (double tissue holder)
        # BH-3609: 144×100×30mm (tissue holder)
        
        # Series 53 (page 155-157)
        # BH-5300: 600×225×120mm
        # BH-5303: 600×65×26mm
        # BH-5302: 600×26×124mm
        # BH-5311: 500×124×65mm
        # BH-5309: 120×80×187mm
        # BH-5301: 60×Φ75×65mm (hook, round)
        # BH-5309S: 485×75×Φ75mm (floor toilet brush)
        
        # Series 46 (page 158)
        # BH-4600: 600×220×114mm
        # BH-71328: 260×100×90mm (double tissue)
        # BH-4603: 600×114×65mm
        # BH-70803: 200×100×90mm (basket)
        # BH-4602: 600×65×47mm
        # BH-4601: 92×50×100mm (hook)
        # BH-4609: similar to 5309S
        
        # Series 58 (pages 160-162)
        # BH-58021: 625×25×70mm (single bar)
        # BH-58022: 625×25×113mm (double bar) 
        # BH-58032: 475×25×95mm (towel rack)
        # BH-58023: 600×25×200mm (shelf)
        # BH-58024: 200×25×35mm (tissue holder)
        # BH-58011: 42×114×44mm (single hook)
        # BH-58025: 94×147×81mm (toilet brush)
        # BH-58026: 185×185×50mm (corner basket)
    }
    return dims


def main():
    print("=" * 60)
    print("Enhanced BACHLI Data Extraction — Phase 2")
    print("=" * 60)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 1. Extract Chinese names for accessories
    print("\n--- Extract Accessories Chinese Names ---")
    acc_names = extract_accessories_names()
    count1 = update_name_cn(conn, c, acc_names)
    print(f"Updated: {count1}")
    
    # 2. Extract Chinese names for towel racks and drains
    print("\n--- Extract Towel/Drain/Niche Chinese Names ---")
    other_names = extract_drain_towel_names()
    count2 = update_name_cn(conn, c, other_names)
    print(f"Updated: {count2}")
    
    # 3. Fill niche dimensions for all variants
    print("\n--- Fill Remaining Niche Dimensions ---")
    count3 = update_dimensions_v2(conn, c)
    print(f"Updated: {count3}")
    
    # 4. Fill remaining materials
    print("\n--- Fill Remaining Materials ---")
    count4 = update_material_for_niches_and_smart_toilets(conn, c)
    print(f"Updated: {count4}")
    
    conn.commit()
    
    # 5. Verify
    print("\n--- Verification ---")
    for col in ['material', 'dimensions', 'name_cn', 'colors']:
        c.execute(f"SELECT COUNT(*) FROM products WHERE {col} IS NULL OR {col} = ''")
        still_empty = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM products")
        total = c.fetchone()[0]
        print(f"  {col}: {still_empty}/{total} still empty ({still_empty/total*100:.1f}%)")
    
    print("\n--- Remaining empty items ---")
    c.execute("SELECT model, category, name_ru FROM products WHERE (name_cn IS NULL OR name_cn = '') ORDER BY category, model")
    rows = c.fetchall()
    if rows:
        print(f"name_cn empty ({len(rows)}):")
        for m, cat, ru in rows:
            print(f"  {m} ({cat}): {ru}")
    
    c.execute("SELECT model, category FROM products WHERE (dimensions IS NULL OR dimensions = '') ORDER BY category, model")
    rows = c.fetchall()
    if rows:
        print(f"\ndimensions empty ({len(rows)}):")
        for m, cat in rows[:10]:
            print(f"  {m} ({cat})")
        if len(rows) > 10:
            print(f"  ... and {len(rows)-10} more")
    
    conn.close()
    print("\nDone!")


if __name__ == '__main__':
    main()
