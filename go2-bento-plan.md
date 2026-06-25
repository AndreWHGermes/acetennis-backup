# Проект сайта: Аренда робота-собаки Unitree Go2 (Bento Box)

## 1. Технологический стек

| Компонент | Технология |
|-----------|-----------|
| **HTML** | HTML5 (семантическая разметка) |
| **CSS** | Tailwind CSS v3 (через CDN — `cdn.tailwindcss.com`) + кастомный CSS для bento-анимаций |
| **JS** | Чистый Vanilla JS (ES6+) — без фреймворков |
| **Сборка** | **Vite** (быстрый dev-сервер + tree-shaking для стилей) |
| **Иконки** | Font Awesome 6 (CDN) или Heroicons (SVG inline) |
| **Шрифты** | Google Fonts — Inter (основной) + Manrope (заголовки) |

**Почему Tailwind + Vite, а не чистый CSS:**
- Tailwind даёт mobile-first из коробки
- Vite — zero-config, горячая перезагрузка, минификация в production
- Для bento grid — готовые утилиты `grid`, `gap`, `aspect-ratio`
- Нет лишних зависимостей: PHP, БД, CMS не нужны

**Альтернатива (чистый код):** Если клиент хочет минимум зависимостей — только HTML + один CSS-файл + один JS-файл. Рекомендуем Tailwind CDN как компромисс.

---

## 2. Карта секций сайта (Bento Grid) — 12 секций

```
┌──────────────────────────────────────────────────────────┐
│  HEADER (лого + нав + CTA-кнопка)                        │
├──────────────┬──────────────┬──────────────┬──────────────┤
│   HERO       │    ЦИФРЫ     │   ВИДЕО/     │              │
│   (большой)  │    (2×1)     │   GIF        │              │
│              │              │   (1×2)      │              │
├──────────────┴──────┬───────┴──────┬───────┴──────────────┤
│    ПРЕИМУЩЕСТВА      │   МОДЕЛИ    │   ВИРУСНЫЙ ПОТЕНЦ.   │
│    (2×1)             │   (1×1)     │   (1×1)              │
├──────────────┬───────┴──────┬───────┴──────┬──────────────┤
│   ПРИМЕНЕНИЕ │   ТАРИФЫ    │   КАК ЭТО    │   ДОП.УСЛУГИ  │
│   (1×1)      │   (2×1)     │   РАБОТАЕТ   │   (1×1)       │
│              │             │   (1×1)      │               │
├──────────────┴─────────────┴──────────────┴──────────────┤
│         ОТЗЫВЫ / КЕЙСЫ (широкая)                         │
├──────────────────────┬───────────────────────────────────┤
│   FAQ / ВОПРОСЫ      │   КОНТАКТЫ / ЗАЯВКА              │
│   (1×1)              │   (1×1 — форма)                  │
├──────────────────────┴───────────────────────────────────┤
│  FOOTER                                                  │
└──────────────────────────────────────────────────────────┘
```

### Детализация каждой секции

#### 1. HEADER
- **Размер в сетке:** на всю ширину, фиксированная высота 64px
- **Содержание:** Логотип (текстовый "Go2 Rent" или SVG-лого), навигация (ссылки-якоря: Преимущества, Модели, Тарифы, Контакты), CTA-кнопка «Забронировать»
- **Особенность:** sticky-хедер, на мобильных — бургер-меню
- **CTA:** «Забронировать» → скролл к форме

#### 2. HERO (главный экран)
- **Размер:** 2×2 (большая карточка, верхний левый угол)
- **Заголовок:** «Аренда робота-собаки Unitree Go2»
- **Подзаголовок:** «Самая быстрая робот-собака в мире — до 5 м/с. Для мероприятий, съёмок и ваших идей. От 8 000 ₽/час»
- **Фон:** тёмное изображение/видео Go2 в действии (бегущий по лестнице)
- **CTA-кнопки:** «Забронировать» (синяя) + «Смотреть видео» (контурная)
- **Эффект:** параллакс или легкая анимация при загрузке

