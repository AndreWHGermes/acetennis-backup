# Архитектура сайта «ЛенЯгода» — Продажа клубники оптом в СПб

**Дата:** 25 июня 2026  
**Версия:** 1.0  
**Статус:** Проектная архитектура (на основе существующей контент-стратегии и MVP landing)

---

## 1. Технический стек — обоснование выбора

### 1.1 Фронтенд

| Компонент | Выбор | Почему | Альтернативы | Риски |
|-----------|-------|--------|--------------|-------|
| Разметка | Один `index.html` (SPA-like landing) | Сервер — Caddy (только статика). Нет нужды в SPA-фреймворке для одностраничного лендинга. YAGNI-принцип. | Vue/Svelte/React — избыточны; добавили бы сборку, роутинг, bundle, бандл-анализатор | При разрастании (блог, страницы сортов) — придётся дублировать хедер/футер вручную |
| CSS | Inline в `<style>` | Один файл без CDN (кроме шрифтов). Zero round-trips. Caddy с HTTP/2 — кэш второго раза не нужен. | Отдельный .css — лишний запрос. Tailwind — принёс бы 99% ненужных классов | Inline CSS = нет разделения ответственности. При 13 секциях файл ~300–400 строк — приемлемо |
| Шрифты | Google Fonts (Cormorant Garamond + Nunito) | Единственное внешнее подключение. Cormorant — для заголовков (элегантный, «премиум» для фермерского). Nunito — для текста (хорошая читаемость на мобильных). | Системные шрифты (дешевле, быстрее) — но потеряем визуальный тон | Google Fonts = +1 DNS lookup, ~30–60 КБ загрузки. Решение: preconnect + font-display: swap |
| Иконки | Inline SVG | Zero network requests, цвет управляется CSS-переменными. | Font Awesome (внешняя зависимость), Unicode символы (не все браузеры одинаково рисуют) | Размер HTML увеличивается (~1–2 КБ на иконку) |
| Изображения | Pollinations AI / Wikimedia / реальные стоковые фото | Согласовано с ТЗ. Pollinations даёт уникальные фото под бренд. Wikimedia — реальные CC-фото ферм. | Unsplash — тоже ок, но Pollinations уникальнее | Качество Pollinations нестабильно; нужен fallback на реальные фото |

### 1.2 Сервер

