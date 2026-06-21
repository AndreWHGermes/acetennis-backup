# RLM (Recursive Language Model) — Setup & Usage

## What it does
RLM v0.1.2 — recursive analysis engine. Unlike a normal LLM call, RLM:
1. Reads the task
2. Spawns sub-calls to clarify/verify
3. Self-reviews its own answers
4. Returns a verified, multi-iteration result

Best for: architecture analysis, trade-off evaluation, complex multi-step reasoning.

## Installation
```bash
python3 -m venv /opt/data/venv_rlm
/opt/data/venv_rlm/bin/pip install rlm
```

## Critical bug fix (openai 2.43+ compatibility)

RLM v0.1.2 is incompatible with openai ≥ 2.0. The `OpenAIClient.__init__` passes `model` from kwargs to `openai.OpenAI()` constructor, which rejects it. 

**File to patch:** `/opt/data/venv_rlm/lib/python3.13/site-packages/rlm/clients/openai.py`

**Fix 1 — Map `model` → `model_name`:**
In `__init__`, after the docstring and before `super().__init__`:
```python
# Support 'model' as alias for 'model_name' (OpenAI compatibility)
if model_name is None and 'model' in kwargs:
    model_name = kwargs.pop('model')
```

**Fix 2 — Exclude `model` from client_kwargs:**
Line ~80, change:
```python
**{k: v for k, v in self.kwargs.items() if k != "model_name"},
```
to:
```python
**{k: v for k, v in self.kwargs.items() if k not in ("model_name", "model")},
```

## Usage with DeepSeek

```python
from rlm import RLM
import os

r = RLM(
    backend="openai",
    backend_kwargs={
        "model": "deepseek-chat",       # or deepseek-v4-pro for complex tasks
        "base_url": "https://api.deepseek.com/v1",
        "api_key": os.environ["DS_KEY"]
    },
    max_depth=1,        # recursion depth for self-review
    max_iterations=8,   # max self-review cycles
    verbose=True        # show iteration details
)

result = r.completion("Your analysis task here...")
print(result)
r.close()
```

## Key parameters

| Param | Default | Effect |
|-------|---------|--------|
| `max_depth` | 1 | Recursion depth. 1 = one level of self-review. 2+ = deeper verification. |
| `max_iterations` | 30 | Max cycles before forced stop. Set lower for simpler tasks. |
| `verbose` | False | Show each iteration with timing and token counts. |

## Token cost

RLM uses MORE tokens than a direct LLM call (each iteration = new call). For a simple analysis, expect 2-3x the tokens of a single completion. Use `deepseek-chat` (cheap) for routine analysis and `deepseek-v4-pro` only for complex multi-step problems.

## Example output

Task: "Монолит PHP vs микросервисы FastAPI для CRM"

```
Iteration 1 (2.04s): Read context, understood task
Iteration 2 (2.28s): Produced final answer with reasoning

Total: 5.03s, 2,788 input tokens, 185 output tokens
Result: "Для 1-3 пользователей лучше монолит на PHP..."
```

## Integration into Hermes pipeline

To use RLM from Hermes without spawning Python each time:
```bash
DS_KEY=$(cat /tmp/ds_key_ph.txt) /opt/data/venv_rlm/bin/python3 -c "
from rlm import RLM
import os, sys
r = RLM(backend='openai', backend_kwargs={'model':'deepseek-chat','base_url':'https://api.deepseek.com/v1','api_key':os.environ['DS_KEY']}, max_depth=1, max_iterations=5)
result = r.completion(sys.argv[1])
print(result)
r.close()
" "Your task here"
```
