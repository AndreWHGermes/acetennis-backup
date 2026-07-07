import sqlite3

conn = sqlite3.connect('/opt/data/bachli_products.db')
c = conn.cursor()

# Add logistics columns if missing
c.execute("PRAGMA table_info(products)")
cols = [col[1] for col in c.fetchall()]
for col in ['logistics_to_wb_rub', 'logistics_to_ozon_rub', 'ozon_last_mile_rub',
            'storage_returns_pct', 'total_costs_wb_rub', 'total_costs_ozon_rub',
            'net_profit_wb_rub', 'net_profit_ozon_rub', 'net_margin_wb_pct', 'net_margin_ozon_pct']:
    if col not in cols:
        c.execute(f"ALTER TABLE products ADD COLUMN {col} REAL DEFAULT 0")
conn.commit()

def get_logistics(cat, model, sub):
    sub_lower = sub.lower()
    if 'Трап' in cat:
        if 'скрыт' in sub_lower or 'двойн' in sub_lower:
            return (40, 40, 60, 2.0)
        else:
            return (35, 35, 50, 2.0)
    elif 'Аксессуар' in cat:
        if '580' in model or '581' in model:
            return (45, 45, 70, 2.5)
        else:
            return (30, 30, 50, 2.5)
    elif 'Ниш' in cat:
        if 'BK-006' in model or 'BK-007' in model:
            return (150, 150, 250, 2.0)
        elif 'навес' in sub_lower or 'BK-010' in model or 'BK-011' in model:
            return (60, 60, 100, 2.0)
        else:
            return (100, 100, 180, 2.0)
    elif 'Смесител' in cat:
        if 'CURVE' in sub or 'настен' in sub_lower:
            return (70, 70, 120, 1.5)
        elif 'GLORY' in sub:
            return (60, 60, 100, 1.5)
        elif 'Pull' in sub or 'кухон' in sub_lower:
            return (65, 65, 110, 1.5)
        elif 'FEELING' in sub or 'Shower' in sub or 'компонент' in sub_lower:
            return (50, 50, 90, 1.5)
        else:
            return (60, 60, 100, 1.5)
    elif 'Душев' in cat or ('душ' in cat.lower() and 'Смесител' in cat):
        if 'премиаль' in sub_lower or '24' in sub or '18' in sub:
            return (200, 200, 350, 1.5)
        elif '10' in sub or 'скрыт' in sub_lower or 'conceal' in sub_lower:
            return (120, 120, 200, 1.5)
        elif 'панел' in sub_lower:
            return (150, 150, 250, 1.5)
        else:
            return (80, 80, 150, 1.5)
    elif 'Полотенц' in cat:
        if 'BH-6005' in model or 'BH-6006' in model:
            return (150, 150, 250, 1.5)
        elif 'поворот' in sub_lower or 'BH-6004' in model:
            return (120, 120, 200, 1.5)
        else:
            return (100, 100, 180, 1.5)
    else:
        return (60, 60, 100, 2.0)

c.execute("SELECT id, model, category, subcategory, is_large_format FROM products")
for pid, model, cat, sub, is_large in c.fetchall():
    if is_large: continue
    sub = sub or ''
    log_wb, log_oz, oz_last, stor_ret = get_logistics(cat, model, sub)
    c.execute("UPDATE products SET logistics_to_wb_rub=?, logistics_to_ozon_rub=?, ozon_last_mile_rub=?, storage_returns_pct=? WHERE id=?",
              (log_wb, log_oz, oz_last, stor_ret, pid))
conn.commit()

# Recalculate net economics
c.execute("""
    SELECT id, cost_price_rub, logistics_cn_rub, packaging_rub, 
           logistics_to_wb_rub, logistics_to_ozon_rub, ozon_last_mile_rub,
           storage_returns_pct, commission_pct_wb, commission_pct_ozon,
           target_price_wb, target_price_ozon
    FROM products WHERE is_large_format = 0
""")
for row in c.fetchall():
    pid, cost, log_cn, pack, l_wb, l_oz, oz_lm, sr, c_wb, c_oz, p_wb, p_oz = row
    
    # WB FBO: all costs to sell
    t_cost_wb = cost + log_cn + pack + l_wb + (p_wb * sr / 100)
    rev_wb = p_wb * (1 - c_wb / 100)
    np_wb = rev_wb - t_cost_wb
    nm_wb = (np_wb / p_wb) * 100 if p_wb > 0 else 0
    
    # Ozon FBO: + last mile (ozon commission doesn't include delivery)
    t_cost_oz = cost + log_cn + pack + l_oz + oz_lm + (p_oz * sr / 100)
    rev_oz = p_oz * (1 - c_oz / 100)
    np_oz = rev_oz - t_cost_oz
    nm_oz = (np_oz / p_oz) * 100 if p_oz > 0 else 0
    
    c.execute("""
        UPDATE products SET total_costs_wb_rub=?, total_costs_ozon_rub=?,
        net_profit_wb_rub=?, net_profit_ozon_rub=?,
        net_margin_wb_pct=?, net_margin_ozon_pct=?
        WHERE id=?
    """, (round(t_cost_wb), round(t_cost_oz), round(np_wb), round(np_oz),
          round(nm_wb, 1), round(nm_oz, 1), pid))

