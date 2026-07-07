#!/usr/bin/env python3
"""Build detailed subcategory classification for BACHLI products — CORRECTED"""
import json

with open('/opt/data/bachli_products_raw.json') as f:
    data = json.load(f)

models_by_code = {item['model']: item for item in data}

def mlist(codes):
    return [c for c in codes if c in models_by_code]

# ============================================================
# 1. СМЕСИТЕЛИ И ДУШИ (125 моделей)
# ============================================================
taps_sub = []

# GLORY Series — Basin faucets (pages 7,8,11)
taps_sub.append({
    "name": "GLORY — Настольные смесители для раковины (Basin Faucets)",
    "models": mlist(["BH-043400","BH-043500","BH-043600","BH-043800",
                      "BH-043401","BH-043501","BH-043601","BH-043801",
                      "BH-043402","BH-043502","BH-043602","BH-0435802"]),
    "count": 0, "description": "Серия GLORY. Геометричные формы, острые углы, 4 цвета. Материал: латунь/ABS."
})

taps_sub.append({
    "name": "GLORY — Смесители для раковины Rose Gold (Розовое золото)",
    "models": mlist(["BH-043720","BH-043721"]),
    "count": 0, "description": "GLORY в цвете розовое золото. Премиальный глянцевый финиш."
})

taps_sub.append({
    "name": "GLORY — Кухонные смесители с выдвижным изливом (Pull-out Kitchen)",
    "models": mlist(["BH-0435722","BH-049851","BH-049854","BH-049850",
                      "BH-049852","BH-049853","BH-049856","BH-049855","BH-049857"]),
    "count": 0, "description": "Кухонные смесители GLORY с выдвижным изливом. Цвета: хром, латунь, белый, серый."
})

taps_sub.append({
    "name": "GLORY — Настенные душевые смесители (Wall Shower Faucets)",
    "models": mlist(["BH-083602","BH-959005","BH-083402","BH-083502","BH-959006"]),
    "count": 0, "description": "Настенные (встраиваемые) душевые смесители GLORY. Цвета: латунь, хром, серый."
})

# CURVE Series
taps_sub.append({
    "name": "CURVE — Настольные смесители для раковины (Basin Faucets)",
    "models": mlist(["BH-043113","BH-043313","BH-043013"]),
    "count": 0, "description": "Серия CURVE. Плавные изогнутые линии, эргономика. Цвета: латунь, хром, серый."
})

taps_sub.append({
    "name": "CURVE — Настенные встраиваемые смесители (Wall-mounted Basin)",
    "models": mlist(["BH-941408","BH-941508","BH-941403","BH-941503",
                      "BH-942403","BH-944402","BH-944502","BH-942503","BH-944602"]),
    "count": 0, "description": "Настенные встраиваемые смесители CURVE с预埋盒 980015. Материал: латунь."
})

# Simple and Elegant
taps_sub.append({
    "name": "SIMPLE & ELEGANT — Настольные смесители для раковины",
    "models": mlist(["BH-949004","BH-949005","BH-943600","BH-943601",
                      "BH-943400","BH-943500","BH-943501","BH-943401"]),
    "count": 0, "description": "Минималистичный дизайн, чистые линии. Цвета: хром, серый, латунь, белый."
})

taps_sub.append({
    "name": "SIMPLE & ELEGANT — Встраиваемые настенные смесители (入墙单把)",
    "models": mlist(["JBH-68090GA","JBH-68090WH","JBH-68090BK"]),
    "count": 0, "description": "Встраиваемые однорычажные смесители. Цвета: хром, матовый белый, матовый черный."
})

taps_sub.append({
    "name": "SIMPLE & ELEGANT — Выдвижной смеситель для раковины (Pull-out)",
    "models": mlist(["BH-85018"]),
    "count": 0, "description": "Выдвижной смеситель для раковины с гибким шлангом. Хром. Латунь."
})

# Shower systems
taps_sub.append({
    "name": "CANOPY — Потолочные душевые системы (Overhead Showers)",
    "models": mlist(["DBH-61150","DBH-611C2","DBH-85803","DBH-801E9","DBH-803E9"]),
    "count": 0, "description": "Потолочные души CANOPY/HONEYCOMB. Крупные насадки, фильтр очистки воды. ABS. Цвета: белый, серый."
})

