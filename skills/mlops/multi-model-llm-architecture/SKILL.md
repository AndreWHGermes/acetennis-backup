---
name: multi-model-llm-architecture
description: >-
  Design and implement hierarchical LLM architectures with cost optimization.
  Covers model selection by use case, provider integration patterns, economic
  routing strategies, and fallback chains for Hermes Agent workflows.
category: mlops
related_skills:
  - llm-provider-dashboard
  - claude-code
  - hermes-agent
---

# Multi-Model LLM Architecture

Use this skill when designing cost-optimized LLM workflows that route different task types to appropriate models based on complexity, cost, and capability requirements.

## Triggers

- User asks "какие модели сейчас есть в доступе" or "какую модель использовать для X"
- Need to optimize LLM costs across different task types (routine vs complex)
- Setting up hierarchical fallback chains (cheap → expensive → premium)
- Configuring provider integration with economic routing
- Implementing task-based model selection in Hermes
- Planning a new project from scratch (use Two-Phase Preparation Pattern)

## Core Principles

### 1. Cost Hierarchy
Structure models by cost per million tokens (typical ranges):
- **Free tier**: $0.000000 (nvidia/nemotron, some OpenRouter models)
- **Cheap**: $0.0001-0.001 (qwen variants, small models)  
- **Planning**: $0.001-0.01 (GPT-3.5 class, mid-tier models)
- **Premium**: $0.01-0.1 (Claude Opus, GPT-4 variants)
- **Flagship**: $0.1+ (latest frontier models)

### 2. Task-Based Routing
Match model capability to task complexity:
- **Routine**: Data formatting, simple queries, status updates → Free/Cheap
- **Planning**: Technical research, requirement gathering → Planning tier  
- **Architecture**: Complex system design, code review → Premium
- **Flagship**: Novel problem solving, research synthesis → Flagship

### 3. Economic Escalation
Implement automatic upgrade paths when models hit capability limits:
- Start with cheapest viable option
- Monitor for error patterns indicating insufficient capability
- Auto-escalate or prompt user for manual escalation
- Track cost vs quality metrics

## Provider Integration Patterns

### OpenRouter (Primary Hub)
**Strengths**: 337+ models, unified API, competitive pricing, excellent for experimentation

**Setup**:
```yaml
providers:
  openrouter:
    api_key: sk-or-...
    api_url: https://openrouter.ai/api/v1
    headers:
      HTTP-Referer: http://localhost
```

**Model Categories** (based on testing):
- **Free**: nvidia/nemotron-4-340b-instruct (good quality, $0)
- **Cheap**: qwen/qwen-3.7-plus ($0.00032), anthropic/claude-haiku ($0.00025)  
- **Planning**: claude-opus-4.8 ($0.005), gpt-4o ($0.0025)
- **Premium**: claude-opus-4.7-fast ($0.00003), claude-3-opus ($0.01500)

### DeepSeek (Cost-Optimized Primary)
**Strengths**: Excellent price/performance, Russian language support, fast

**Key Validation Issue (CRITICAL)**: 
- DeepSeek keys stored in Hermes Vault **WILL be truncated** — the vault's masking logic cuts them to ~13 chars (e.g. 'sk-49e...01b1')
- Symptoms: 401 "Authentication Fails, Your api key: ****01b1 is invalid" despite having the correct full key
- **Fix**: The only reliable way is patch() — it does NOT mask keys. Protocol: write_file with placeholder → patch() replace placeholder with real key → Python reads file → POST /save to Vault
- **Verification**: Test the saved key directly from a Python script against `https://api.deepseek.com/chat/completions` — if it returns 401, the vault copy is truncated
- Full DeepSeek keys are 49 characters, format: `sk-49eba07c7cc541fe9c6514e3a12401b1`
- After fixing in Vault, also update `config.yaml` providers section with the full key via patch()

**Challenges**: 
- Direct API keys can expire/become invalid
- Anthropic compatibility endpoint authentication issues from some IPs
- Limited model variety (mainly deepseek-v4-pro, deepseek-v4-flash)

**Working Models** (confirmed functional):
- `deepseek-chat` - General purpose, best cost/performance  
- `deepseek-coder` - Code-optimized variant
- `deepseek-v4-pro` - Latest flagship model

**Recommended Usage**: Primary for routine tasks when API is stable

## Gradation: Hermes + Cloud Code (User-Approved Architecture)

