# Full System Prompt Stack

What gets sent to the LLM with every request, in order of assembly:

## 1. Persona (~15 KB)
The agent's identity, behavior rules, tool-use enforcement, and formatting guidance. Loaded from the system prompt template.

## 2. Environment (~1 KB)
OS, Python version, working directory, HERMES_HOME, active profile, WSL detection.

## 3. USER.md (variable, target 2-3 KB)
User profile — 5 blocks: 👤 Личность, 💬 Коммуникация, 📝 Формат, ⚙️ Процессы, 🎨 Дизайн.
Loaded from `/opt/data/memories/USER.md`.

## 4. MEMORY.md (variable, target 3-10 KB)
Agent memory — 7 blocks: 🖥 Сервер, 👥 Команда, 🔧 Инструменты, 📁 Проекты, 🔄 Конфиг, 💡 Паттерны, ❓ Неопределённое.
Loaded from `/opt/data/memories/MEMORY.md`.

## 5. Skills Index (~8 KB)
List of all 80+ installed skills with names and descriptions. Used by the agent to know what skills exist so it can load them via skill_view().

## 6. Tool Schemas (large)
JSON schemas for 200+ tool functions. The complete interface specification.

## 7. Conversation History (grows)
Compressed history of the current session. Managed by context compression.

## 8. RAG Prefetch (variable)
Vector search results from ChromaDB, queried before each turn based on the user's message.

## 9. Active Skills (variable)
Skill files explicitly loaded via `/skill name` or `hermes -s skill-name`. Their full content enters the prompt.

## What I Can Control

| Component | Control | Mechanism |
|-----------|---------|-----------|
| USER.md | ✅ Full control | memory tool, cron cleanup |
| MEMORY.md | ✅ Full control | memory tool, cron cleanup |
| Active Skills | ✅ Manage via skill_manage | Don't keep unused skills loaded |
| Conversation History | ⚠️ Compression only | Automatic, no manual control |
| Everything else | ❌ System | Managed by Hermes core |

## Speed Impact Rules

- 1 KB of extra prompt text adds roughly 250-500 tokens
- Each additional token adds ~2-5ms to generation time
- USER.md + MEMORY.md ideally combined under 10 KB total
- Cron at 3:00 daily keeps them clean
