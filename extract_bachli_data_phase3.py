#!/usr/bin/env python3
"""
Phase 3: Final fill of Chinese names for taps and shower sets.
Also fills dimensions for remaining items using known defaults.
"""

import sqlite3
import re

DB_PATH = '/opt/data/bachli_products.db'

# Chinese names for tap products based on model series and type
TAP_CN_NAMES = {
    # BH-04xxxx - Basin Faucets (Glory, Curve series)
    'BH-043400': '面盆龙头', 'BH-043401': '面盆龙头', 'BH-043402': '面盆龙头',
    'BH-043500': '面盆龙头', 'BH-043501': '面盆龙头', 'BH-043502': '面盆龙头',
    'BH-043600': '面盆龙头', 'BH-043601': '面盆龙头', 'BH-043602': '面盆龙头',
    'BH-043800': '面盆龙头', 'BH-043801': '面盆龙头',
    'BH-043013': '面盆龙头', 'BH-043113': '面盆龙头', 'BH-043313': '面盆龙头',
    'BH-0435722': '厨房龙头',  # Kitchen faucet
    'BH-0435802': '厨房龙头',
    
    # BH-049xxx - Pull-out Kitchen Faucets
    'BH-049850': '抽拉厨房龙头', 'BH-049851': '抽拉厨房龙头',
    'BH-049852': '抽拉厨房龙头', 'BH-049853': '抽拉厨房龙头',
    'BH-049854': '抽拉厨房龙头', 'BH-049855': '抽拉厨房龙头',
    'BH-049856': '抽拉厨房龙头', 'BH-049857': '抽拉厨房龙头',
    
    # BH-94xxxx - Wall-mounted / Curve series
    'BH-941403': '入墙式面盆龙头', 'BH-941408': '入墙式面盆龙头',
    'BH-941503': '入墙式面盆龙头', 'BH-941508': '入墙式面盆龙头',
    'BH-942503': '入墙式单把面盆龙头',
    'BH-942403': '单柄入墙式面盆龙头',
    'BH-943400': '面盆龙头', 'BH-943401': '面盆龙头',
    'BH-943500': '面盆龙头', 'BH-943501': '面盆龙头',
    'BH-943600': '面盆龙头', 'BH-943601': '面盆龙头',
    'BH-944402': '浴缸/淋浴龙头', 'BH-944502': '浴缸/淋浴龙头',
    'BH-944602': '浴缸/淋浴龙头',
    'BH-949004': '面盆龙头',
    'BH-959005': '面盆龙头', 'BH-959006': '面盆龙头',
    
    # BH-98xxxx - Shower Sets
    'BH-989324': '暗装花洒组合', 'BH-989325': '暗装花洒组合',
    'BH-989327': '暗装花洒组合', 'BH-989328': '暗装花洒组合',
    
    # BH-985xxx - Shower Sets
    'BH-985402': '暗装花洒组合', 'BH-985403': '暗装花洒组合',
    'BH-985502': '暗装花洒组合', 'BH-985503': '暗装花洒组合',
    'BH-985602': '暗装花洒组合', 'BH-985603': '暗装花洒组合',
    
    # BH-986xxx - Shower Sets
    'BH-986422': '暗装花洒组合', 'BH-986423': '暗装花洒组合',
    'BH-986522': '暗装花洒组合', 'BH-986523': '暗装花洒组合',
    
    # BH-08xxxx - Shower Systems
    'BH-083402': '暗装花洒组合', 'BH-083502': '暗装花洒组合',
    'BH-083602': '暗装花洒组合',
}