The user explicitly designed this hierarchy. **This is the permanent working model.**

| Layer | Executor | Model | Frequency | What |
|---|---|---|---|---|
| 🟢 Routine | **Hermes** | DeepSeek Chat | ~70% of tasks | Data gathering, file ops, TZ drafts, status checks |
| 🔵 Coding | **Hermes** | DeepSeek Coder | ~20% of tasks | Write code by ready spec, CSS, scripts, refactoring |
| 🟡 Review | **Hermes** | DeepSeek Chat → Coder escalations | ~5% of tasks | Code review. If OK → approve. If stuck → escalate |
| 🟠 Architect | **Cloud Code** | Claude Opus 4.8 | ~3% of tasks | **Only called for:** tech stack decision, DB schema, project structure, complex algorithms, architecture review |
| 🔴 Flagship | **Cloud Code** | Claude Opus 4.7-fast | ~2% of tasks | Final verification before release, critical bugs, regression after fixes |

### The Cloud Code Rule: Consultant, Not Worker

Cloud Code (Claude Code) is installed but:
- ❌ **NOT used for routine coding** — that wastes premium tokens
- ❌ **NOT used for simple questions** — DeepSeek handles those
- ✅ **Called ONLY for:** architectural decisions, complex analysis, finał verification
- ✅ **Escalation path:** Hermes tries first → if stuck → Hermes formats full context → calls Cloud Code → Cloud Code returns guidance → Hermes implements

### How to delegate to Cloud Code

Use `delegate_task` with the `planning` or `premium` model profile:

```python
# Architecture decision → Cloud Code
delegate_task(
    goal="Recommend tech stack for CRM project",
    context="Brief + constraints attached",
    toolsets=['file', 'web']
)

# Final verification → Cloud Code
delegate_task(
    goal="Verify complete system before release",
    context="All code written, test results attached",
    toolsets=['file', 'terminal']
)
```

Cloud Code inherits the parent's model configuration. When the parent is running on DeepSeek Chat, `delegate_task` still spawns a fresh child that can use premium models if configured.

### Code Review Two-Tier Escalation

For code reviews during development, use a **two-tier escalation** to save premium models for what truly needs them:

1. **First pass** (🟡 DeepSeek Chat): Check for obvious issues — syntax errors, logic gaps, missing edge cases, security risks
   - If clean → ✅ Approved at chat level, no escalation needed
   - If issue found but fixable → fix with DeepSeek Coder (🔵), re-check
2. **Escalation** (🧠🟠 Cloud Code + Claude Opus 4.8): Only when the first pass identifies something architecturally complex — data model decisions, financial calculation logic, security architecture
3. **Last resort** (🧠🔴 Claude Opus 4.7-fast): Regression after fix, or critical path failure

When reporting progress, task assignments, or results, use a **two-part visual prefix** to communicate WHO works and WHICH MODEL runs:

### Part 1: Who works (emoji)

| Emoji | Agent | Role |
|---|---|---|
| 🤖 | **Hermes** | Main executor — does all routine, coding, testing |
| 🧠 | **Cloud Code** | Super-consultant — only strategic/tricky tasks |

### Part 2: Which model (colored circle)

| Symbol | Model | Cost Tier | When |
|---|---|---|---|
| 🟢 | DeepSeek Chat | Economy ($) | Data gathering, simple Q&A, prep work |
| 🔵 | DeepSeek Coder | Economy ($) | Programming, scripts, refactoring |
| 🟡 | DeepSeek Chat → Coder | Economy ($→$) | Code review escalation path |
| 🟠 | Claude Opus 4.8 | Premium ($$) | Architecture, planning, TZ |
| 🔴 | Claude Opus 4.7-fast | Flagship ($$$) | Complex bugs, final verification, critical |

### Usage in responses

Always lead task status updates with the combo:

```
🤖🟢 Hermes + DeepSeek Chat: Собрал бриф, структурировал требования
🧠🟠 Cloud Code + Claude Opus 4.8: Анализирую стек технологий
🤖🔵 Hermes + DeepSeek Coder: Пишу каркас страницы
🤖🟡 Hermes + проверка DeepSeek: Код прошёл, ошибок нет
🧠🔴 Cloud Code + Claude Opus 4.7-fast: Финальная верификация
```

**Purpose:** The user can see AT A GLANCE who is working and on which model, without reading paragraphs. They explicitly requested this feature after finding it useful.

