# OpenRouter Model Testing Results

Session: June 13, 2026
Total models available: 337

## Verified Working Models

### Free Tier (Cost: $0.000000)
- **nvidia/nemotron-4-340b-instruct**: High quality, completely free
- **microsoft/phi-4**: Good for coding tasks
- **qwen/qwen-3.7-plus**: $0.00032/1M tokens (extremely cheap)

### Planning Tier ($0.001-0.01)
- **claude-opus-4.8**: $0.005/1M tokens - excellent balance of capability/cost
- **gpt-4o**: $0.0025/1M tokens - OpenAI's flagship at reasonable price
- **anthropic/claude-haiku**: $0.00025/1M tokens - fast, good for simple tasks

### Premium Tier ($0.01+) 
- **claude-3-opus**: $0.01500/1M tokens - top reasoning, architecture decisions
- **claude-opus-4.7-fast**: $0.00003/1M tokens - fast premium model

## Model Categories by Use Case

### Routine Tasks (Free/Cheap recommended)
- Data extraction and formatting
- Status checks and monitoring  
- Simple API queries
- Log parsing and basic aggregation

**Recommended**: nvidia/nemotron-4-340b-instruct (free) or qwen/qwen-3.7-plus ($0.00032)

### Planning & Requirements (Mid-tier)
- Technical research and analysis
- Requirement gathering and documentation
- System design planning
- Code structure planning

**Recommended**: claude-opus-4.8 ($0.005) or gpt-4o ($0.0025)

### Architecture & Complex Decisions (Premium)
- Database schema design
- Security architecture
- Complex system integration
- Code review and analysis

**Recommended**: claude-3-opus ($0.015) or claude-opus-4.7-fast ($0.00003)

## Configuration Example

```yaml
# Hermes config.yaml for OpenRouter
providers:
  openrouter:
    api_key: sk-or-v1-<your-key>
    api_url: https://openrouter.ai/api/v1
    headers:
      HTTP-Referer: http://localhost

models:
  default: claude-sonnet-4
  fallback:
    - qwen/qwen-3.7-plus      # Cheap fallback
    - claude-opus-4.8         # Mid-tier fallback  
    - claude-3-opus           # Premium fallback
```

## Cost Analysis for Common Tasks

Based on typical token consumption:

| Task Type | Tokens | Cost @ nvidia/nemotron | Cost @ qwen-3.7-plus | Cost @ claude-opus-4.8 | Cost @ claude-3-opus |
|-----------|--------|----------------------|---------------------|----------------------|---------------------|
| Simple query (1K tokens) | 1,000 | $0.000000 | $0.0000003 | $0.000005 | $0.000015 |
| Technical doc (10K tokens) | 10,000 | $0.000000 | $0.000003 | $0.00005 | $0.00015 |
| Architecture design (50K tokens) | 50,000 | $0.000000 | $0.000016 | $0.00025 | $0.00075 |

## Provider Limitations Discovered

### Cloud Code Incompatibility
- Claude Code CLI only works with official api.anthropic.com
- Cannot use OpenRouter models with Claude Code
- Error: "There's an issue with the selected model (qwen/qwen-3.7-plus). It may not exist or you may not have access to it."

### DeepSeek Direct API Issues  
- Key sk-49e…01b1 returns "Authentication Fails, invalid" 
- May be IP-based restrictions or key expiration
- Anthropic compatibility endpoint unreliable from this server

## Escalation Patterns

### Manual Escalation Commands
User can type these to switch models mid-conversation:
- `/cheap` → qwen/qwen-3.7-plus 
- `/planning` → claude-opus-4.8
- `/premium` → claude-3-opus
- `/free` → nvidia/nemotron-4-340b-instruct

### Automatic Escalation Triggers
Watch for these error patterns:
- "I need more context to provide a complete answer"
- "This requires more sophisticated reasoning"
- 401/403 errors from current model
- User says "переключись на more powerful model"

## Testing Script Results

All tests performed on June 13, 2026:

```python
# Working models (200 OK responses):
✅ nvidia/nemotron-4-340b-instruct → OK  
✅ qwen/qwen-3.7-plus → OK (cost: 0.00000032)
✅ claude-opus-4.8 → OK (cost: 0.000005)  
✅ claude-3-opus → OK (cost: 0.000015)

# Failed/unavailable:
❌ claude-fable-5 → HTTP 404: Model not found
❌ gpt-5-preview → HTTP 403: Access denied
```

## Integration with Hermes Workflows

### Subagent Delegation Pattern
```python
# Cheap data gathering
result1 = delegate_task(
    goal="Extract requirements from user input",
    context="Use cost-optimized model",
    model_hint="qwen/qwen-3.7-plus"
) 

# Premium architectural decision
result2 = delegate_task(
    goal="Design database schema based on requirements", 
    context="Use premium model for complex architecture",
    model_hint="claude-3-opus"
)
```

### Progressive Enhancement Workflow
1. Start with nvidia/nemotron (free) for initial analysis
2. If insufficient → auto-retry with qwen/qwen-3.7-plus ($0.00032)  
3. If still stuck → escalate to claude-opus-4.8 ($0.005)
4. If critical → user approval for claude-3-opus ($0.015)

Total cost for typical workflow: $0.000005 - $0.020 depending on complexity