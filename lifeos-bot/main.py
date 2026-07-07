"""
LifeOS Bot — Telegram ассистент для управления делами и финансами

Запуск: python3 main.py
Для работы нужен .env с BOT_TOKEN
"""
import asyncio, json, logging, sys
from datetime import datetime

from aiogram import Bot, Dispatcher, F, types, BaseMiddleware
from aiogram.filters import Command
from aiogram.types import Message, ChatMemberUpdated, MenuButtonWebApp, WebAppInfo

# Внешний HTTPS-URL (Cloudflare Tunnel)
DASHBOARD_URL = "https://packages-cited-speeds-netscape.trycloudflare.com"

from config import BOT_TOKEN, LIFEOS_API_URL, ALLOWED_USERS
from nlp import parse_message
from vision import scan_receipt

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ── АУТЕНТИФИКАЦИЯ ────────────────────────────────

class AuthMiddleware(BaseMiddleware):
    """Пропускает только разрешённых пользователей"""
    async def __call__(self, handler, event: Message, data):
        if not ALLOWED_USERS:
            return await handler(event, data)
        user = event.from_user
        if user and user.id in ALLOWED_USERS:
            return await handler(event, data)
        # Жёсткая блокировка — чужим отвечаем и не пропускаем
        log.warning(f"BLOCKED user {user.id if user else 'unknown'} (@{user.username if user else '?'})")
        await event.answer("⛔ Доступ запрещён.\nЭто персональный бот. Доступ только по приглашению.")
        return

dp.message.middleware(AuthMiddleware())

# ── API HELPER ──────────────────────────────────────

import aiohttp

async def api_get(path: str) -> dict:
    async with aiohttp.ClientSession() as s:
        async with s.get(f"{LIFEOS_API_URL}{path}", timeout=aiohttp.ClientTimeout(total=10)) as r:
            return await r.json()

async def api_post(path: str, data: dict) -> dict:
    async with aiohttp.ClientSession() as s:
        async with s.post(f"{LIFEOS_API_URL}{path}", json=data, timeout=aiohttp.ClientTimeout(total=10)) as r:
            return await r.json()

# ── КОМАНДЫ ─────────────────────────────────────────

@dp.message(Command("start", "help"))
async def cmd_help(message: Message):
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="📊 Открыть дашборд LifeOS", web_app=types.WebAppInfo(url=DASHBOARD_URL))]
    ])
    msg = """👋 Привет! Я LifeOS — твой личный ассистент.

📝 **Пиши свободным текстом:**
— «купил продукты на 3500» → запишу расход
— «пришла зарплата 150к» → запишу доход
— «задача: сделать прототип, срочно, до пятницы» → создам задачу
— «сколько денег осталось?» → покажу финансы
— «что мне сегодня делать?» → план на день
— «сделал задачу» → отмечу выполненным

📸 **Пришли фото чека** — сам распознаю

🔗 Кнопка внизу — откроет полный дашборд"""
    await message.answer(msg, reply_markup=kb)

@dp.message(Command("dashboard"))
async def cmd_dashboard(message: Message):
    """Кнопка для открытия дашборда"""
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(
            text="📊 Открыть дашборд LifeOS",
            web_app=types.WebAppInfo(url=DASHBOARD_URL)
        )]
    ])
    await message.answer(
        "📊 **Дашборд LifeOS**\nНажми кнопку ниже:",
        reply_markup=kb
    )

@dp.message(Command("stats"))
async def cmd_stats(message: Message):
    """Сводка по финансам"""
    fin = await api_get("/api/finance/summary")
    text = (
        f"💰 **Финансы за месяц**\n\n"
        f"Доходы: {fin['income']:,.0f} ₽\n"
        f"Расходы: {fin['expense']:,.0f} ₽\n"
        f"Остаток: {fin['net']:+,.0f} ₽\n"
        f"Баланс на карте: {fin['balance']:,.0f} ₽\n\n"
        f"📊 {DASHBOARD_URL}"
    )
    await message.answer(text, disable_web_page_preview=True)

@dp.message(Command("advice"))
async def cmd_advice(message: Message):
    """Совет от агента"""
    advice = await api_get("/api/advice")
    text = "🤖 **Совет агента:**\n\n" + "\n".join(advice.get("advice", ["Пока нет советов"]))
    await message.answer(text)

@dp.message(Command("myid"))
async def cmd_myid(message: types.Message):
    """Показать Telegram user ID"""
    user = message.from_user
    await message.answer(
        f"🆔 **Твой Telegram ID:** `{user.id}`\n\n"
        f"Отправь его Андрею, чтобы он добавил тебя в белый список."
    )