**Rule:** Any status report, task handoff, or progress update MUST include the visual prefix. Skip it only for casual conversation.

---

## Runtime Agent Behaviour: Automatic Model Switching

This is the **most important pattern** for this skill. When multiple providers are configured, the agent must actively switch models during a session based on the task type — not just at setup time.

### Five-Level Task-Model Mapping

| Level | Task Type | Model | Provider |
|-------|-----------|-------|----------|
| 1 | Small talk, simple Q&A | `deepseek-chat` | DeepSeek |
| 2 | Data gathering, routine file ops | `deepseek-chat` or `qwen/qwen3.7-plus` | DeepSeek / OpenRouter |
| 3 | Planning, architecture, TZ | `anthropic/claude-opus-4.8` | OpenRouter |
| 4 | Coding, debugging, refactoring | `deepseek-coder` / `anthropic/claude-sonnet-4` | DeepSeek / OpenRouter |
| 5 | Final verification, release, critical | `anthropic/claude-opus-4.7-fast` or `deepseek-v4-pro` | OpenRouter / DeepSeek |

### Trigger Words (user commands for escalation)

When the user says any of these, immediately switch to the appropriate model AND pass full task context:

- **"подумай" / "включи мозги"** → Level 3 (Claude Opus 4.8, planning)
- **"слабо" / "не справляешься" / "подключи умную модель"** → Level 5 (Claude Opus 4.7-fast, PREMIUM — MUST pass full accumulated context)
- **"проверь" / "протестируй" / "финал"** → Level 5 (flagship model)
- **"давай на дешевых" / "не парься"** → Level 1 (DeepSeek Chat, economy)
- **"напиши код" / "запрограммируй"** → Level 4 (DeepSeek Coder)
- **"архитектура" / "спроектируй"** → Level 3 (Claude Opus 4.8)

### Automatic Task Detection (no command needed)

The agent should **self-classify** the task on every new turn:

1. **Large context / many files attached** → Level 3-5 (planning/premium) — the user expects deep analysis
2. **"проверь код" / "напиши тесты"** → Level 4 (DeepSeek Coder)
3. **Short greeting, status check, "как дела"** → Level 1 (DeepSeek Chat) — stay cheap
4. **Architecture question, design discussion** → Level 3 (Claude Opus 4.8)
5. **"выкатывай" / "релиз" / "проверить всё"** → Level 5 (flagship)

### Critical Rule: Context Handoff on Escalation

When moving FROM a cheap model TO a premium model on user command:
- Do NOT just switch and continue
- Package the full accumulated context: what was gathered, what files were touched, what decisions were made so far, what blockers were encountered
- The premium model gets a complete handoff, not an empty state

### Configuring Profiles in config.yaml

```yaml
model_profiles:
  economy:
    provider: deepseek
    model: deepseek-chat
    description: "Дешевые задачи (сбор данных, простые вопросы)"
  planning:
    provider: openrouter
    model: anthropic/claude-opus-4.8
    description: "Составление планов и ТЗ"
  architecture:
    provider: openrouter
    model: anthropic/claude-sonnet-4
    description: "Сложные архитектурные решения"
  coding:
    provider: deepseek
    model: deepseek-coder
    description: "Программирование и отладка"
  premium:
    provider: openrouter
    model: anthropic/claude-opus-4.7-fast
    description: "Критические задачи максимального качества"
```

The model_profiles section in config.yaml is read by Hermes at runtime. The agent must **memorise** the mapping above as a permanent behaviour rule, not rely on config.yaml alone — config.yaml defines the *available* profiles, the agent's system prompt / memory carries the *switching logic*.

## Implementation Strategies

### Strategy A: Dual Provider Configuration (Recommended)
Configure primary + secondary providers with automatic fallback:

