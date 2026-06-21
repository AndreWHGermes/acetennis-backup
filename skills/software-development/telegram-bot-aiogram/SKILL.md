---
name: telegram-bot-aiogram
description: "Build Telegram bots with aiogram 3.x: structure, FSM, keyboards, persistence, deployment, and common pitfalls. Covers calculator-bot and Mini App hybrid bots."
version: 1.6.0
author: Hermes
platforms: [linux]
---

# Telegram Bot Development with aiogram 3.x

## Overview

Build Telegram bots using aiogram 3.x with clean architecture: separate handlers/, keyboards/, states/, utils/ modules. Includes FSM state management, inline/reply keyboards, safe expression evaluation, persistent storage, and Telegram Mini App integration.

## Project Structure

```
project_name/
├── main.py                 # Entry point: Bot, Dispatcher, polling
├── config.py               # BOT_TOKEN and configuration
├── handlers/
│   ├── __init__.py
│   ├── common.py           # /start, /help, /menu, /cancel, main-menu buttons
│   └── calculator.py       # Core feature handlers (calculator example)
├── keyboards/
│   ├── __init__.py
│   └── main.py             # All keyboard layouts (reply + inline)
├── states/
│   ├── __init__.py
│   └── states.py           # FSM state groups
├── utils/
│   ├── __init__.py
│   └── history.py          # Data persistence (JSON, DB, etc.)
├── mini-app/               # 📱 Telegram Mini App (if applicable)
│   ├── index.html          # Full HTML app opened via WebView
│   ├── style.css
│   └── app.js
├── requirements.txt        # aiogram>=3.0.0
└── .gitignore
```

## Key Patterns

### 0. Inline calculator with digit/operator buttons

For a visual calculator where users tap buttons instead of typing:

**FSM state setup** (states/states.py):
```python
class CalculatorStates(StatesGroup):
    idle = State()
    waiting_for_expression = State()
    inline_calc = State()     # NEW: inline keyboard mode
```

**Keyboard layout** (keyboards/main.py) — define button grid and map each to a callback_data:
```python
INLINE_BUTTONS = [
    ["7️⃣", "8️⃣", "9️⃣", "➗"],
    ["4️⃣", "5️⃣", "6️⃣", "✖️"],
    ["1️⃣", "2️⃣", "3️⃣", "➖"],
    ["0️⃣", ".",  "➕", "🟰"],
    ["⌫ C", "❌ Очистить"],
]

CB_DIGITS = {"7️⃣": "7", "8️⃣": "8", ...}
CB_OPS = {"➗": "/", "✖️": "*", ...}

def get_inline_calc_kb(expression: str = "") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for row in INLINE_BUTTONS:
        for btn_text in row:
            cb_data = ...  # map to inline_calc:digit:X / inline_calc:op:X / inline_calc:= / inline_calc:clear / inline_calc:backspace
            builder.button(text=btn_text, callback_data=cb_data)
    builder.adjust(4, 4, 4, 4, 2)  # one adjust-arg per row

    # Expression display + eval button (separate section)
    expr_builder = InlineKeyboardBuilder()
    if expression:
        expr_builder.button(text=f"📝 {expression[:30]}", callback_data="inline_calc:nop")
    expr_builder.button(text="✅ Готово (отправить)", callback_data="inline_calc:eval")
    expr_builder.adjust(1)

    # Back button
    back_builder = InlineKeyboardBuilder()
    back_builder.button(text="🔙 Выход", callback_data="back_to_menu")

    # Compose: attach() merges builders sequentially
    full = InlineKeyboardBuilder()
    full.attach(builder)
    full.attach(expr_builder)
    full.attach(back_builder)
    return full.as_markup()
```

**Handlers** (handlers/calculator.py) — each button action updates expression in FSM state:
```python
@router.callback_query(StateFilter(CalculatorStates.inline_calc), F.data.startswith("inline_calc:digit:"))
async def cb_inline_digit(callback: CallbackQuery, state: FSMContext):
    digit = callback.data.split(":", 2)[2]
    data = await state.get_data()
    expr = data.get("inline_expr", "") + digit
    await state.update_data(inline_expr=expr)
    await callback.message.edit_reply_markup(reply_markup=get_inline_calc_kb(expr))
    await callback.answer()
```

Same pattern for `op:`, `clear`, `backspace`, `=`, and `eval` (which calls safe_eval then transitions back to `idle`).

**Key insight:** `edit_reply_markup()` replaces only the keyboard — the message text stays. This makes the calculator feel like a native app, not a chat.

### 1. Reply buttons MUST be in common.py, NOT feature handlers

**CRITICAL RULE:** Main-menu reply buttons (`📜 История`, `ℹ️ Помощь`, `🔙 В главное меню`, `🧮 Новый пример`) must be registered in `common.py` with **no StateFilter** — otherwise they block when the user is inside an FSM state.

✅ **Correct — in common.py:**
```python
@router.message(F.text == "📜 История")
async def cmd_history(message: Message):
    # runs from ANY state
    ...

@router.message(F.text == "ℹ️ Помощь")
async def cmd_help(message: Message):
    ...
```

❌ **Wrong — in calculator.py with StateFilter:**
```python
@router.message(StateFilter(CalculatorStates.idle), F.text == "📜 История")
async def show_history(message: Message):
    # blocks when user is in waiting_for_expression state!
    ...
```

### 2. Never stack @router.message and @router.callback_query on one function

Aiogram 3.x can conflict when the same function handles both message and callback_query types, even with different F-filters.

✅ **Correct — separate functions:**
```python
@router.message(F.text == "📜 История")
async def history_msg(message: Message):
    ...

@router.callback_query(F.data == "show_history")
async def history_cb(callback: CallbackQuery):
    ...
```

### 3. Guard against reply-button clicks inside FSM input states

When user is in `waiting_for_expression` or similar FSM state and taps a reply button, the text of that button hits the `process_expression` handler. Catch it early:

