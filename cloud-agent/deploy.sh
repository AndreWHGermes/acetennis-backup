#!/bin/bash
# Deploy cloud agent to host - run via SSH as root
set -e

WORK=/home/cloud/work

# 1. Copy bot.py
cat > $WORK/mcp_bot.py << 'BOTPY'
#!/usr/bin/env python3
import asyncio, subprocess, os, sys, logging
from pathlib import Path
from aiogram import Bot, Dispatcher, types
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
    cmd = [str(CLD), "--print", prompt]
    if "ANTHROPIC_MODEL" in env: cmd += ["--model", env["ANTHROPIC_MODEL"]]
    log.info(f"Run: {prompt[:60]}...")
    try:
        p = await asyncio.create_subprocess_exec(*cmd, env={**os.environ, **env}, cwd=str(W),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        o, e = await asyncio.wait_for(p.communicate(), timeout)
        if p.returncode: return f"❌ Error {p.returncode}: {e.decode()[:500]}"
        return o.decode().strip() or "✅ Done"
    except asyncio.TimeoutError: return "⏰ Timeout"
    except Exception as ex: return f"❌ {ex}"

bot = Bot(token=TOK.read_text().strip())
dp = Dispatcher()

@dp.message()
async def h(msg: types.Message):
    if not msg.text or msg.text.startswith("/") or (msg.from_user and msg.from_user.is_bot): return
    s = await msg.reply("⏳ Thinking...")
    try:
        r = await run_claude(msg.text)
        kw = {}
        if msg.message_thread_id: kw["message_thread_id"] = msg.message_thread_id
        await s.edit_text(f"🤖 *Claude Code:*\n\n{r[:4000]}", **kw)
    except Exception as ex: await s.edit_text(f"❌ {ex}")

async def main():
    if not TOK.exists(): log.error("No token"); sys.exit(1)
    log.info("CC MCP Bot starting")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
BOTPY
chown cloud:cloud $WORK/mcp_bot.py
chmod 755 $WORK/mcp_bot.py
echo "✅ mcp_bot.py"

# 2. Install aiogram
pip3 install aiogram 2>&1 | tail -3
echo "✅ aiogram installed"

# 3. Create bot.token
echo -n '8982967765:***' > $WORK/bot.token
chmod 400 $WORK/bot.token
chown cloud:cloud $WORK/bot.token
echo "✅ bot.token"

# 4. Verify everything
echo "=== Files ==="
ls -la $WORK/mcp_bot.py $WORK/bot.token $WORK/CLAUDE.md $WORK/.env
echo "=== Test Claude ==="
su - cloud -c "cd $WORK && ANTHROPIC_BASE_URL=*** ; .; export ANTHROPIC_AUTH_TOKEN=*** | cut -d= -f2) && export ANTHROPIC_MODEL=deepseek-v4-flash && ./node_modules/.bin/claude --print 'say hello' 2>&1" 2>&1
echo ""
echo "=== Starting bot ==="
cd $WORK && python3 mcp_bot.py &
sleep 3 && echo "Bot PID: $!"
