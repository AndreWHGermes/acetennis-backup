---
name: visual-without-images
description: "Создание визуально привлекательных страниц и макетов без единого изображения — только CSS, SVG и HTML"
version: 1.0.0
author: Hermes
platforms: [linux, macos, windows]
---

# Визуал без картинок (CSS-only)

## Зачем
100% бесплатно. Не нужно API, ключей, загрузок.

## 🎨 Приёмы

### 1. Градиенты
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
background: radial-gradient(circle at 50% 50%, #... , #...);
```

### 2. CSS-формы
```css
clip-path: polygon(0 0, 100% 0, 100% 85%, 0 100%); /* скошенный низ */
clip-path: circle(50% at 50% 50%); /* круг */
border-radius: 50% 20% 50% 20%; /* органические формы */
```

### 3. CSS-анимации для привлечения внимания
```css
@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}
```

### 4. SVG-иконки прямо в HTML
```html
<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2z"/>
</svg>
```

### 5. Фоновые паттерны из CSS
```css
background-image: 
  linear-gradient(45deg, #eee 25%, transparent 25%),
  linear-gradient(-45deg, #eee 25%, transparent 25%);
background-size: 20px 20px; /* клетка */
```

## 📐 Структура бизнес-страницы без картинок

```html
<section class="hero">
  <div class="gradient-bg"></div>  <!-- секция с градиентом -->
  <h1>Заголовок</h1>
  <div class="stats">
    <div class="card"><span>📊</span><h3>100+</h3></div>  <!-- эмодзи вместо иконок -->
  </div>
</section>
```