```python
@router.message(StateFilter(CalculatorStates.waiting_for_expression), F.text)
async def process_expression(message: Message, state: FSMContext):
    expr = message.text.strip()
    # Guard: ignore main-menu button texts
    if expr in ("🧮 Новый пример", "📜 История", "ℹ️ Помощь", "🔙 В главное меню"):
        await message.answer("⚠️ Сначала введите выражение, или /cancel")
        return
    # ... proceed with evaluation
```

### 4. Persist data to JSON file, not in-memory

In-memory data (history, scores, etc.) is lost on bot restart. Save to `data/*.json`:

```python
import json, os

HISTORY_FILE = os.path.join("data", "history.json")

def _load(self):
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE) as f:
            self._data = defaultdict(list, json.load(f))

def _save(self):
    os.makedirs("data", exist_ok=True)
    with open(HISTORY_FILE, "w") as f:
        json.dump(dict(self._data), f)
```

### 5. Register /commands in on_startup

```python
async def on_startup(bot: Bot):
    from aiogram.types import BotCommand
    await bot.set_my_commands([
        BotCommand(command="start", description="🚀 Запустить бота"),
        BotCommand(command="help", description="ℹ️ Помощь"),
        BotCommand(command="history", description="📜 История"),
        BotCommand(command="menu", description="🔙 Главное меню"),
        BotCommand(command="cancel", description="❌ Отменить ввод"),
    ])
```

### 6. Safe math evaluation via AST (not eval)

For calculator bots, parse expressions with `ast.parse(mode="eval")` and whitelist operators + functions explicitly:

```python
SAFE_OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ...}
SAFE_NAMES = {"sqrt": math.sqrt, "sin": math.sin, "pi": math.pi, ...}

def safe_eval(expr):
    tree = ast.parse(expr.strip(), mode="eval")
    def _eval(node):
        # walk AST safely with whitelisted operators
        ...
    return str(_eval(tree.body))
```

## Telegram Mini App Integration

A Mini App is a full HTML/CSS/JS page that opens inside Telegram as a WebView. The bot sends a special button with a `web_app` URL; Telegram opens it in an overlay.

### Bot side — add WebApp button

```python
from aiogram.types import WebAppInfo, ReplyKeyboardMarkup, KeyboardButton

MINI_APP_URL = "https://your-app.trycloudflare.com"  # or Vercel URL — NO trailing slash!
# MINI_APP_URL MUST NOT end with / — "url?param=1" works, "url/?param=1" may fail

# Reply-keyboard button with WebApp
btn = KeyboardButton(
    text="🚀 Открыть Mini App",
    web_app=WebAppInfo(url=MINI_APP_URL)
)
menu = ReplyKeyboardMarkup(keyboard=[[btn]], resize_keyboard=True)
```

### Passing data to Mini App via URL query parameters (Bot → Mini App direction)

When a Mini App needs to display **user-specific data** (SVG drawings, parameter tables, price breakdowns), encode it into the Mini App URL as query parameters. This is the standard way to pass initial state Bot → Mini App:

```python
from urllib.parse import quote

# Encode all data into the Mini App URL
svg_encoded = quote(svg_content)
mini_app_url = (
    f"{MINI_APP_URL}"
    f"?svg={svg_encoded}"
    f"&steps={result.step_count}"
    f"&height={round(result.total_height)}"
    f"&price={round(price.total)}"
    f"&material={quote(material_name)}"
    f"&checks={checks_json}"      # JSON-array can be encoded too
)

# Send as InlineKeyboard with WebApp button
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

await callback.message.edit_text(
    "✅ *Расчёт готов!*",
    reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🖼️ Открыть в Mini App", web_app=WebAppInfo(url=mini_app_url))],
        ]
    ),
)
```

**Mini App JS side — read from URL params:**

```javascript
function getParam(name) {
    return new URLSearchParams(window.location.search).get(name);
}
const svg = decodeURIComponent(getParam('svg'));
document.getElementById('svgContainer').innerHTML = svg;
```

**Constraints:**
- URL length limit ~2000 chars for Telegram WebView. For very large payloads (SVGs, large JSON), **generate them on the client side from small integer/string params** instead
- NEVER pass raw SVG through URL query params — 3000-5000 char SVGs will cause `URI malformed` errors. Instead pass `steps=15&height=2700&tread=270&...` and have the Mini App draw the SVG in JS from these numbers
- Use `encodeURIComponent` on JS side, `urllib.parse.quote` on Python side
- For arrays/objects (e.g. checks list), JSON-encode then URL-encode: `quote(json.dumps(checks))`
- The Mini App URL MUST end with a trailing slash when behind Cloudflare Tunnel. `url/?param=1` works (HTTP 200), `url?param=1` does NOT — Cloudflare redirects `/path?param=1` to `/path/` dropping query params. Always use `https://domain.com/stair/` as base URL, then append `?key=val`. Verify: `curl -svo /dev/null "https://domain.com/stair/?param=1" 2>&1 | grep "< HTTP"` must show `200`.
- Test URL length offline before deploying: `curl -s "http://localhost:PORT/?param=..." | head -5`
- Verify no 301 redirect: `curl -svo /dev/null "https://domain.com/stair/?param=1" 2>&1 | grep "< HTTP"` should show `200`, not `301`

**Choosing between URL params and sendData:**

| Method | Direction | Max data | Use case |
|--------|-----------|----------|----------|
| URL query params | Bot → Mini App | ~2000 chars | Initial state (SVG, params, prices) |
| `tg.sendData()` | Mini App → Bot | ~4096 bytes | User actions (request offer, submit form) |
| Both combined | Bidirectional | — | Full interactive experience |

### Handling JSON data from Mini App

When the Mini App calls `tg.sendData(data)`, the data arrives at the bot as a `message.web_app_data` update. Use a JSON protocol between app and bot:

**Mini App JS side (`sendToChatBtn`):**
```javascript
tg.sendData(JSON.stringify({
    type: 'result',           // or 'history', 'graph', 'conversion'
    text: `🧮 ${text}`,
    expression: state.expression,
    result: state.display
}));
```