taps_sub.append({
    "name": "FEELING/SHOWER SET — Открытые душевые гарнитуры",
    "models": mlist(["BH-989324","BH-989325","BH-989328","BH-989327",
                      "BH-985402","BH-985502","BH-985602",
                      "BH-985403","BH-985503","BH-985603"]),
    "count": 0, "description": "Душевые гарнитуры: верхний душ + ручной душ + шланг. Открытый монтаж. Функции: дождь, массаж, пульверизация."
})

# CONCEAL SHOWER — 10" systems (pages 57-74)
taps_sub.append({
    "name": "СКРЫТЫЕ ДУШИ — 10\" комплекты (Conceal Shower 10\")",
    "models": mlist(["BH-055512","BH-083430","BH-054023","BH-050010",
                      "BH-055513","BH-083830","BH-054024","BH-050013",
                      "BH-055509","BH-083530","BH-054021","BH-050015",
                      "BH-055511","BH-083630","BH-054022","BH-050014",
                      "BH-055429","BH-055431",
                      "BH-055004","BH-055005","BH-055006","BH-055007",
                      "BH-083429"]),
    "count": 0, "description": "10-дюймовые скрытые душевые системы (摇臂入墙/吸顶). Включают клапан +预埋盒 081112/081193/081111. Цвета: хром, серый, белый, латунь."
})

# CONCEAL SHOWER — 2-func wall panels 628mm (pages 76-78)
taps_sub.append({
    "name": "СКРЫТЫЕ ДУШИ — 2-функциональные панели (Rain + Waterfall) 628мм",
    "models": mlist(["BH-055517","BH-087432","BH-054003","BH-050010",
                      "BH-055514","BH-087632","BH-054000","BH-050015",
                      "BH-055516","BH-087532","BH-054001","BH-050014"]),
    "count": 0, "description": "Скрытые панели 628x280мм. 2 функции: дождь + водопад. + ручной душ 3-функции.预埋盒 081191/081141."
})

# CONCEAL SHOWER — 18" square ceiling (pages 80-82)
taps_sub.append({
    "name": "СКРЫТЫЕ ДУШИ — 18\" квадратные потолочные (450x450мм)",
    "models": mlist(["BH-055661","BH-083432","BH-054003","BH-055105","BH-050010",
                      "BH-055658","BH-083532","BH-054000","BH-055108","BH-050015",
                      "BH-055660","BH-083632","BH-054022","BH-055107","BH-050014"]),
    "count": 0, "description": "18\" (450x450мм) потолочные души: дождь + завеса. + плечевой душ 200x22мм."
})

# CONCEAL SHOWER — 24" premium with LED (pages 83-84)
taps_sub.append({
    "name": "СКРЫТЫЕ ДУШИ — 24\" премиальные с LED (600x600мм)",
    "models": mlist(["BH-055662","BH-083532","BH-054000","BH-055102","BH-050015",
                      "BH-055664","BH-083135","BH-054022","BH-055100","BH-050014"]),
    "count": 0, "description": "24\" (600x600мм) премиальные потолочные души с LED. 3+ функции. Боковые форсунки 135мм."
})

# Individual shower components
taps_sub.append({
    "name": "Компоненты: настенные руки, клапаны, ручные души",
    "models": mlist(["BH-050011","BH-052100","BH-053302","BH-054007",
                      "BH-052121","BH-083829","BH-054005","BH-053312",
                      "BH-052119","BH-083629","BH-054008","BH-053310",
                      "BH-052118","BH-083529","BH-054004","BH-053311",
                      "BH-986522","BH-986422","BH-986523","BH-986423"]),
    "count": 0, "description": "Отдельные компоненты: стенные душевые руки 400мм, одиночные верхние души 200x320мм, ручные души 3-функции, термостатические клапаны,预埋盒."
})

# Deduplicate
seen = set()
for sub in taps_sub:
    deduped = []
    for m in sub['models']:
        if m not in seen:
            deduped.append(m)
            seen.add(m)
    sub['models'] = deduped
    sub['count'] = len(deduped)

# Remove empty
taps_sub = [s for s in taps_sub if s['count'] > 0]

categories = {}
categories["Смесители и души (Taps & Showers)"] = {
    "models_count": 125,
    "subcategories": taps_sub
}
total_taps = sum(s['count'] for s in taps_sub)
print(f"Taps assigned: {total_taps} / 125")