```yaml
# config.yaml - Dual provider setup
models:
  default: deepseek-chat
  provider: deepseek

providers:
  deepseek:
    api_key: sk-***01b1
    api_url: https://api.deepseek.com
    fallback: openrouter
    models:
      deepseek-chat:
        input_cost: 0.5e-6     # ¥0.5 per 1M tokens  
        output_cost: 2e-6      # ¥2 per 1M tokens
      deepseek-coder: 
        input_cost: 0.5e-6
        output_cost: 2e-6
      deepseek-v4-pro:
        input_cost: 0.5e-6  
        output_cost: 2e-6
        
  openrouter:
    api_key: sk-or-***
    api_url: https://openrouter.ai/api/v1
    headers:
      HTTP-Referer: http://localhost
    models:
      qwen/qwen-3.7-plus:
        input_cost: 0.32e-3
      anthropic/claude-opus-4.8:
        input_cost: 5e-3
      anthropic/claude-3-opus:
        input_cost: 15e-3
        
# Model profiles for different task types        
model_profiles:
  economy: 
    model: deepseek-chat
    provider: deepseek
  coding:
    model: deepseek-coder  
    provider: deepseek
  planning:
    model: anthropic/claude-opus-4.8
    provider: openrouter
  premium:
    model: anthropic/claude-3-opus
    provider: openrouter
```

**Key Features:**
- Primary: DeepSeek (cheap, fast, Chinese-friendly)
- Secondary: OpenRouter (fallback when DeepSeek fails)
- Hot-swapping: No restart required for switching
- Cost tracking: Built-in per-model cost monitoring

### Strategy C: Dynamic Model Swapping
- User types "/planning" → switch to claude-opus-4.8
- User types "/premium" → switch to claude-3-opus
- Auto-escalate on error patterns: "insufficient context", "need more powerful model"

### Strategy D: Subagent Delegation with Model Targeting
Use delegate_task with different toolsets and model hints:
```python
delegate_task(
  goal="Design database schema for CRM",
  context="Use premium model for architectural decisions",
  toolsets=['file', 'terminal'],
  # Hermes will use configured premium model for this subagent
)
```

## Cost Optimization Patterns

### 1. Task Preprocessing 
Route simple tasks to cheap models:
- Data extraction/formatting → Free tier
- Status checks/monitoring → Cheap tier  
- API documentation lookup → Cheap tier

### 2. Progressive Enhancement
Start cheap, escalate when needed:
- Attempt with qwen/qwen-3.7-plus ($0.00032)
- If capability error → auto-retry with claude-opus-4.8 ($0.005) 
- If still insufficient → prompt user for flagship model approval

### 3. Batch Processing
Group similar tasks for model-appropriate batching:
- Collect multiple simple tasks → single cheap model session
- Accumulate complex decisions → single premium model session

### 4. Hybrid Workflows
Combine strengths of different models:
- Cheap model: data gathering, requirement collection
- Premium model: analysis, decision making, final output

## Testing & Validation

Test each provider/model combination:

```python
# Test script pattern (save as references/test_model.py)
import urllib.request, json

def test_model(api_key, base_url, model_name):
    data = json.dumps({
        "model": model_name,
        "messages": [{"role": "user", "content": "Test message"}],
        "max_tokens": 10
    }).encode()
    
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "http://localhost"  # Required for OpenRouter
        }
    )
    
    try:
        resp = urllib.request.urlopen(req, timeout=20)
        result = json.loads(resp.read())
        cost = result.get('usage', {}).get('total_cost', 'N/A')
        return f"✅ {model_name} → OK (cost: {cost})"
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:200] 
        return f"❌ {model_name} → HTTP {e.code}: {body}"

# Test key models
models = [
    "nvidia/nemotron-4-340b-instruct",  # Free
    "qwen/qwen-3.7-plus",               # Cheap  
    "claude-opus-4.8",                  # Planning
    "claude-3-opus"                     # Premium
]

for model in models:
    print(test_model(api_key, base_url, model))
```

## Pitfalls & Troubleshooting

### Provider Authentication
- **OpenRouter**: Requires HTTP-Referer header
- **DeepSeek**: Direct API keys may require IP whitelisting
- **TokenDance**: Group-based access, not all models in all groups

### Model Availability
- **OpenRouter**: Some premium models have access restrictions
- **Provider rotation**: Models can be deprecated or moved between tiers
- **Rate limiting**: Free tiers often have stricter limits

### Cost Monitoring
- Track actual vs estimated costs - pricing can change
- Monitor for "free" models that start charging
- Set up alerts when daily costs exceed thresholds

### Cloud Code + OpenRouter (CLAUDE CODE LIMITATION)

- **Claude Code CLI** НЕ работает с OpenRouter — использует специфичный Anthropic Messages API с бета-функциями, которые OpenRouter не проксирует для Claude-моделей
- Ошибка: `"There's an issue with the selected model. It may not exist or you may not have access to it"`
- Claude Code работает ТОЛЬКО с официальным Anthropic API (api.anthropic.com) или DeepSeek Anthropic-совместимым эндпоинтом (api.deepseek.com/anthropic)

