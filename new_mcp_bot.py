#!/usr/bin/env python3
"""Telegram -> Claude Code proxy with persistent memory (memory_db + history)."""

import html, asyncio, subprocess, os, sys, json, logging
from pathlib import Path
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

W = Path("/home/cloud/work")
TOK = W / "bot.token"
ENV = W / ".env"
CLD = W / "node_modules/.bin/claude"
MEMORY_DB = W / "memory_db.py"
MEMORY_HISTORY = W / "memory_history.json"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("cc-bot")

# --- Memory helpers ---

def load_history():
    if MEMORY_HISTORY.exists():
        return json.loads(MEMORY_HISTORY.read_text())
    return {}

def save_history(h):
    MEMORY_HISTORY.write_text(json.dumps(h, ensure_ascii=False, indent=2))

def thread_key(msg):
    cid = msg.chat.id
    tid = msg.message_thread_id or 0
    return f"{cid}:{tid}"

def recent_context(history, key, n=6):
    xs = history.get(key, [])
    if not xs:
        return ""
    recent = xs[-n:]
    lines = ["## Previous conversation:"]
    for t in recent:
        lines.append(f"**Human:** {t['q'][:500]}")
        lines.append(f"**Assistant:** {t['a'][:500]}")
    return "\n".join(lines)

def memory_search(query):
    try:
        r = subprocess.run(
            [sys.executable, str(MEMORY_DB), "search", query],
            capture_output=True, text=True, timeout=10, cwd=str(W))
        out = r.stdout.strip()
        return "" if ("No results" in out or not out) else out
    except Exception as e:
        log.warning(f"mem_search: {e}")
        return ""

def memory_save(name, content, mtype="reference", desc=""):
    try:
        subprocess.run(
            [sys.executable, str(MEMORY_DB), "add", name, mtype, content,
             "--desc", desc[:100] or name],
            capture_output=True, text=True, timeout=10, cwd=str(W))
    except Exception as e:
        log.warning(f"mem_save: {e}")

def save_exchange(q, a, key):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"exchange_{key}_{ts}"
    memory_save(name, f"Q: {q}\nA: {a[:500]}", "reference", f"Exchange {key}")

# --- Env ---

def load_env():
    e = {}
    if ENV.exists():
        for l in ENV.read_text().split("\n"):
            if "=" in l and not l.startswith("#"):
                k, v = l.split("=", 1)
                e[k.strip()] = v.strip()
    return e

# --- Claude runner (streaming) ---

async def get_claude_activity():
    """Check what bash commands Claude is currently running."""
    try:
        p = await asyncio.create_subprocess_exec(
            "ps", "aux", "--no-headers",
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        o, _ = await p.communicate()
        for line in o.decode().split("\n"):
            if "claude" in line and "bash" in line and "snapshot" in line:
                # Extract the command from the eval
                if "eval" in line:
                    parts = line.split("eval")[1].strip()
                    parts = parts.split("&&")[0].strip()[:60]
                    if parts:
                        return f"Bash: {parts}"
        # Also check for docker/ssh/npm processes
        for line in o.decode().split("\n"):
            if any(x in line for x in ["docker ", "npm ", "node ", "tar ", "ssh "]):
                cmd = line.split()[-1] if line.split() else ""
                return f"Running: {cmd[:40]}"
    except Exception:
        pass
    return ""

async def run_claude_with_timer(prompt, status_msg, timeout=600):
    """Run Claude with periodic status updates (timer + activity check)."""
    env = load_env()
    cmd = [str(CLD), "--print",
           "--dangerously-skip-permissions", prompt]
    if "ANTHROPIC_MODEL" in env:
        cmd += ["--model", env["ANTHROPIC_MODEL"]]
    log.info(f"Run: {prompt[:80]}...")

    start_time = asyncio.get_event_loop().time()

    p = await asyncio.create_subprocess_exec(
        *cmd, env={**os.environ, **env}, cwd=str(W),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    async def updater():
        while True:
            elapsed = int(asyncio.get_event_loop().time() - start_time)
            if elapsed > timeout:
                break
            activity = await get_claude_activity()
            parts = [f"⏳ [{elapsed}s]"]
            if activity:
                parts.append(activity)
            try:
                await status_msg.edit_text(" ".join(parts))
            except Exception:
                pass
            await asyncio.sleep(5)

    updater_task = asyncio.create_task(updater())

    try:
        o, e = await asyncio.wait_for(p.communicate(), timeout)
        updater_task.cancel()

        if p.returncode and p.returncode != 0:
            return None, f"Error {p.returncode}: {e.decode()[:500]}"

        try:
            await status_msg.edit_text("⏳ Finishing up...")
        except Exception:
            pass

        return o.decode().strip() or "Done", None

    except asyncio.TimeoutError:
        updater_task.cancel()
        return None, f"Timeout >{timeout}s"
    except Exception as ex:
        updater_task.cancel()
        return None, f"{ex}"
    finally:
        if p.returncode is None:
            try:
                p.kill()
            except Exception:
                pass

# --- Bot ---

bot = Bot(token=TOK.read_text().strip(),
          default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

def esc(t):
    return html.escape(t, quote=False)

@dp.message()
async def h(msg: types.Message):
    if not msg.text or msg.text.startswith("/") or (msg.from_user and msg.from_user.is_bot):
        return

    key = thread_key(msg)
    history = load_history()
    user_text = msg.text

    # 1. Search memories
    mem = memory_search(user_text)

    # 2. Recent conversation
    ctx = recent_context(history, key)

    # 3. Build prompt with context
    parts = []
    if mem:
        parts.append(f"## Relevant memories:\n{mem[:2000]}")
    if ctx:
        parts.append(ctx)
    parts.append(f"## Current question:\n{user_text}")
    full = "\n\n".join(parts)

    s = await msg.reply("⏳ [0s] Starting...")
    try:
        response, error = await run_claude_with_timer(full, s, timeout=600)

        if error:
            await s.edit_text(error)
            return

        # 4. Save to history
        if key not in history:
            history[key] = []
        history[key].append({"q": user_text, "a": response, "ts": datetime.now().isoformat()})
        if len(history[key]) > 20:
            history[key] = history[key][-20:]
        save_history(history)

        # 5. Save substantive exchanges to long-term memory
        if len(response) > 100:
            save_exchange(user_text, response, key)

        kw = {}
        if msg.message_thread_id:
            kw["message_thread_id"] = msg.message_thread_id
        await s.edit_text(f"Claude Code:\n\n{esc(response[:4000])}", **kw)
    except Exception as ex:
        await s.edit_text(f"{ex}")

async def main():
    if not TOK.exists():
        log.error("No token file"); sys.exit(1)
    log.info("CC MCP Bot starting with memory...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