| Компонент | Выбор | Почему |
|-----------|-------|--------|
| Веб-сервер | **Caddy** | Автоматический HTTPS (Let's Encrypt), zero config, HTTP/2 по умолчанию, статическая раздача |
| Деploy | Одна HTML-директория | `caddy file-server browse` из любой папки. Никакого бэка, базы данных, серверного кода |
| Telegram Bot API | Прямой `fetch()` из браузера | Единственная внешняя интеграция. Никакого прокси-сервера не нужно |

### 1.3 Обоснование «без CDN, кроме шрифтов»

- Caddy сам отдаёт статику с кэш-заголовками (`Cache-Control: public, max-age=3600`)
- Все ресурсы (CSS, JS, изображения, иконки) — **в одном файле** или рядом на том же сервере
- Исключение: Google Fonts — единственная внешняя загрузка. `preconnect` ускоряет DNS + TLS

### 1.4 Производительность — целевые метрики

| Метрика | Цель | Как достигаем |
|---------|------|---------------|
| FCP (First Contentful Paint) | < 1.5 с | Inline CSS + preconnect шрифтов |
| LCP (Largest Contentful Paint) | < 2.5 с | Hero-изображение с `loading="eager"`, preload-подсказка, сжатие до 1920px ширины |
| TBT (Total Blocking Time) | < 100 мс | JS только в конце body, нет blocking-скриптов |
| CLS (Cumulative Layout Shift) | < 0.05 | Все изображения с явными `width`/`height`, шрифты с `font-display: swap` |
| TTFB | < 200 мс | Caddy + статика = минимальная задержка |
| Размер HTML | < 50 КБ (gzip) | Inline CSS/SVG, оптимизированные изображения (WebP/AVIF) |
| Total requests | < 10 | Шрифты (2), изображение hero (1), остальное — всё внутри HTML |

---

## 2. HTML-структура — семантические теги и якоря

### 2.1 Полный порядок секций (13 секций)

```
<header>                          ← Хедер (лого + навигация)
<main>
  <!-- 1. Hero -->               <section id="hero">
  <!-- 2. Блок доверия -->       <section id="trust">
  <!-- 3. Сегменты ЦА -->        <section id="audience">
  <!-- 4. УТП (преимущества) --> <section id="benefits">
  <!-- 5. Сорта и сезонность --> <section id="varieties">
  <!-- 6. Схема работы -->       <section id="process">
  <!-- 7. Прайс -->              <section id="pricing">
  <!-- 8. Отзывы -->             <section id="reviews">
  <!-- 9. Галерея -->            <section id="gallery">
  <!-- 10. FAQ -->               <section id="faq">
  <!-- 11. Форма заявки -->      <section id="order">
  <!-- 12. Контакты -->          <section id="contacts">
</main>
<footer>                          ← Футер
```

### 2.2 Семантическая разметка

| Элемент | Тег | Пояснение |
|---------|-----|-----------|
| Навигация | `<nav>` с `role="navigation"` | Адаптивное меню (десктоп — inline, мобайл — гамбургер) |
| Hero-секция | `<section id="hero">` с `aria-label="Главный экран"` | Фоновое изображение + заголовок + CTA |
| Блок доверия | `<section id="trust">` | Счётчики: «N лет», «N тонн», «N клиентов» |
| Сегменты ЦА | `<section id="audience">` | 4 карточки с иконками |
| УТП | `<section id="benefits">` | 4–5 преимуществ |
| Сорта | `<section id="varieties">` | Карточки сортов + календарь |
| Схема работы | `<section id="process">` | 4 шага (нумерованный список) |
| Прайс | `<section id="pricing">` | Таблица цен (скрываемая по кнопке) |
| Отзывы | `<section id="reviews">` с `itemscope itemtype="https://schema.org/Review"` | Карточки с цитатами |
| Галерея | `<section id="gallery">` | Сетка изображений + лайтбокс |
| FAQ | `<section id="faq">` с `itemscope="" itemtype="https://schema.org/FAQPage"` | Аккордеон |
| Форма | `<section id="order">` | `<form>` с POST на Telegram Bot API |
| Контакты | `<section id="contacts">` | Телефон, Telegram, WhatsApp, адрес |
| Футер | `<footer>` | Копирайт, политика, соцсети |

### 2.3 Навигация (якорные ссылки)

```html
<nav class="nav" id="nav" role="navigation" aria-label="Основная навигация">
  <a href="#" class="nav__logo" aria-label="На главную">ЛенЯгода</a>
  <div class="nav__links">
    <a href="#trust">О нас</a>
    <a href="#audience">Кому</a>
    <a href="#benefits">Почему мы</a>
    <a href="#varieties">Сорта</a>
    <a href="#pricing">Цены</a>
    <a href="#order">Заказать</a>
  </div>
  <a href="tel:+78121234567" class="nav__phone" aria-label="Позвонить">+7 (812) 123-45-67</a>
  <button class="nav__toggle" aria-label="Открыть меню" aria-expanded="false">
    <svg><!-- burger icon --></svg>
  </button>
</nav>
```

**Порядок пунктов меню:** доверие → кому → преимущества → сорта → цены → форма.  
Это путь клиента: «Кто вы?» → «Это для меня?» → «Почему вы?» → «Что у вас?» → «Сколько?» → «Заказываю!»

---

## 3. CSS-архитектура — mobile-first с CSS-переменными

### 3.1 CSS-переменные (:root)

```css
:root {
  /* Brand */
  --color-primary: #C1121F;
  --color-primary-dark: #8B1A1A;
  --color-bg: #FFF5F0;
  --color-text: #2D2D2D;
  --color-text-light: #666;
  --color-white: #FFFFFF;

  /* Typography */
  --font-heading: 'Cormorant Garamond', Georgia, serif;
  --font-body: 'Nunito', sans-serif;

  /* Spacing */
  --section-padding: clamp(2.5rem, 5vw, 5rem);
  --container-max: 1140px;
  --gap: 1rem;

  /* Effects */
  --shadow-card: 0 4px 20px rgba(139, 26, 26, 0.04);
  --shadow-btn: 0 4px 16px rgba(193, 18, 31, 0.3);
  --radius-card: 16px;
  --radius-btn: 50px;
  --radius-input: 8px;

  /* Transitions */
  --transition-fast: 0.2s ease;
  --transition-normal: 0.3s ease;
  --transition-slow: 0.6s ease;
}
```

### 3.2 Mobile-first сетка

```css
/* Mobile first — 1 колонка */
.section { padding: var(--section-padding) 0; }
.container { max-width: var(--container-max); margin: 0 auto; padding: 0 20px; }
.grid { display: grid; grid-template-columns: 1fr; gap: var(--gap); }

/* Tablet (≥640px) */
@media (min-width: 640px) {
  .grid--2 { grid-template-columns: 1fr 1fr; }
  .grid--4 { grid-template-columns: repeat(2, 1fr); }
}

/* Desktop (≥1024px) */
@media (min-width: 1024px) {
  .grid--4 { grid-template-columns: repeat(4, 1fr); }
}
```

**Обоснование:** 1 колонка на мобильных — единственно верный UX для B2B-лендинга.  
На планшетах (640px+) — 2 колонки для карточек.  
На десктопе (1024px+) — 4 колонки для блока доверия/схемы работы.

### 3.3 Типографика

| Элемент | Mobile | Desktop | Шрифт |
|---------|--------|---------|-------|
| h1 (Hero) | `clamp(1.8rem, 7vw, 3.5rem)` | 3.5rem | Cormorant Garamond 700 |
| h2 (секции) | `clamp(1.5rem, 5vw, 2.8rem)` | 2.8rem | Cormorant Garamond 700 |
| h3 (карточки) | `clamp(1.1rem, 3vw, 1.3rem)` | 1.3rem | Cormorant Garamond 600 |
| body | 0.95rem → 1.05rem | 1.05rem | Nunito 400 |
| small (подписи) | 0.78rem → 0.85rem | 0.85rem | Nunito 400 |

### 3.4 Анимации (IntersectionObserver-driven)

```css
.fade-in {
  opacity: 0;
  transform: translateY(25px);
  transition: opacity var(--transition-slow), transform var(--transition-slow);
}
.fade-in.visible {
  opacity: 1;
  transform: translateY(0);
}
.fade-in-left { /* аналогично, translateX(-25px) */ }
.fade-in-right { /* аналогично, translateX(25px) */ }
.delay-1 { transition-delay: 0.1s; }
.delay-2 { transition-delay: 0.2s; }
.delay-3 { transition-delay: 0.3s; }
.delay-4 { transition-delay: 0.4s; }
```

### 3.5 Особые блоки

| Блок | Особенности CSS |
|------|-----------------|
| Hero | `min-height: 100vh`, background-image + overlay, текст белый на тёмном фоне |
| Блок доверия | Счётчики: крупные цифры (Cormorant 2rem+), подпись мелкая |
| Сегменты ЦА | Карточки с `background: #fff`, `border-radius: 16px`, иконка + таг |
| Схема работы | Нумерованные шаги: крупная цифра (порядковый номер) слева/сверху |
| Прайс | Таблица на десктопе, карточки на мобайле (адаптивная таблица со скроллом) |
| Галерея | Flexbox/grid сетка, изображения с `object-fit: cover`, лайтбокс с `position: fixed` |
| FAQ | Аккордеон: `max-height: 0` / `max-height: 300px`, `overflow: hidden`, `transition` |
| Форма | Inputs с `border: 2px solid #eee`, `focus: border-color: #C1121F` |

---

## 4. JavaScript — ровно 4 модуля (минимум)

### 4.1 Бургер-меню

```js
// Mobile nav toggle
const menuToggle = document.getElementById('menuToggle');
const mobileMenu = document.getElementById('mobileMenu');

menuToggle?.addEventListener('click', () => {
  const isOpen = mobileMenu.classList.toggle('open');
  menuToggle.setAttribute('aria-expanded', isOpen);
});

// Close on link click
document.querySelectorAll('.mobile-link').forEach(el => {
  el.addEventListener('click', () => {
    mobileMenu.classList.remove('open');
    menuToggle.setAttribute('aria-expanded', 'false');
  });
});
```

### 4.2 IntersectionObserver для анимаций

```js
document.addEventListener('DOMContentLoaded', () => {
  const animEls = document.querySelectorAll('.fade-in, .fade-in-left, .fade-in-right');
  if (!animEls.length) return;

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target); // одноразовая анимация
        }
      });
    },
    { threshold: 0.1, rootMargin: '0px 0px -50px 0px' }
  );

  animEls.forEach(el => observer.observe(el));
});
```

### 4.3 FAQ-аккордеон

```js
function toggleFaq(el) {
  const item = el.closest('.faq-item') || el.parentElement;
  const isOpen = item.classList.toggle('open');
  el.setAttribute('aria-expanded', isOpen);
}
```

### 4.4 Форма → Telegram Bot API (ключевой модуль)

```js
const TELEGRAM_BOT_TOKEN = 'ВАШ_ТОКЕН_БОТА'; // получить у @BotFather
const TELEGRAM_CHAT_ID = 'ВАШ_CHAT_ID'; // ID чата или группы

document.getElementById('orderForm')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const form = e.target;
  const btn = form.querySelector('button[type="submit"]');
  btn.disabled = true;
  btn.textContent = 'Отправка...';

  const name = document.getElementById('formName').value.trim();
  const phone = document.getElementById('formPhone').value.trim();
  const segment = document.getElementById('formSegment')?.value || 'Не указан';
  const volume = document.getElementById('formVolume')?.value || 'Не указан';
  const comment = document.getElementById('formComment')?.value || '';

  const message = [
    `🍓 *Новая заявка ЛенЯгода*`,
    `*Имя:* ${name}`,
    `*Телефон:* ${phone}`,
    `*Сегмент:* ${segment}`,
    `*Объём:* ${volume} кг`,
    comment ? `*Комментарий:* ${comment}` : ''
  ].filter(Boolean).join('\n');

  try {
    const resp = await fetch(
      `https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: TELEGRAM_CHAT_ID,
          text: message,
          parse_mode: 'Markdown'
        })
      }
    );
    if (!resp.ok) throw new Error('Telegram API error');
    form.style.display = 'none';
    document.getElementById('formSuccess').style.display = 'block';
  } catch (err) {
    btn.disabled = false;
    btn.textContent = 'Ошибка, попробуйте ещё раз';
    alert('Не удалось отправить. Пожалуйста, позвоните нам: +7 (812) 123-45-67');
  }
});
```

**Безопасность:** Токен бота в открытом JS — осознанный риск для статического сайта.  
**Митигация:**  
- Использовать бота только для отправки сообщений (не для чтения/управления)  
- Ограничить команды бота в @BotFather  
- При высоких нагрузках — добавить reCAPTCHA v3 или Cloudflare Turnstile  
- Альтернатива: прокси-эндпоинт (но нарушает принцип «без бэка» — YAGNI, пока сайт не атакуют)

**Формат сообщения в Telegram:**
```
🍓 Новая заявка ЛенЯгода
Имя: Иван Петров
Телефон: +7 (912) 345-67-89
Сегмент: Ресторан / кафе
Объём: 10-30 кг
Комментарий: Интересует сорт Альбион, доставка к 9 утра
```

### 4.5 Лайтбокс галереи

```js
// Lightbox for gallery images
const gallery = document.getElementById('gallery');
let lightbox = null;

