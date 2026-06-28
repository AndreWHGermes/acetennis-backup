#!/usr/bin/env python3
"""Верификация ключевых расчётов бизнес-плана аренды Go2 Pro"""
import math

# ====== 1. CAPEX ======
# 1 юнит по бизнес-плану
unit_breakdown = {
    "Go2 Pro (завод)": 224_000,
    "Таможня/пошлины/НДС/доставка": 235_000,
    "Доп. АКБ (2 шт)": 24_000,
    "Кейс/упаковка": 15_000,
    "Операторское оборудование": 10_000,
    "Брендирование/чехлы": 15_000,
    "Резерв на ремонт (10%)": 10_000,
}
unit_total = sum(unit_breakdown.values())
print(f"=== CAPEX ===\n1 юнит (бизнес-план): {unit_total:,} ₽ (заявлено 533,000)")
print(f"3 юнита (бизнес-план): {unit_total*3:,} ₽ (заявлено 1,599,000)")
print()

# Архитектор: hardware
arch_hw = {
    "3 Go2 Pro с растаможкой (459K×3)": 1_377_000,
    "Доп. АКБ 6 шт": 72_000,
    "Зарядная станция": 15_000,
    "Кейсы 3 шт": 45_000,
    "Пульты 3+1": 30_000,
    "Чехлы 3 шт": 45_000,
    "ЗИП комплект": 50_000,
}
arch_total = sum(arch_hw.values())
print(f"Архитектор hardware total: {arch_total:,} ₽")
print(f"Расхождение с бизнес-планом (1,599,000): {arch_total - 1_599_000:,} ₽")
print()

# ====== 2. МАРЖИНАЛЬНОСТЬ ======
print("=== МАРЖИНАЛЬНОСТЬ ===")
packages = [
    ("B2B «Ивент»", 39_900, 25_500),
    ("B2B «Премьер»", 69_900, 25_500),
    ("B2C «Стандарт»", 19_900, 16_500),
]
for name, price, cost in packages:
    margin = price - cost
    margin_pct = margin / price * 100
    markup_pct = margin / cost * 100
    print(f"{name}: цена={price:,}, себест.={cost:,}, маржа={margin:,}")
    print(f"  Маржинальность (margin/price) = {margin_pct:.1f}%")
    print(f"  Наценка (margin/cost) = {markup_pct:.1f}%")
    if name.startswith("B2B"):
        print(f"  ЗАЯВЛЕНО: 70-80% → НЕ СООТВЕТСТВУЕТ (реально {margin_pct:.1f}%)")
    else:
        print(f"  ЗАЯВЛЕНО: 45-91% → НЕ СООТВЕТСТВУЕТ (реально {margin_pct:.1f}%)")
    print()

# ====== 3. ОКУПАЕМОСТЬ 1 ЮНИТА ======
print("=== ОКУПАЕМОСТЬ 1 ЮНИТА ===")
unit_cost = 533_000

# Сценарий: 8 дней/мес, пакет «Ивент» 39,900
monthly_revenue = 8 * 39_900  # 319,200
monthly_var_cost = 8 * 25_500  # 204,000
monthly_contrib = monthly_revenue - monthly_var_cost  # 115,200
print(f"Месячная выручка (8 дн × 39,900): {monthly_revenue:,} ₽")
print(f"Месячные переменные затраты: {monthly_var_cost:,} ₽")
print(f"Маржинальный доход/мес: {monthly_contrib:,} ₽")
payback_months = unit_cost / monthly_contrib
print(f"Окупаемость 1 юнита (только переменные): {payback_months:.1f} мес")
print(f"  ЗАЯВЛЕНО: 1.5 мес → НЕ СООТВЕТСТВУЕТ (реально {payback_months:.1f} мес)")
print(f"  Даже по выручке без затрат: {unit_cost/monthly_revenue:.2f} мес")
print()

# Если использовать «Премьер» (69,900) — тогда сходится
monthly_revenue_prem = 8 * 69_900
monthly_contrib_prem = monthly_revenue_prem - monthly_var_cost
payback_prem = unit_cost / monthly_contrib_prem
print(f"При «Премьер» (69,900/день): окупаемость = {payback_prem:.1f} мес")
print(f"  Сходится к 1.5 мес — значит расчёт сделан для «Премьер», а не для «Ивент»")
print()