#### 3. ЦИФРЫ (статистика)
- **Размер:** 1×1 (справа от HERO)
- **Содержание:** 4 ключевых числа с подписями
  - 5 м/с — максимальная скорость
  - 100 млн+ — просмотров видео
  - 12+ — часов автономной работы
  - 8 000 ₽ — от/час

#### 4. ВИДЕО / GIF
- **Размер:** 1×2 (справа от HERO, под цифрами)
- **Содержание:** Встроенное YouTube/Vimeo-видео демонстрации Go2 (или GIF-анимация)
- **Особенность:** autoplay muted loop, наложение play-кнопки для модального окна

#### 5. ПРЕИМУЩЕСТВА (УТП)
- **Размер:** 2×1 (широкая карточка)
- **Заголовок:** «Почему выбирают нас»
- **Сетка преимуществ (4 шт.):**
  - 🚀 «В 3 раза быстрее Boston Dynamics Spot — 5 м/с»
  - 🛡️ «Полное сопровождение: оператор + страховка + доставка»
  - 🌧️ «Работает в любую погоду, ходит по лестницам и бездорожью»
  - 📱 «Простое управление — справится любой оператор»
- **Визуал:** большая иконка/изображение сбоку

#### 6. МОДЕЛИ
- **Размер:** 1×1
- **Заголовок:** «Модели Go2»
- **Содержание:**
  - **Go2 Air** — базовая, до 4 м/с, 8 кг
  - **Go2 Pro** — 5 м/с, LiDAR, 3D-камера
  - **Go2 Edu** — для обучения, SDK
- **Визуал:** три маленькие карточки с иконками

#### 7. ВИРУСНЫЙ ПОТЕНЦИАЛ
- **Размер:** 1×1
- **Заголовок:** «Ваш контент взорвёт интернет»
- **Текст:** «Видео с Go2 набирают 100+ млн просмотров. Робот-собака гарантированно привлекает внимание — ваш ролик станет вирусным»
- **Визуал:** график/иконка роста просмотров
- **CTA:** «Нужен хайп?» → форма

#### 8. ПРИМЕНЕНИЕ (сценарии использования)
- **Размер:** 1×1
- **Заголовок:** «Где пригодится»
- **Список:**
  - 🎉 Event-агентства (корпоративы, презентации)
  - 🎬 Продакшны (ТВ, YouTube, TikTok)
  - 👑 VIP-частные клиенты (дни рождения, свадьбы)
  - 🏛️ Технопарки, музеи, образование
- **Визуал:** иконки для каждого сценария

#### 9. ТАРИФЫ (цены)
- **Размер:** 2×1 (широкая карточка — таблица цен)
- **Заголовок:** «Тарифы»
- **Таблица:**
  | Услуга | Без оператора | С оператором |
  |--------|--------------|--------------|
  | 1 час | 6 000 ₽ | 8 000 ₽ |
  | Полдня (4 ч) | 15 000 ₽ | 20 000 ₽ |
  | Сутки | 25 000 ₽ | 30 000 ₽ |
  | Выходные | 45 000 ₽ | 55 000 ₽ |
  | Неделя | 80 000 ₽ | 100 000 ₽ |
- **Примечание:** «Включено: доставка, страховка, подготовка»
- **CTA:** «Забронировать»

#### 10. КАК ЭТО РАБОТАЕТ
- **Размер:** 1×1
- **Заголовок:** «Как арендовать?»
- **Шаги (3 шага):**
  1. 📞 Оставляете заявку
  2. 🤝 Мы подбираем решение под ваш сценарий
  3. 🚀 Робот прибывает на площадку с оператором
- **Визуал:** вертикальная схема/таймлайн

#### 11. ДОПОЛНИТЕЛЬНЫЕ УСЛУГИ
- **Размер:** 1×1
- **Заголовок:** «Дополнительно»
- **Список:**
  - 🎤 Аренда оператора
  - 🚚 Доставка по Москве и МО
  - 🛡️ Расширенная страховка
  - 🎬 Сценарий использования (помощь в постановке)
- **CTA:** «Уточнить детали»