# ============================================================
# 2. УМНЫЕ УНИТАЗЫ (3 модели) — крупногабарит
# ============================================================
categories["Умные унитазы (Smart Toilets)"] = {
    "models_count": 3,
    "is_large_format": True,
    "note": "КРУПНОГАБАРИТ — полноразмерные напольные унитазы. Не подходят для нишевой перепродажи (сложная логистика).",
    "subcategories": [
        {
            "name": "i7 Базовый смарт-унитаз (Light Smart)",
            "models": ["TBH-765"], "count": 1,
            "description": "Базовая модель. Серая декоративная полоса. Подогрев сиденья, автосмыв, ночник."
        },
        {
            "name": "iT7 Продвинутый смарт-унитаз (High-performance)",
            "models": ["TBH-761ZD"], "count": 1,
            "description": "Серебряная полоса. + омывание, сушка, пульт ДУ, дезодорация, двойные форсунки."
        },
        {
            "name": "S5 Флагманский смарт-унитаз (Flagship Full Smart)",
            "models": ["TBH-572ZD"], "count": 1,
            "description": "Топ-модель. + пена, педальное управление, нулевое давление, мгновенный нагрев."
        }
    ]
}

# ============================================================
# 3. ЭЛЕКТРОПОЛОТЕНЦЕСУШИТЕЛИ (39 моделей)
# ============================================================
racks_sub = []

racks_sub.append({
    "name": "Минималистичные (2+1) — 2 перекладины + боковая",
    "models": mlist(["BH-1002-J","BH-1002-G","BH-1002-Q","BH-1002-H"]),
    "count": 0, "description": "345x800x78мм, 76W, 304SS. 45-70°C. Цифровой дисплей, таймер."
})

racks_sub.append({
    "name": "Минималистичные (3+1) — латунные, с хрусталем (BH-0073)",
    "models": mlist(["BH-0073-J","BH-0073-G","BH-0073-M"]),
    "count": 0, "description": "515x500x110мм, 45W, латунь. Хрустальные вставки. Бесступенчатое управление. 35-65°C."
})

racks_sub.append({
    "name": "Минималистичные (3+1) — 304SS (BH-2003/BH-0023)",
    "models": mlist(["BH-2003-J","BH-2003-G","BH-2003-Q","BH-2003-H",
                      "BH-0023-J","BH-0023-Q","BH-0023-H"]),
    "count": 0, "description": "520x495x78мм (54W) / 460x450x80мм (40W), 304SS. 45-70/45-60°C."
})

racks_sub.append({
    "name": "Минималистичные (4+1) — 4 перекладины + боковая",
    "models": mlist(["BH-2004-J","BH-2004-G","BH-2004-Q","BH-2004-H",
                      "BH-0024-J","BH-0024-Q","BH-0024-H"]),
    "count": 0, "description": "520x645x78мм (72W) / 460x600x80мм (60W), 304SS. Цифровой дисплей, таймер."
})

racks_sub.append({
    "name": "Односторонние компактные (Single-sided)",
    "models": mlist(["BH-8004-QU","BH-8004-RU","BH-6001-J","BH-6001-Q"]),
    "count": 0, "description": "Односторонние. 520x510x116мм (BH-8004, 70W, углеволокно) / 425x435x106мм (BH-6001, 68W). Скрытый монтаж."
})

racks_sub.append({
    "name": "Поворотные (Rotating) — 180° вращение",
    "models": mlist(["BH-6004-J","BH-6004-H","BH-6004-R","BH-6004-Q",
                      "BHLX-024-WO","BHLX-024-WU"]),
    "count": 0, "description": "Поворот на 180°. 465x565x106мм (BH-6004, 68W, 304SS) / 590x500мм (BHLX-024, 55W, 201SS)."
})

racks_sub.append({
    "name": "Умные (Smart) — с LED-дисплеем, высокая мощность",
    "models": mlist(["BH-6005-JO","BH-6005-JU","BH-6005-QO","BH-6005-QU",
                      "BH-6006-JO","BH-6006-JU","BH-6006-QO","BH-6006-QU"]),
    "count": 0, "description": "BH-6005: 500x630x106мм, 120W. BH-6006: 600x500x229мм, 68W. LED-дисплей, таймер 1-24ч."
})

# Update counts
for sub in racks_sub:
    sub['count'] = len(sub['models'])

categories["Электрополотенцесушители (Electric Towel Racks)"] = {
    "models_count": 39,
    "subcategories": racks_sub
}
total_racks = sum(s['count'] for s in racks_sub)
print(f"Racks assigned: {total_racks} / 39")

# ============================================================
# 4. ТРАПЫ/СЛИВЫ (66 моделей)
# ============================================================
drains_sub = []

