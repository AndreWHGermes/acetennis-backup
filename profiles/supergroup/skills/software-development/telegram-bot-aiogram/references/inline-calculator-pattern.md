# Inline Calculator Pattern

## What It Is

An inline keyboard with digit and operator buttons (like a phone calculator) that lets users build expressions by tapping. The expression is stored in FSM state and updated live on the keyboard.

## Files Modified

### states/states.py
```python
from aiogram.fsm.state import State, StatesGroup

class CalculatorStates(StatesGroup):
    idle = State()
    waiting_for_expression = State()
    inline_calc = State()     # NEW
```

### keyboards/main.py — Full working keyboard

```python
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

INLINE_BUTTONS = [
    ["7️⃣", "8️⃣", "9️⃣", "➗"],
    ["4️⃣", "5️⃣", "6️⃣", "✖️"],
    ["1️⃣", "2️⃣", "3️⃣", "➖"],
    ["0️⃣", ".", "➕", "🟰"],
    ["⌫ C", "❌ Очистить"],
]

CB_DIGITS = {
    "7️⃣": "7", "8️⃣": "8", "9️⃣": "9",
    "4️⃣": "4", "5️⃣": "5", "6️⃣": "6",
    "1️⃣": "1", "2️⃣": "2", "3️⃣": "3",
    "0️⃣": "0", ".": ".",
}
CB_OPS = {"➗": "/", "✖️": "*", "➖": "-", "➕": "+"}


def get_inline_calc_kb(expression: str = "") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for row in INLINE_BUTTONS:
        for btn_text in row:
            if btn_text == "🟰":
                cb_data = "inline_calc:="
            elif btn_text == "❌ Очистить":
                cb_data = "inline_calc:clear"
            elif btn_text == "⌫ C":
                cb_data = "inline_calc:backspace"
            elif btn_text in CB_DIGITS:
                cb_data = f"inline_calc:digit:{CB_DIGITS[btn_text]}"
            elif btn_text in CB_OPS:
                cb_data = f"inline_calc:op:{CB_OPS[btn_text]}"
            else:
                cb_data = f"inline_calc:digit:{btn_text[0]}"
            builder.button(text=btn_text, callback_data=cb_data)
    builder.adjust(4, 4, 4, 4, 2)

    expr_builder = InlineKeyboardBuilder()
    if expression:
        expr_builder.button(text=f"📝 {expression[:30]}", callback_data="inline_calc:nop")
    expr_builder.button(text="✅ Готово (отправить)", callback_data="inline_calc:eval")
    expr_builder.adjust(1)

    back_builder = InlineKeyboardBuilder()
    back_builder.button(text="🔙 Выход", callback_data="back_to_menu")

    full = InlineKeyboardBuilder()
    full.attach(builder)
    full.attach(expr_builder)
    full.attach(back_builder)
    return full.as_markup()
```

### handlers/calculator.py — All inline handlers

```python
@router.callback_query(F.data == "start_inline_calc")
async def cb_start_inline_calc(callback: CallbackQuery, state: FSMContext):
    """Launch the inline calculator mode."""
    await state.set_state(CalculatorStates.inline_calc)
    await state.update_data(inline_expr="")
    await callback.message.edit_text(
        "🧮 Нажимай кнопки прямо здесь! 👇",
        reply_markup=get_inline_calc_kb(""),
    )
    await callback.answer()

# Digit button
@router.callback_query(StateFilter(CalculatorStates.inline_calc), F.data.startswith("inline_calc:digit:"))
async def cb_inline_digit(callback: CallbackQuery, state: FSMContext):
    digit = callback.data.split(":", 2)[2]
    data = await state.get_data()
    expr = data.get("inline_expr", "") + digit
    await state.update_data(inline_expr=expr)
    await callback.message.edit_reply_markup(reply_markup=get_inline_calc_kb(expr))
    await callback.answer()

# Operator button
@router.callback_query(StateFilter(CalculatorStates.inline_calc), F.data.startswith("inline_calc:op:"))
async def cb_inline_op(callback: CallbackQuery, state: FSMContext):
    op = callback.data.split(":", 2)[2]
    data = await state.get_data()
    expr = data.get("inline_expr", "") + f" {op} "
    await state.update_data(inline_expr=expr)
    await callback.message.edit_reply_markup(reply_markup=get_inline_calc_kb(expr))
    await callback.answer()

# Clear
@router.callback_query(StateFilter(CalculatorStates.inline_calc), F.data == "inline_calc:clear")
async def cb_inline_clear(callback: CallbackQuery, state: FSMContext):
    await state.update_data(inline_expr="")
    await callback.message.edit_reply_markup(reply_markup=get_inline_calc_kb(""))
    await callback.answer()

# Backspace — remove last char or 3-char operation (" + ")
@router.callback_query(StateFilter(CalculatorStates.inline_calc), F.data == "inline_calc:backspace")
async def cb_inline_backspace(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    expr = data.get("inline_expr", "")
    if expr.endswith(" "):
        expr = expr[:-3]  # remove " + " / " - " / " * " / " / "
    elif expr:
        expr = expr[:-1]
    await state.update_data(inline_expr=expr)
    await callback.message.edit_reply_markup(reply_markup=get_inline_calc_kb(expr))
    await callback.answer()

# Evaluate
@router.callback_query(StateFilter(CalculatorStates.inline_calc), F.data == "inline_calc:eval")
async def cb_inline_eval(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    expr = data.get("inline_expr", "").strip()
    if not expr:
        await callback.answer("⚠️ Выражение пустое!", show_alert=True)
        return
    if expr.endswith("="):
        expr = expr[:-1].strip()
    try:
        result = safe_eval(expr)  # from calculator.py
    except (ValueError, ZeroDivisionError) as e:
        await callback.answer(f"❌ Ошибка: {e}", show_alert=True)
        return
    history_manager.add(callback.from_user.id, expr, result)
    await state.set_state(CalculatorStates.idle)
    await callback.message.edit_text(
        f"🧮 *Выражение:* `{expr}`\n✅ *Результат:* **{result}**",
        reply_markup=get_calculator_actions_kb(),
    )
    await callback.answer()

# NOP — display-only expression button
@router.callback_query(StateFilter(CalculatorStates.inline_calc), F.data == "inline_calc:nop")
async def cb_inline_nop(callback: CallbackQuery):
    await callback.answer()
```

### handlers/common.py — Entry button

```python
@router.message(F.text == "🧮🔢 Инлайн")
async def cmd_inline_calc(message: Message, state: FSMContext):
    await state.set_state(CalculatorStates.inline_calc)
    await state.update_data(inline_expr="")
    await message.answer(
        "🧮 *Inline-калькулятор*\n\nНажимай кнопки прямо здесь! 👇",
        reply_markup=get_inline_calc_kb(""),
    )
```

## Key Technical Details

1. **`edit_reply_markup()`** replaces only the keyboard — message text unchanged. This makes it feel native.
2. **`InlineKeyboardBuilder.attach()`** merges separate builders sequentially. Use for composing sections.
3. **Operators are wrapped in spaces** (`" + "`, `" * "`) so backspace removes them as a unit (3 chars).
4. **FSM state stores the expression** — lost on bot restart. For durable expressions, save to history on eval.
5. **StateFilter protects handlers** — inline handlers only fire when `CalculatorStates.inline_calc` is active.
6. **`show_alert=True`** on `callback.answer()` shows a popup error (not just a toast).
