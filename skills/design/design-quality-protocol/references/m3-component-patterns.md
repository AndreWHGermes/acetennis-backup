# Material 3 Component Patterns — Бизнес-Машина

Справочник по компонентам Google-level для сборки сайтов.
Каждый компонент использует только `var(--md-*)` токены.

Источник демо: http://91.132.57.16:8093/ace-demo.html

---

## 1. Hero секция (градиентный фон + stats)

```html
<section class="hero">
  <div class="container">
    <div class="hero-content">
      <div class="hero-badge">🎾 Премиум-клуб</div>
      <h1>Название школы</h1>
      <p>Описание в 1-2 предложения</p>
      <div class="hero-actions">
        <a href="#" class="btn btn-primary">CTA</a>
        <a href="#" class="btn btn-secondary">Вторичная</a>
      </div>
      <div class="stats">
        <div class="stat-item stagger-1">
          <div class="stat-number">15+</div>
          <div class="stat-label">Лет</div>
        </div>
        <!-- ... 4 stat items с stagger-1..4 -->
      </div>
    </div>
  </div>
</section>
```

```css
.hero {
  padding: var(--md-space-16) 0 var(--md-space-12);
  background: linear-gradient(135deg,
    var(--md-secondary) 0%,
    color-mix(in srgb, var(--md-secondary) 60%, var(--md-tertiary) 40%) 50%,
    var(--md-primary) 100%);
  text-align: center; color: white;
  position: relative; overflow: hidden;
}
.hero::before {
  content: ''; position: absolute; inset: 0;
  background:
    radial-gradient(ellipse 600px 400px at 20% 80%, rgba(101,183,48,0.3) 0%, transparent 70%),
    radial-gradient(ellipse 500px 500px at 80% 20%, rgba(37,99,235,0.2) 0%, transparent 70%);
  pointer-events: none;
}
.hero-badge {
  display: inline-flex; align-items: center; gap: var(--md-space-1);
  background: rgba(255,255,255,0.15); backdrop-filter: blur(10px);
  border-radius: var(--md-shape-full);
  padding: var(--md-space-1) var(--md-space-4);
  font-size: 13px; font-weight: 500; margin-bottom: var(--md-space-6);
  border: 1px solid rgba(255,255,255,0.2);
}
.stats {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: var(--md-space-4);
  margin-top: var(--md-space-12); padding: var(--md-space-6);
  background: rgba(255,255,255,0.08); backdrop-filter: blur(10px);
  border-radius: var(--md-shape-lg);
  border: 1px solid rgba(255,255,255,0.15);
}
.stat-number { font: var(--md-display-medium); font-weight: 700; color: white; }
```

---

## 2. Кнопки (Primary / Secondary / Outline)

```css
.btn {
  display: inline-flex; align-items: center; gap: var(--md-space-2);
  padding: var(--md-space-3) var(--md-space-6);
  border-radius: var(--md-shape-sm);
  font: var(--md-label-large); font-weight: var(--md-weight-semibold);
  cursor: pointer; border: none; text-decoration: none;
  transition: all var(--md-duration-medium) var(--md-easing-emphasized);
  position: relative; overflow: hidden;
}
.btn-primary {
  background: var(--md-primary); color: var(--md-on-primary);
  box-shadow: var(--md-elevation-2);
}
.btn-primary:hover {
  box-shadow: var(--md-elevation-3), var(--md-elevation-glow-green);
  transform: translateY(-2px);
}
.btn-secondary {
  background: rgba(255,255,255,0.15); color: white;
  backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.25);
}
.btn-outline {
  background: transparent; color: var(--md-secondary);
  border: 1.5px solid var(--md-outline-variant);
}
.btn-outline:hover {
  border-color: var(--md-primary); color: var(--md-primary);
  background: var(--md-primary-container);
}
```

---

## 3. Карточка тарифа (Pricing Card)

```html
<div class="pricing-card featured stagger-2">
  <div class="pricing-badge">Популярное</div>
  <div class="pricing-icon">👥</div>
  <h3>Групповые</h3>
  <div class="subtitle">Мини-группы до 4 человек</div>
  <div class="pricing-price">1 500 <span>₽ / час</span></div>
  <p class="desc">Описание тарифа</p>
  <ul class="pricing-features">
    <li><span class="check">✓</span> До 4 человек в группе</li>
  </ul>
  <a href="#" class="btn btn-primary" style="margin-top:auto">Выбрать</a>
</div>
```

```css
.pricing-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--md-space-5); }
.pricing-card {
  background: var(--md-surface); border-radius: var(--md-shape-lg);
  padding: var(--md-space-8);
  box-shadow: var(--md-elevation-1);
  border: 1px solid var(--md-outline-variant);
  transition: all var(--md-duration-medium) var(--md-easing-emphasized);
  display: flex; flex-direction: column;
}
.pricing-card:hover {
  box-shadow: var(--md-elevation-3);
  transform: translateY(-4px);
  border-color: var(--md-primary);
}
.pricing-card.featured {
  border: 2px solid var(--md-primary);
  box-shadow: var(--md-elevation-2), var(--md-elevation-glow-green);
  transform: scale(1.03); z-index: 1;
}
.pricing-icon {
  width: 48px; height: 48px; border-radius: var(--md-shape-md);
  background: var(--md-primary-container); color: var(--md-primary);
  display: flex; align-items: center; justify-content: center;
  margin-bottom: var(--md-space-4); font-size: 24px;
}
.pricing-features li {
  display: flex; align-items: center; gap: var(--md-space-2);
  padding: var(--md-space-2) 0;
  font: var(--md-body-medium); color: var(--md-on-surface);
  border-bottom: 1px solid var(--md-outline-variant);
}
```

---

