#!/usr/bin/env python3
"""CC MCP Bot — Telegram прокси к Claude Code через DeepSeek."""

import html, asyncio, subprocess, os, sys, logging
from pathlib import Path
from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

W = Path("/home/cloud/work")
ENV = W / ".env"
TOK = W / "bot.token"
CLD = W / "node_modules/.bin/claude"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("cc-bot")

def load_env():
    e = {}
    if ENV.exists():
        for l in ENV.read_text().split("\n"):
            if "=" in l and not l.startswith("#"):
                k, v = l.split("=", 1)
                e[k.strip()] = v.strip()
    return e

async def run_claude(prompt, timeout=180):
    env = load_env()
    cmd = [str(CLD), "--print", "--dangerously-skip-permissions", prompt]
    if "ANTHROPIC_MODEL" in env:
        cmd += ["--model", env["ANTHROPIC_MODEL"]]
    log.info(f"Run: {prompt[:60]}...")
    try:
        p = await asyncio.create_subprocess_exec(
            *cmd, env={**os.environ, **env}, cwd=str(W),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        o, e = await asyncio.wait_for(p.communicate(), timeout)
        if p.returncode:
            return f"❌ Error {p.returncode}: {e.decode()[:500]}"
        return o.decode().strip() or "✅ Done"
    except asyncio.TimeoutError:
        return "⏰ Timeout >180s"
    except Exception as ex:
        return f"❌ {ex}"

bot = Bot(token=TOK.read_text().strip(),
          default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

def esc(text):
    """Escape HTML special chars for Telegram HTML parse mode."""
    return html.escape(text, quote=False)

@dp.message()
async def h(msg: types.Message):
    if not msg.text or msg.text.startswith("/") or (msg.from_user and msg.from_user.is_bot):
        return
    s = await msg.reply("⏳ Thinking...")
    try:
        r = await run_claude(msg.text)
        kw = {}
        if msg.message_thread_id:
            kw["message_thread_id"] = msg.message_thread_id
        await s.edit_text(f"🤖 <b>Claude Code:</b>\n\n{esc(r[:4000])}", **kw)
    except Exception as ex:
        await s.edit_text(f"❌ {ex}")

async def main():
    if not TOK.exists():
        log.error("No token file"); sys.exit(1)
    log.info("CC MCP Bot starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