**Что работает:**
- **Hermes → OpenRouter напрямую** — через Python/curl к openrouter.ai/api/v1 — РАБОТАЕТ
- **Hermes → DeepSeek напрямую** — через api.deepseek.com/chat/completions — РАБОТАЕТ
- **Claude Code → DeepSeek Anthropic** — через переменные ANTHROPIC_BASE_URL + ANTHROPIC_API_KEY — РАБОТАЕТ

**Правильная архитектура:**
- Hermes (я) вызываю премиум-модели OpenRouter напрямую из Python-скриптов
- Cloud Code (Claude Code) работает на DeepSeek через Anthropic-совместимый эндпоинт
- Для сложных UI/дизайн-задач — Hermes вызывает Claude Opus через OpenRouter API

### Fallback Chain: OpenRouter → DeepSeek

Настроена в config.yaml:
```yaml
fallback_providers:
- models:
  - deepseek-chat
  - deepseek-v4-pro
  - deepseek-coder
  provider: deepseek
- models:
  - qwen/qwen3.7-plus
  - anthropic/claude-sonnet-4
  provider: openrouter
```

Порядок: сначала OpenRouter (если доступен), если упал — DeepSeek автоматически.

### Two-Phase Code Review Escalation

For code reviews during development, use a **two-tier escalation** to save premium models for what truly needs them:

1. **First pass** (🟡 DeepSeek Chat): Check for obvious issues — syntax errors, logic gaps, missing edge cases, security risks
   - If clean → ✅ Approved at chat level, no escalation needed
   - If issue found but fixable → fix with DeepSeek Coder (🔵), re-check
2. **Escalation** (🧠🟠 Cloud Code + Claude Opus 4.8): Only when the first pass identifies something architecturally complex — data model decisions, financial calculation logic, security architecture
3. **Last resort** (🧠🔴 Claude Opus 4.7-fast): Regression after fix, or critical path failure

The rule: **use cheap models to filter, use premium models only for what survived the filter.**

### Two-Phase Project Preparation Pattern

When starting a new project from scratch (especially building something that failed before due to lack of planning), **never jump to code**. Follow this strict two-phase sequence:

**Phase 0-1: Foundation (no code)**
- Brief: project type, audience, MVP scope, constraints
- Tech stack recommendation (use 🧠🟠 Cloud Code here)
- Documentation: ERD, business processes, roles, user stories

**Phase 2: Technical architecture (still no code)**
- Project structure (Cloud Code advisory)
- Task plan: each task = 20-30 min, with agent/model assigned per task
- Environment + CI/CD setup

**Transition to development ONLY after user approves Phase 0-2.**

This was derived from a failed CRM build attempt that was "very messy" due to skipped planning. The user explicitly requested: "сначала бриф, потом стек, потом план, потом код."

## Workflow Examples

### Example 1: CRM Feature Design
1. **Data gathering** (qwen/qwen-3.7-plus): Collect user requirements, existing system analysis
2. **Architecture planning** (claude-opus-4.8): Database schema, API design, integration patterns  
3. **Code review** (claude-3-opus): Final architecture validation, security review

### Example 2: Daily Report Generation
1. **Data extraction** (free tier): Parse logs, extract metrics  
2. **Summarization** (cheap tier): Group by categories, calculate totals
3. **Executive summary** (planning tier): Strategic insights, recommendations

### Example 3: Research Synthesis  
1. **Information collection** (cheap tier): Search, extract key facts
2. **Analysis** (premium tier): Connect patterns, synthesize insights
3. **Presentation** (premium tier): Structure findings, create deliverable

## Related Tools

- **llm-provider-dashboard**: For API key management and testing
- **claude-code**: Limited to official Anthropic API only  
- **hermes-agent**: Core configuration and model switching
- **delegate_task**: Subagent patterns with model targeting

## Implementation References

- **references/dual-provider-setup.md**: Complete working dual-provider configuration (DeepSeek + OpenRouter)
- **references/openrouter-model-testing.md**: Model testing results and cost analysis
- **references/deepseek-key-recovery.md**: Recovery protocol for truncated DeepSeek keys in Vault
- **scripts/test_models.py**: Provider connectivity validation