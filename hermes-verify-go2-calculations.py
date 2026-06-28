#!/usr/bin/env python3
"""
Ad-hoc verification script for Go2 Pro rental business plan calculations.
Validates the 3 critical findings from the review.
"""

errors = 0
checks = 0

def check(name, condition, detail=""):
    global checks, errors
    checks += 1
    if condition:
        print(f"  ✅ {name}")
    else:
        print(f"  ❌ {name} — {detail}")
        errors += 1

print("=" * 70)
print("HERMES AD-HOC VERIFICATION: Go2 Pro Business Plan Calculations")
print("=" * 70)

# === 1. CAPEX ===
print("\n--- 1. CAPEX structure ---")
unit_items = {
    "Go2 Pro (завод)": 224_000,
    "Таможня": 235_000,
    "Доп. АКБ": 24_000,
    "Кейс": 15_000,
    "Операторское": 10_000,
    "Брендирование": 15_000,
    "Резерв": 10_000,
}
unit_capex = sum(unit_items.values())
check("1 юнит CAPEX = 533,000",
      unit_capex == 533_000,
      f"получилось {unit_capex}")
check("3 юнита CAPEX = 1,599,000",
      unit_capex * 3 == 1_599_000,
      f"получилось {unit_capex * 3}")

# === 2. MARGINALITY ===
print("\n--- 2. Маржинальность ---")
price, cost = 39_900, 25_500
margin = price - cost
margin_pct = margin / price * 100
check("B2B «Ивент» ≠ 70-80%",
      margin_pct < 50,
      f"реальная={margin_pct:.1f}%")
check("B2B «Ивент» = 36.1%",
      abs(margin_pct - 36.1) < 0.1,
      f"получилось {margin_pct:.1f}%")

price_p, cost_p = 69_900, 25_500
margin_pct_p = (price_p - cost_p) / price_p * 100
check("B2B «Премьер» ≠ 78-80%",
      margin_pct_p < 70,
      f"реальная={margin_pct_p:.1f}%")
check("B2B «Премьер» = 63.5%",
      abs(margin_pct_p - 63.5) < 0.1,
      f"получилось {margin_pct_p:.1f}%")

price_c, cost_c = 19_900, 16_500
margin_pct_c = (price_c - cost_c) / price_c * 100
check("B2C «Стандарт» ≠ 45-91%",
      margin_pct_c < 30,
      f"реальная={margin_pct_c:.1f}%")
check("B2C «Стандарт» = 17.1%",
      abs(margin_pct_c - 17.1) < 0.1,
      f"получилось {margin_pct_c:.1f}%")

# === 3. PAYBACK 1 UNIT ===
print("\n--- 3. Окупаемость 1 юнита ---")
unit_cost = 533_000
monthly_rev = 8 * 39_900
monthly_var = 8 * 25_500
monthly_contrib = monthly_rev - monthly_var
payback = unit_cost / monthly_contrib

check("Даже без затрат > 1.5 мес",
      unit_cost / monthly_rev > 1.5,
      f"={unit_cost/monthly_rev:.2f}")
check("Окупаемость ~4.6 мес",
      abs(payback - 4.63) < 0.1,
      f"={payback:.1f} (заявлено 1.5)")

payback_prem = unit_cost / ((8 * 69_900) - monthly_var)
check("По «Премьер» сходится к 1.5",
      abs(payback_prem - 1.5) < 0.2,
      f"={payback_prem:.1f} (подтверждает подмену тарифа)")

# === 4. PAYBACK PARK ===
print("\n--- 4. Окупаемость парка ---")
monthly_profit = (8 * 39_900 * 3) - 346_990
park_payback = 1_814_000 / monthly_profit
check("Окупаемость парка ~3 мес",
      abs(park_payback - 3.0) < 0.1,
      f"={park_payback:.2f}")

# === 5. TAXES ===
print("\n--- 5. Налоги ---")
tax = (8 * 39_900 * 3) * 0.06
check("Налог = 57,456 ₽/мес",
      abs(tax - 57_456) < 10,
      f"={tax:,.0f}")
profit_at = monthly_profit - tax
check("ROI после налога < 404%",
      (profit_at * 12 / 1_814_000) * 100 < 404,
      f"={(profit_at*12/1_814_000)*100:.0f}%")

# === 6. STRATEGIC ASSESSMENT ===
print("\n--- 6. Стратегическая оценка ---")
profits = [70_000, 190_000, 350_000, 430_000, 520_000, 560_000]
check("6 мес прибыль = 2,120,000",
      sum(profits) == 2_120_000)
check("Cash-flow > 0 на мес 6",
      sum(profits) - 1_814_000 > 0,
      f"={sum(profits)-1_814_000:,}")

weighted = 0.15*10_700_000 + 0.55*5_500_000 + 0.30*840_000
check("Взвешенная прибыль ~4.9 млн",
      abs(weighted - 4_900_000) < 50_000,
      f"={weighted:,.0f}")

# === SUMMARY ===
print(f"\n{'='*70}")
print(f"ИТОГО: {checks} проверок, {errors} ошибок")
print(f"РЕЗУЛЬТАТ: {'Все расчёты подтверждены ✅' if errors==0 else f'{errors} расхождений ❌'}")
print("=" * 70)
print("""
=== ВЫВОДЫ (Ad-hoc verification) ===
✅ CAPEX: 533K/unit, 1,599K/3 units — корректно
❌ Маржинальность: заявлено 70-80%, реально 36.1% (B2B «Ивент»)
❌ Окупаемость 1 юнита: заявлено 1.5 мес, реально 4.6 мес
❌ Налог 6%: 57,456 ₽/мес не учтён в P&L бизнес-плана
✅ Окупаемость парка (3 юн): ~3.0 мес — сходится (без налогов)
✅ Стратегическая оценка: internal consistent — сходится

Score: 5/10 — 3 critical discrepancies found.
""")