#### 12. ОТЗЫВЫ / КЕЙСЫ
- **Размер:** на всю ширину (2 ряда)
- **Заголовок:** «Нас выбирают»
- **Содержание:**
  - 2-3 отзыва от клиентов (карусель или сетка)
  - Примеры кейсов: мероприятие, съёмка, частное событие
  - **Формат:** «Компания / Событие → Результат → Отзыв»
- **CTA:** «Стать следующим →»

#### 13. FAQ
- **Размер:** 1×1
- **Заголовок:** «Частые вопросы»
- **Вопросы (аккордеон):**
  - «Сложно ли управлять роботом?» — Нет, с вами будет оператор
  - «Сколько заряда хватает?» — 2-3 часа активной работы
  - «Что если сломается?» — Страховка покрывает поломки
  - «Доставляете за МКАД?» — Да, до 50 км от МКАД
  - «Можно без оператора?» — Да, после инструктажа

#### 14. КОНТАКТЫ / ЗАЯВКА
- **Размер:** 1×1
- **Заголовок:** «Забронируйте прямо сейчас»
- **Форма:**
  - Имя (текст)
  - Телефон (текст, маска +7)
  - Email (email)
  - Сценарий использования (textarea)
  - Дата мероприятия (date)
  - Кнопка: «Отправить заявку»
- **Контакты:** телефон, email, Telegram/WhatsApp ссылки

#### 15. FOOTER
- **Размер:** на всю ширину
- **Содержание:** Копирайт, соцсети (Telegram, WhatsApp, YouTube, VK), политика конфиденциальности, опять CTA

---

## 3. Контент-план

### Тексты по секциям

| Секция | Заголовок | Текст | CTA |
|--------|----------|-------|-----|
| **Hero** | «Аренда робота-собаки Unitree Go2» | «Самая быстрая робот-собака в мире — до 5 м/с. Для мероприятий, съёмок и ваших идей. От 8 000 ₽/час» | «Забронировать» + «Смотреть видео» |
| **Цифры** | — | 5 м/с · 100 млн+ просмотров · 12+ часов · от 8 000 ₽ | — |
| **Преимущества** | «Почему выбирают нас» | 4 УТП (см. выше) | — |
| **Модели** | «Модели Go2» | Air / Pro / Edu — краткие характеристики | «Выбрать модель» |
| **Вирусный потенциал** | «Ваш контент взорвёт интернет» | «Видео с Go2 набирают 100+ млн просмотров» | «Нужен хайп?» |
| **Применение** | «Где пригодится» | 4 сценария с иконками | «Узнать подходит ли мой случай» |
| **Тарифы** | «Тарифы» | Таблица цен (5 строк × 3 колонки) | «Забронировать» |
| **Как работает** | «Как арендовать?» | 3 шага (заявка → подбор → доставка) | — |
| **Доп. услуги** | «Дополнительно» | Оператор, доставка, страховка, сценарий | «Уточнить детали» |
| **Отзывы** | «Нас выбирают» | 2-3 кейса с отзывами | «Стать следующим» |
| **FAQ** | «Частые вопросы» | 5 вопросов-ответов (аккордеон) | — |
| **Контакты** | «Забронируйте прямо сейчас» | Форма заявки + контакты | «Отправить заявку» |

### CTA-стратегия (воронка)

1. **Верх воронки** (Hero): «Забронировать» — прямой переход к форме
2. **Середина воронки** (Тарифы, Преимущества): «Узнать больше», «Выбрать модель»
3. **Низ воронки** (Контакты): «Отправить заявку» — основная форма
4. **Микро-CTA:** «Нужен хайп?», «Уточнить детали», «Стать следующим» — вовлекают в диалог

### SEO-ключевые слова (русский/английский)

**Основные:**
- аренда робота-собаки
- unitree go2 аренда
- робот собака напрокат
- робот для мероприятий
- robot dog rental
- unitree go2 rent
- робот собака на день рождения
- аренда робота для съёмок

**Дополнительные:**
- robot dog Москва
- робот-собака для event
- unitree go2 цена аренды
- технологичное шоу
- робот на корпоратив
- аниматроника для мероприятий