conn.commit()

# Results
print("=== ПОЛНАЯ ЮНИТ-ЭКОНОМИКА (С ЛОГИСТИКОЙ ДО СКЛАДА МП) ===")
print()
c.execute("""
    SELECT 
        CASE 
            WHEN category LIKE '%Смесител%' AND (subcategory LIKE '%Скр%' OR subcategory LIKE '%Conceal%' OR subcategory LIKE '%FEELING%' OR subcategory LIKE '%панел%' OR subcategory LIKE '%10"%' OR subcategory LIKE '%18"%' OR subcategory LIKE '%24"%' OR subcategory LIKE '%компонент%') THEN '1. ДУШЕВЫЕ СИСТЕМЫ'
            WHEN category LIKE '%Полотенц%' THEN '2. ПОЛОТЕНЦЕСУШИТЕЛИ'
            WHEN category LIKE '%Смесител%' AND subcategory LIKE '%Pull%' THEN '3. КУХОННЫЕ ВЫДВИЖНЫЕ'
            WHEN category LIKE '%Смесител%' AND (subcategory LIKE '%CURVE%' OR subcategory LIKE '%настен%') THEN '4. НАСТЕННЫЕ СМЕСИТЕЛИ'
            WHEN category LIKE '%Смесител%' AND (subcategory LIKE '%GLORY%' OR subcategory LIKE '%SIMPLE%') THEN '5. СМЕСИТЕЛИ РАКОВИНА'
            WHEN category LIKE '%Трап%' AND subcategory LIKE '%Скрыт%' THEN '6. ТРАПЫ СКРЫТЫЕ'
            WHEN category LIKE '%Трап%' THEN '7. ТРАПЫ ЛИНЕЙНЫЕ'
            WHEN category LIKE '%Ниш%' THEN '8. НИШИ/ПОЛКИ'
            WHEN category LIKE '%Аксесс%' THEN '9. АКСЕССУАРЫ'
            ELSE '10. ПРОЧЕЕ'
        END as g,
        count(*) as cnt,
        round(avg(cost_price_rub),0) as cst,
        round(avg(logistics_cn_rub + packaging_rub + logistics_to_wb_rub + target_price_wb * storage_returns_pct / 100),0) as add_costs,
        round(avg(total_costs_wb_rub),0) as tc,
        round(avg(target_price_wb),0) as price_wb,
        round(avg(net_profit_wb_rub),0) as profit_wb,
        round(avg(net_margin_wb_pct),1) as m_wb,
        round(avg(net_margin_ozon_pct),1) as m_oz
    FROM products WHERE is_large_format = 0
    GROUP BY g ORDER BY m_wb DESC
""")
print(f"{'ГРУППА':38s} | {'ШТ':>2s} | {'CEBEC':>5s} | {'ДОП.РАСХ':>8s} | {'ВСЕГО':>6s} | {'ЦЕНА':>6s} | {'ПРИБЫЛЬ':>7s} | {'МАРЖАWB':>7s} | {'МАРЖАOZ':>7s}")
print('-'*105)
for g, cnt, cst, add, tc, pw, npw, mw, mo in c.fetchall():
    if g is None: continue
    print(f"{g:36s} | {cnt:2d} | {cst:>4.0f} | {add:>7.0f} | {tc:>5.0f} | {pw:>5.0f} | {npw:>6.0f} | {mw:>6.1f}% | {mo:>6.1f}%")

print(f"\n{'='*80}")
print("ИТОГО ПО ВСЕМ КАТЕГОРИЯМ:")
c.execute("SELECT round(avg(net_margin_wb_pct),1), round(avg(net_margin_ozon_pct),1) FROM products WHERE is_large_format = 0")
mw_all, mo_all = c.fetchone()
print(f"Средняя чистая маржа WB:  {mw_all}%")
print(f"Средняя чистая маржа Ozon: {mo_all}%")
print()
print("ТОП-10 ПОЗИЦИЙ ПО МАРЖЕ (WB):")
c.execute("""SELECT model, name_ru, target_price_wb, net_margin_wb_pct 
    FROM products WHERE is_large_format = 0 AND net_margin_wb_pct > 0
    ORDER BY net_margin_wb_pct DESC LIMIT 10""")
for m, n, p, margin in c.fetchall():
    print(f"  {m:20s} | {str(n or '')[:45]:45s} | {p:>6.0f} руб | {margin:.1f}%")

conn.close()