@dp.message(Command("tasks"))
async def cmd_tasks(message: Message):
    """Список задач"""
    tasks = await api_get("/api/tasks")
    if not tasks:
        await message.answer("📋 Задач пока нет")
        return
    
    lines = []
    for t in tasks:
        icon = {"надо": "📋", "в работе": "⚡", "готово": "✅", "отложено": "📌"}.get(t["column_name"], "•")
        fin = f" 💰{t['finance_amount']:,.0f}" if t.get("is_finance") else ""
        lines.append(f"{icon} {t['title']}{fin}")
    
    await message.answer("📋 **Твои задачи:**\n\n" + "\n".join(lines[:20]))

# ── РАСПОЗНАВАНИЕ ТЕКСТА ────────────────────────────

@dp.message(F.text & ~F.command())
async def handle_text(message: Message):
    text = message.text.strip()
    if not text:
        return
    
    # Сначала проверим простые команды
    lower = text.lower()
    
    # Вопросы про деньги
    if any(q in lower for q in ["сколько денег", "мой баланс", "остаток", "сколько осталось"]):
        fin = await api_get("/api/finance/summary")
        await message.answer(
            f"💰 **Баланс:** {fin['balance']:,.0f} ₽\n"
            f"Доходы за месяц: {fin['income']:,.0f} ₽\n"
            f"Расходы: {fin['expense']:,.0f} ₽"
        )
        return
    
    # "могу купить X за Y"
    if "могу" in lower and ("купить" in lower or "потратить" in lower):
        fin = await api_get("/api/finance/summary")
        await message.answer(
            f"💡 **Анализ трат:**\n\n"
            f"На карте: {fin['balance']:,.0f} ₽\n"
            f"Свободно (после расходов): {fin['net']:,.0f} ₽\n\n"
            f"Доходы в этом месяце: {fin['income']:,.0f} ₽\n"
            f"Расходы: {fin['expense']:,.0f} ₽\n\n"
            f"— Если покупка до {(fin['net'] * 0.5):,.0f} ₽ — ок\n"
            f"— Если больше — лучше подождать\n"
            f"— Есть регулярные платежи {fin.get('budgets', 'не настроены')}"
        )
        return
    
    # "что делать", "мой план"
    if any(q in lower for q in ["что делать", "мой план", "план на сегодня", "что сегодня"]):
        today = datetime.now().strftime("%Y-%m-%d")
        tasks = await api_get("/api/tasks")
        today_tasks = [t for t in tasks if t.get("due_date") == today and t["column_name"] in ("надо", "в работе")]
        
        if not today_tasks:
            await message.answer("📋 **На сегодня ничего срочного.** Отдохни или займись тем, что давно откладывал!")
        else:
            lines = [f"{'🔥' if t.get('priority') == 'high' else '•'} {t['title']}" for t in today_tasks[:10]]
            await message.answer("📋 **План на сегодня:**\n\n" + "\n".join(lines))
        return
    
    # Распознаём через DeepSeek
    await message.answer("⏳ Анализирую...")
    
    try:
        intent = await parse_message(text)
        log.info(f"Intent: {intent}")
        
        t = intent.get("type")
        data = intent.get("data", {})
        
        if t == "transaction":
            # Создаём транзакцию в LifeOS
            tx_data = {
                "type": "expense" if data.get("is_expense", True) else "income",
                "amount": float(data.get("amount", 0)),
                "category": data.get("category", "прочее"),
                "description": data.get("description", text[:100]),
                "source": data.get("source", ""),
                "date": data.get("date", datetime.now().strftime("%Y-%m-%d"))
            }
            result = await api_post("/api/transactions", tx_data)
            if result.get("ok"):
                await message.answer(
                    f"✅ Записал: {'💰 Расход' if tx_data['type'] == 'expense' else '💵 Доход'}\n"
                    f"Сумма: {tx_data['amount']:,.0f} ₽\n"
                    f"Категория: {tx_data['category']}\n"
                    f"Описание: {tx_data['description']}"
                )
            else:
                await message.answer(f"❌ Ошибка записи: {result}")
        
        elif t == "task":
            task_data = {
                "title": data.get("title", text[:200]),
                "description": data.get("description", ""),
                "category": data.get("category", "личное"),
                "column_name": "надо",
                "priority": data.get("priority", "medium"),
                "due_date": data.get("due_date", ""),
                "is_finance": 1 if data.get("is_finance") else 0,
                "finance_amount": float(data.get("finance_amount", 0))
            }
            result = await api_post("/api/tasks", task_data)
            if result.get("ok"):
                reply = "✅ **Задача добавлена:**\n" + task_data["title"]
                if task_data["due_date"]:
                    reply += f"\n📅 Дедлайн: {task_data['due_date']}"
                if task_data["finance_amount"]:
                    reply += f"\n💰 Сумма: {task_data['finance_amount']:,.0f} ₽"
                await message.answer(reply)
            else:
                await message.answer("❌ Ошибка добавления задачи")
        
        elif t == "reminder":
            # Создаём задачу с датой
            task_data = {
                "title": data.get("text", text[:200]),
                "description": "Напоминание",
                "category": "личное",
                "column_name": "надо",
                "priority": "medium",
                "due_date": data.get("date", ""),
                "is_finance": 0,
                "finance_amount": 0
            }
            result = await api_post("/api/tasks", task_data)
            date_str = data.get("date", "не указана")
            await message.answer(f"✅ **Напоминание сохранено!**\n{task_data['title']}\n📅 {date_str}")
        
        elif t == "question":
            await message.answer(
                f"❓ **Вопрос:** {data.get('question', text)}\n\n"
                f"Попробуй написать точнее или используй /advice для совета"
            )
        
        else:
            await message.answer(
                f"📝 Я тебя понял, но не уверен что делать с этим.\n"
                f"Попробуй написать:\n"
                f"— «купил Х на Y рублей»\n"
                f"— «напомни Z через 2 дня»\n"
                f"— «сколько денег осталось?»"
            )
    
    except Exception as e:
        log.error(f"Error: {e}")
        await message.answer("⚠️ Что-то пошло не так. Попробуй ещё раз или напиши проще.")

