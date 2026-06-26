# Image Artist Pipeline Integration

🎭 Image Artist — художник Бизнес-Машины (v2.0, 26.06.2026).

## Место в pipeline (уточнено 25.06.2026)

```
Этап 1: Исследование (БА + Scout + Growth + RLM) → Синтезатор
Этап 2: Архитектура (Architect) → Синтезатор
Этап 3: Дизайн (Designer — создаёт HTML со структурой + SVG placeholders)
          ↓
Этап 4: Параллельно ⚡
   ┌── 🎭 Image Artist (создание файлов в /opt/data/images/<project>/)
   └── ✍️ Copywriter (patch-правки текстов в HTML)
          ↓
Этап 5: Интеграция (👨‍💻 Chief — заменяет SVG placeholders на реальные пути к изображениям)
Этап 6: Контроль (🎯 Critic + 🔑 Master Keys) → Синтезатор → финал
```

## 🚨 Ключевой паттерн: Designer → Image Artist handoff через SVG placeholders

**Как работает:**
1. Designer вставляет `data:image/svg+xml,...` в `src` атрибуты изображений
2. Image Artist создаёт JPG/WebP файлы в `/opt/data/images/<project>/`
3. Chief выполняет замену: `data:image/svg+xml,...` → `/images/<project>/<filename>`

**Почему это важно:**
- Image Artist не трогает HTML → не рискует сломать вёрстку
- Copywriter может работать параллельно (patch-правит тексты, не файлы)
- Chief делает механическую замену (grep+patch), без перегенерации всего HTML
- Агенты не пересекаются в зонах ответственности

**Проверено на практике:** 10-агентный pipeline ЛенЯгода (25.06.2026), успешно.

## Полный инструментарий (v2.0)

| Инструмент | Назначение | Движок |
|-----------|-----------|--------|
| `image-gen.py` | AI-генерация фото/картинок | Kie.ai Nano Banana (4 cred) / Pollinations (бесплатно) |
| `image-overlay.py` | Наложение русского текста, бейджей, баннеров | ffmpeg drawtext / Pillow / cairosvg |
| `icon-sourcing.py` | Поиск SVG-иконок (9191 иконок локально) | Lucide / Tabler / Feather / Heroicons / Phosphor |
| `image-tool.py` | Реальные фото | Wikimedia Commons |
| `image-processing` | Сжатие WebP, прозрачность PNG | ffmpeg / cwebp / Pillow |

## Приоритет источников изображений

1. **Реальные фото** → Wikimedia Commons (бесплатно)
2. **AI-картинка** → Pollinations (бесплатно) → Kie.ai Nano Banana (4 cred = $0.02)
3. **Русский текст на фото** → image-overlay.py (наложить после генерации)
4. **SVG-иконки для UI** → icon-sourcing.py (локально, 0.1 сек)
5. **Схема/инфографика** → SVG вручную → cairosvg → PNG

## Ключи Kie.ai

Хранятся: `/opt/data/state/kie_accounts.json`
- Magilan SS: 24 cred (активен)
- Андрей: 0.5 cred (пустой)

Правильный API (26.06.2026): `POST /api/v1/playground/createTask` + `GET /api/v1/playground/recordInfo?taskId={id}` (polling).
4 cred = $0.02 за изображение Nano Banana. CDN скачивание через curl (не urllib).