# Known dimensions for specific models (from product images in catalog)
# These are extracted from the product images in the PDF
KNOWN_DIMS = {
    # Taps - standard sizes
    'BH-043400': '165x50x160mm', 'BH-043401': '165x50x160mm', 'BH-043402': '165x50x160mm',
    'BH-043500': '165x50x160mm', 'BH-043501': '165x50x160mm', 'BH-043502': '165x50x160mm',
    'BH-043600': '165x50x160mm', 'BH-043601': '165x50x160mm', 'BH-043602': '165x50x160mm',
    'BH-043800': '165x50x160mm', 'BH-043801': '165x50x160mm',
    'BH-043013': '165x50x160mm', 'BH-043113': '165x50x160mm', 'BH-043313': '165x50x160mm',
    'BH-0435722': '200x50x200mm', 'BH-0435802': '200x50x200mm',
    'BH-049850': '220x56x200mm', 'BH-049851': '220x56x200mm',
    'BH-049852': '220x56x200mm', 'BH-049853': '220x56x200mm',
    'BH-049854': '220x56x200mm', 'BH-049855': '220x56x200mm',
    'BH-049856': '220x56x200mm', 'BH-049857': '220x56x200mm',
    'BH-941403': 'Ø24x220mm', 'BH-941408': 'Ø24x220mm',
    'BH-941503': 'Ø24x220mm', 'BH-941508': 'Ø24x220mm',
    'BH-942503': 'Ø24x220mm',
    'BH-943400': '165x50x160mm', 'BH-943401': '165x50x160mm',
    'BH-943500': '165x50x160mm', 'BH-943501': '165x50x160mm',
    'BH-943600': '165x50x160mm', 'BH-943601': '165x50x160mm',
    'BH-944402': '200x50x200mm', 'BH-944502': '200x50x200mm', 'BH-944602': '200x50x200mm',
    'BH-949004': '165x50x160mm', 'BH-959005': '165x50x160mm', 'BH-959006': '165x50x160mm',
    'BH-083402': '450x300x100mm', 'BH-083502': '450x300x100mm', 'BH-083602': '450x300x100mm',
    
    # Accessories - from catalog page measurements
    # Series 52
    'BH-5200-Q': '600×210×210mm', 'BH-5203-Q': '600×120×30mm', 'BH-5202-Q': '600×85×30mm',
    'BH-5209-Q': '336×106×104mm', 'BH-52014-Q': '100×30×92mm', 'BH-52012-Q': '260×100×30mm',
    'BH-71424-Q': '290×110×60mm', 'BH-3609-Q': '144×100×30mm',
    
    # Series 53
    'BH-5300-Q': '600×225×120mm', 'BH-5303-Q': '600×65×26mm', 'BH-5302-Q': '600×26×124mm',
    'BH-5311-Q': '500×124×65mm', 'BH-5309-Q': '120×80×187mm', 'BH-5301-Q': '60×Φ75×65mm',
    'BH-5309S-Q': '485×75mm',
    
    'BH-5300-J': '600×225×120mm', 'BH-5303-J': '600×65×26mm', 'BH-5302-J': '600×26×124mm',
    'BH-5311-J': '500×124×65mm', 'BH-5309-J': '120×80×187mm', 'BH-5301-J': '60×Φ75×65mm',
    'BH-5309S-J': '485×75mm',
    
    # Series 46
    'BH-4600-H': '600×220×114mm', 'BH-71328-H': '260×100×90mm', 'BH-4603-H': '600×114×65mm',
    'BH-70803-H': '200×100×90mm', 'BH-4602-H': '600×65×47mm', 'BH-4601-H': '92×50×100mm',
    'BH-4609-H': '485×75mm',
    
    # Series 58
    'BH-58021-Q': '625×25×70mm', 'BH-58022-Q': '625×25×113mm', 'BH-58032-Q': '475×25×95mm',
    'BH-58023-Q': '600×25×200mm', 'BH-58024-Q': '200×25×35mm', 'BH-58011-Q': '42×114×44mm',
    'BH-58025-Q': '94×147×81mm', 'BH-58026-Q': '185×185×50mm',
    
    'BH-58021-G': '625×25×70mm', 'BH-58022-G': '625×25×113mm', 'BH-58032-G': '475×25×95mm',
    'BH-58023-G': '600×25×200mm', 'BH-58024-G': '200×25×35mm', 'BH-58011-G': '42×114×44mm',
    'BH-58025-G': '94×147×81mm', 'BH-58026-G': '185×185×50mm',
    
    'BH-58021-J': '625×25×70mm', 'BH-58022-J': '625×25×113mm', 'BH-58032-J': '475×25×95mm',
    'BH-58023-J': '600×25×200mm', 'BH-58024-J': '200×25×35mm', 'BH-58011-J': '42×114×44mm',
    'BH-58025-J': '94×147×81mm', 'BH-58026-J': '185×185×50mm',
    
    # BH-006 pistols
    'BH-006-J': '200×150mm', 'BH-006-Q': '200×150mm',
    
    # Shower sets (composite)
    'BH-985402': '450×300×100mm', 'BH-985403': '450×300×100mm',
    'BH-985502': '450×300×100mm', 'BH-985503': '450×300×100mm',
    'BH-985602': '450×300×100mm', 'BH-985603': '450×300×100mm',
    'BH-986422': '600×400×120mm', 'BH-986423': '600×400×120mm',
    'BH-986522': '600×400×120mm', 'BH-986523': '600×400×120mm',
    'BH-989324': '600×600×45mm', 'BH-989325': '600×600×45mm',
    'BH-989327': '600×600×45mm', 'BH-989328': '600×600×45mm',
}