**Bot handler:**
```python
import json

@router.message(F.web_app_data)
async def handle_miniapp_data(message: Message):
    data = json.loads(message.web_app_data.data)
    data_type = data.get("type", "unknown")
    text = data.get("text", "")
    expression = data.get("expression", "")
    result = data.get("result", "")

    if data_type == "result":
        # Save to history if applicable
        if expression and result:
            history_manager.add(message.from_user.id, expression, result)
        await message.answer(f"{text}", reply_markup=get_calculator_actions_kb())
    elif data_type == "history":
        await message.answer(f"{text}", reply_markup=get_main_menu_kb())
    elif data_type in ("graph", "conversion"):
        await message.answer(f"{text}", reply_markup=get_main_menu_kb())
```

### Registering the Mini App domain in BotFather

The URL domain MUST be registered with BotFather before users can open the Mini App:

```
1. Open @BotFather
2. /mybots → select your bot
3. Bot Settings → Menu Button → Configure menu button
   OR just type /setdomain → select bot → enter domain
4. Send the full domain (e.g. "project.vercel.app" or "abc123.trycloudflare.com")
```

Without this step, the button appears but Telegram refuses to open the WebView.

## Mini App Hosting & HTTPS

Mini Apps require HTTPS. See `references/mini-app-deployment-options.md` for a full decision tree and step-by-step instructions for each method:

| Method | HTTPS | Free | Permanent URL | Best For |
|--------|-------|------|---------------|----------|
| **Cloudflare Tunnel** (quick tunnel) | ✅ | ✅ | ❌ (changes) | Testing now, no domain |
| **Cloudflare Tunnel** (named) | ✅ | 🟡 domain | ✅ | Self-hosted services |
| **Vercel** | ✅ | ✅ | ✅ | Quick deploys, static |
| **Own domain + Cloudflare** | ✅ | 🟡 domain | ✅ | Business clients |

### Quick Tunnel (5-min test, no account needed)

```bash
cloudflared tunnel --url http://localhost:8080
```
Output: `https://random-words.trycloudflare.com` — HTTPS immediately.

Keep the tunnel running as a background process. The URL is printed once at startup — capture it from the log output.

### Permission troubleshooting for local Nginx

When hosting Mini App files locally behind Nginx:

```bash
# Diagnose: nginx runs as www-data, can't traverse drwx------ paths
namei -l /opt/data/mini-app/index.html

# Option A: Add execute permission to parent directories
sudo chmod a+x /opt/data

# Option B: Copy files to nginx-accessible location (most reliable)
sudo mkdir -p /var/www/html/mini-app
sudo cp /opt/data/mini-app/* /var/www/html/mini-app/
sudo chown -R www-data:www-data /var/www/html/mini-app
```

### Static Nginx config for Mini App

```nginx
server {
    listen 8080;
    server_name _;
    root /var/www/html/mini-app;
    index index.html;
    location / {
        try_files $uri $uri/ =404;
    }
}
```

## Repeatable Bot-Building Workflow

For creating production-quality bots efficiently, follow this algorithm:

### Phase 0: Competitive Analysis (NEW — always do before coding)
Before writing a single line, study 2-3 direct competitors:
1. **Open their sites/apps in browser** — `browser_navigate(url)` + `browser_snapshot(full=true)` + `browser_vision()`
2. **Extract their parameter set** — what inputs do they collect? What format are results in?
3. **Note their pricing model** — per-item, package, tiers?
4. **Identify their missing features** — this is your USP
5. **Save analysis** as `references/<project>-tz.md` for the project

Example workflow (stair calculator):
```python
browser_navigate("https://stairwork.ru/...conf=...")
browser_snapshot(full=true)  # gets all dropdowns, parameters
browser_vision(question="Как выглядит визуализация?")  # 3D/2D
browser_navigate("https://расчет-лестницы.рф")
# extract from snapshot: types, materials, pricing flow
```
Write findings into a TZ.md file and show to user for approval before coding.

### Phase 1: Understand & Plan (1 interaction)
1. User describes what the bot should do
2. Map requirements to: what data needs to persist, whether a Mini App is needed, what FSM states are required
3. **Show user the TZ for approval** — this catches misunderstandings BEFORE coding
4. User confirms

### Phase 2: Scaffold (single session)
1. Create project dir with standard structure (handlers/, keyboards/, states/, utils/)
2. Write main.py with dispatcher, router registration, on_startup/on_shutdown
3. Write config.py with BOT_TOKEN
4. Create stub files for all handlers, states, keyboards
5. Check: `python3 -m py_compile main.py`

### Phase 3: Core features one at a time
For each feature:
1. Define FSM states (if needed)
2. Implement handlers with proper StateFilter
3. Add keyboard layouts
4. Add persistence (JSON file)
5. Wire into main.py (include router)
6. Test: compile-check + run

### Phase 4: Infrastructure
1. Choose hosting: Quick Tunnel for test, own domain for production
2. Start the tunnel/server
3. Register domain in BotFather (/setdomain) — USER does this
4. Wire WebApp button in bot
5. Test end-to-end in Telegram

### Phase 5: Polish & Document
1. Test all states (idle, input, error, empty)
2. Update help text and /start greeting
3. Handle edge cases
4. Update skill with any new findings

### Toggle-Options Pattern (inline keyboard with cyclic state)

For settings/options screens where user toggles multiple boolean/choice values before confirming:

```python
# One state for the entire options screen
class BotStates(StatesGroup):
    idle = State()
    waiting_options = State()  # instead of 5 separate states

def _options_kb(state: dict) -> InlineKeyboardMarkup:
    """Build keyboard showing current toggle states."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text=f"🪜 Ограждение: {'нет' if state.get('fence',0)==0 else '1 сторона' if state.get('fence',0)==1 else '2 стороны'}",
        callback_data="opt:fence"
    )
    builder.button(
        text=f"🎨 Окраска: {PAINTING_NAMES[state.get('painting', 'lak_sample')]}",
        callback_data="opt:painting"
    )
    builder.button(text=f"✅ Продолжить →", callback_data="opt:done")
    builder.adjust(1)
    return builder.as_markup()

@router.callback_query(StateFilter(BotStates.waiting_options), F.data.startswith("opt:"))
async def cb_options(callback: CallbackQuery, state: FSMContext):
    action = callback.data.split(":", 1)[1]
    data = await state.get_data()
    
    if action == "fence":
        # Cycle: 0→1→2→0
        current = data.get('fence_sides', 0)
        data['fence_sides'] = (current + 1) % 3
        await state.set_data(data)
        await callback.message.edit_reply_markup(reply_markup=_options_kb(data))
    
    elif action == "painting":
        # Cycle through list
        options = ["no", "lak", "lak_sample", "lak_emal"]
        current = data.get('painting', 'lak_sample')
        idx = options.index(current) if current in options else 2
        data['painting'] = options[(idx + 1) % len(options)]
        await state.set_data(data)
        await callback.message.edit_reply_markup(reply_markup=_options_kb(data))
    
    elif action == "done":
        # Move to confirmation
        await show_summary(callback.message, state, data)
    
    await callback.answer()
```

**Benefits over multi-step FSM:**
- One state, one handler — less code
- Keyboard stays the same message, only markup changes (no message noise)
- User can change their mind by tapping again before "Done"
- Works well for 3-6 options on a single screen

**Pitfall:** `edit_reply_markup()` replaces ONLY the keyboard, keeping the message text. If you need to update text too, use `edit_text()` with the full markup.

### FSM Survey Kvik Pattern (for multi-step bots like stair calculator)
For bots that collect user data through a questionnaire (e.g. stair parameters, booking forms):

**FSM States** — one state per question step:
```python
class BotStates(StatesGroup):
    idle = State()
    waiting_step_1 = State()
    waiting_step_2 = State()
    # ... one per question
    waiting_confirm = State()
```

**Data storage** — use a global dict (expand to DB later):
```python
user_data: dict[int, dict] = {}

def get_ud(user_id: int) -> dict:
    if user_id not in user_data:
        user_data[user_id] = {}
    return user_data[user_id]
```

**Handler pattern per step:**
```python
# Step 1: inline keyboard with callback
@router.callback_query(StateFilter(BotStates.waiting_step_1), F.data.startswith("action:"))
async def cb_step_1(callback: CallbackQuery, state: FSMContext):
    value = callback.data.split(":", 1)[1]
    get_ud(callback.from_user.id)['key'] = value
    await state.set_state(BotStates.waiting_step_2)
    await callback.message.edit_text("✅ Выбрано: ...\n\nШаг 2: Вопрос?")
    await callback.answer()

# Step 2: free text input
@router.message(StateFilter(BotStates.waiting_step_2), F.text)
async def text_step_2(message: Message, state: FSMContext):
    get_ud(message.from_user.id)['key2'] = message.text
    await state.set_state(BotStates.waiting_step_3)
    await message.answer("✅ ...\n\nШаг 3: ...", reply_markup=get_some_kb())

# Final step: summary + confirmation
async def _show_summary(message, state, user_id, ud):
    result = calculate(ud)
    await state.set_state(BotStates.waiting_confirm)
    await message.answer(format_summary(result), reply_markup=get_confirm_kb())
```

**Safety:** ALWAYS add `/cancel` handler in common.py that resets to `idle` with any StateFilter. Also add guard in text handlers to ignore reply-button presses during input states.

### Survey result delivery: send image THEN text as separate messages

After the final FSM confirmation (`cb_approve`), deliver the result in this exact order:

1. **Edit the confirmation message** — replace the keyboard with decision buttons (Mini App, Send to self, Back to menu)
2. **Send the SVG/PNG image** — via `answer_photo()` (convert SVG→PNG with cairosvg)
3. **Send the price/summary text** — as a separate `answer()` call. Don't cram into the image caption
4. **Reset state** — `await state.set_state(States.idle)` AFTER all sends are done
5. **Store SVG in user_data** — `ud['mini_data']['svg'] = svg` for replay via `view_drawing` handler
6. **Call `await callback.answer()` early** — within the first few lines of the handler, not at the end. This dismisses the Telegram "loading" spinner on the pressed button

```python
@router.callback_query(StateFilter(StairStates.waiting_confirm), F.data == "approve_calc")
async def cb_approve(callback: CallbackQuery, state: FSMContext):
    # 1. Generate SVG + build Mini App URL with query params
    svg = generate_drawing(result)
    mini_app_url = build_miniapp_url(result, price)
    
    # 2. Reply early to dismiss button spinner
    await callback.answer()
    
    # 3. Edit message with action buttons (Mini App, Send, Back)
    await callback.message.edit_text(
        "✅ *Расчёт готов!*",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🖼️ Открыть в Mini App", web_app=WebAppInfo(url=mini_app_url))],
            [InlineKeyboardButton(text="📤 Отправить себе", callback_data="send_result")],
            [InlineKeyboardButton(text="🔙 В меню", callback_data="back_to_menu")],
        ])
    )
    
    # 4. Send PNG image
    png_data = cairosvg.svg2png(bytestring=svg.encode('utf-8'))
    photo = BufferedInputFile(png_data, filename="drawing.png")
    await callback.message.answer_photo(photo=photo, caption=f"🖼️ Чертёж")
    
    # 5. Send price breakdown as separate message
    await callback.message.answer(f"📋 {price.format_breakdown()}")
    
    # 6. Reset state
    await state.set_state(StairStates.idle)
```### SVG drawing + delivery after FSM completion: For bots that generate visual output (charts, blueprints, floorplans):

1. Write a utility `utils/svg_drawing.py` that generates SVG markup from the result dataclass
2. **Use white background for printability** — users want to save/print as PDF. Design SVG with:
   - White fill (`#ffffff`) for pages
   - Dark stroke (`#333`) for outlines (readable on paper)
   - Red stroke (`#e53935`) for dimension lines (visible in B&W print)
   - Light gray fill (`#fafafa`) for shape interiors
   - Dark text (`#333`/`#666`) for labels
   - Pale grid (`#f0f0f0`/`#e0e0e0`) — visible in editor but barely on paper
   - Title at top of SVG — self-doc when printed
   - No transparent fills — PDF viewers often render them incorrectly