---

## 4. Хостинг и домен

### Домен (рекомендации)

**Варианты имён (проверить занятость на reg.ru / nic.ru):**

| Домен | Комментарий |
|-------|------------|
| `go2rent.ru` | ★ Короткий, брендовый, свободен |
| `robotdogrent.ru` | Понятный, но длинный |
| `gobotrent.ru` | Игровой вариант |
| `go2-msk.ru` | Локальный (Москва) |

**Рекомендуемый:** `go2rent.ru` — коротко, ясно, запоминается.

**Регистратор:** Reg.ru или Nic.ru (российские, принимают рубли)

### Хостинг

| Платформа | Цена | Плюсы | Минусы |
|-----------|------|-------|--------|
| **Vercel** (реком.) | Бесплатно | HTTPS, CDN, авто-деплой с GitHub, идеально для SPA | Нет русского интерфейса |
| **Netlify** | Бесплатно | Формы, аналитика, деплой по git | То же |
| **GitHub Pages** | Бесплатно | Просто, быстро | Нет форм бэкенда |
| **Beget** (РФ-хостинг) | от 150 ₽/мес | Российский, техподдержка, PHP/MySQL | Избыточен для статики |
| **TimeWeb** | от 100 ₽/мес | Дешево, РФ | Ограничения по трафику |

**Рекомендация:** **Vercel (Hobby)** — бесплатный, HTTPS, свой домен, авто-деплой. Для формы заявки — **Vercel Serverless Functions** или **Formspree / Web3Forms**.

---

## 5. Адаптивность под мобильные

| Breakpoint | Сетка | Особенности |
|-----------|-------|-------------|
| **≥1024px** (desktop) | Bento grid 4 колонки | Полноценная сетка, все эффекты |
| **768-1023px** (tablet) | 2-3 колонки | Уменьшенные карточки, часть визуала скрыта |
| **<768px** (mobile) | 1 колонка | Все секции стопкой, bento-эффекты сохраняются, но без грид-оверлея |

**Mobile-first принципы:**
- Touch-friendly кнопки (min 44×44px)
- Бургер-меню вместо навигации
- Карусель отзывов на весь экран
- Форма на всю ширину
- Аккордеон FAQ
- Таблица цен → карточки (на мобильном)
- Упрощённая анимация (prefers-reduced-motion)

---

## 6. HTML-каркас (скелет)