## 4. Карточка тренера (Coach Card)

```html
<div class="coach-card stagger-1">
  <div class="coach-avatar">
    <i data-lucide="user" style="width:64px;height:64px;stroke-width:1;opacity:0.5"></i>
    <svg width="100%" height="100%" style="position:absolute;inset:0;opacity:0.06">
      <circle cx="20%" cy="20%" r="30%" fill="var(--md-primary)"/>
      <circle cx="80%" cy="80%" r="25%" fill="var(--md-secondary)"/>
    </svg>
  </div>
  <div class="coach-info">
    <h3>Имя тренера</h3>
    <div class="coach-role">Должность</div>
    <p class="coach-desc">Описание</p>
  </div>
</div>
```

```css
.coaches-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--md-space-5); }
.coach-card {
  background: var(--md-surface); border-radius: var(--md-shape-lg); overflow: hidden;
  box-shadow: var(--md-elevation-1); border: 1px solid var(--md-outline-variant);
  transition: all var(--md-duration-medium) var(--md-easing-emphasized);
}
.coach-card:hover { box-shadow: var(--md-elevation-3); transform: translateY(-4px); }
.coach-avatar {
  width: 100%; aspect-ratio: 1;
  background: linear-gradient(135deg, var(--md-primary-container), var(--md-secondary-container));
  display: flex; align-items: center; justify-content: center; font-size: 48px;
  position: relative;
}
.coach-info { padding: var(--md-space-5); }
.coach-role {
  font: var(--md-body-small); color: var(--md-primary); font-weight: var(--md-weight-medium);
  text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: var(--md-space-2);
}
```

---

## 5. Форма записи

```html
<div class="form-card">
  <form>
    <div class="form-group">
      <label>Ваше имя</label>
      <input type="text" class="form-input" placeholder="Иван Петров" required>
    </div>
    <div class="form-row">
      <div class="form-group"> ... </div>
      <div class="form-group"> ... </div>
    </div>
    <button type="submit" class="btn btn-primary">Записаться</button>
  </form>
</div>
```

```css
.form-card {
  max-width: 560px; margin: 0 auto;
  background: var(--md-surface); border-radius: var(--md-shape-xl);
  padding: var(--md-space-8); box-shadow: var(--md-elevation-3);
}
.form-group { margin-bottom: var(--md-space-4); }
.form-group label {
  display: block; font: var(--md-label-large); color: var(--md-on-surface);
  margin-bottom: var(--md-space-1); font-weight: var(--md-weight-medium);
}
.form-input {
  width: 100%; padding: var(--md-space-3) var(--md-space-4);
  border: 1.5px solid var(--md-outline-variant);
  border-radius: var(--md-shape-sm); font: var(--md-body-large);
  color: var(--md-on-surface); background: var(--md-surface);
  transition: all var(--md-duration-short) var(--md-easing-standard);
  outline: none;
}
.form-input:focus {
  border-color: var(--md-primary);
  box-shadow: 0 0 0 3px rgba(101,183,48,0.15);
}
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: var(--md-space-4); }
```

---

## 6. Footer (4-колоночный)

```css
.footer { background: var(--md-secondary); padding: var(--md-space-8) 0; color: rgba(255,255,255,0.7); }
.footer-grid {
  display: grid; grid-template-columns: 2fr 1fr 1fr 1fr;
  gap: var(--md-space-8); margin-bottom: var(--md-space-8);
}
.footer h4 { font: var(--md-title-small); color: white; margin-bottom: var(--md-space-4); }
.footer a { display: block; color: rgba(255,255,255,0.6); margin-bottom: var(--md-space-2); }
.footer a:hover { color: var(--md-primary); }
.social-links { display: flex; gap: var(--md-space-2); margin-top: var(--md-space-3); }
.social-link {
  width: 36px; height: 36px; border-radius: var(--md-shape-full);
  background: rgba(255,255,255,0.08);
  display: flex; align-items: center; justify-content: center;
  transition: all var(--md-duration-short);
}
.social-link:hover { background: var(--md-primary); color: white; transform: translateY(-2px); }
.footer-bottom {
  border-top: 1px solid rgba(255,255,255,0.1);
  padding-top: var(--md-space-4); text-align: center; font-size: 12px;
}
```

---

## 7. Анимации (stagger)

```css
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(24px); }
  to   { opacity: 1; transform: translateY(0); }
}
.fade-in-up { animation: fadeInUp 0.6s var(--md-easing-emphasized) both; }
.stagger-1 { animation-delay: 0.1s; }
.stagger-2 { animation-delay: 0.2s; }
.stagger-3 { animation-delay: 0.3s; }
.stagger-4 { animation-delay: 0.4s; }
```

---

## Варианты колонок

```css
/* Тарифы: 3 колонки */
.pricing-grid { grid-template-columns: repeat(3, 1fr); gap: var(--md-space-5); }

/* Тренеры: 3 колонки */
.coaches-grid { grid-template-columns: repeat(3, 1fr); gap: var(--md-space-5); }

/* Форма: 2 колонки для телефона + email */
.form-row { grid-template-columns: 1fr 1fr; gap: var(--md-space-4); }

/* Footer: 4 колонки (2x шире первая) */
.footer-grid { grid-template-columns: 2fr 1fr 1fr 1fr; gap: var(--md-space-8); }

/* Stats: 4 колонки */
.stats { grid-template-columns: repeat(4, 1fr); gap: var(--md-space-4); }

/* Mobile: все в 1 колонку */
@media (max-width: 768px) {
  .pricing-grid, .coaches-grid { grid-template-columns: 1fr; }
  .stats { grid-template-columns: repeat(2, 1fr); }
  .form-row, .footer-grid { grid-template-columns: 1fr; }
}
```
