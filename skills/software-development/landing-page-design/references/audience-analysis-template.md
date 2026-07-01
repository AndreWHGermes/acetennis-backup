# Audience Analysis Template

Use this at the start of any Content-First Pipeline for a school/club/service site.

## Step 1: Identify audiences

Ask: who are the TWO main people that might land on this page?

| # | Audience | Age | Income | Pain points | What they REALLY want |
|---|----------|-----|--------|-------------|----------------------|
| 1 | | | | | |
| 2 | | | | | |

## Step 2: Map current text issues

Read each block of text and ask: is this written for the audience or about the school?

| Блок | Текущий тон | Проблема | Как исправить |
|------|-------------|----------|---------------|
| Hero | | | |
| О школе | | | |
| ... | | | |

## Step 3: Common mistakes to catch

- ❌ Технические термины вместо человеческого языка («алгоритмы», «методика», «NTRP»)
- ❌ Правила вместо выгоды («не пускаем», «нормативы», «критерии отбора»)
- ❌ Школьный/армейский тон («докажите», «сдайте нормативы», «решение тренера»)
- ❌ Перекос на одну аудиторию (если школа — должны быть дети И взрослые равноправно)
- ✅ Человечный тон: «научим», «подберём», «поможем», «будет комфортно»
- ✅ Выгода: «через месяц обыгрываете друзей», «без стресса», «в своём темпе»

## Step 4: Verify all claims are reflected

Extract ALL values/claims from client's raw materials. Then grep the resulting text:
```bash
# Example — find all values mentioned, check each appears in output
for keyword in "уникальный" "дети" "взрослые" "атмосфера" "онлайн"; do
  grep -qi "$keyword" output.html && echo "✅ $keyword" || echo "❌ $keyword MISSING"
done
```