gallery?.addEventListener('click', (e) => {
  const img = e.target.closest('.gallery-item img');
  if (!img) return;

  // Create lightbox
  lightbox = document.createElement('div');
  lightbox.className = 'lightbox';
  lightbox.innerHTML = `
    <div class="lightbox__overlay"></div>
    <img src="${img.src}" alt="${img.alt}" class="lightbox__img">
    <button class="lightbox__close" aria-label="Закрыть">&times;</button>
  `;
  document.body.appendChild(lightbox);
  document.body.style.overflow = 'hidden';

  // Close handlers
  const close = () => {
    lightbox.remove();
    document.body.style.overflow = '';
    lightbox = null;
  };
  lightbox.querySelector('.lightbox__overlay').addEventListener('click', close);
  lightbox.querySelector('.lightbox__close').addEventListener('click', close);
  document.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape' && lightbox) close();
  }, { once: true });
});
```

---

## 5. Telegram Bot API интеграция

### 5.1 Схема интеграции

```
[Браузер] → POST https://api.telegram.org/bot<TOKEN>/sendMessage → [Telegram Bot API]
   ↓
[Telegram-чат фермера] ← получено уведомление о новой заявке
```

### 5.2 Настройка

1. Создать бота в @BotFather → получить `BOT_TOKEN`
2. Создать чат-канал или группу → добавить бота как администратора
3. Получить `CHAT_ID`: отправить `/start` → `https://api.telegram.org/bot<TOKEN>/getUpdates`
4. Вставить токен и chat_id в JS-код (через конфиг-объект в начале скрипта)