3. On FSM final step (`cb_approve`), generate SVG and send it as a **PNG photo** via `cairosvg`:
```python
import cairosvg
from aiogram.types import BufferedInputFile

svg = generate_drawing(result)
png_data = cairosvg.svg2png(bytestring=svg.encode('utf-8'))
photo = BufferedInputFile(png_data, filename="drawing.png")
await callback.message.answer_photo(
    photo=photo,
    caption=f"🖼️ Чертёж • {result.title} • {result.count} шт.",
)
```
4. If `cairosvg` is not installed, fallback to sending SVG as a document file
5. Call `await state.set_state(BotStates.idle)` after all messages are sent so the user can start a new survey
6. Store the SVG in user_data for replay: `ud['mini_data']['svg'] = svg`
7. Add `view_drawing` handler that re-sends the stored SVG so users can re-view without re-running the survey
8. **Send price/summary as a separate message** after the image — don't cram everything into one message. This keeps the image clean and allows copying the text separately.

### Three.js 3D + Canvas 2D in Mini App (3-tab layout)

For bots that need proper visualisation (stairs, floorplans, furniture), replace the SVG-in-bot approach with a **3-tab Mini App**:

| Tab | Content | Technology |
|-----|---------|-----------|
| 3D модель 🏗️ | Interactive 3D model (rotate, zoom, pan) | Three.js + OrbitControls |
| Чертёж 🖼️ | 2D drawing with dimension lines, print-ready | HTML Canvas 2D |
| Параметры 📐 | Full parameter table, price breakdown, checks | HTML/CSS cards |

**Architecture — three layers:**

1. **Bot side (Python)** — sends only integer/string parameters via Mini App URL:
```python
mini_app_url = (
    f"{MINI_APP_URL}"
    f"?type={quote(type_name)}"
    f"&height={round(result.total_height)}"
    f"&width={round(result.total_width)}"
    f"&steps={result.step_count}"
    f"&riser={round(result.riser_height)}"
    f"&tread={round(result.tread_depth)}"
    f"&angle={round(result.angle_deg)}"
    f"&length={round(result.total_length)}"
    f"&material={quote(material_name)}"
    f"&grade={quote(grade_name)}"
    f"&finish={quote(finish_name)}"
    f"&constructPrice={round(price.construct_price)}"
    f"&treadPrice={round(price.tread_price)}"
    f"&railingPrice={round(price.railing_price)}"
    f"&finishPrice={round(price.finish_price)}"
    f"&assemblyPrice={round(price.assembly_price)}"
    f"&discount={round(price.discount)}"
    f"&price={round(price.total)}"
    f"&config={quote(result.config_string)}"
    f"&checks={checks_json}"
)
```
2. **Mini App JS** — reads URL params, renders 3D in Three.js, draws 2D on Canvas
3. **sendData()** — Mini App -> Bot for "request offer" / "send to chat" actions

**3D model with Three.js (client-side render):**

Key patterns borrowed from `korchel/staircase-configurator-three.js` (ISC licensed):

- **Imports:** Three.js r128 from CDN + OrbitControls
- **Scene setup:** Clear color `#f5f5f7`, ambient + directional + hemisphere light, ground plane with grid
- **Stringers (тетивы):** Two `ExtrudeGeometry` shapes along the pitch angle, positioned left/right of the staircase. Use `MeshStandardMaterial` with a brown wood color (`0x8B5A2B`)
- **Steps (ступени):** Loop `steps` times, create a small rectangle box (`ExtrudeGeometry` of a tread shape) at each (x=stepNumber*tread, y=stepNumber*riser) position. Use lighter wood color (`0xDEB887`). Add `castShadow = true`, `receiveShadow = true`
- **Camera position:** Center on the model: `camera.position.set(len/2 + 3, height/2 + 2, 4)`; `controls.target.set(len/2, height/2, 0)`
- **Controls:** `OrbitControls` with damping for smooth rotation

#### 2D drawing with Canvas API — top view for any stair type:

- **Viewport:** Canvas at wrap width x min(wrapWidth * 1.2, 600) with hi-DPI (`scale(2)`)
- **Drawing order:** White bg ; Side view (stringer line, treads + risers, step numbers, red dashed dimension lines L= and H=) ; Top view (flight width) ; Info line at bottom
- **Scale factor** auto-calculated to fit within canvas

**Tab switching:**
```javascript
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    tab.classList.add('active');
    document.getElementById('panel' + tab.dataset.tab).classList.add('active');
  });
});
```

**Critical constraints for Mini App 3D/2D:**
- URL length must stay under ~2000 chars — generate 3D and 2D from integer/string params, NEVER pass raw SVG/JSON through URL
- Three.js CDN adds ~500ms load; show a loading state immediately
- Call `tg.expand()` + `tg.ready()` early; enable `tg.enableClosingConfirmation()`
- OrbitControls need `canvas.parentElement.getBoundingClientRect()` for resize — not `window.innerWidth` which differs in WebView
- Canvas must be re-drawn when switching to the 2D tab (tab may have been hidden during initial load)
- **Canvas 2D scale on mobile — invisible steps** — The `drawTopView` scale must use real staircase dimensions in mm, not arbitrary divisors. Formula: `sc = (availPx * 0.7) / maxDim_mm * 1000`. Dividing maxDim by 3 makes treads <1px on 360px mobile canvases
- **Missing flight params in Mini App URL** — For multi-flight stairs (Г/П), pass `stairType`, `lowerSteps`, `upperSteps`, `winderSteps`, `lowerLen`, `upperLen` in URL params. Without them the Mini App only renders straight stairs
- **Cloudflare Tunnel trailing-slash rule** — `https://domain.com/path?params` gets silently redirected to `https://domain.com/path/` by Cloudflare, DROPPING all query params. Always use trailing slash base: `https://domain.com/path/` then `?key=val`. Verify with `curl -svo /dev/null "https://domain.com/path/?key=val" 2>&1 | grep "< HTTP"` must show `200` not `301`.
- See `references/threejs-stair-visualisation.md` for the full working Mini App HTML