drains_sub.append({
    "name": "Гибкие линейные трапы 25x30мм — набор 300/600/888мм (BH-50xxx)",
    "models": mlist(["BH-50300-GD","BH-50600-BN","BH-50600-GB","BH-50600-GD","BH-50888-BN"]),
    "count": 0, "description": "Нажатие,一体式 решетка-фильтр. Гравитационный防臭. Цвета: латунь, черный, сатин."
})

drains_sub.append({
    "name": "Гибкие линейные трапы 30x30мм — 600/888мм (BH-60xxx)",
    "models": mlist(["BH-60600-BN","BH-60600-GB","BH-60600-GD","BH-60888-BN"]),
    "count": 0, "description": "Более высокие (30мм) трапы. Нажатие, фильтр,磁力防臭. SUS304."
})

drains_sub.append({
    "name": "Линейные трапы 55мм — серия BH-10xxx (300/600мм)",
    "models": mlist(["BH-10300-BN","BH-10300-GB","BH-10600-BN","BH-10600-GB","BH-10600-GD"]),
    "count": 0, "description": "Классические линейные 55мм. Длины 300/600мм. Магнитный防臭. SUS304."
})

drains_sub.append({
    "name": "Линейные трапы 55мм — серия BH-20xxx (300/600/900мм)",
    "models": mlist(["BH-20300-BN","BH-20300-GB","BH-20300-GD",
                      "BH-20600-BN","BH-20600-GB","BH-20600-GD",
                      "BH-20900-BN","BH-20900-GB","BH-20900-GD"]),
    "count": 0, "description": "Линейные трапы 55мм, расширенная гамма. Длины 300/600/900мм. Цвета: сатин, черный, латунь."
})

drains_sub.append({
    "name": "Линейные трапы 55мм — серия BH-30xxx (600/900мм)",
    "models": mlist(["BH-30600-BN","BH-30600-GB","BH-30600-GD",
                      "BH-30900-BN","BH-30900-GB","BH-30900-GD"]),
    "count": 0, "description": "Линейные трапы 55мм, крупные размеры 600/900мм. Магнитный防臭. SUS304."
})

drains_sub.append({
    "name": "Скрытые трапы 100x100мм — двухсторонние и решетчатые (BH-8000/8001)",
    "models": mlist(["BH-8000-BN","BH-8000-CP","BH-8000-GB","BH-8000-GD",
                      "BH-8001-BN","BH-8001-CP","BH-8001-GB","BH-8001-GD"]),
    "count": 0, "description": "Скрытые трапы 100x100мм (двухсторонние + решетчатые灵动). Латунь. Магнитный防臭."
})

drains_sub.append({
    "name": "Скрытые трапы 100x100мм — BH-8002/8003/8004 (для стиральной машины)",
    "models": mlist(["BH-8002-BN","BH-8002-CP","BH-8002-GB",
                      "BH-8003-BN","BH-8003-CP","BH-8003-GB",
                      "BH-8002X-BN","BH-8002X-CP","BH-8002X-GB",
                      "BH-8004-BN","BH-8004-CP","BH-8004-GB"]),
    "count": 0, "description": "Скрытые трапы из латуни. BH-8003: 300x85мм для стиральной машины. BH-8004: с нажатием."
})

drains_sub.append({
    "name": "Трапы для стиральной машины и аксессуары (вентили, переходники)",
    "models": mlist(["BH-8005-BN","BH-8005-CP","BH-8005-GB",
                      "BH-8004X-BN","BH-8004X-CP","BH-8004X-GB",
                      "Z001-BN","Z001-CP","Z001-GB",
                      "J001-CP","J002-CP","T001-MB"]),
    "count": 0, "description": "Трапы для стиральной машины 100мм,磁力直排防臭芯, угловые вентили (4分), переходники. Латунь/ABS."
})

drains_sub.append({
    "name": "Двойные скрытые и барьерные трапы 300-1400мм",
    "models": mlist(["BH-6021-300L","BH-6021-600L","BH-6022-300L","BH-6022-600L",
                      "BH-9603-2LS","BH-9603LS","BH-9701","BH-9801",
                      "BH-6001-300L","BH-6001-600L","BH-6002-300L","BH-6002-600L"]),
    "count": 0, "description": "Двойные скрытые трапы (дренаж с 2 сторон). Барьерные 1400x60мм для раздвижных дверей. Магнитный防臭."
})

