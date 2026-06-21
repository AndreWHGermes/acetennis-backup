# Countdown Timer Pattern

Single-page countdown timer to a target date/time. Green → red transition with CSS animation.

## HTML

```html
<div class="timer-block" id="timerBlock">
  <div class="timer-label">Таймер контрольной связи</div>
  <div class="timer-digits" id="timerDigits">--:--:--</div>
</div>
```

## CSS

```css
.timer-block { 
  display: inline-flex; flex-direction: column; align-items: center;
  background: var(--surface); border: 1.5px solid var(--secondary); 
  border-radius: 50px; padding: 6px 16px; transition: border-color .5s; 
}
.timer-block.warn { border-color: var(--primary); }
.timer-label { font-size: 9px; font-weight: 700; text-transform: uppercase; }
.timer-digits { 
  font-family: monospace; font-size: 20px; font-weight: 800; 
  color: var(--secondary); transition: color .5s; line-height: 1.1;
}
.timer-block.warn .timer-digits { color: var(--primary); animation: pulse .8s infinite; }
```

## JS

```javascript
var target = new Date('2026-06-20T11:00:00+03:00');   // MSK timezone
var warnAt = new Date('2026-06-20T09:00:00+03:00');    // 2 hours before = red

function updateTimer() {
  var now = new Date();
  var diff = target - now;
  var digitsEl = document.getElementById('timerDigits');
  var blockEl = document.getElementById('timerBlock');
  
  if (diff <= 0) {
    digitsEl.textContent = '📞 Время!';
    blockEl.classList.add('warn');
    return;
  }
  
  var h = Math.floor(diff / 3600000);
  var m = Math.floor((diff % 3600000) / 60000);
  var s = Math.floor((diff % 60000) / 1000);
  digitsEl.textContent = String(h).padStart(2,'0') + ':' + 
                         String(m).padStart(2,'0') + ':' + 
                         String(s).padStart(2,'0');
  
  if (now >= warnAt) { blockEl.classList.add('warn'); }
  else { blockEl.classList.remove('warn'); }
}

updateTimer();
setInterval(updateTimer, 1000);
```

## Layout with other elements

Place timer next to date badge and language button in a flex row:

```html
<div class="hero-top">
  <div class="hero-badge">20 июня • Суббота</div>
  <div class="timer-block" id="timerBlock">...</div>
  <button class="lang-btn" onclick="toggleLang()">🇨🇳 中文</button>
</div>
```

```css
.hero-top { display: flex; align-items: center; justify-content: center; gap: 10px; flex-wrap: nowrap; }
@media(max-width:768px) { .hero-top { flex-wrap: wrap; justify-content: center; } }
```

## Pitfalls

- **Timer must be compact** — on mobile, `padding: 6px 16px`, font `20px` max. Oversized timers eat hero space
- **Timezones**: Use `+03:00` (MSK) explicitly, not relying on server timezone
- **Don't hide when done** — show "📞 Время!" text, don't collapse to nothing
- **flex-wrap: nowrap on desktop** — prevents the three hero-top items from jumping between lines unpredictably
