---
name: free-image-resources
description: "Бесплатные ресурсы для изображений, иконок и визуала (без API-ключей)"
version: 1.0.0
author: Hermes
platforms: [linux, macos, windows]
---

# Бесплатные ресурсы для изображений

## 🎨 Иконки (SVG, без API-ключа)

### Heroicons
- `https://heroicons.com/` — SVG иконки от Tailwind Labs
- Использование: `<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">...`
- CDN не нужен — просто копируй SVG код

### Lucide Icons
- `https://lucide.dev/icons/` — открытые SVG иконки
- CDN: `https://unpkg.com/lucide-static@latest/icons/название.svg`

### Tabler Icons
- `https://tabler-icons.io/` — 5200+ бесплатных SVG иконок
- CDN: `https://cdn.jsdelivr.net/npm/@tabler/icons/icons/название.svg`

## 🖼️ Стоковые фото (нужен бесплатный ключ)

### Pexels (рекомендую)
- Бесплатно: 200 запросов/час
- Регистрация: https://www.pexels.com/api/
- Потом: `curl -H "Authorization: API_KEY" "https://api.pexels.com/v1/search?query=business&per_page=5"`

### Unsplash
- Бесплатно: 50 запросов/час
- Регистрация: https://unsplash.com/developers

## 🎯 Для MVP без картинок

Использовать CSS вместо изображений:
- CSS градиенты (linear-gradient, radial-gradient)
- CSS фигуры (border-radius, clip-path)
- Тени (box-shadow, drop-shadow)
- Анимированные SVG прямо в HTML
- Эмодзи как иконки (через `<span>`)

## 🔧 Практическое использование

При генерации HTML/CSS через popular-web-designs:
1. SVG-иконки из Heroicons/Tabler
2. CSS-градиенты вместо фоновых изображений
3. Границы и тени вместо фото-бэкграундов
4. Эмодзи для UI-элементов
