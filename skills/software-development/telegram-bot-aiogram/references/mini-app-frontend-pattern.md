# Mini App Frontend Pattern — Калькулятор Pro

## Architecture Overview

A Telegram Mini App is a single-page HTML application that opens inside Telegram's WebView. It communicates with the bot via `tg.sendData()` → `F.web_app_data` handler.

```
User taps "🚀 Mini App" button
        │
        ▼
Telegram WebView opens
  https://your-url.trycloudflare.com/
        │
        ▼
Mini App HTML/CSS/JS loads
  - Telegram SDK (theme, user info, closing)
  - Chart.js for graph plotting
        │
User interacts, presses "Отправить в чат"
        │
        ▼
tg.sendData(JSON.stringify({type, text, ...}))
        │
        ▼
Bot receives @router.message(F.web_app_data)
        │
        ▼
Handler processes JSON and replies
```

## File Structure

```
mini-app/
├── index.html     # Full page: header, tabs, calculator, graph, converter, history
├── style.css      # Dark/light theme via CSS variables, responsive layout
└── app.js         # All logic: calculator engine, graph plotter, converter, history, Telegram SDK
```

## Key Files Reference

### index.html Structure

```
<header>         — Title, theme toggle, close button
<nav.tabs>       — 4 tabs: Кальк | График | Конв | Ист
<tab-calc>       — Calculator display + key grid + scientific row + action buttons
<tab-graph>      — f(x) input, range sliders, canvas for Chart.js
<tab-convert>    — Type selector, from/to inputs, swap button, result display
<tab-history>    — Scrollable list of past calculations (click to re-use)
<footer>         — Attribution
```

### Telegram SDK Integration (app.js)

```javascript
const tg = window.Telegram?.WebApp;

// Essential startup
tg.expand();                          // full-screen mode
tg.enableClosingConfirmation();       // confirm before close

// Theme detection
let isDark = tg?.colorScheme === 'dark';
tg.setHeaderColor(isDark ? '#1a1b2e' : '#ffffff');
tg.setBackgroundColor(isDark ? '#1a1b2e' : '#ffffff');

// Ready signal
tg.ready();

// User info
const user = tg.initDataUnsafe?.user;
if (user?.first_name) {
    document.querySelector('.title').textContent = `🧮 Привет, ${user.first_name}!`;
}

// Send data back to bot
tg.sendData(JSON.stringify({
    type: 'result',
    text: `🧮 ${expr} = ${result}`,
    expression: expr,
    result: result
}));

// Close Mini App
tg.close();
```

### Calculator Engine (safe evaluation for JS)

```javascript
function safeEval(expr) {
    // Replace display symbols with JS equivalents
    const compiled = expr
        .replace(/×/g, '*').replace(/÷/g, '/').replace(/−/g, '-')
        .replace(/π/g, Math.PI).replace(/\be\b(?!\w)/g, Math.E)
        .replace(/sin\(/g, 'Math.sin(').replace(/cos\(/g, 'Math.cos(')
        .replace(/tan\(/g, 'Math.tan(').replace(/sqrt\(/g, 'Math.sqrt(')
        .replace(/log\(/g, 'Math.log10(').replace(/ln\(/g, 'Math.log(')
        .replace(/factorial\(/g, 'factorial(');

    function factorial(n) {
        if (n < 0) throw 'Отрицательный факториал';
        if (n <= 1) return 1;
        let r = 1;
        for (let i = 2; i <= n; i++) r *= i;
        return r;
    }

    const result = Function('factorial', `"use strict"; return (${compiled})`)(factorial);
    if (typeof result !== 'number' || !isFinite(result)) throw 'Некорректное выражение';
    return result;
}
```

### Graph Plotter (Chart.js)

```javascript
// Single-function plot with two optional curves
function plotFunctions(funcStr, func2Str, from, to) {
    const clean = s => s.replace(/^\w+\(x\)\s*=\s*/, '');
    const points = 500, step = (to - from) / points;
    const labels = [], data1 = [];

    for (let i = 0; i <= points; i++) {
        const x = from + i * step;
        labels.push(x.toFixed(2));
        data1.push(safeMathEval(clean(funcStr), x));
    }

    if (plotChart) plotChart.destroy();

    plotChart = new Chart(ctx, {
        type: 'line',
        data: { labels, datasets: [{
            label: funcStr,
            data: data1,
            borderColor: '#64b5f6',
            borderWidth: 2, pointRadius: 0, tension: 0.4, fill: true,
        }]},
        options: {
            responsive: true, maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#e8eaf6' } } },
            scales: {
                x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#9ea0b6' } },
                y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#9ea0b6' } },
            }
        }
    });
}
```

### History (localStorage)

```javascript
// Save/load from localStorage — persists across Mini App sessions
function addToHistory(expr, result) {
    history.unshift({ expr, result, time: new Date().toISOString() });
    if (history.length > 50) history.pop();
    localStorage.setItem('calcHistory', JSON.stringify(history));
}

function renderHistory() {
    // Render clickable list items; clicking one populates the calculator
}
```

### Converter

Supports 4 categories: currency (with hardcoded realistic rates), length, weight, temperature. Each category defines either a `base` (conversion factor) or a custom `convert` function (for temperature).

```javascript
const convUnits = {
    currency: { units: ['USD', 'EUR', 'RUB'], rates: {USD:1, EUR:0.92, RUB:88.5} },
    length:   { units: ['м','км','см','дюйм'], base: {'м':1, 'км':1000, 'дюйм':0.0254} },
    temperature: {
        units: ['°C', '°F', 'K'],
        convert: (v, from, to) => { /* custom formula */ }
    },
};
```

### CSS Theme System

Uses `[data-theme]` attribute on `<html>` to toggle between light/dark. Telegram's `colorScheme` is read on init.

```css
:root {
    --bg-primary: #ffffff;
    --text-primary: #1a1a2e;
    --accent: #2481cc;
    --key-bg: #f0f2f5;
    --key-op-bg: #e3f2fd;
    --result-color: #2481cc;
}

[data-theme="dark"] {
    --bg-primary: #1a1b2e;
    --text-primary: #e8eaf6;
    --accent: #64b5f6;
    --key-bg: #2a2b4a;
    --key-op-bg: #1a237e;
    --result-color: #64b5f6;
}
```

## JSON Protocol (Mini App → Bot)

```json
// Result of a calculation
{"type": "result", "text": "🧮 2+2 = 4", "expression": "2+2", "result": "4"}

// History export
{"type": "history", "text": "📜 История:\n1. 2+2 = 4\n2. sqrt(16) = 4"}

// Graph export (with base64 image)
{"type": "graph", "image": "data:image/png;base64,...", "text": "📊 График: sin(x)"}

// Conversion result
{"type": "conversion", "text": "100 USD = 92.00 EUR"}
```

## Getting It Running End-to-End

1. Build the Mini App HTML/CSS/JS
2. Serve it via Nginx or Vercel/Pages/Tunnel
3. Copy the Nginx config from `references/mini-app-deployment-options.md`
4. Start the tunnel: `cloudflared tunnel --url http://localhost:8080`
5. Register domain in BotFather: `/setdomain` → `abc123.trycloudflare.com`
6. Add WebApp button in bot: `KeyboardButton(text="🚀 Mini App", web_app=WebAppInfo(url=URL))`
7. Add `@router.message(F.web_app_data)` handler in bot
8. Test in Telegram
