# Sport Priority — Полная карта функций

Источник: разбор APK com.sportpriority.app v4.5.3

## Техстек приложения
- Ionic (Angular) + Capacitor — гибридное мобильное приложение
- Firebase Auth — аутентификация
- REST API: `api.sportpriority.com/v1/`
- Web: `my.sportpriority.com` (кабинет клуба)
- Платежи: `pay.sportpriority.com`
- WebSocket: `wg.sportpriority.com`
- Медиа: `media.sportpriority.com/img/`

## Дизайн-система
- **Шрифт**: Comfortaa (Regular + Bold)
- **Градиент**: #5f498f → #d62445 (фиолетовый → красный)
- **Акцент**: #d62445
- **Фон**: #e4e8f1 (светлый серо-голубой)
- **Карточки**: #f8fafe, скруглённые 16px
- **Кастомные иконки**: sportpriority.svg (317KB шрифт)
- **Тёмная тема**: #232527 фон

## Все страницы приложения (22 блока)

### 1. 🏠 Главная (home, tab-main-cards)
Лента рекомендаций, карточки клубов

### 2. 📅 Расписание (tab-main-schedule, schedule-choice, schedule-classes, schedule-class-details, schedule-direction, schedule-help)
Календарь, выбор времени, детали занятий

### 3. 🔍 Поиск (search-index, search-results, search-results-cards, search-results-map, search-results-predefined)
Поиск клубов с картой и списком

### 4. 👤 Профиль (profile, user-photo, login-item-edit)
Личный кабинет, аватар, редактирование

### 5. 🔐 Авторизация (login, registration, restore-password, login-social)
Вход по телефону, соцсети, восстановление

### 6. 🏋️ Мои клубы (user-clubs, user-places)
Список клубов пользователя

### 7. 🎫 Абонементы (subscriptions, subscriptions-details, subscriptions-details/receipt)
Просмотр, детали, квитанции

### 8. 🛒 Корзина (cart)
Множественное бронирование (корзина)

### 9. 💳 Баланс (balanse)
Счёт, история пополнений

### 10. 🎁 Сертификаты (certificate, certificate-design, certificate-text, my-certificate)
Подарочные сертификаты

### 11. 💬 Чаты (chat, main-chats)
Переписка с клубом/тренером

### 12. 💰 Продажи (sales)
История покупок

### 13. 📊 События (main-events, club-events, club-event, events-line-cards)
Мероприятия и акции

### 14. ⭐ Отзывы (feedback)
Отзывы и оценки

### 15. 📍 Детали клуба (club-details-about, coaches, directions, reviews, schedule, rent, subscriptions, atletica)
Полная информация о клубе

### 16. 📚 Курсы (course-details)
Онлайн-курсы

### 17. 🗺️ Карта (map-popup)
Карта с клубами

### 18. 📖 Инструкция (howitworsk, instruction)
Как это работает

### 19. 📄 Оферта (offer)
Договор оферты

### 20. 💳 Подтверждение оплаты (payment-confirmation)
Страница после оплаты

### 21. 🎉 Промо (promo)
Акции и промо-коды

### 22. 🔧 Дополнительно (criteria-summary, training-category-select, listorganizations)
Критерии, категории

## Что адаптировать для одно-клуба (Тело в балансе)
- [x] Расписание → календарь с качелями
- [x] Профиль → личный кабинет
- [x] Авторизация → вход по телефону
- [x] Мои клубы → не нужно (один клуб)
- [x] Абонементы → назначение админом
- [x] Корзина → множественная запись
- [ ] Сертификаты → не нужно
- [ ] Чаты → можно через Telegram
- [ ] Поиск/карта → не нужно
- [ ] Платежи → не нужно (по условию)
