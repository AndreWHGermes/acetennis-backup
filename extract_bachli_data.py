#!/usr/bin/env python3
"""
BACHLI Catalog PDF Data Extraction & SQLite Update Script
Extracts materials, dimensions, Chinese names from PDF catalog pages
"""

import sqlite3
import re
import sys
from collections import defaultdict

from pypdf import PdfReader

DB_PATH = '/opt/data/bachli_products.db'

# ─── Known default materials by category ────────────────────────────────
DEFAULT_MATERIALS = {
    'Taps & Showers (Смесители и души)': 'латунь (铜) с хром/цветным PVD покрытием',
    'Towel Racks (Полотенцесушители)': 'SUS304 нержавеющая сталь',
    'Floor Drains (Трапы/сливы)': 'SUS304 нержавеющая сталь',
    'Niches (Ниши/полки)': 'SUS304 нержавеющая сталь с PVD покрытием',
    'Accessories (Аксессуары)': 'SUS304 нержавеющая сталь',
}

def extract_material_cn(text: str) -> str | None:
    """Extract Chinese material (材质/主要材质/材料) from text"""
    # 材质：铜, 主要材质：铜, 材质 : 304 不锈钢
    patterns = [
        r'主要材质[：:]\s*([^\\n]+)',
        r'材质[：:]\s*([^\\n]+)',
        r'材料[：:]\s*([^\\n]+)',
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            return m.group(1).strip()
    return None

def extract_dimensions_cn(text: str) -> str | None:
    """Extract dimensions (尺寸/规格) from text"""
    # Many formats: 尺寸 : 515*500*110mm, 产品规格：200x320mm, 产品尺寸 : 300×460×120mm
    # Look for patterns with numbers and mm/CM/cm
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        # 尺寸 : XXXmm, 尺寸：XXXmm
        m = re.search(r'尺寸[：:]\s*([\d\*xX×ØΦ\s\.]+mm)', line, re.IGNORECASE)
        if m:
            return m.group(1).strip()
        # 产品规格：XXXmm
        m = re.search(r'产品规格[：:]\s*([\d\*xX×ØΦ\s\.]+mm)', line, re.IGNORECASE)
        if m:
            return m.group(1).strip()
        # 产品尺寸 : XXXmm
        m = re.search(r'产品尺寸[：:]\s*([\d\*xX×ØΦ\s\.]+mm)', line, re.IGNORECASE)
        if m:
            return m.group(1).strip()
        # 规格：XXXmm (for shower sets)
        m = re.search(r'产品规格[：:]\s*([\d\*xX×ØΦ\s\.\(\)]+mm)', line, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None

def extract_chinese_name(text: str) -> str | None:
    """Extract Chinese product name (产品名称) from text"""
    m = re.search(r'产品名称[：:]\s*([^\\n]+)', text)
    if m:
        return m.group(1).strip()
    return None

def extract_models_from_text(text: str) -> list[str]:
    """Extract BACHLI model numbers from text"""
    # Patterns: BH-xxxxx, BH-xxxxx-XX, JBH-xxxxx, BK-xxx, BHLX-xxx
    models = re.findall(r'(?:BH|JBH|BK|BHLX|KB|BH\d)[-\w]*\d+[-\w]*', text)
    return list(set(models))

def extract_color_from_text(text: str) -> list[str]:
    """Extract Chinese color names"""
    colors = ['铬色', '枪灰', '枪灰色', '拉丝金', '雅白', '哑白', '哑黑', '哑黑色', 
              '镜光色', '拉丝枪灰', '拉丝枪灰色', '拉丝镐金', '拉丝镐金色', 
              '拉丝玫瑰金', '亮铬色', '亮光铬', '钛金色', '玫瑰金', '锆金色',
              '拉丝纹', '枪黑色', '镍拉丝', '镐金色', '拉丝抗指纹', '拉丝纹抗指纹',
              '拉丝色', '高光白', '黑色']
    found = []
    for c in colors:
        if c in text:
            found.append(c)
    return found


def extract_voltage(text: str) -> str | None:
    """Extract voltage"""
    m = re.search(r'电压[：:]\s*(\d+V)', text)
    if m:
        return m.group(1).strip()
    return None

def extract_power(text: str) -> str | None:
    """Extract power"""
    m = re.search(r'功率[：:]\s*(\d+W)', text)
    if m:
        return m.group(1).strip()
    return None


def get_model_base(model: str) -> str:
    """Get base model without color suffix"""
    # Remove color suffixes like -J, -Q, -G, -H, -CP, -BN, -GB, -GD etc.
    # Also handle variants like -WO, -WU, -JO, -JU, -QO, -QU
    # And -LED, -2LS etc.
    suffixes = r'-[JQGHCPBNGDWOUJLERXMK]+(?:[OULED\d]*)?$'
    base = re.sub(suffixes, '', model)
    # Also handle -XXXX-LED patterns
    base = re.sub(r'-LED$', '', base)
    return base


def parse_both_pdfs():
    """Parse both PDFs and extract all product data."""
    
    all_data = []  # list of dicts with model info
    
    # ─── Process complete catalog ───────────────────────────────────
    print("=== Processing bacgli_complete_catalog_2025.pdf ===")
    reader = PdfReader('/opt/data/bacgli_complete_catalog_2025.pdf')
    
    for page_num, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        if not text.strip():
            continue
        
        models = extract_models_from_text(text)
        if not models:
            continue
        
        material_cn = extract_material_cn(text)
        dimensions = extract_dimensions_cn(text)
        chinese_name = extract_chinese_name(text)
        voltage = extract_voltage(text)
        power = extract_power(text)
        colors = extract_color_from_text(text)
        
        # Also try to extract dimensions from lines that look like dimension specs
        if not dimensions:
            # Try alternate format: "尺寸 = XXX*XXX*XXXmm"
            for line in text.split('\n'):
                line = line.strip()
                m = re.search(r'(\d+[\*×xX]\d+[\*×xX]\d+mm)', line)
                if m:
                    dimensions = m.group(1)
                    break
                # Also single dimension products like 600*55mm
                m = re.search(r'(\d+[\*×xX]\d+mm)', line)
                if m and any(kw in text.lower() for kw in ['尺寸', '规格']):
                    dimensions = m.group(1)
                    break
        
        for model in models:
            entry = {
                'model': model,
                'page': page_num,
                'material_cn': material_cn,
                'dimensions': dimensions,
                'name_cn': chinese_name,
                'voltage': voltage,
                'power': power,
                'colors': ', '.join(colors) if colors else '',
                'source': 'complete',
            }
            all_data.append(entry)
    
    # ─── Process short catalog ──────────────────────────────────────
    print("=== Processing bachli_catalog_2025.pdf ===")
    reader = PdfReader('/opt/data/bachli_catalog_2025.pdf')
    
    for page_num, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        if not text.strip():
            continue
        
        models = extract_models_from_text(text)
        if not models:
            continue
        
        material_cn = extract_material_cn(text)
        dimensions = extract_dimensions_cn(text)
        chinese_name = extract_chinese_name(text)
        voltage = extract_voltage(text)
        power = extract_power(text)
        colors = extract_color_from_text(text)
        
        if not dimensions:
            for line in text.split('\n'):
                line = line.strip()
                m = re.search(r'(\d+[\*×xX]\d+[\*×xX]\d+mm)', line)
                if m:
                    dimensions = m.group(1)
                    break
                m = re.search(r'(\d+[\*×xX]\d+mm)', line)
                if m and any(kw in text.lower() for kw in ['尺寸', '规格']):
                    dimensions = m.group(1)
                    break
        
        for model in models:
            entry = {
                'model': model,
                'page': page_num + 165,  # offset to avoid page overlap
                'material_cn': material_cn,
                'dimensions': dimensions,
                'name_cn': chinese_name,
                'voltage': voltage,
                'power': power,
                'colors': ', '.join(colors) if colors else '',
                'source': 'short',
            }
            all_data.append(entry)
    
    return all_data


def update_database(extracted_data):
    """Update SQLite database with extracted data."""
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Get all products from DB
    c.execute('SELECT id, model, category, material, dimensions, name_cn, colors FROM products')
    db_products = c.fetchall()
    
    # Index extracted data by model
    extracted_by_model = defaultdict(list)
    for entry in extracted_data:
        extracted_by_model[entry['model']].append(entry)
    
    updates_done = {
        'material': 0,
        'dimensions': 0,
        'name_cn': 0,
        'colors': 0,
    }
    
    for prod_id, model, category, curr_material, curr_dimensions, curr_name_cn, curr_colors in db_products:
        if model not in extracted_by_model:
            continue
        
        entries = extracted_by_model[model]
        
        # Merge data from all entries (prefer non-empty)
        material_cn = None
        dimensions = None
        name_cn = None
        voltage = None
        power = None
        colors_list = []
        
        for e in entries:
            if e['material_cn'] and not material_cn:
                material_cn = e['material_cn']
            if e['dimensions'] and not dimensions:
                dimensions = e['dimensions']
            if e['name_cn'] and not name_cn:
                name_cn = e['name_cn']
            if e['voltage'] and not voltage:
                voltage = e['voltage']
            if e['power'] and not power:
                power = e['power']
            if e['colors']:
                for color_val in e['colors'].split(', '):
                    if color_val and color_val not in colors_list:
                        colors_list.append(color_val)
        
        # Update material if empty
        if (curr_material is None or curr_material == '') and material_cn:
            # Translate Chinese material to Russian
            mat_ru = translate_material(material_cn, category)
            c.execute("UPDATE products SET material = ? WHERE id = ?", (mat_ru, prod_id))
            updates_done['material'] += 1
            print(f"  [{model}] material: '{curr_material}' -> '{mat_ru}'")
        elif (curr_material is None or curr_material == '') and category:
            # Use default material based on category
            mat_default = get_default_material(model, category)
            if mat_default:
                c.execute("UPDATE products SET material = ? WHERE id = ?", (mat_default, prod_id))
                updates_done['material'] += 1
                print(f"  [{model}] material: default '{mat_default}' (cat: {category})")
        
        # Update dimensions if empty
        if (curr_dimensions is None or curr_dimensions == '') and dimensions:
            c.execute("UPDATE products SET dimensions = ? WHERE id = ?", (dimensions, prod_id))
            updates_done['dimensions'] += 1
            print(f"  [{model}] dimensions: '{curr_dimensions}' -> '{dimensions}'")
        
        # Update name_cn if empty
        if (curr_name_cn is None or curr_name_cn == '') and name_cn:
            c.execute("UPDATE products SET name_cn = ? WHERE id = ?", (name_cn, prod_id))
            updates_done['name_cn'] += 1
            print(f"  [{model}] name_cn: -> '{name_cn}'")
        
        # Update colors if empty  
        if (curr_colors is None or curr_colors == '') and colors_list:
            colors_str = ', '.join(colors_list)
            c.execute("UPDATE products SET colors = ? WHERE id = ?", (colors_str, prod_id))
            updates_done['colors'] += 1
            print(f"  [{model}] colors: '{curr_colors}' -> '{colors_str}'")
    
    conn.commit()
    conn.close()
    
    return updates_done


def translate_material(mat_cn: str, category: str = '') -> str:
    """Translate Chinese material string to Russian."""
    mat = mat_cn.strip()
    
    # Handle compound materials
    if '304' in mat and '不锈钢' in mat:
        return 'SUS304 нержавеющая сталь'
    if '不锈钢' in mat:
        return 'SUS304 нержавеющая сталь'
    if '铜' in mat and '液态硅胶' in mat:
        return 'латунь + жидкий силикон'
    if '铜' in mat and 'ABS' in mat:
        return 'латунь + ABS-пластик'
    if mat == '铜' or '铜' in mat:
        return 'латунь (铜)'
    if 'ABS' in mat and '液态硅胶' in mat:
        return 'ABS + жидкий силикон'
    if 'ABS' in mat:
        return 'ABS-пластик'
    if 'PVC' in mat:
        return 'PVC'
    if 'SUS304' in mat:
        return 'SUS304 нержавеющая сталь'
    if '201' in mat and '不锈钢' in mat:
        return '201 нержавеющая сталь'
    
    # Default by category
    if category and ('Трапы' in category or 'Floor Drains' in category):
        return 'SUS304 нержавеющая сталь'
    if category and ('Ниши' in category or 'Niches' in category):
        return 'SUS304 нержавеющая сталь с PVD покрытием'
    if category and ('Полотенце' in category or 'Towel' in category):
        return 'SUS304 нержавеющая сталь'
    if category and ('Смесители' in category or 'Taps' in category):
        return 'латунь (铜) с хром/цветным PVD покрытием'
    if category and ('Аксессуары' in category or 'Accessories' in category):
        return 'SUS304 нержавеющая сталь'
    
    return mat_cn


def get_default_material(model: str, category: str) -> str | None:
    """Get default material based on model prefix and category."""
    
    cat_lower = category.lower()
    
    # Model-specific overrides
    if 'BH-0073' in model:
        return 'латунь (铜)'
    if model.startswith('BH-10') or model.startswith('BH-20') or model.startswith('BH-60') or model.startswith('BH-80'):
        if 'полотенц' in cat_lower or 'towel' in cat_lower:
            return 'SUS304 нержавеющая сталь'
    if model.startswith('BHLX'):
        return '201 нержавеющая сталь'
    if model.startswith('BH-006'):
        return 'ABS-пластик / латунь'
    if model.startswith('BH-52') or model.startswith('BH-53') or model.startswith('BH-46'):
        return 'SUS304 нержавеющая сталь'
    if model.startswith('BH-58'):
        return 'латунь (铜)'
    if model.startswith('BK-'):
        return 'SUS304 нержавеющая сталь с PVD покрытием'
    
    # Category-based defaults
    if 'трап' in cat_lower or 'дренаж' in cat_lower or 'drain' in cat_lower:
        # Check model for copper drains
        if model.startswith('BH-80') or model.startswith('BH-96'):
            return 'латунь (铜)'  # Some drains are copper
        return 'SUS304 нержавеющая сталь'
    if 'смесител' in cat_lower or 'taps' in cat_lower or 'shower' in cat_lower:
        return 'латунь (铜) с хром/цветным PVD покрытием'
    if 'аксессуар' in cat_lower or 'accessor' in cat_lower:
        return 'SUS304 нержавеющая сталь'
    if 'ниш' in cat_lower or 'nich' in cat_lower:
        return 'SUS304 нержавеющая сталь с PVD покрытием'
    if 'полотенц' in cat_lower or 'towel' in cat_lower:
        return 'SUS304 нержавеющая сталь'
    
    return None


def main():
    print("=" * 60)
    print("BACHLI PDF Data Extraction & Database Update")
    print("=" * 60)
    
    # Step 1: Parse both PDFs
    print("\n--- Step 1: Extracting data from PDFs ---")
    extracted = parse_both_pdfs()
    print(f"\nTotal extracted entries: {len(extracted)}")
    
    # Count unique models
    unique_models = set(e['model'] for e in extracted)
    print(f"Unique models found: {len(unique_models)}")
    
    # Count by data present
    with_material = sum(1 for e in extracted if e['material_cn'])
    with_dims = sum(1 for e in extracted if e['dimensions'])
    with_name = sum(1 for e in extracted if e['name_cn'])
    print(f"Entries with material_cn: {with_material}")
    print(f"Entries with dimensions: {with_dims}")
    print(f"Entries with name_cn: {with_name}")
    
    # Step 2: Update database
    print("\n--- Step 2: Updating database ---")
    updates = update_database(extracted)
    
    print("\n--- Summary ---")
    for key, val in updates.items():
        print(f"  {key}: {val} updates")
    
    # Step 3: Verify
    print("\n--- Step 3: Verification ---")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for col in ['material', 'dimensions', 'name_cn', 'colors']:
        c.execute(f"SELECT COUNT(*) FROM products WHERE {col} IS NULL OR {col} = ''")
        still_empty = c.fetchone()[0]
        c.execute(f"SELECT COUNT(*) FROM products")
        total = c.fetchone()[0]
        print(f"  {col}: {still_empty}/{total} still empty ({still_empty/total*100:.1f}%)")
    
    # Show some updated samples
    print("\n--- Sample updated products ---")
    c.execute("SELECT model, material, dimensions, name_cn FROM products WHERE material IS NOT NULL AND material != '' LIMIT 10")
    for row in c.fetchall():
        print(f"  {row[0]}: mat='{str(row[1])[:40]}' dim='{str(row[2])[:30]}' cn='{str(row[3])[:30]}'")
    
    conn.close()
    
    print("\nDone!")


if __name__ == '__main__':
    main()
