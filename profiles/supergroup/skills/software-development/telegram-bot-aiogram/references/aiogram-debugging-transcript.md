# Telegram Bot: aiogram 3.x Debugging Notes

## Symptom: "📜 История" button does nothing

**Reproduction:**
1. User sends /start → sees main menu with [📜 История] reply button
2. User presses [📜 История] → nothing happens (no error, no response)
3. Other buttons like "ℹ️ Помощь" work fine

**Root cause:**

The handler was registered in `calculator.py` with default router (no StateFilter). But in practice, aiogram 3.x can silently drop messages when:
- The handler uses mixed `@router.message` + `@router.callback_query` decorators on the same function (the function signature expects `Message | CallbackQuery` but each decorator binds to its own event type)
- aiogram internally filters by the first matching decorator and the other never fires

## Symptom: "🧮 Новый пример" after a previous example shows "Ошибка: Некорректное выражение"

**Reproduction:**
1. User types "2+2" → gets result "4"
2. User presses reply button "🧮 Новый пример"
3. Bot responds with "❌ Ошибка: Некорректное выражение. Проверьте синтаксис."

**Root cause:**

After step 1, the handler `process_expression` sets state to `CalculatorStates.idle`. But when the user presses the "🧮 Новый пример" reply button, the `new_example` handler (which has `StateFilter(CalculatorStates.idle)`) should catch it.

However, `new_example` only has `F.text == "🧮 Новый пример"` — it needs the StateFilter to be active. If the state was not properly reset (or the user tapped quickly), the message arrives while still in `waiting_for_expression` state, and the catch-all `process_expression(StateFilter(waiting_for_expression), F.text)` tries to eval "🧮 Новый пример" as math → syntax error.

**Fix:** Add a guard in `process_expression` that checks if the text matches any main-menu button text, and returns a helpful prompt instead of trying to evaluate it.

## Symbol: `@router.message(F.text == "📜 История")`

The text comparison is exact. If the user's Telegram client sends a slightly different Unicode character (e.g., variant emoji style, or a zero-width joiner in the emoji), the match fails silently. This is rare but can happen with cross-platform clients.

## Order of handler registration matters

```python
dp.include_router(common.router)    # register first
dp.include_router(calculator.router) # register second
```

aiogram 3.x processes handlers in registration order. If a common handler and a calculator handler both match the same message type, the first registered wins. This is why common.py should go first — its generic handlers (start, help, history, menu) should take priority over feature-specific logic.