# ── ОБРАБОТКА ФОТО ──────────────────────────────────

@dp.message(F.photo)
async def handle_photo(message: Message):
    """Сканирование чека по фото"""
    await message.answer("📸 Сканирую чек...")
    
    try:
        # Получаем фото
        photo = message.photo[-1]
        file = await bot.get_file(photo.file_id)
        
        # Скачиваем
        import io
        from aiogram.types import BufferedInputFile
        
        image_bytes = await bot.download_file(file.file_path)
        image_data = image_bytes.read()
        
        # Распознаём
        receipt = await scan_receipt(image_data)
        
        if receipt.get("amount"):
            tx_data = {
                "type": "expense",
                "amount": float(receipt["amount"]),
                "category": receipt.get("category", "прочее"),
                "description": f"{receipt.get('store', 'Магазин')} — {'; '.join([i['name'] for i in receipt.get('items', [])[:5]])}" if receipt.get("items") else f"Покупка в {receipt.get('store', 'магазине')}",
                "date": receipt.get("date", datetime.now().strftime("%Y-%m-%d"))
            }
            
            result = await api_post("/api/transactions", tx_data)
            
            if result.get("ok"):
                items_list = "\n".join([f"  • {i['name']} — {i['price']} ₽" for i in receipt.get("items", [])[:5]])
                await message.answer(
                    f"✅ **Чек распознан!**\n\n"
                    f"🏪 {receipt.get('store', 'Магазин')}\n"
                    f"💰 Сумма: {receipt['amount']:,.0f} ₽\n"
                    f"📂 Категория: {receipt.get('category', 'прочее')}\n"
                    f"{items_list}\n\n"
                    f"Записано в расходы."
                )
            else:
                await message.answer("❌ Ошибка записи чека")
        else:
            await message.answer(
                "⚠️ Не удалось распознать сумму на чеке.\n"
                "Попробуй сфоткать чётче или введи вручную:\n"
                "«купил в Пятёрочке на 1500»"
            )
    
    except Exception as e:
        log.error(f"Photo error: {e}")
        await message.answer("⚠️ Ошибка обработки фото. Попробуй ещё раз.")

# ── ЗАПУСК ──────────────────────────────────────────

async def main():
    log.info("LifeOS Bot starting...")
    # Проверяем связь с LifeOS API
    try:
        health = await api_get("/health")
        log.info(f"LifeOS API: {health}")
    except Exception as e:
        log.warning(f"LifeOS API недоступен: {e}")

    # Устанавливаем кнопку меню (Mini App)
    await setup_menu_button()

    await dp.start_polling(bot)

async def setup_menu_button():
    """Устанавливает кнопку меню (Mini App — открывает дашборд)"""
    try:
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(
                text="📊 LifeOS",
                web_app=WebAppInfo(url=DASHBOARD_URL)
            )
        )
        log.info("Menu Button set: 📊 LifeOS (Mini App)")
    except Exception as e:
        log.warning(f"Menu Button setup failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
