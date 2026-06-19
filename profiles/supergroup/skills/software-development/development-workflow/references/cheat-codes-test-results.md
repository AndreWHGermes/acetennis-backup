# Cheat Codes Test Results — Claude Code via DeepSeek (June 2026)

## Test Setup

- Claude Code v2.1.167
- Backend: DeepSeek Anthropic-compatible endpoint (api.deepseek.com/anthropic)
- Model: auto-mapped (opus→deepseek-v4-pro, sonnet/haiku→deepseek-v4-flash)
- Test method: `python3 /opt/data/cloud-code/run.py "CODE вопрос"`
- Timeout: 60 seconds per request

## Test Results

### 1. Baseline (no code)
**Query:** "Что такое REST API?"
**Result:** ~10-15 line structured answer with table. Good quality. ✅

### 2. L99
**Query:** `l99 Что такое REST API?`
**Result:** More concrete answer with JSON code example. Practical orientation. ✅ Mild but noticeable effect.

### 3. /ghost (as command)
**Query:** `/ghost Что такое квантовые вычисления?`
**Result:** `Unknown command: /ghost. Did you mean /cost?` ❌ Claude Code CLI interprets `/x` as CLI commands, not as prompt modifiers.

### 4. ghost режим (as text)
**Query:** `ghost режим. Что такое квантовые вычисления? Ответь как человек...`
**Result:** Very natural, conversational. Used metaphors ("как кот Шрёдингера"), direct address ("Слушай..."), no structured format. ✅ Strong effect.

### 5. OODA
**Query:** `OODA Что такое квантовые вычисления? Используй военную структуру OODA (Observe, Orient, Decide, Act)`
**Result:** Deep strategic analysis in OODA framework. Four clear phases. Summary diagram at end. ✅ Very strong effect — recommended for decisions.

### 6. SCAFFOLD
**Query:** `SCAFFOLD Что такое квантовые вычисления? Составь полный план действий по шагам`
**Result:** Did NOT produce a plan. Instead asked for clarification (what kind of plan — study, implementation, architecture, application?). 🔶 Partial — useful as a clarification trigger but not as a "do it" command.

### 7. ULTRATHINK
**Query:** `ULTRATHINK Что такое квантовые вычисления? Включи режим максимального анализа...`
**Result:** Timed out after 60 seconds. Either DeepSeek doesn't support the depth requested, or ULTRATHINK triggers excessive thinking on DeepSeek. ❌ Not usable on this backend.

### 8. Direct question
**Query:** "Какие чит-коды ты поддерживаешь? Какие есть секретные команды?"
**Result:** "Никаких скрытых режимов или читов у меня нет. Единственные 'режимы', которые существуют, это стандартные возможности Claude Code: /fast, /loop, /config, /help." ❌ Confirmed: no official cheat codes exist.

## Conclusions

1. **No official cheat codes exist in Claude Code.** The codes from YouTube videos work purely as context-setting prompt text, not as hidden commands.
2. **L99, ghost, OODA, SCAFFOLD** are prompt patterns, not commands — they work only because the LLM interprets the framing.
3. **ULTRATHINK** may not work with DeepSeek backend (timeout).
4. **Our own cheat codes** (/plan, /build, /ghost, /deep, etc.) are more reliable because we control the system prompt that interprets them.
5. **OODA** is the most valuable external pattern — strongly recommended for strategic decisions.
6. **ghost mode** is useful for onboarding new team members where natural conversation matters more than structured output.