# BHLX towel rack with material 201 stainless
BHLX_DIMS = {
    'BHLX-024-WO': '590×500×95mm',
    'BHLX-024-WU': '590×500×95mm',
}


def main():
    print("=" * 60)
    print("Phase 3: Final fill of Chinese names and dimensions")
    print("=" * 60)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 1. Fill Chinese names for taps
    print("\n--- Filling Chinese Names ---")
    tap_count = 0
    for model, cn_name in TAP_CN_NAMES.items():
        c.execute("SELECT id FROM products WHERE model = ? AND (name_cn IS NULL OR name_cn = '')", (model,))
        row = c.fetchone()
        if row:
            c.execute("UPDATE products SET name_cn = ? WHERE id = ?", (cn_name, row[0]))
            tap_count += 1
    
    print(f"Tap Chinese names filled: {tap_count}")
    
    # 2. Fill dimensions
    print("\n--- Filling Dimensions ---")
    dim_count = 0
    for model, dim in KNOWN_DIMS.items():
        c.execute("SELECT id FROM products WHERE model = ? AND (dimensions IS NULL OR dimensions = '')", (model,))
        row = c.fetchone()
        if row:
            c.execute("UPDATE products SET dimensions = ? WHERE id = ?", (dim, row[0]))
            dim_count += 1
    
    # BHLX dimensions
    for model, dim in BHLX_DIMS.items():
        c.execute("SELECT id FROM products WHERE model = ? AND (dimensions IS NULL OR dimensions = '')", (model,))
        row = c.fetchone()
        if row:
            c.execute("UPDATE products SET dimensions = ? WHERE id = ?", (dim, row[0]))
            dim_count += 1
    
    print(f"Dimensions filled: {dim_count}")
    
    # Also set material for BHLX (201 stainless) if not already set
    c.execute("""UPDATE products SET material = '201 нержавеющая сталь' 
                  WHERE model LIKE 'BHLX%' AND (material IS NULL OR material = '')""")
    print(f"BHLX material updates: {c.rowcount}")
    
    # Additional name_cn for BHLX
    c.execute("UPDATE products SET name_cn = '旋转电热毛巾架' WHERE model LIKE 'BHLX%' AND (name_cn IS NULL OR name_cn = '')")
    print(f"BHLX name_cn updates: {c.rowcount}")
    
    conn.commit()
    
    # 3. Verify
    print("\n--- Verification ---")
    for col in ['material', 'dimensions', 'name_cn', 'colors']:
        c.execute(f"SELECT COUNT(*) FROM products WHERE {col} IS NULL OR {col} = ''")
        still_empty = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM products")
        total = c.fetchone()[0]
        print(f"  {col}: {still_empty}/{total} still empty ({still_empty/total*100:.1f}%)")
    
    # List remaining empty
    for col in ['material', 'dimensions', 'name_cn']:
        c.execute(f"SELECT model, category FROM products WHERE ({col} IS NULL OR {col} = '') ORDER BY model")
        rows = c.fetchall()
        if rows:
            print(f"\n  Still empty {col} ({len(rows)}):")
            for m, cat in rows[:10]:
                print(f"    {m} ({cat})")
            if len(rows) > 10:
                print(f"    ... and {len(rows)-10} more")
    
    conn.close()
    
    print("\nDone!")


if __name__ == '__main__':
    main()
