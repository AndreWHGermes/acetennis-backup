---
name: ui-ux-pro-max
category: design
description: AI-powered UI/UX design intelligence toolkit. Анализирует и рекомендует стили, цвета, шрифты, структуру страниц для веб-проектов.
---

# UI UX Pro Max Skill

Использует базу данных UI-стилей, цветовых палитр, типографики и UX-паттернов из [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill).

## Установка

```bash
cd /opt/data/ui-ux-pro-max-skill
source .venv/bin/activate
```

## Использование

### Поиск стилей для продукта
```bash
python3 src/ui-ux-pro-max/scripts/search.py "admin dashboard" --domain product -n 5
```

### Поиск UI-стилей
```bash
python3 src/ui-ux-pro-max/scripts/search.py "glassmorphism" --domain style -n 3
```

### Поиск цветовых палитр
```bash
python3 src/ui-ux-pro-max/scripts/search.py "corporate blue" --domain color -n 3
```

### Поиск типографики
```bash
python3 src/ui-ux-pro-max/scripts/search.py "modern sans-serif" --domain typography -n 3
```

### Поиск структуры лендинга
```bash
python3 src/ui-ux-pro-max/scripts/search.py "saas landing" --domain landing -n 3
```

### Поиск UX-паттернов
```bash
python3 src/ui-ux-pro-max/scripts/search.py "form design" --domain ux -n 3
```

### Генерация дизайн-системы
```bash
python3 src/ui-ux-pro-max/scripts/design_system.py --product "CMS Admin Panel" --description "Drag-and-drop редактор для школы тенниса"
```

## Применение к проекту CMS

После получения рекомендаций:
1. Обновить CSS-переменные в site.css
2. Улучшить структуру админки согласно UX-паттернам
3. Применить рекомендации по типографике и цветам
