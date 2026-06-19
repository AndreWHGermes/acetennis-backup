# Calculator Bot Project Structure (aiogram 3.x)

```
calculator_bot/
├── main.py                 # Entry point (see below)
├── config.py               # BOT_TOKEN="..."
├── handlers/
│   ├── __init__.py
│   ├── common.py           # start, help, history, menu, cancel
│   └── calculator.py       # expression input, safe_eval, history callbacks
├── keyboards/
│   ├── __init__.py
│   └── main.py             # ReplyKeyboardMarkup + InlineKeyboardMarkup
├── states/
│   ├── __init__.py
│   └── states.py           # CalculatorStates (idle, waiting_for_expression)
├── utils/
│   ├── __init__.py
│   └── history.py          # JSON-backed HistoryManager
├── data/
│   └── history.json         # auto-created at runtime
├── requirements.txt         # aiogram>=3.0.0
└── .gitignore
```

## main.py (canonical)

```python
import asyncio, logging, sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from handlers import common, calculator

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", stream=sys.stdout)
logger = logging.getLogger(__name__)

async def on_startup(bot: Bot):
    from aiogram.types import BotCommand
    await bot.set_my_commands([
        BotCommand(command="start", description="🚀 Запустить бота"),
        BotCommand(command="help", description="ℹ️ Помощь"),
        BotCommand(command="history", description="📜 История вычислений"),
        BotCommand(command="menu", description="🔙 Главное меню"),
        BotCommand(command="cancel", description="❌ Отменить ввод"),
    ])
    logger.info("Бот запущен!")

async def main():
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN))
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(common.router)
    dp.include_router(calculator.router)
    dp.startup.register(on_startup)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped")
```

## safe_eval (calculator.py)

```python
import ast, math, operator

SAFE_OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv, ast.Pow: operator.pow,
    ast.Mod: operator.mod, ast.USub: operator.neg, ast.UAdd: operator.pos,
}
SAFE_NAMES = {
    "abs": abs, "round": round, "min": min, "max": max, "sum": sum,
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "log": math.log, "log10": math.log10, "factorial": math.factorial,
    "pi": math.pi, "e": math.e, "degrees": math.degrees, "radians": math.radians,
    "ceil": math.ceil, "floor": math.floor,
}

def safe_eval(expr: str) -> str:
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError:
        raise ValueError("Некорректное выражение")

    def _eval(node):
        if isinstance(node, ast.Expression): return _eval(node.body)
        if isinstance(node, ast.Constant): return node.value
        if isinstance(node, ast.BinOp):
            op = SAFE_OPERATORS.get(type(node.op))
            if op is None: raise ValueError("Операция не поддерживается")
            return op(_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp):
            op = SAFE_OPERATORS.get(type(node.op))
            return op(_eval(node.operand))
        if isinstance(node, ast.Call):
            func = SAFE_NAMES.get(node.func.id)
            if func is None: raise ValueError(f"Функция '{node.func.id}' не поддерживается")
            return func(*[_eval(a) for a in node.args])
        if isinstance(node, ast.Name):
            if node.id in SAFE_NAMES: return SAFE_NAMES[node.id]
            raise ValueError(f"Переменная '{node.id}' не определена")
        raise ValueError(f"Неподдерживаемый синтаксис: {type(node).__name__}")

    result = _eval(tree)
    if isinstance(result, float):
        result = int(result) if result == int(result) else round(result, 10)
    return str(result)
```