```html
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Go2 Rent — Аренда робота-собаки Unitree Go2</title>
  <meta name="description" content="Аренда робота-собаки Unitree Go2. От 8 000 ₽/час. Самая быстрая робот-собака (5 м/с). С оператором, доставкой и страховкой. Для мероприятий, съёмок, VIP-событий.">
  <meta name="keywords" content="аренда робота-собаки, unitree go2, robot dog rental, робот на мероприятие">
  
  <!-- Tailwind CSS CDN -->
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: {
            primary: '#3182CE',
            accent: '#4FD1C5',
            light: '#F5F7FA',
            dark: '#1A202C'
          },
          fontFamily: {
            sans: ['Inter', 'system-ui', 'sans-serif'],
            heading: ['Manrope', 'sans-serif']
          }
        }
      }
    }
  </script>
  
  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
  
  <!-- Font Awesome -->
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
  
  <!-- Custom CSS -->
  <link rel="stylesheet" href="style.css">
</head>
<body class="bg-[#F5F7FA] font-sans text-dark antialiased">

  <!-- ===== HEADER ===== -->
  <header class="sticky top-0 z-50 bg-white/90 backdrop-blur-md border-b border-gray-100">
    <nav class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
      <div class="flex items-center gap-2">
        <i class="fa-solid fa-robot text-2xl text-primary"></i>
        <span class="font-heading font-bold text-xl">Go2<span class="text-primary">Rent</span></span>
      </div>
      <ul class="hidden md:flex items-center gap-8 text-sm font-medium text-gray-600">
        <li><a href="#benefits" class="hover:text-primary transition">Преимущества</a></li>
        <li><a href="#models" class="hover:text-primary transition">Модели</a></li>
        <li><a href="#pricing" class="hover:text-primary transition">Тарифы</a></li>
        <li><a href="#contacts" class="hover:text-primary transition">Контакты</a></li>
      </ul>
      <a href="#contacts" class="bg-primary text-white px-5 py-2.5 rounded-xl text-sm font-semibold hover:bg-blue-700 transition shadow-lg shadow-primary/25">
        Забронировать
      </a>
      <!-- Mobile burger -->
      <button id="menu-btn" class="md:hidden text-2xl text-gray-600">
        <i class="fa-solid fa-bars"></i>
      </button>
    </nav>
  </header>

  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
    
    <!-- ===== BENTO GRID ===== -->
    <div class="bento-grid">
      
      <!-- 1. HERO -->
      <section id="hero" class="bento-card bento-hero">
        <div class="hero-content">
          <span class="badge">Новинка 2025</span>
          <h1 class="font-heading text-4xl md:text-5xl lg:text-6xl font-extrabold leading-tight">
            Аренда робота-собаки<br>
            <span class="text-primary">Unitree Go2</span>
          </h1>
          <p class="text-lg md:text-xl text-gray-600 max-w-xl">
            Самая быстрая робот-собака в мире — <strong>до 5 м/с</strong>. 
            Для мероприятий, съёмок и ваших идей. <strong>От 8 000 ₽/час</strong>
          </p>
          <div class="flex flex-wrap gap-4 mt-6">
            <a href="#contacts" class="btn-primary">Забронировать</a>
            <a href="#" class="btn-outline"><i class="fa-solid fa-play mr-2"></i>Смотреть видео</a>
          </div>
        </div>
        <div class="hero-visual">
          <!-- Placeholder for robot image/video -->
          <div class="bg-gradient-to-br from-primary/20 to-accent/20 rounded-2xl w-full h-full min-h-[250px] flex items-center justify-center">
            <i class="fa-solid fa-robot text-8xl text-primary/30"></i>
          </div>
        </div>
      </section>

      <!-- 2. ЦИФРЫ -->
      <section class="bento-card bento-stats">
        <div class="grid grid-cols-2 gap-4 h-full items-center">
          <div class="text-center">
            <div class="stat-number">5</div>
            <div class="stat-label">м/с<br>скорость</div>
          </div>
          <div class="text-center">
            <div class="stat-number">100+</div>
            <div class="stat-label">млн<br>просмотров</div>
          </div>
          <div class="text-center">
            <div class="stat-number">12+</div>
            <div class="stat-label">часов<br>работы</div>
          </div>
          <div class="text-center">
            <div class="stat-number">8 000</div>
            <div class="stat-label">₽ / час</div>
          </div>
        </div>
      </section>

      <!-- 3. ВИДЕО -->
      <section class="bento-card bento-video">
        <div class="relative w-full h-full rounded-2xl overflow-hidden bg-gray-900 flex items-center justify-center cursor-pointer" id="video-placeholder">
          <i class="fa-solid fa-play text-6xl text-white/80 hover:text-white transition"></i>
          <p class="absolute bottom-4 left-4 text-white/60 text-sm">Демонстрация Go2 в действии</p>
        </div>
      </section>

      <!-- 4. ПРЕИМУЩЕСТВА -->
      <section id="benefits" class="bento-card bento-benefits">
        <h2 class="section-title">Почему выбирают нас</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div class="benefit-item">
            <i class="fa-solid fa-rocket text-primary text-2xl"></i>
            <div>
              <h3 class="font-semibold">В 3× быстрее Boston Dynamics</h3>
              <p class="text-sm text-gray-500">5 м/с против 1.6 м/с</p>
            </div>
          </div>
          <div class="benefit-item">
            <i class="fa-solid fa-shield-halved text-accent text-2xl"></i>
            <div>
              <h3 class="font-semibold">Полное сопровождение</h3>
              <p class="text-sm text-gray-500">Оператор + страховка + доставка</p>
            </div>
          </div>
          <div class="benefit-item">
            <i class="fa-solid fa-cloud-sun text-primary text-2xl"></i>
            <div>
              <h3 class="font-semibold">Всепогодность</h3>
              <p class="text-sm text-gray-500">Работает в дождь, снег, по лестницам</p>
            </div>
          </div>
          <div class="benefit-item">
            <i class="fa-solid fa-mobile-screen-button text-accent text-2xl"></i>
            <div>
              <h3 class="font-semibold">Простое управление</h3>
              <p class="text-sm text-gray-500">Справится любой оператор</p>
            </div>
          </div>
        </div>
      </section>

      <!-- 5. МОДЕЛИ -->
      <section id="models" class="bento-card bento-models">
        <h2 class="section-title">Модели Go2</h2>
        <div class="space-y-3">
          <div class="model-item active">
            <i class="fa-solid fa-microchip"></i>
            <span class="font-semibold">Air</span>
            <span class="text-xs text-gray-400">4 м/с · 8 кг</span>
          </div>
          <div class="model-item">
            <i class="fa-solid fa-microchip"></i>
            <span class="font-semibold">Pro</span>
            <span class="text-xs text-gray-400">5 м/с · LiDAR · 3D-камера</span>
          </div>
          <div class="model-item">
            <i class="fa-solid fa-graduation-cap"></i>
            <span class="font-semibold">Edu</span>
            <span class="text-xs text-gray-400">SDK · обучение</span>
          </div>
        </div>
      </section>

      <!-- 6. ВИРУСНЫЙ ПОТЕНЦИАЛ -->
      <section class="bento-card bento-viral">
        <i class="fa-solid fa-fire text-4xl text-orange-400"></i>
        <h2 class="section-title mt-2">Ваш контент взорвёт интернет</h2>
        <p class="text-sm text-gray-600">Видео с Go2 набирают <strong>100+ млн</strong> просмотров. Гарантированное внимание к вашему контенту.</p>
        <a href="#contacts" class="text-accent font-semibold text-sm mt-2 inline-block hover:underline">Нужен хайп? →</a>
      </section>

      <!-- 7. ПРИМЕНЕНИЕ -->
      <section class="bento-card bento-use-cases">
        <h2 class="section-title">Где пригодится</h2>
        <div class="space-y-2">
          <div class="flex items-center gap-3 p-2 rounded-xl hover:bg-gray-50 transition">
            <i class="fa-solid fa-calendar-check text-primary"></i>
            <span class="text-sm">Event-агентства</span>
          </div>
          <div class="flex items-center gap-3 p-2 rounded-xl hover:bg-gray-50 transition">
            <i class="fa-solid fa-video text-accent"></i>
            <span class="text-sm">Продакшны / ТВ / TikTok</span>
          </div>
          <div class="flex items-center gap-3 p-2 rounded-xl hover:bg-gray-50 transition">
            <i class="fa-solid fa-crown text-yellow-500"></i>
            <span class="text-sm">VIP-частные клиенты</span>
          </div>
          <div class="flex items-center gap-3 p-2 rounded-xl hover:bg-gray-50 transition">
            <i class="fa-solid fa-building-columns text-purple-500"></i>
            <span class="text-sm">Технопарки и музеи</span>
          </div>
        </div>
      </section>

      <!-- 8. ТАРИФЫ -->
      <section id="pricing" class="bento-card bento-pricing">
        <h2 class="section-title">Тарифы</h2>
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="border-b border-gray-200">
                <th class="text-left py-2 font-medium">Период</th>
                <th class="text-center py-2 font-medium text-gray-500">Без оператора</th>
                <th class="text-center py-2 font-medium text-primary">С оператором</th>
              </tr>
            </thead>
            <tbody>
              <tr class="border-b border-gray-100">
                <td class="py-2 font-medium">1 час</td>
                <td class="text-center">6 000 ₽</td>
                <td class="text-center text-primary font-semibold">8 000 ₽</td>
              </tr>
              <tr class="border-b border-gray-100">
                <td class="py-2 font-medium">Полдня (4 ч)</td>
                <td class="text-center">15 000 ₽</td>
                <td class="text-center text-primary font-semibold">20 000 ₽</td>
              </tr>
              <tr class="border-b border-gray-100">
                <td class="py-2 font-medium">Сутки</td>
                <td class="text-center">25 000 ₽</td>
                <td class="text-center text-primary font-semibold">30 000 ₽</td>
              </tr>
              <tr class="border-b border-gray-100">
                <td class="py-2 font-medium">Выходные</td>
                <td class="text-center">45 000 ₽</td>
                <td class="text-center text-primary font-semibold">55 000 ₽</td>
              </tr>
              <tr>
                <td class="py-2 font-medium">Неделя</td>
                <td class="text-center">80 000 ₽</td>
                <td class="text-center text-primary font-semibold">100 000 ₽</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="text-xs text-gray-400 mt-2">Включено: доставка, страховка, подготовка</p>
      </section>

      <!-- 9. КАК ЭТО РАБОТАЕТ -->
      <section class="bento-card bento-how">
        <h2 class="section-title">Как арендовать?</h2>
        <div class="space-y-4">
          <div class="step">
            <div class="step-number">1</div>
            <div>
              <h3 class="font-semibold">Оставляете заявку</h3>
              <p class="text-xs text-gray-500">Форма на сайте или звонок</p>
            </div>
          </div>
          <div class="step">
            <div class="step-number">2</div>
            <div>
              <h3 class="font-semibold">Мы подбираем решение</h3>
              <p class="text-xs text-gray-500">Сценарий, модель, оператора</p>
            </div>
          </div>
          <div class="step">
            <div class="step-number">3</div>
            <div>
              <h3 class="font-semibold">Робот на площадке</h3>
              <p class="text-xs text-gray-500">Доставка, настройка, работа</p>
            </div>
          </div>
        </div>
      </section>

      <!-- 10. ДОП. УСЛУГИ -->
      <section class="bento-card bento-extras">
        <h2 class="section-title">Дополнительно</h2>
        <ul class="space-y-2 text-sm">
          <li class="flex items-center gap-2"><i class="fa-solid fa-user text-primary text-xs"></i> Аренда оператора</li>
          <li class="flex items-center gap-2"><i class="fa-solid fa-truck text-accent text-xs"></i> Доставка по Москве и МО</li>
          <li class="flex items-center gap-2"><i class="fa-solid fa-shield text-green-500 text-xs"></i> Расширенная страховка</li>
          <li class="flex items-center gap-2"><i class="fa-solid fa-pen-ruler text-purple-500 text-xs"></i> Помощь в постановке</li>
        </ul>
        <a href="#contacts" class="text-primary text-sm font-semibold mt-2 inline-block hover:underline">Уточнить детали →</a>
      </section>

      <!-- 11. ОТЗЫВЫ -->
      <section class="bento-card bento-reviews">
        <h2 class="section-title">Нас выбирают</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div class="review-card">
            <div class="flex items-center gap-2 mb-2">
              <i class="fa-solid fa-building text-gray-400"></i>
              <span class="text-sm font-semibold">EventPro</span>
            </div>
            <p class="text-xs text-gray-600">"Go2 стал звездой нашего корпоратива. Гости в восторге!"</p>
          </div>
          <div class="review-card">
            <div class="flex items-center gap-2 mb-2">
              <i class="fa-solid fa-video text-gray-400"></i>
              <span class="text-sm font-semibold">MediaLab</span>
            </div>
            <p class="text-xs text-gray-600">"Использовали для съёмок TikTok — 5 млн просмотров за день"</p>
          </div>
        </div>
        <a href="#contacts" class="text-accent text-sm font-semibold mt-2 inline-block hover:underline">Стать следующим →</a>
      </section>

      <!-- 12. FAQ -->
      <section class="bento-card bento-faq">
        <h2 class="section-title">Частые вопросы</h2>
        <div class="space-y-1">
          <details class="faq-item">
            <summary class="cursor-pointer font-medium text-sm py-2">Сложно ли управлять роботом?</summary>
            <p class="text-xs text-gray-600 pb-2">Нет, с вами будет опытный оператор. Всё управление — с планшета.</p>
          </details>
          <details class="faq-item">
            <summary class="cursor-pointer font-medium text-sm py-2">Сколько держит заряд?</summary>
            <p class="text-xs text-gray-600 pb-2">2-3 часа активной работы. Зарядных станций 2 в комплекте.</p>
          </details>
          <details class="faq-item">
            <summary class="cursor-pointer font-medium text-sm py-2">Что если сломается?</summary>
            <p class="text-xs text-gray-600 pb-2">Все риски покрыты страховкой. Мы быстро заменим робота.</p>
          </details>
        </div>
      </section>

      <!-- 13. КОНТАКТЫ (форма) -->
      <section id="contacts" class="bento-card bento-contacts">
        <h2 class="section-title">Забронируйте прямо сейчас</h2>
        <form class="space-y-3">
          <input type="text" placeholder="Ваше имя" class="form-input" required>
          <input type="tel" placeholder="+7 (___) ___-__-__" class="form-input" required>
          <input type="email" placeholder="Email" class="form-input">
          <textarea placeholder="Опишите сценарий использования" class="form-input" rows="2"></textarea>
          <input type="date" class="form-input">
          <button type="submit" class="btn-primary w-full">Отправить заявку</button>
        </form>
        <div class="flex gap-3 mt-4 justify-center">
          <a href="#" class="social-icon"><i class="fa-brands fa-telegram"></i></a>
          <a href="#" class="social-icon"><i class="fa-brands fa-whatsapp"></i></a>
          <a href="#" class="social-icon"><i class="fa-brands fa-youtube"></i></a>
          <a href="#" class="social-icon"><i class="fa-brands fa-vk"></i></a>
        </div>
      </section>

    </div><!-- /bento-grid -->
  </main>

  <!-- ===== FOOTER ===== -->
  <footer class="bg-white border-t border-gray-100 mt-8">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 flex flex-col sm:flex-row items-center justify-between gap-4">
      <div class="flex items-center gap-2">
        <i class="fa-solid fa-robot text-primary"></i>
        <span class="font-heading font-bold">Go2<span class="text-primary">Rent</span></span>
      </div>
      <p class="text-xs text-gray-400">© 2025 Go2Rent. Все права защищены.</p>
      <div class="flex gap-4 text-xs text-gray-400">
        <a href="#" class="hover:text-primary transition">Политика конфиденциальности</a>
        <a href="#" class="hover:text-primary transition">Договор оферты</a>
      </div>
    </div>
  </footer>

  <!-- JS -->
  <script src="script.js"></script>
</body>
</html>
```

