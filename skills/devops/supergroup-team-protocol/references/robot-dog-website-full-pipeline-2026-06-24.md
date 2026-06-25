# Robot Dog Website — Full Pipeline Execution (Session 2026-06-24)

**Цель:** Полный pipeline сайта аренды робота-собаки Unitree Go2 PRO
**Топик:** 452 / https://t.me/c/3989457196/452
**Стиль:** l-e-r.ru (тёмная тема, #70EF35, Golos Text)
**Результат:** Готовый самодостаточный HTML (10 секций, 62 КБ), деплой-ready

---

## Pipeline

| Шаг | Агент | Время | Результат |
|-----|-------|-------|-----------|
| 1 | 🤵 Бизнес Ассистент | ~1 мин | Анализ ЦА (3 сегмента), 10 секций, KPI, tone of voice |
| 2 | 🔍 Scout | ~8.5 мин | 33 фото (HTTP 200), 2 конкурента, цены, 13 видео, 5 референсов |
| 3 | 🔬 RLM Analyst | ~1 мин | 3 тарифа (8 000 / 29 000 / 75 000 ₽), позиционирование, план по лидам |
| 4 | 🎨 Designer + ✍️ Copywriter | ~2.5 мин | index.html (62 КБ, 1133 строки) + DESIGN_DNA.md + copy.md |
| 5 | 👨‍💻 Chief Programmer | ~1.5 мин | Исправление битых фото, кнопок тарифов, текста |
| 6 | 🎯 Critic | ~2.5 мин | Оценка 8.3/10 → после фикса 9+/10 |

**Общее время:** ~17 минут

---

## Ключевые артефакты

| Файл | Описание |
|------|----------|
| `/opt/data/index.html` | Готовый сайт (самодостаточный HTML) |
| `/opt/data/DESIGN_DNA.md` | Дизайн-концепция (цвета, типографика, сетка) |
| `/opt/data/copy-robot-dog-rental.md` | Тексты для всех секций |
| `/opt/data/robot_dog_pricing_strategy.md` | Ценовая стратегия и анализ рынка |

---

## Проблемы и решения

### 1. priority-vote.py misclassifies "website + research" as pure "research"

**Симптом:** Запрос «сделай сайт, изучи рынок, найди картинки» классифицирован как type=research, что ведёт к короткому pipeline (БА → Synth → Critic) вместо полного website-pipeline.

**Причина:** TF-IDF видит больше ключевых слов research (изучить, найти, цены) чем website (сделай сайт).

**Решение:** Ручная коррекция pipeline. Если запрос содержит «сделай сайт» + исследовательские слова — приоритет website, research добавляется как подзадача Scout.

### 2. Scout → Designer image URL handoff failure

**Симптом:** Scout собрал 33 проверенных URL фото (HTTP 200), но Designer использовал другие URL-паттерны (`3-1024x640.jpg`, `4-1024x640.jpg`), которых не существует на l-e-r.ru → 6/13 фото битые.

**Причина:** Designer не использовал список URL от Scout, а сгенерировал свои по паттерну.

**Как предотвратить:** В контекст делегирования Designer ДОБАВЛЯТЬ конкретный блок:
```
ИСПОЛЬЗУЙ ТОЛЬКО эти URL для изображений (все проверены, HTTP 200):
![alt](url)
...
НЕ генерируй свои URL-паттерны.
```

### 3. Кнопки тарифов не работают (отсутствует onclick/href)

**Симптом:** Designer создал `<button>` без `onclick` или `href` — клик не ведёт к форме.

**Решение:** В правила делегирования добавить: «Кнопки тарифов — это `<a href="#contacts">`, не `<button>`», либо проверять через Critic.

### 4. Расхождение копирайта с HTML

**Симптом:** Copywriter написал «3 года на рынке», Designer поставил «5 лет» в HTML.

**Решение:** После Designer запускать проверку соответствия HTML текстам Copywriter через Critic.

---

## Что сработало отлично

### Параллельные Designer + Copywriter
Два delegate_task одной пачкой (tasks=[...]) — оба завершились почти одновременно (~2.5 мин оба). Экономия времени ~2x.

### Critic → Chief Programmer loop
Critic нашёл проблемы → Chief исправил → все 11 фото HTTP 200 после фикса. Работает как конвейер QA.

### Реальные фото с внешних CDN
Scout нашёл фото на unitree.com и l-e-r.ru (не нужно хостить свои). Все проверены curl --max-time 5.

### Проверка URL через curl после фикса
```bash
cd /opt/data && while IFS= read -r url; do
  code=$(curl -s -o /dev/null -w "%{http_code}" "$url" --max-time 5)
  [ "$code" = "200" ] && echo "✅ $url" || echo "❌ $code $url"
done <<< "$(grep -oP 'https?://[^\"'"'"'<> ]+\.(jpg|jpeg|png|webp)' index.html | sort -u)"
```

---

## Рекомендации для следующих проектов

1. **Scout → Designer** — передавать конкретный блок verified URL, а не надеяться что Designer прочитает весь отчёт Scout
2. **priority-vote.py** — при смешанных запросах (website + research) всегда ставить website, research делать подзадачей Scout
3. **После фикса Chief** — запускать проверку curl всех URL и console errors (browser_console)
4. **Critic** — добавить в чеклист: «Кнопки тарифов ведут к форме (href=#contacts)»

## НОВОЕ (Session 2026-06-24, №2)

### 5. Деплой — сразу без вопроса пользователю

После того как Chief Programmer исправил ошибки, а Critic подтвердил — **НЕМЕДЛЕННО деплой.** Не писать «Что дальше: нужно задеплоить. Куда ставить?» — пользователь ответит «Всегда после исправления сразу давай мне итого ссылку».

**Правильный протокол деплоя:**
```bash
# 1. Копирование
scp -i ~/.ssh/id_ed25519 /opt/data/index.html root@172.17.0.1:/var/www/<project>/

# 2. Права (критично — иначе 404)
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 "chmod 644 /var/www/<project>/index.html && chown caddy:caddy /var/www/<project>/index.html"

# 3. Caddyfile + fmt (без fmt — не работает)
ssh ... "echo $'\nhttp://<project>.91.132.57.16.nip.io {\n\troot * /var/www/<project>\n\tfile_server\n}' >> /etc/caddy/Caddyfile"
ssh ... "caddy fmt --overwrite /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile"

# 4. Проверка извне (browser_navigate, не только curl)
browser_navigate("http://<project>.91.132.57.16.nip.io/")

# 5. Отправка ссылки пользователю
# → "👉 http://project.91.132.57.16.nip.io/ — нажимай проверяй"
```

### 6. Причина 404 после деплоя

Если Caddy возвращает 404 на правильно настроенный Caddyfile:
1. **Права на файл** — должен быть 644, владелец caddy:caddy (scp копирует с 660 root:root)
2. **Caddy не отформатирован** — `caddy fmt --overwrite` перед reload
3. **Файл не туда скопирован** — проверь `ls -la /var/www/<project>/`
