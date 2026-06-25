# Лучшие практики Telegram ботов на Python (исследование)

Лучшие практики Telegram ботов на Python — Сводка для проекта
1. Топ-5 функций качественных Telegram ботов
1.1. Inline-клавиатуры (InlineKeyboardMarkup)
Кнопки, встроенные прямо в сообщение. Используются для навигации и действий без отправки текста.
from aiogram.utils.keyboard import InlineKeyboardBuilder

builder = InlineKeyboardBuilder()
builder.button(text="🔄 Новый пример", callback_data="new_example")
builder.button(text="📜 История", callback_data="show_history")
builder.adjust(2)  # 2 кнопки в ряд
await message.answer("Выберите:", reply_markup=builder.as_markup())
1.2. Reply-клавиатуры (ReplyKeyboardMarkup)
Кнопки вместо текстового ввода. Удобное главное меню.
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🧮 Новый пример")],
        [KeyboardButton(text="📜 История"), KeyboardButton(text="ℹ️ Помощь")],
    ],
    resize_keyboard=True,
    input_field_placeholder="Выберите действие...",
)
1.3. FSM (Finite State Machine) — aiogram.fsm.state
Управление состояниями диалога. Бот помнит, на каком этапе пользователь.
from aiogram.fsm.state import State, StatesGroup

class CalculatorStates(StatesGroup):
    idle = State()
    waiting_for_expression = State()

@router.message(StateFilter(CalculatorStates.waiting_for_expression), F.text)
async def process_expr(message: Message, state: FSMContext):
    expr = message.text
    result = solve(expr)
    await state.set_state(CalculatorStates.idle)
1.4. Callback Data
Данные, передаваемые с инлайн-кнопкой. Позволяют обрабатывать нажатия.
builder.button(text="📜 История", callback_data="show_history")

@router.callback_query(F.data == "show_history")
async def show_history(callback: CallbackQuery):
    await callback.message.edit_text("История...")
    await callback.answer()  # обязательно!
1.5. Middleware и фильтры (F, StateFilter, Command)
Фильтры для маршрутизации хендлеров — чистый и предсказуемый код.
@router.message(CommandStart())
@router.message(F.text == "🧮 Новый пример", StateFilter(CalculatorStates.idle))
@router.callback_query(F.data == "new_example")
2. UX/UI в Telegram ботах
Приветствие (/start)
Имя пользователя (user.first_name)
Краткое описание возможностей
Эмодзи для вовлечения
Reply-клавиатура с основными действиями
Главное меню
Reply-кнопки: "Новый пример", "История", "Помощь"
resize_keyboard=True — компактный вид
input_field_placeholder — подсказка в поле ввода
Навигация
После каждого действия показывать кнопки "Назад" или действия
/cancel для отмены ввода на любом шаге
Команды бота (BotCommand) в меню Telegram
Обратная связь
typing action при вычислениях (send_chat_action)
Подтверждение опасных действий (очистка истории с confirm/cancel)
Эмодзи для эмоциональной окраски
3. Архитектура проекта
calculator_bot/
  main.py                 # Точка входа: Bot, Dispatcher, роутеры
  config.py               # BOT_TOKEN и настройки
  handlers/
    __init__.py
    common.py             # start, help, menu, callback навигации
    calculator.py         # ввод примеров, вычисление, история
  states/
    __init__.py
    states.py             # FSM: CalculatorStates
  keyboards/
    __init__.py
    main.py               # Все клавиатуры (inline + reply)
  utils/
    __init__.py
    history.py            # История вычислений (можно заменить на БД)
Принципы
handlers/ — логика обработки сообщений, разделёна по темам
states/ — состояния FSM
keyboards/ — все клавиатуры в одном месте
utils/ — вспомогательные сервисы (история, БД, API)
config.py — конфигурация отдельно
main.py — сборка и запуск
4. Библиотеки
Библиотека
Назначение
aiogram 3.x
Основной фреймворк. FSM, роутеры, middleware, вебхуки
asyncio (встроен)
Асинхронность
ast (встроен)
Безопасный парсинг выражений (без eval)
Redis/aioredis (доп.)
Хранение состояний FSM в продакшене
SQLite/Postgres (доп.)
Постоянное хранение истории
Почему aiogram 3.x?
Современная архитектура с Router
Встроенная FSM (конечный автомат)
InlineKeyboardBuilder (удобный builder API)
Поддержка вебхуков и поллинга
Активное сообщество
5. Пример бота-калькулятора (создан)
Готовый проект находится в /opt/data/calculator_bot/.
Возможности
Приветствие с именем пользователя и описанием
Главное меню с reply-кнопками
Ввод выражений через FSM (состояние waiting_for_expression)
Безопасное вычисление через AST — никакого eval()
Инлайн-кнопки после результата: "Новый пример", "История", "Помощь"
История вычислений (последние 50 записей)
Очистка истории с подтверждением (callback data confirm/cancel)
/cancel для отмены ввода
Команды в меню Telegram (BotCommand)
Структура
# main.py — запуск
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN))
dp = Dispatcher(storage=MemoryStorage())
dp.include_router(common.router)
dp.include_router(calculator.router)
dp.startup.register(on_startup)
await dp.start_polling(bot)
Запуск
cd /opt/data/calculator_bot
source ../.venv/bin/activate
export BOT_TOKEN="your_telegram_bot_token_here"
python3 main.py
Что применить в нашем проекте (выводы)
aiogram 3.x — однозначно. Это стандарт индустрии.
FSM — обязательно. Состояния idle/waiting_for_expression — минимум.
InlineKeyboardBuilder — удобный современный API для кнопок.
Раздельная архитектура — handlers/states/keyboards/utils по папкам.
Безопасное вычисление через AST (safe_eval), а не eval().
Callback data — для всех кнопок; callback.answer() обязателен.
Фильтры StateFilter — чтобы хендлеры срабатывали только в нужном состоянии.
Подтверждение опасных действий — с двумя кнопками (Да/Нет).
send_chat_action — индикатор "печатает" при вычислениях.
Команды бота (BotCommand) — отображаются в интерфейсе Telegram.