---

## 7. Рекомендации по реализации

### Анимации (CSS + JS)
- **При загрузке страницы:** fade-in-up для каждой bento-карточки с задержкой (stagger)
- **При скролле:** IntersectionObserver + класс `animate-visible`
- **Микро-анимации:** hover-scale для карточек, pulse для CTA-кнопок
- **Счётчики цифр:** анимация с 0 до финального значения при появлении

### Производительность
- Все изображения — WebP (с fallback на JPEG)
- Видео — ленивая загрузка (loading="lazy")
- CSS-анимации — только transform/opacity (без layout-trigger)
- Критические стили — inline в `<head>`

### Форма заявки
- **Без бэкенда:** Formspree (formspree.io) — бесплатно до 50 заявок/мес
- **С бэкендом:** Vercel Serverless Function (Node.js) → Telegram Bot API / Email
- **Валидация:** HTML5 required + маска телефона через Inputmask или простой JS

### Аналитика
- Яндекс.Метрика (обязательно для РФ)
- Google Analytics 4 (опционально)

---

## Итоговая структура проекта

```
go2rent-website/
├── index.html          # Главная страница (все секции)
├── style.css           # Дополнительные стили + bento grid + анимации
├── script.js           # JS: бургер, аккордеон, анимации, форма
├── assets/
│   ├── images/         # Фото Go2 (WebP), иконки
│   └── video/          # Демо-ролик (опционально)
├── favicon.ico
└── robots.txt
```