## Bot Lifecycle

### Starting
```bash
cd project_dir
/opt/data/.venv/bin/python main.py
```
Use `terminal(background=true)` — the bot runs as a long-lived daemon process.

### Stopping
```bash
pkill -f "path/to/main.py"  # precise path to avoid killing wrong bots
```

### Verifying it's alive
- Check `ps aux | grep "main.py" | grep -v grep`
- Check logs: `tail -20 /var/log/botname.log`
- Expected output: `Start polling`, `Run polling for bot @bot_username`

### Debugging a non-responsive bot (TelegramConflictError)

**Symptom:** User clicks a button or sends a message — bot takes 30+ seconds to respond or never responds at all.

**Diagnosis path:**

1. **Check for orphan processes** — the most common cause:
```bash
ps aux | grep -E "(python.*main\.py|project_name)" | grep -v grep
```
If you see 2+ Python processes running `main.py` for the SAME bot token, you have a conflict.

2. **Check the logs** for the telltale error:
```bash
tail -20 /var/log/botname.log
```
Look for: `TelegramConflictError: Telegram server says - Conflict: terminated by other getUpdates request`

3. **Why orphans happen:**
   - Previously started bot in a different terminal/session died without cleanup
   - Bot was started with `nohup` and the parent shell exited, leaving the child as an orphan (PPID=1)
   - A cron-based watchdog kicked in and started a second copy while the first was still alive
   - Each process starts its own long-polling loop; Telegram rejects the new poller but the old one keeps running

4. **Fix — kill all instances of the target bot:**
```bash
# Find all PIDs
pgrep -f "project_name/main.py"
# Kill them all
kill -9 $(pgrep -f "project_name/main.py")
# OR use precise pkill
pkill -f "stair_bot/main.py"
```
⚠️ Use a unique path fragment — `pkill -f "main.py"` is too broad and may kill unrelated bots (e.g. calculator_bot).

5. **Verify clean slate:**
```bash
ps aux | grep "stair_bot" | grep -v grep
# Should return nothing (or at most grep itself)
```

6. **Start one clean instance:**
```bash
cd /opt/data/project_name
/opt/data/.venv/bin/python main.py
```

7. **Verify no conflict in logs:**
```bash
tail -5 /var/log/botname.log
# Expected: "Start polling", "Run polling for bot @bot_username"
# NOT: "Conflict" or "Sleep for X seconds and try again"
```

**Root-cause prevention:**
- Use a `start.sh` script that kills old instances before starting:
```bash
#!/bin/bash
pkill -f "project_name/main.py" 2>/dev/null
sleep 1
cd /opt/data/project_name && /opt/data/.venv/bin/python main.py
```
- For cron-based watchdog, have it CHECK first, don't blindly start:
  "Check if /path/to/main.py is running. If not, start it with the start.sh script." — but even this is fragile. Better to start once and rely on `Restart=always` semantics (which Docker/container-init provide).
- In Docker containers (no systemd), run ONE bot process per container/image. If you need multiple bots, use separate Docker services. Avoid running multiple bot processes in the same container — they contend for the same token if they share it, and even with different tokens they make debugging harder.

**Common Pitfalls**

- **StateFilter blocking main-menu buttons** — always route reply buttons through common.py handlers without StateFilter
- **Mixed @router.message + @router.callback_query** on one function — split into separate functions
- **Bot crashes silently** — background=True without notify_on_complete means you never learn it died. For bounded tasks use notify_on_complete
- **Token in config.py** — keep simple, no .env needed for small projects
- **Killing the wrong process** — kill the python PID first, then the bash wrapper
- **Quick Tunnel expires mid-session** — trycloudflare.com tunnels have no uptime guarantee. If the URL stops resolving (`ERR_NAME_NOT_RESOLVED`), the tunnel must be recreated. The new URL will be different. After recreating, update `MINI_APP_URL` in both `keyboards/main.py` AND `handlers/survey.py` (if it hardcodes the URL instead of importing from keyboards). Then restart the bot process. Quick Tunnels are for testing only — for stable URLs, use a named Cloudflare Tunnel or a cloud host like Vercel. **Diagnosis steps when Mini App shows ERR_NAME_NOT_RESOLVED:** (1) check if cloudflared is running: `ps aux | grep cloudflared`, (2) check if Nginx is running: `sudo nginx -t && ps aux | grep nginx`, (3) check port: `curl -s --max-time 5 "http://localhost:8081/" | head -5`, (4) restart tunnel: `cloudflared tunnel --url http://localhost:8081 --no-autoupdate`, (5) capture new URL from logs, (6) update MINI_APP_URL in keyboards/main.py, (7) restart bot with `uv run python3 main.py`.
- **Memory-only state** — always persist user data to JSON/DB file
- **Nginx permissions with /opt/data** — nginx runs as `www-data`, can't traverse `drwx------` directories. Copy files to `/var/www/html/` or add execute bit to parent dirs
- **Missing `inline_calc` FSM state** — Pyright will error on `CalculatorStates.inline_calc` if the state isn't added to `CalculatorStates`
- **BotFather domain registration** — MUST register the Mini App domain via /setdomain, or users see a blank WebView
- **Mini App JSON protocol** — use a `type` field to differentiate result/history/graph/conversion messages on the bot side
- **BotFather requires both /setdomain AND Menu Button** — `/setdomain` registers the domain for WebView security; `Menu Button → Configure menu button` sets what URL the Mini App menu button opens. BotFather considers them separate settings — one does not imply the other. After changing either, the user may need to re-open the bot for changes to take effect.
- **Quick Tunnel URL changes on restart** — if you restart cloudflared, the URL changes. Named tunnels are more stable
- **Cloudflare 301 redirect silently drops query params** — when Cloudflare Tunnel receives `https://domain.com/path?param=1` and the backend returns 301 to `/path/`, the redirect **drops query parameters**. This means `https://domain.com/stair?steps=15` gets 301'd to `http://domain.com:8080/stair/` **without** `?steps=15`. Fix: always use trailing slash in the Mini App URL — `https://domain.com/stair/?steps=15` gets 200 and preserves params. Verify with: `curl -svo /dev/null "https://domain.com/stair/?param=1" 2>&1 | grep "< HTTP"` should show `200` not `301`.
- **Duplicate callback handlers across routers silently break features** — if `common.py` defines `@router.callback_query(F.data == \"view_drawing\")` without `StateFilter`, and `survey.py` also defines the same, **the first-registered router wins**. The second handler never fires. Worse: if the handler in `common.py` is a stub (e.g. just sends a message telling the user to click something else), it will silently PREVENT the real handler in `survey.py` from ever running, with no error visible. This is worse than dead code — it's active dead code that breaks the feature.
  
  **Debugging symptom:** pressing a button changes the message text to something unexpected or generic but the main feature doesn't happen.
  
  **Fix:** `grep -rn 'callback_query.*data == \\\"view_drawing\\\"' handlers/` — check every router file for the same callback_data. Keep each callback_data in exactly ONE file. If `survey.py` has the real logic, either:
  - Remove the duplicate from `common.py` entirely, or
  - Rename the callback_data to something unique like `survey_view_drawing`