### 5.3 Поля формы

| Поле | Тип | Обязательное | Валидация |
|------|-----|-------------|-----------|
| Имя | `<input type="text">` | Да | minlength=2 |
| Телефон | `<input type="tel">` | Да | маска +7 (___) ___-__-__ |
| Сегмент | `<select>` | Нет | выпадающий список |
| Объём | `<select>` | Нет | выпадающий список |
| Комментарий | `<textarea>` | Нет | maxlength=1000 |

### 5.4 Маска телефона (vanilla JS)

```js
document.getElementById('formPhone')?.addEventListener('input', function(e) {
  let x = this.value.replace(/\D/g, '').match(/(\d{0,1})(\d{0,3})(\d{0,3})(\d{0,2})(\d{0,2})/);
  if (x) {
    this.value = !x[2] ? '+7' : '+7 (' + x[2] + (!x[3] ? ')' : ') ' + x[3] + (!x[4] ? '' : '-' + x[4] + (!x[5] ? '' : '-' + x[5])));
  }
});
```

---

## 6. SEO-архитектура

### 6.1 Мета-теги (head)

```html
<title>Свежая клубника оптом в Санкт-Петербурге | ЛенЯгода</title>
<meta name="description" content="Семейная ферма в Ленобласти. Своя клубника оптом в СПб и ЛО. Сбор в день заказа. Доставка от 1 ящика. Работаем с HoReCa, переработчиками и магазинами.">
<meta name="keywords" content="клубника оптом СПб, свежая клубника Ленинградская область, ягода оптом от производителя, клубника ресторанам СПб, клубника кондитерским">
<link rel="canonical" href="https://lenyagoda.ru/">
<meta name="robots" content="index, follow">
<meta name="format-detection" content="telephone=yes">

<!-- Open Graph -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="ЛенЯгода">
<meta property="og:title" content="ЛенЯгода — свежая клубника оптом в СПб">
<meta property="og:description" content="Клубника сегодняшнего сбора под ваш заказ. От 1 ящика. Доставка по СПб и ЛО.">
<meta property="og:image" content="https://lenyagoda.ru/images/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="https://lenyagoda.ru/">
<meta property="og:locale" content="ru_RU">

<!-- Twitter Card -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="ЛенЯгода — свежая клубника оптом в СПб">
<meta name="twitter:description" content="Сбор в день заказа. Доставка от 1 ящика по СПб и ЛО.">
<meta name="twitter:image" content="https://lenyagoda.ru/images/og-image.jpg">

<!-- Favicon -->
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🍓</text></svg>">
```