drains_sub.append({
    "name": "Свободно-резаный трап (Free-cut) 888x15мм",
    "models": mlist(["BH-70888-GB"]),
    "count": 0, "description": "Трап 888x15x25мм для резки под нужную длину. Гравитационный防臭. SUS304."
})

# Deduplicate drains
seen_d = set()
for sub in drains_sub:
    deduped = []
    for m in sub['models']:
        if m not in seen_d:
            deduped.append(m)
            seen_d.add(m)
    sub['models'] = deduped
    sub['count'] = len(deduped)

drains_sub = [s for s in drains_sub if s['count'] > 0]

categories["Трапы/сливы (Floor Drains)"] = {
    "models_count": 66,
    "subcategories": drains_sub
}
total_drains = sum(s['count'] for s in drains_sub)
print(f"Drains assigned: {total_drains} / 66")

# ============================================================
# 5. НИШИ/ПОЛКИ (31 модель)
# ============================================================
niches_sub = []

niches_sub.append({
    "name": "Стандартные ниши (置物壁龛) 300x460мм",
    "models": mlist(["BK-001-GB","BK-001-GD","BK-001-N"]),
    "count": 0, "description": "300x460x120мм. PVD+нано-антиотпечатки. Цвета: черный, латунь, сатин."
})

niches_sub.append({
    "name": "Ниши с двойными крючками (带双挂钩) 220x720мм и 220x900мм",
    "models": mlist(["BK-002-GB","BK-002-GD","BK-002-N",
                      "BK-003-GB","BK-003-GD","BK-003-N"]),
    "count": 0, "description": "С 2 крючками. Размеры: 220x720мм и 220x900мм. SUS304, PVD+нано."
})

niches_sub.append({
    "name": "Ниша для бумаги (纸巾架置物壁龛) 170x600мм",
    "models": mlist(["BK-004-GB","BK-004-GD","BK-004-N"]),
    "count": 0, "description": "С держателем для бумаги. 170x600x120мм."
})

niches_sub.append({
    "name": "Многоярусные ниши (多层置物) 300x1260мм",
    "models": mlist(["BK-005-GB","BK-005-GD","BK-005-N"]),
    "count": 0, "description": "Многоярусная полка. 300x1260x120мм."
})

niches_sub.append({
    "name": "Ниши с LED-подсветкой (LED置物壁龛) 1210x296мм",
    "models": mlist(["BK-006-GB","BK-006-GD","BK-006-N"]),
    "count": 0, "description": "С LED-подсветкой. 1210x296x120мм."
})

niches_sub.append({
    "name": "Многоярусные ниши с LED/без LED (带灯) 2208x250мм",
    "models": mlist(["BK-007-GB","BK-007-GB-LED","BK-007-GD","BK-007-GD-LED"]),
    "count": 0, "description": "Очень длинные (2208x250мм). Есть с LED и без. Отверстие до 2195мм."
})

niches_sub.append({
    "name": "Ниша для бумаги с мусорным ведром (纸巾带垃圾桶) 600x230мм",
    "models": mlist(["BK-008-GB","BK-008-GD","BK-008-N"]),
    "count": 0, "description": "С встроенным мусорным ведром. 600x230x125мм."
})

niches_sub.append({
    "name": "Навесные ниши (明装置物壁龛) 600x100x60мм",
    "models": mlist(["BK-010-GB","BK-010-GD","BK-010-N",
                      "BK-011-GB","BK-011-GD","BK-011-N"]),
    "count": 0, "description": "Навесные (не встраиваемые). 600x100x60мм. Цвета: черный, латунь, сатин."
})

# Update counts
for sub in niches_sub:
    sub['count'] = len(sub['models'])

categories["Ниши/полки (Niches)"] = {
    "models_count": 31,
    "subcategories": niches_sub
}
total_niches = sum(s['count'] for s in niches_sub)
print(f"Niches assigned: {total_niches} / 31")

# ============================================================
# 6. АКСЕССУАРЫ (55 моделей)
# ============================================================
acc_sub = []

acc_sub.append({
    "name": "Серия 52 (枪灰色 нерж.) — вешалки, крючки, бумагодержатели",
    "models": mlist(["BH-5200-Q","BH-5202-Q","BH-5203-Q","BH-5209-Q",
                      "BH-52012-Q","BH-52014-Q","BH-3609-Q","BH-71424-Q"]),
    "count": 0, "description": "Серия 52 из нерж. стали, цвет枪灰. Полотенцесушитель 600мм, крючки 2/4, бумагодержатели."
})