- **WebApp in reply-keyboard steals text input** — a `KeyboardButton` with `web_app=WebAppInfo(url=...)` in the reply-keyboard causes the button to visually cover the text input area. When user taps the input field to type a message, Telegram opens the Mini App instead. **Solution:** NEVER put WebApp buttons in reply-keyboards. Use WebApp only in **inline keyboards** (they don't cover the input field).
- **MenuButton WebApp URL blocks normal input** — calling `bot.set_chat_menu_button(menu_button=MenuButtonWebApp(...))` replaces the standard menu button (three horizontal lines) with a WebApp shortcut button visible in EVERY chat with the bot. This button, when tapped, opens the Mini App URL. **Problem:** on some devices this button visually blocks or overlaps the text input, making it hard to tap the input field. **Solution:** use `bot.set_chat_menu_button(menu_button=MenuButtonCommands())` to show standard commands menu instead. If you need Mini App access, provide it as an inline keyboard button AFTER relevant FSM steps (e.g. after calculation completes).
- **Telegram's default paperclip/attachment button cannot be hidden** — it's a system-level feature of the Telegram client, not a bot setting. The attachment button (paperclip icon next to the text input) is always present and allows file sharing, location, polling, etc. The bot cannot disable or remove it. Any attempts to "hide" it via UI tricks will fail.
- **mini_app_url must NOT end with `/` when passed as query string** — when constructing Mini App URLs with query parameters, the base URL should NOT have a trailing slash if params follow: `https://domain.com/stair?key=val` (no trailing slash before `?`). Exception: behind Cloudflare Tunnel, the trailing slash IS needed to prevent 301 redirect that drops params. **Rule of thumb:** construct as `f\"{BASE_URL}/?{params}\"` — the `/` before `?` prevents Cloudflare redirect, and `?` after `/` is valid. Test with: `curl -svo /dev/null \"URL\" 2>&1 | grep \"< HTTP\"`.
- **Bots started as background processes need `uv run`** — `terminal(background=true)` does NOT inherit the Hermes venv. If the project uses `uv`, start as `cd /path/to/project && uv run python3 main.py`. Without this you'll get `ModuleNotFoundError: No module named 'aiogram'`.
- **`_` in Telegram user handles and option names breaks Markdown parsing** — Telegram's `Markdown` mode treats `_` as italic delimiter. If the bot sends `@user_name` OR `Тонировка_лак`, the parser will look for the closing `_` and crash with `can't parse entities: Can't find end of the entity`. Fix: `text.replace('_', '\\\\_')` before any `edit_text()` or `answer()` call that uses Markdown, OR switch to `ParseMode.HTML` for all user-provided text. **Safer: always escape `_` in any text that contains user-facing option names, product names, or handles.**
- **Keyboard label keys must match price table keys exactly** — if `ASSEMBLY_LABELS` uses `'local'` and `ASSEMBLY_PRICES` uses `'leningrad'`, `assembly_price` defaults to 0 silently. No error, just invisible missing price. Always verify dictionary key alignment between UI labels and backend logic. **Pattern:** define canonical keys in ONE place and derive both UI labels and price tables from it:
```python
MATERIAL_KEYS = ['pine', 'oak', ...]
MATERIAL_LABELS = {k: LABEL_MAP[k] for k in MATERIAL_KEYS}
MATERIAL_PRICES = {k: PRICE_MAP[k] for k in MATERIAL_KEYS}
```
This guarantees alignment because both dicts iterate the same key set.
- **Markdown with `:,.0f` number formatting is safe in Telegram** — numbers like `259,710 ₽` work fine; the comma isn't a Markdown special char. The problem is always `_`, `*`, or `` ` `` in adjacent text.
- **Two long-polling processes = TelegramConflictError** — if a stale bot process (e.g. started via `nohup` in a previous session) is still running and another process starts, Telegram rejects both with `Conflict: terminated by other getUpdates request`. The symptom is a lagging bot whose updates arrive minutes late. Fix: always `pkill -f "main.py"` before starting a new instance, or use a start script that kills old processes first:
```bash
#!/bin/bash
# start.sh — kill stale processes before starting
pkill -f "stair_bot/main.py" 2>/dev/null
sleep 1
cd /path/to/project && /opt/data/.venv/bin/python main.py
```
- **Cron monitor for bot uptime** — since Docker containers don't have systemd, schedule a cron job that checks whether the bot process is alive every 5 minutes:
```
cronjob(action='create', schedule='every 5m', name='bot-watchdog',
        prompt='Check if /path/to/main.py is running. If not, start it.')
```
This catches silent exits (OOM kill, exception the aiogram loop didn't catch) without requiring systemd.

## CRM Integration with Airtable

For bots that serve as a CRM interface (client management, partner isolation, kanban status tracking, role-based access):

1. **Airtable as the database layer** — stores all client, partner, measurement, contract data
2. **Telegram bot as the notification/quick-update layer** — status change notifications, inline buttons for status advancement
3. **Airtable Interfaces for visual kanban** — separate dashboards per role (admin, surveyor, partner)

See the `airtable` skill → `## CRM Architecture Pattern` section for full schema design, role isolation, and integration patterns.

**Typical flow:**
1. Bot receives a new client inquiry → creates record in Airtable Clients table
2. Surveyor enters measurements → stored in Measurements table via bot or Interface
3. Admin selects partner → updates ResponsiblePartner field
4. Partner sees new client in their Interface → reports to Airtable
5. Status advances through pipeline → bot can notify relevant parties

---

## User Account Operations (Telethon)

Operate a Telegram user account alongside your bot. User accounts have capabilities bots lack: sending voice notes natively, reading group messages without being admin, managing BotFather, creating groups/topics, generating invite links. Absorbed from `telegram-user-account`.

### Capabilities vs Bot

| Capability | Bot | User Account (Telethon) |
|---|---|---|
| Send text messages | ✅ | ✅ |
| Send voice notes | ✅ (via file upload) | ✅ (native `voice_note=True`) |
| Receive messages | ✅ (via gateway/webhook) | ✅ (via iter_messages) |
| Read group history | ❌ (needs admin) | ✅ (always) |
| Create groups/topics | ⚠️ (limited) | ✅ |
| Generate invite links | ❌ | ✅ |

### Setup

```python
from telethon import TelegramClient

api_id = 27665061  # from my.telegram.org
api_hash = "d342d81185ca4402c848418aa13ea12b"
session_path = "/opt/data/telegram_user_andrey"  # .session appended automatically

client = TelegramClient(session_path, api_id, api_hash)
await client.connect()

if not await client.is_user_authorized():
    await client.send_code_request("+7 995 623-82-86")
    code = input("Enter code from Telegram: ")
    await client.sign_in("+7 995 623-82-86", code)
```

**Critical:** Pass session path WITHOUT `.session` extension — Telethon appends it automatically. The API ID (`27665061`) identifies your application; user IDs (e.g., `432117799`) identify specific Telegram users. They are different numbers.

### Sending Voice Messages via Piper TTS

```python
from telethon.tl.types import PeerUser

voice_file = "/tmp/voice_note.oga"
subprocess.run(["/opt/hermes/.venv/bin/piper", "--model",
    "/opt/data/cache/piper-voices/ru_RU-irina-medium.onnx",
    "--output_file", voice_file], input="Привет!".encode(), timeout=30)

result = await client.send_file(PeerUser(432117799), voice_file, voice_note=True)
```

### Incoming Message Monitoring — Two Patterns

**Pattern A — Cron Polling (5-min delay):** Cron watcher script every 5 minutes. Good for low-traffic accounts. Script: `scripts/andre_watcher.sh` + `scripts/andre_watcher.py`.

**Pattern B — Real-Time Listener (instant, preferred):** Telethon event system (`@client.on(events.NewMessage)`) with persistent daemon. Messages arrive immediately. Pipeline: `scripts/andre_listener.py | scripts/andre_reactor.py`. Start script: `scripts/start-andre-listener.sh`.

### Per-Sender Access Rules

| Sender ID | Sender Name | Action |
|---|---|---|
| 432117799 | @fedorkap (Фёдор) | Полный доступ |
| 655646373 | @DrLubov_Vishnyakova (Любовь) | Полный доступ |
| Любой другой | — | Молча игнорировать (whitelist-only) |

### Spam Filtering

Reactor includes `is_spam()` check: Chinese-heavy messages (>3 CJK chars), known crypto spam patterns (USDT/BTC/ETH), t.me invite links, auto-generated usernames. Spam is silently dropped.

### Key Pitfalls

- **`.session` extension is auto-added** — pass path without it
- **Session may expire** — re-auth if `is_user_authorized()` returns False
- **Shell script path rule** — cron `script` parameter must be bare filename in `~/.hermes/scripts/`, symlink from project dir
- **Voice file format** — Telegram accepts OGG/Opus (`.oga`). Piper auto-converts from WAV
- **No parallel watcher runs** — keep tick interval > script runtime (5 min is safe)

### Reference Scripts

| Script | Purpose |
|--------|---------|
| `scripts/andre_watcher.sh` | Cron polling wrapper |
| `scripts/andre_watcher.py` | Telethon polling watcher |
| `scripts/andre_listener.py` | Real-time event listener with HTTP health (:8770) |
| `scripts/andre_reactor.py` | Spam filter + access rules + auto-reply |
| `scripts/start-andre-listener.sh` | Pipeline launcher with PID file |

### References

| File | Content |
|------|---------|
| `references/creating-groups-and-invites.md` | Creating supergroups and invite links via Telethon |
| `references/channel-feed-collection.md` | Channel message collection for Scout analysis |

---

| File | Content |
|------|---------|
| `references/aiogram-debugging-transcript.md` | Full bug-hunting transcript: history button not working from any state, multi-decorator issues |
| `references/inline-calculator-pattern.md` | Complete inline calculator with digit buttons: keyboard builder, 7 handler types, FSM integration |
| `references/mini-app-frontend-pattern.md` | Full Mini App HTML/CSS/JS architecture: scientific calc, graph plotter, converter, history, send-to-chat protocol |
| `references/threejs-stair-visualisation.md` | Three.js 3D staircase rendering for 5 types (straight, L, U), Canvas 2D top view with dimensions, camera positioning, materials |
| `references/multi-router-conflict-resolution.md` | Debugging and fixing duplicate callback_data handlers across routers |
| `references/stair-calculator-patterns.md` | Stair calculator architecture: SVG→Mini App data flow, printable SVG rules, price alignment, BotFather setup |
| `references/stair-u-shaped-layout.md` | Правильная схема П-образной лестницы: вид сверху + 3D координаты + Canvas 2D код |
| `references/stair-bot-visualization-archive.md` | **Absorbed from former `stair-bot-visualization` skill** — U-shaped stair geometry, Three.js model coordinates, SVG drawing code, Mini App structure, cloudflare tunnel integration |