### 6.2 Структура заголовков

```
H1: Свежая клубника оптом в Санкт-Петербурге
  └ H2: Доверие (статистика)
  └ H2: Кому подходит наша клубника
  └ H2: Почему выбирают нас
  └ H2: Сорта и сезонность
  └ H2: Как мы работаем
  └ H2: Цены и объёмы
  └ H2: Отзывы клиентов
  └ H2: Фотогалерея
  └ H2: Часто задаваемые вопросы
  └ H2: Оставьте заявку
  └ H2: Контакты
```

**Правило:** 1 H1 (уникальный, с ключевыми словами), 11 H2 (по числу секций).  
Никаких пропусков уровней (H1 → H3 без H2).

### 6.3 JSON-LD (Schema.org)

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "@id": "https://lenyagoda.ru/#business",
  "name": "ЛенЯгода",
  "description": "Семейное фермерское хозяйство. Продажа свежей клубники оптом в Санкт-Петербурге и Ленинградской области.",
  "url": "https://lenyagoda.ru",
  "telephone": "+78121234567",
  "email": "info@lenyagoda.ru",
  "image": "https://lenyagoda.ru/images/og-image.jpg",
  "areaServed": [
    { "@type": "City", "name": "Санкт-Петербург" },
    { "@type": "State", "name": "Ленинградская область" }
  ],
  "address": {
    "@type": "PostalAddress",
    "addressLocality": "Ленинградская область, Приозерский район",
    "addressRegion": "Ленинградская область",
    "addressCountry": "RU"
  },
  "openingHoursSpecification": [
    { "@type": "OpeningHoursSpecification", "dayOfWeek": "Monday", "opens": "07:00", "closes": "20:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": "Tuesday", "opens": "07:00", "closes": "20:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": "Wednesday", "opens": "07:00", "closes": "20:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": "Thursday", "opens": "07:00", "closes": "20:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": "Friday", "opens": "07:00", "closes": "20:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "08:00", "closes": "18:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": "08:00", "closes": "16:00" }
  ],
  "priceRange": "₽₽",
  "sameAs": [
    "https://t.me/lenyagoda",
    "https://wa.me/78121234567"
  ],
  "agriculturalOperation": {
    "@type": "AgriculturalOperation",
    "produces": {
      "@type": "AgriculturalProduct",
      "name": "Клубника свежая",
      "description": "Свежая клубника ремонтантных сортов (Альбион, Сан-Андреас, Мурано)"
    }
  }
}
</script>
```

Дополнительно: микроразметка для FAQ (каждый вопрос — `mainEntity` с `acceptedAnswer`).

### 6.4 Ключевые слова (SEO-ядро)

| Группа | Ключевые слова | Где использовать |
|--------|---------------|------------------|
| Основные | клубника оптом СПб, свежая клубника Ленинградская область, ягода оптом от производителя | H1, H2, meta description, alt, JSON-LD |
| HoReCa | клубника ресторанам СПб, клубника для кондитерских, ягода HoReCa | Секция «Сегменты ЦА», отзывы |
| Переработка | клубника для варенья оптом, ягода для заморозки, клубника на переработку | Секция «Сорта», FAQ |
| Магазины | клубника для магазинов, фермерская ягода оптом, местная клубника | Секция «Сегменты ЦА», преимущества |
| Гео | клубника СПб, Приозерский район клубника, Ленобласть клубника | Контакты, about-секция, JSON-LD |

### 6.5 Alt-тексты для изображений

Паттерн: `[описание] + [контекст] + [ключевое слово]`  
Примеры:
- `Свежая клубника на грядке, ферма ЛенЯгода, Ленинградская область`
- `Крупная ягода сорта Альбион, клубника оптом СПб`
- `Сбор клубники вручную, свежая ягода для ресторанов`
- `Упаковка клубники в ящики, доставка по Санкт-Петербургу`
- `Отзыв клиента: клубника ЛенЯгода в десерте ресторана`

---

## 7. Рекомендации по изображениям

### 7.1 Размеры и форматы

| Секция | Изображение | Рекомендуемый размер | Формат | Особенности |
|--------|------------|----------------------|--------|-------------|
| Hero | Фон: поле клубники | 1920×1080 px | WebP (с fallback JPG) | `object-fit: cover`, preload |
| Hero | Продукт: крупная клубника | 800×800 px | WebP | Прозрачный фон / изолированный объект |
| Блок доверия | Иконки (SVG) | 28×28 px | Inline SVG | Цвет через `currentColor` |
| Сегменты ЦА | Иконки (SVG) | 28×28 px | Inline SVG | Уникальная иконка на сегмент |
| Сорта | Фото каждого сорта | 600×400 px | WebP | Крупный план ягоды с подписью |
| Схема работы | Иконки шагов (SVG) | 32×32 px | Inline SVG | Нумерация CSS-псевдоэлементами |
| Галерея | Поле, сбор, упаковка, доставка | 800×600 px | WebP | 6–8 фото, квадратная сетка |
| Отзывы | Фото продукции клиентов | 400×400 px | WebP | Фото десерта/упаковки с продуктом |
| Форма | Фон или продукт рядом | 400×300 px | WebP | Декоративное, low priority |

### 7.2 Стратегия генерации через Pollinations / Wikimedia

**Pollinations.ai:**  
- Prompt: `fresh strawberries on a bush, farm field, natural lighting, photorealistic, high detail, 4k`  
- Размер: `?width=1920&height=1080` для hero  
- Стиль: `&model=flux` для фотореализма  

**Wikimedia Commons (реальные фото):**  
- Поиск: `strawberry farm Russia`, `земляника садовая Ленинградская область`  
- Лицензия: CC-BY-SA 4.0 или Public Domain  
- Fallback: при недоступности Pollinations  

**Локальное хранение:**  
- Все изображения лежат в `/opt/data/images/` на сервере  
- Имена файлов: `hero-field.webp`, `product-albion.webp`, `gallery-harvest-01.webp`  
- Caddy раздаёт с `Cache-Control: public, max-age=2592000` (30 дней)  

### 7.3 Оптимизация

```html
<!-- Preload hero image for LCP -->
<link rel="preload" as="image" href="/images/hero-field.webp" type="image/webp">