acc_sub.append({
    "name": "Серия 53 (枪灰色/镜光色 нерж.) — вешалки, полки, крючки",
    "models": mlist(["BH-5300-Q","BH-5302-Q","BH-5303-Q","BH-5311-Q","BH-5309-Q","BH-5301-Q","BH-5309S-Q",
                      "BH-5300-J","BH-5302-J","BH-5303-J","BH-5311-J","BH-5309-J","BH-5301-J","BH-5309S-J"]),
    "count": 0, "description": "Серия 53. Цвета:枪灰 (Q) и хром (J). Полотенцесушители, полка, бумагодержатель с крышкой, крючки, ершик."
})

acc_sub.append({
    "name": "Серия 46 (哑黑色 нерж.) — вешалки, корзины, крючки",
    "models": mlist(["BH-4600-H","BH-4602-H","BH-4603-H","BH-4601-H","BH-4609-H",
                      "BH-71328-H","BH-70803-H"]),
    "count": 0, "description": "Серия 46. Матовый черный. Полотенцесушитель, одинарный/двойной, крючки, ершик, бумагодержатель, сетчатая корзина."
})

acc_sub.append({
    "name": "Серия 58 (латунь) — 枪黑色 — премиум аксессуары",
    "models": mlist(["BH-58021-Q","BH-58022-Q","BH-58032-Q","BH-58023-Q","BH-58024-Q","BH-58011-Q","BH-58025-Q","BH-58026-Q"]),
    "count": 0, "description": "Серия 58 из латуни, цвет枪黑色. Одно/двухстержневые, полка, бумагодержатель, крючки, ершик, угловая корзина."
})

acc_sub.append({
    "name": "Серия 58 (латунь) — 锆金色 — премиум аксессуары",
    "models": mlist(["BH-58021-G","BH-58022-G","BH-58032-G","BH-58023-G","BH-58024-G","BH-58011-G","BH-58025-G","BH-58026-G"]),
    "count": 0, "description": "Серия 58 из латуни, цвет锆金色. Тот же ассортимент в золотом цвете."
})

acc_sub.append({
    "name": "Серия 58 (латунь) — 亮铬色 — премиум аксессуары",
    "models": mlist(["BH-58021-J","BH-58022-J","BH-58032-J","BH-58023-J","BH-58024-J","BH-58011-J","BH-58025-J","BH-58026-J"]),
    "count": 0, "description": "Серия 58 из латуни, цвет亮铬色 (хром). Тот же ассортимент в хроме."
})

acc_sub.append({
    "name": "Многофункциональные пистолеты (喷枪)",
    "models": mlist(["BH-006-J","BH-006-Q"]),
    "count": 0, "description": "Многофункциональные распылители. Цвета: хром (J) и серый (Q). Для биде/уборки."
})

# Update counts
for sub in acc_sub:
    sub['count'] = len(sub['models'])

categories["Аксессуары (Accessories)"] = {
    "models_count": 55,
    "subcategories": acc_sub
}
total_acc = sum(s['count'] for s in acc_sub)
print(f"Accessories assigned: {total_acc} / 55")

# ============================================================
# FINAL VALIDATION
# ============================================================
all_assigned = set()
for cat_name, cat_data in categories.items():
    for sub in cat_data.get("subcategories", []):
        for m in sub.get("models", []):
            all_assigned.add(m)

all_models = set(models_by_code.keys())
unassigned_all = all_models - all_assigned
if unassigned_all:
    print(f"\n!!! UNASSIGNED MODELS: {unassigned_all}")
else:
    print(f"\n✓ All {len(all_models)} models accounted for!")

with open('/opt/data/bachli_subcategories.json', 'w', encoding='utf-8') as f:
    json.dump(categories, f, ensure_ascii=False, indent=2, sort_keys=False)

print(f"\n✓ Saved to /opt/data/bachli_subcategories.json")
print(f"\n=== FINAL SUMMARY ===")
for cat_name, cat_data in categories.items():
    subs = cat_data.get("subcategories", [])
    total = sum(s['count'] for s in subs) if subs else 0
    expected = cat_data.get("models_count", 0)
    flag = ""
    if cat_data.get("is_large_format"):
        flag = " [КРУПНОГАБАРИТ]"
    match = "✓" if total == expected else f"✗ (expected {expected})"
    print(f"  {cat_name}: {len(subs)} подкатегорий, {total} моделей {match}{flag}")
    for s in subs:
        print(f"    - {s['name']}: {s['count']} моделей")