# ====== 4. ОКУПАЕМОСТЬ ПАРКА (3 ЮНИТА) ======
print("=== ОКУПАЕМОСТЬ ПАРКА (3 юнита) ===")
total_capex = 1_814_000
monthly_revenue_3 = 8 * 39_900 * 3  # 957,600
monthly_opex = 346_990
monthly_profit = monthly_revenue_3 - monthly_opex  # 610,610
print(f"Доход/мес (3 юн, 8 дн): {monthly_revenue_3:,} ₽")
print(f"OPEX/мес: {monthly_opex:,} ₽")
print(f"Прибыль/мес: {monthly_profit:,} ₽")
payback_park = total_capex / monthly_profit
print(f"Окупаемость парка: {payback_park:.2f} мес (заявлено ~3 мес)")
print(f"  СХОДИТСЯ (3 мес) ✓")
print()

# ====== 5. ROI ======
print("=== ROI (годовой) ===")
annual_profit = monthly_profit * 12  # 7,327,320
roi_profit_over_inv = (annual_profit / total_capex) * 100
roi_gain_over_cost = ((annual_profit - total_capex) / total_capex) * 100
print(f"Годовая чистая прибыль: {annual_profit:,} ₽")
print(f"ROI = Прибыль/Инвестиции: {roi_profit_over_inv:.0f}% (заявлено ~404%)")
print(f"ROI = (Прибыль-Инвестиции)/Инвестиции: {roi_gain_over_cost:.0f}%")
print(f"  Методология бизнес-плана: Прибыль/Инвестиции → {roi_profit_over_inv:.0f}% СХОДИТСЯ ✓")
print()

# ====== 6. НАЛОГИ ======
print("=== ВЛИЯНИЕ НАЛОГОВ (УСН 6%) ===")
tax_per_month = monthly_revenue_3 * 0.06
tax_per_year = tax_per_month * 12
print(f"Налог/мес (6% от дохода): {tax_per_month:,.0f} ₽ (не учтён в P&L)")
print(f"Налог/год: {tax_per_year:,.0f} ₽ (не учтён в P&L)")
profit_after_tax = monthly_profit - tax_per_month
print(f"Прибыль/мес после налога: {profit_after_tax:,.0f} ₽")
payback_after_tax = total_capex / profit_after_tax
print(f"Окупаемость с учётом налога: {payback_after_tax:.2f} мес (было {payback_park:.2f})")
roi_after_tax = (profit_after_tax * 12 / total_capex) * 100
print(f"ROI после налога: {roi_after_tax:.0f}% (было {roi_profit_over_inv:.0f}%)")
print()

# ====== 7. ТОЧКА БЕЗУБЫТОЧНОСТИ ======
print("=== ТОЧКА БЕЗУБЫТОЧНОСТИ ===")
# Revised by strategic assessment
margin_per_day_after_tax = 39_900 - 25_500 - (39_900 * 0.06)
break_even_days = total_capex / margin_per_day_after_tax
break_even_per_unit = break_even_days / 3
print(f"Маржа/день после налога: {margin_per_day_after_tax:,.0f} ₽")
print(f"Дней аренды для окупаемости всего парка: {break_even_days:.0f}")
print(f"Дней на 1 юнит: {break_even_per_unit:.0f}")
print(f"При 8 дн/мес: {break_even_per_unit/8:.1f} мес на юнит (заявлено 1.5)")
print()

# ====== 8. ПРОВЕРКА СТРАТЕГИЧЕСКОЙ ОЦЕНКИ ======
print("=== ВЕРИФИКАЦИЯ СТРАТЕГИЧЕСКОЙ ОЦЕНКИ ===")
# Base case cumulative months 1-6
base_cases = [70_000, 190_000, 350_000, 430_000, 520_000, 560_000]
cumulative = 0
for i, p in enumerate(base_cases, 1):
    cumulative += p
    print(f"  Мес {i}: прибыль {p:,.0f} ₽, накоплено {cumulative:,.0f} ₽")
print(f"  Накоплено за 6 мес: {cumulative:,.0f} ₽")
print(f"  CAPEX: {total_capex:,} ₽")
print(f"  Чистый cash-flow (с CAPEX): {cumulative - total_capex:,.0f} ₽")
print(f"  Точка безубыточности: ~мес 6 ✓ сходится")
print()

# Weighted expected profit
weighted = 0.15 * 10_700_000 + 0.55 * 5_500_000 + 0.30 * 840_000
print(f"Взвешенная ожидаемая прибыль: {weighted:,.0f} ₽ (заявлено ~4.9 млн)")
print(f"  СХОДИТСЯ ✓")
