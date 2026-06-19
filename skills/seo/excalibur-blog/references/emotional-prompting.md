# Эмоциональный промптинг для Pollinations.ai

Каталог проверенных формулировок, которые дают персонажей с выраженными эмоциями.

## Принципы

1. **Конкретный персонаж в конкретной ситуации** — не «свобода от телефона», а «человек сидит в тёмной комнате, телефон светится»
2. **Эмоция названа явно** — `expression of exhaustion`, `genuine happiness`, `feeling liberated`
3. **Освещение определяет настроение** — `dramatic lighting` (тревога), `golden sunlight streaming` (надежда), `warm atmosphere` (уют)
4. **Стиль всегда указан** — `digital art illustration emotional`, `painterly style`
5. **Антипримеры избегать** — слишком буквальные описания («человек откладывает телефон») могут дать персонажа всё ещё с телефоном

## Проверенные промпты

### Зависимость / trapped
```
Young person sitting in dark room staring at glowing smartphone 
colorful game elements pulling them in like puppet strings 
expression of exhaustion and emptiness 
dramatic lighting 
emotional digital art style
```
Результат: ✅ 55K JPEG, подросток в тёмной комнате, телефон как единственный источник света, выражение одержимости

### Освобождение / liberation
```
Person walking out of darkness into bright sunny nature 
phone abandoned on floor behind them 
feeling liberated 
illustration
```
Результат: ✅ 87K JPEG, человек идёт по лесной тропе к свету, «божественные лучи», метафора освобождения

### Трансформация / freedom
```
Smiling person outside in park reading book on bench 
surrounded by green trees sunlight 
warm atmosphere 
phone in bag unused 
expression of genuine happiness and freedom 
illustration soft pastel colors digital art emotional
```
Результат: ✅ 82K JPEG, человек с книгой в залитом солнцем парке, искренняя радость

## Антипримеры (неудачные)

```
# ❌ Персонаж всё ещё смотрит в телефон вместо того чтобы уходить
Person putting smartphone down on table walking toward bright window 
expression of relief and hope
→ Получился человек, сидящий за столом и смотрящий в телефон

# ❌ Слишком буквально, модель «не поняла» метафору
Person walking away from phone on floor toward light
→ Нет персонажа, абстрактная сцена
```

## Rate limit

Строго 1 запрос одновременно. Параллельные curl в фоне = ошибка `Queue full for IP`.
Пауза 30+ сек между запросами. Проверять размер файла: < 1KB = JSON-ошибка, не картинка.