<!-- Responsive images with srcset (если нужно) -->
<img src="/images/hero-field-800.webp"
     srcset="/images/hero-field-400.webp 400w,
             /images/hero-field-800.webp 800w,
             /images/hero-field-1200.webp 1200w"
     sizes="100vw"
     alt="Поле клубники фермы ЛенЯгода, Ленинградская область"
     width="1920" height="1080"
     loading="eager"   <!-- only for hero -->
     decoding="async">

<!-- Галерея — lazy loading -->
<img src="/images/gallery-01-thumb.webp"
     data-src="/images/gallery-01.webp"
     alt="Сбор свежей клубники на ферме ЛенЯгода"
     width="800" height="600"
     loading="lazy"
     class="gallery-item lazy">
```

---

## 8. Производительность — детальные требования

### 8.1 Оптимизации

| Область | Действие | Ожидаемый эффект |
|---------|---------|------------------|
| CSS | Inline + минификация | −1 HTTP-запрос, −5–10 КБ (gzip) |
| Шрифты | `preconnect` + `font-display: swap` | −200 мс FCP |
| JS | Минификация, в конце `<body>` | −50 мс TBT |
| Изображения | WebP + lazy loading (кроме hero) | −30–50% размера |
| Hero-изображение | `<link rel="preload">` | −300 мс LCP |
| Иконки | Inline SVG | −2–3 HTTP-запроса |
| Кэш Caddy | `Cache-Control: public, max-age=2592000` для статики | 0 повторных загрузок при возврате |
| Gzip/Brotli | Caddy по умолчанию | −60–70% размера HTML |

### 8.2 Lighthouse-цели

| Метрика | Mobile | Desktop |
|---------|--------|---------|
| Performance | ≥ 85 | ≥ 95 |
| Accessibility | ≥ 95 | ≥ 95 |
| Best Practices | ≥ 90 | ≥ 90 |
| SEO | 100 | 100 |

### 8.3 Core Web Vitals

- **LCP:** hero image preloaded, ≤ 400 KB, WebP → target < 2.0s
- **FID:** no blocking JS → target < 50ms
- **CLS:** all images have explicit `width` + `height`, font-display swap → target < 0.05

---

## 9. Caddyfile (конфигурация сервера)

```
lenyagoda.ru {
    root * /opt/data/www/lenyagoda
    file_server
    
    # Security headers
    header {
        X-Content-Type-Options "nosniff"
        X-Frame-Options "DENY"
        Referrer-Policy "strict-origin-when-cross-origin"
        Permissions-Policy "geolocation=(), microphone=(), camera=()"
    }
    
    # Cache static assets
    @static {
        path *.webp *.jpg *.png *.svg *.css *.js
    }
    header @static Cache-Control "public, max-age=2592000, immutable"
    
    # Compress
    encode gzip
    
    # Health check
    @health {
        path /health
    }
    respond @health "OK" 200
    
    # Logs
    log {
        output file /var/log/caddy/lenyagoda-access.log
    }
}
```

---

## 10. Процесс разработки и деплой

### 10.1 Порядок сборки

1. **Скелет HTML** — все 13 секций с пустыми контейнерами, навигация, якоря
2. **CSS-переменные** + mobile-first сетка + типографика
3. **Hero-секция** — фон, заголовок, CTA, анимация
4. **Блок доверия + УТП** — счётчики, карточки
5. **Сегменты ЦА + Сорта** — карточки с иконками
6. **Схема работы + Прайс** — шаги и таблица
7. **Отзывы + Галерея** — контент с фото
8. **FAQ + Форма + Контакты** — интерактив
9. **Футер** — соцсети, политика
10. **JavaScript** — все 4 модуля
11. **SEO** — мета-теги, JSON-LD, alt
12. **Telegram Bot** — токен, тестирование отправки
13. **Изображения** — генерация, оптимизация, вставка

### 10.2 Размеры файлов (оценка)

| Файл | Размер (сырой) | Размер (gzip) |
|------|---------------|---------------|
| `index.html` (всё inline) | ~35–45 КБ | ~12–16 КБ |
| Изображения (1 hero + 6 галерея + 4 продукт) | ~600–800 КБ | N/A |
| **Total page weight** | **~650–850 КБ** | **~300–400 КБ загружено** |

---

## 11. Структура данных (data model)

Вся структура данных статична (в HTML). Псевдо-модель для CMS (если понадобится в будущем):

```json
{
  "business": {
    "name": "ЛенЯгода",
    "type": "Семейное фермерское хозяйство",
    "location": "Ленинградская область, Приозерский район",
    "phone": "+7 (812) 123-45-67",
    "telegram": "@lenyagoda",
    "whatsapp": "+78121234567",
    "email": "info@lenyagoda.ru",
    "founded": 2022
  },
  "statistics": {
    "yearsInMarket": 4,
    "tonsPerSeason": 10,
    "satisfiedClients": 98,
    "sectionsCount": 13
  },
  "varieties": [
    {
      "name": "Альбион",
      "characteristic": "Крупная, плотная, тёмно-красная, транспортабельная",
      "bestFor": ["Десерты", "Доставка", "Продажа"],
      "season": "июнь–сентябрь",
      "brix": 8,
      "image": "variety-albion.webp"
    },
    { "name": "Сан-Андреас", "characteristic": "Сладкая, сочная, универсальная", "bestFor": ["Варенье", "Джемы", "Свежий рынок"], "season": "июнь–октябрь", "brix": 9, "image": "variety-sanandreas.webp" },
    { "name": "Мурано", "characteristic": "Ярко-красная, ароматная, высокая урожайность", "bestFor": ["Соки", "Пюре", "Заморозка"], "season": "июнь–сентябрь", "brix": 7.5, "image": "variety-murano.webp" },
    { "name": "Мальвина", "characteristic": "Поздняя, очень сладкая, темно-бордовая", "bestFor": ["Десерты", "Элитный сегмент"], "season": "август–октябрь", "brix": 10, "image": "variety-malvina.webp" }
  ],
  "audienceSegments": [
    { "id": "horeca", "label": "HoReCa", "minOrder": 3, "icon": "chef-hat" },
    { "id": "processing", "label": "Переработчики", "minOrder": 30, "icon": "factory" },
    { "id": "retail", "label": "Магазины", "minOrder": 10, "icon": "shop" },
    { "id": "wholesale", "label": "Частные оптовики", "minOrder": 1, "icon": "box" }
  ],
  "processSteps": [
    { "step": 1, "title": "Заявка", "description": "Оставьте заявку на сайте или в WhatsApp" },
    { "step": 2, "title": "Подтверждение", "description": "Мы уточняем сорт, объём, время доставки" },
    { "step": 3, "title": "Сбор", "description": "Собираем ягоду утром в день доставки" },
    { "step": 4, "title": "Доставка", "description": "Привозим в охлаждаемом транспорте" }
  ],
  "pricing": [
    { "item": "1 ящик (1-2 кг)", "price": "По запросу", "note": "Тестовый заказ" },
    { "item": "От 10 кг", "price": "По запросу", "note": "Низкая цена за кг" },
    { "item": "От 50 кг", "price": "По запросу", "note": "Оптовая скидка" },
    { "item": "Сезонный контракт", "price": "Индивидуально", "note": "Фиксация цены" }
  ],
  "reviews": [
    { "author": "Анна", "role": "Кондитерская «Клюква»", "text": "Берём клубнику для тортов второй сезон...", "rating": 5 },
    { "author": "Иван", "role": "Кафе «Чиполлино»", "text": "Работали раньше через базу...", "rating": 5 }
  ],
  "faq": [
    { "q": "Какой минимальный заказ?", "a": "От 1 ящика (от 5–10 кг в зависимости от сорта и сезона)." },
    { "q": "Есть ли фиксированная цена на сезон?", "a": "Цена плавающая по рынку — уточняйте перед заказом." },
    { "q": "Можно ли попробовать перед заказом?", "a": "Да, приезжайте на ферму или закажите тестовую партию." }
  ]
}
```

---

## 12. Миграция с MVP на полноценный сайт

### Фаза 1 (сейчас) — MVP landing
- Один `index.html`, 13 секций
- Inline CSS + JS
- Изображения с Unsplash (временные)
- Форма отправляет в Telegram
- Caddy раздаёт статику

### Фаза 2 — Расширение
- **GrapesJS** (уже установлен на порту 8092) — визуальное редактирование
- **Блог** — отдельные HTML-страницы, каждая как копия index.html с изменённым контентом
- **Страницы сортов** — детальные страницы для SEO
- **Страница «О ферме»** — история, фото команды, карта

### Фаза 3 — CMS (только если нужна)
- Деплой лёгкой CMS (Kirby / Grav / Statamic — flat-file, без MySQL)
- Импорт данных из JSON-модели выше
- Автоматическая генерация страниц из шаблонов

---

## 13. Риски и митигация

| Риск | Вероятность | Влияние | Митигация |
|------|-------------|---------|-----------|
| Telegram Bot токен украден из JS | Средняя | Средняя (спам в бота) | Ограничить команды бота в BotFather; добавить reCAPTCHA при первой жалобе |
| Pollinations изображения низкого качества | Высокая | Средняя (внешний вид) | Fallback на Wikimedia фото; предварительная валидация |
| LCP > 2.5s на медленном 3G | Средняя | Высокая (потеря клиентов) | WebP + preload hero + сжатие hero до 200 КБ |
| Клиенты не находят форму (13 секций — много) | Средняя | Средняя | Липкая CTA-кнопка «Заказать» в нижней части экрана на мобильных |
| Отсутствие аналитики | Низкая | Средняя | Добавить Яндекс.Метрику (счётчик в footer, async) |
| Salted hash в URL (Yonote issue) | Низкая | Низкая | Не актуально для статики на Caddy |

---

## 14. Сводка (key takeaways)

1. **Один файл** — `index.html` со всем inline (кроме шрифтов Google Fonts)
2. **Mobile-first** — 1 колонка на мобильных → 2 на планшетах → 4 на десктопе
3. **13 семантических секций** — `<section>` с id-якорями, `<nav>`, `<main>`, `<footer>`
4. **4 JS-модуля** — бургер, анимации, FAQ, форма→Telegram (ничего лишнего)
5. **Telegram Bot API** — прямая отправка из браузера через `fetch()`, без бэкенда
6. **SEO** — микроразметка JSON-LD (LocalBusiness + FAQPage), строгая иерархия H1-H2, OG-теги
7. **Изображения** — WebP, lazy loading (кроме hero), предзагрузка hero, alt с ключевыми словами
8. **Caddy** — HTTPS автоматом, Brotli/gzip, кэширование статики на 30 дней
9. **Производительность** — target LCP < 2.0s, Lighthouse SEO 100

---

*Документ создан 25.06.2026. Все технические решения обоснованы в колонках «Почему», «Альтернативы», «Риски».*  
*YAGNI-принцип соблюдён: ни одного компонента, который не нужен прямо сейчас.*
