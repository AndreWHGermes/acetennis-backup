---
name: image-processing-setup-and-fallback
description: Configure vision/image-processing capabilities for the agent, diagnose vision failures, and use fallback techniques (ASCII art, metadata analysis) when no vision model is available.
---

# Image Processing Setup & Fallback

## When to use
- User sends a screenshot or image and you need to understand its contents
- The `vision_analyze` or `browser_vision` tool fails
- Diagnosing why the agent can't see images (401, model not supported, etc.)
- Setting up or reconfiguring the auxiliary vision provider in `config.yaml`
- Needing to extract information from images without a vision-capable model

## How vision works in the agent

Most agent setups use an **auxiliary vision model** (configured under `auxiliary.vision` in `config.yaml`) when the primary model doesn't natively support vision:

```yaml
auxiliary:
  vision:
    provider: <provider_name>       # e.g. deepseek, openai, anthropic
    model: <vision-capable-model>   # e.g. gpt-4o, claude-3.5-sonnet
    base_url: <api_endpoint>
```

If the primary model has native vision (e.g., GPT-4o, Claude Opus, Gemini 2.5), images are handled directly without the auxiliary model.

The `image_input_mode: auto` config setting controls how images are processed.

## Diagnosing vision failures

### Step 1: Check config
```bash
grep -A3 'vision:' /opt/data/config.yaml
```
Look for the `auxiliary.vision` section — what provider and model are configured?

### Step 2: Check environment
```bash
env | grep -iE 'vision|api_key|openai|anthropic|gemini'
```

### Step 3: Test the provider API directly
```python
import json, urllib.request
# Quick text-only test to verify the API key works
data = {"model": "configured-model", "messages": [{"role": "user", "content": "ping"}], "max_tokens": 5}
req = urllib.request.Request(api_url, data=json.dumps(data).encode(),
    headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
resp = urllib.request.urlopen(req, timeout=15)
```

### Common error patterns

| Error | Likely cause |
|-------|-------------|
| `401 Authentication Fails` | API key invalid/expired |
| `401 ... key is invalid` | Model doesn't support vision (e.g., DeepSeek) — not always a key issue |
| `404 Not Found` | Wrong API endpoint or model name |
| Vision returns nonsense/garbage | Model is text-only, can't process image data |

**DeepSeek-specific caveat:** DeepSeek models (`deepseek-chat`, `deepseek-v4-flash`, `deepseek-v4-pro`, `deepseek-reasoner`) are **text-only**. They do NOT support image inputs. Even if the API key is valid, sending an image will fail. The error often looks like an auth error but is actually the API rejecting image content.

## Fallback approaches (when no vision model is available)

### 1. ASCII Art Conversion
Use Pillow to convert images to ASCII art for basic layout/shape understanding:

```bash
pip install Pillow
```

```python
from PIL import Image

img = Image.open('/path/to/image.jpg')
gray = img.convert('L')
w, h = gray.size
new_w = 80  # width in characters
new_h = int(h / w * new_w * 0.45)  # 0.45 accounts for ~2:1 terminal char aspect
small = gray.resize((new_w, new_h))

chars = '@%#*+=-:. '  # dark → light mapping
pixels = list(small.getdata())
for i, p in enumerate(pixels):
    print(chars[p * len(chars) // 256], end='')
    if (i + 1) % new_w == 0:
        print()
```

### 2. Section brightness analysis
Divide the image into vertical sections and analyze brightness distribution to detect layout patterns (header, content list, navigation bar):

```python
sections = {
    'top (0-20%)': img.crop((0, 0, w, int(h*0.2))),
    'mid (40-60%)': img.crop((0, int(h*0.4), w, int(h*0.6))),
    'bottom (80-100%)': img.crop((0, int(h*0.8), w, h)),
}
for name, section in sections.items():
    gray = section.convert('L')
    pixels = list(gray.getdata())
    avg = sum(pixels) / len(pixels)
    white = sum(1 for p in pixels if p > 200) / len(pixels) * 100
    black = sum(1 for p in pixels if p < 50) / len(pixels) * 100
    print(f"{name}: avg={avg:.0f}, white={white:.1f}%, black={black:.1f}%")
```

### 3. OCR (when tesseract is installed)
```bash
# Install system binary (needs root):
apt-get install -y tesseract-ocr tesseract-ocr-rus

# Python wrapper:
pip install pytesseract
python3 -c "
import pytesseract
from PIL import Image
text = pytesseract.image_to_string(Image.open('image.jpg'), lang='rus+eng')
print(text)
"
```

Note: Without root access, tesseract is unavailable via apt. Consider the alternatives below.

### 4. Online OCR API (free, no install, no root) — RECOMMENDED FALLBACK

When vision is unavailable AND tesseract can't be installed, use OCR.space free API. It requires no registration (free tier uses `apikey: helloworld`) and works from any Python environment.

**Engine choice:** Engine 2 (OCREngine=2) gives better results for Russian text in complex layouts (tables, spreadsheets). Engine 1 is the default but handles Russian less reliably.

**Image enhancement:** Pre-process with Pillow (contrast + sharpness boost) before sending:

```python
from PIL import Image, ImageEnhance
import base64, json, urllib.request, urllib.parse
import io

# Open image
img = Image.open("image.jpg")

# Enhance for OCR
gray = img.convert("L")
enhancer = ImageEnhance.Contrast(gray)
enhanced = enhancer.enhance(2.0)
enhancer2 = ImageEnhance.Sharpness(enhanced)
enhanced = enhancer2.enhance(2.0)

# Encode to base64
buf = io.BytesIO()
enhanced.save(buf, format="JPEG", quality=95)
img_b64 = base64.b64encode(buf.getvalue()).decode()

# Send to OCR.space (Engine 2 for better Russian/table OCR)
url = "https://api.ocr.space/parse/image"
payload = {
    "base64Image": f"data:image/jpeg;base64,{img_b64}",
    "language": "rus",
    "OCREngine": "2",           # ← Engine 2 for tables/mixed content
    "detectOrientation": "true",
    "scale": "true"
}
data = urllib.parse.urlencode(payload).encode()
req = urllib.request.Request(url, data=data)
req.add_header("apikey", "helloworld")  # free tier key

resp = urllib.request.urlopen(req, timeout=30)
result = json.loads(resp.read())
text = result.get("ParsedResults", [{}])[0].get("ParsedText", "")

# Print each line
for line in text.split('\n'):
    if line.strip():
        print(line)
```

**Limitations:**
- ~2 second processing time per image
- For spreadsheets, OCR reads column-by-column, so quantities and prices may appear on separate lines from their item names. Post-processing (manual matching) is usually required.
- Free tier rate-limited (no official cap, but don't spam)
- English OCR is higher quality than Russian; expect ~70-80% accuracy for complex Russian tables

**Best for:** Complex table/spreadsheet images where you need structured data extracted. The output is raw text lines — you'll need to organize into rows/columns manually based on context and position.

## Setting up a vision provider

### OpenRouter (recommended — one key for many models)
1. Get API key from https://openrouter.ai/keys
2. Add to config.yaml:
   ```yaml
   providers:
     openrouter:
       api_key: sk-or-...
       base_url: https://openrouter.ai/api/v1
   auxiliary:
     vision:
       provider: openrouter
       model: openai/gpt-4o  # or anthropic/claude-3.5-sonnet, google/gemini-2.0-flash-001
   ```

### Google Gemini (free tier — recommended for budget setups)

Google Gemini offers **free** API access with `gemini-2.5-flash` (supports vision, 1M context). No credit card required for the free tier.

**Setup steps:**

1. Get a free API key from https://aistudio.google.com/apikey
2. Add the key to `.env`:
   ```bash
   echo 'GOOGLE_API_KEY=your_key_here' >> /opt/data/.env
   echo 'GEMINI_API_KEY=your_key_here' >> /opt/data/.env
   ```
3. Configure `auxiliary.vision` to use Google via its OpenAI-compatible endpoint (recommended — avoids `image_url` format conflicts):
   ```bash
   hermes config set auxiliary.vision.provider openai
   hermes config set auxiliary.vision.model gemini-2.5-flash
   hermes config set auxiliary.vision.base_url https://generativelanguage.googleapis.com/v1beta/openai/
   ```
   Or with the native Google provider (simpler but may have format issues):
   ```bash
   hermes config set auxiliary.vision.provider google
   hermes config set auxiliary.vision.model gemini-2.5-flash
   ```
4. **Important:** Remove any empty `api_key` or `base_url` from the `auxiliary.vision` section — a blank value overrides the env var and breaks auth:
   ```yaml
   # BAD — empty api_key overrides GOOGLE_API_KEY env var:
   auxiliary:
     vision:
       provider: openai
       model: gemini-2.5-flash
       api_key: ''     # ← REMOVE THIS LINE

   # GOOD — no api_key line, inherits from env var:
   auxiliary:
     vision:
       provider: openai
       model: gemini-2.5-flash
       base_url: https://generativelanguage.googleapis.com/v1beta/openai/
   ```
5. **Also set the env vars** (some tools read from env, not config):
   ```bash
   echo 'AUXILIARY_VISION_PROVIDER=openai' >> /opt/data/.env
   echo 'AUXILIARY_VISION_MODEL=gemini-2.5-flash' >> /opt/data/.env
   ```
6. Restart gateway: `hermes gateway restart`
7. **CRITICAL:** Tell the user to send `/reset` in the chat, or wait for the session to expire. *Gateway restart alone does NOT reload config for running agent sessions.*
8. **Optional but recommended:** Save the key to a secure vault (if one exists) for long-term storage and reuse by team members. Example:
   ```bash
   ssh -i <key_path> root@<host> "python3 /opt/data/vault/vault.py save google-gemini <key> --description 'Google Gemini API ключ для vision' --type api_key --provider google"
   ```

**Why OpenAI-compatible endpoint over native Google provider?**

Hermes' vision tool sends images in OpenAI format (`image_url` with base64 data). The native Google provider (`provider: google`) sends this format to Google's native API, which rejects it with:
```
unknown variant `image_url`, expected `text`
```

Using `provider: openai` with `base_url: https://generativelanguage.googleapis.com/v1beta/openai/` makes Hermes send the same OpenAI-format request to Gemini's OpenAI-compatible endpoint, which accepts it correctly. Verify the endpoint works:
```bash
curl -X POST "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions" \
  -H "Authorization: Bearer $GOOGLE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"gemini-2.5-flash","messages":[{"role":"user","content":[{"type":"text","text":"Describe this image"},{"type":"image_url","image_url":{"url":"data:image/png;base64,..."}}]}]}'
```

### Google Gemini API key format

Google AI Studio API keys start with `AIza...` or (newer format) `AQ.` followed by a long alphanumeric string (e.g. `AQ.Ab8RN6I_DrpPvBUMj6P0GeZ7p7pMpFZI9RDKluhEQ1UCubpWnA`).

Both formats work as `GOOGLE_API_KEY=<key>` in `.env`.

**Note:** The `AQ.` prefix is an OAuth-style token, not a traditional API key. Treat it the same — put it in `GOOGLE_API_KEY` or `GEMINI_API_KEY`.

**Free tier limits:** 60 requests per minute, 1,500 requests per day (varies by region). Sufficient for vision analysis in a single-user setup.

**IMPORTANT: Per-model independent quotas.** Each Gemini model has its own daily/minute quota. If one model returns `429 Quota exceeded for metric: ... limit: 0`, try a different model — it may have fresh quota.

**Models available for free (as of June 2026):**
- `gemini-2.5-flash` — ✅ best free vision model, works reliably, separate quota from 2.0 series
- `gemini-2.5-flash-lite` — ⚠️ text works (200) but images return 503 (high demand), unreliable for vision
- `gemini-2.0-flash` — fastest, good for vision, but quota often exhausts first
- `gemini-2.0-flash-lite` — faster/lower quality, same quota pool as 2.0-flash

**NOT available (404):** `gemini-1.5-flash`, `gemini-1.5-flash-8b` — removed from API, no longer accessible.

## Pitfalls
- **DeepSeek models do NOT support vision** — even with a valid key
- The `401` error from DeepSeek when sending images is misleading; it's rejecting image content, not the key itself
- `pytesseract` needs the system `tesseract` binary — pip alone is not enough
- OCR without language packs (`-rus`, `-eng`) gives poor results for mixed-language screenshots
- Without root/sudo, you can't `apt-get install`; use static binaries or pure-Python solutions
- Large images (>20MB) should be resized before sending to vision APIs
- The `browser_vision` tool captures a screenshot even when vision analysis fails — the screenshot can be shared with the user via `MEDIA:<path>`

### Stale config cache — the most common vision failure

If you changed `auxiliary.vision` config but `vision_analyze` still sends the OLD model name, **the running agent session has cached stale config**. This produces errors like:

```
models/deepseek-v4-pro is not found for API version v1beta
```

(Where `deepseek-v4-pro` was the old model and `v1beta` is the new provider's API — a provider/model mismatch caused by cache split.)

**Fix:** The user needs to send `/reset` in the chat. Gateway restart alone is NOT enough — the agent process serving that specific conversation started with old config.

**Verification:** After `/reset`, test with a simple image.

### Ollama (local, fully offline, no quotas)

If you have a server with spare RAM/VRAM, running vision locally via Ollama gives unlimited, zero-cost inference with no API quotas.

**Option A — Direct install:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Option B — Docker (when Hermes runs in a container or you prefer containerized setup):**
```bash
docker pull ollama/ollama:latest
docker run -d --restart unless-stopped -p 11434:11434 --name ollama ollama/ollama
```

**Pull a vision-capable model:**
```bash
# Inside the Ollama container:
docker exec ollama ollama pull llama3.2-vision:11b    # ~7GB, good quality
docker exec ollama ollama pull llava:7b                # ~4.5GB, lighter, decent quality
docker exec ollama ollama pull minicpm-v              # ~3GB, fastest
```

**Configure Hermes to use it:**
```bash
hermes config set auxiliary.vision.provider openai
hermes config set auxiliary.vision.model llava:7b
hermes config set auxiliary.vision.base_url http://localhost:11434/v1
hermes config set auxiliary.vision.api_key ollama
```

Or edit `config.yaml` directly:
```yaml
auxiliary:
  vision:
    provider: openai
    model: llava:7b
    base_url: http://localhost:11434/v1
    api_key: ollama  # Ollama ignores the key, but field must be non-empty for some code paths
```

**When Hermes is in Docker and Ollama is on the host:**
If Hermes runs inside a Docker container and Ollama on the host, use the host's internal IP as base_url:
```yaml
base_url: http://172.17.0.1:11434/v1   # default Docker bridge gateway
```
Or use the hostname `host.docker.internal` if Docker Desktop is in use.

**Important:** Ollama's OpenAI-compatible endpoint (`/v1`) exposes the model via standard chat completions. The `model` name must match exactly what `ollama list` shows.

**Verify it works:**
```bash
# Via Ollama API (native format):
curl http://localhost:11434/api/generate -d '{"model":"llava:7b","prompt":"describe this image","images":["<base64>"],"stream":false}'

# Via OpenAI-compatible endpoint:
curl http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"llava:7b","messages":[{"role":"user","content":[{"type":"image_url","image_url":{"url":"data:image/png;base64,..."}}]}]}'
```

**Pros:** No quotas, no API keys, runs on your hardware, works offline.
**Cons:** Uses 4–8GB disk per model, slower than cloud APIs on CPU-only servers, inference time scales with hardware.

> 📎 See `references/docker-host-ollama-via-ssh.md` for step-by-step SSH-based setup when Hermes runs inside a Docker container and Ollama must be deployed on the host.

### HuggingFace Inference API (alternative to Ollama)

HuggingFace provides free inference for vision and image-generation models through their Inference API (requires `HF_TOKEN` env var). Registration is manual-only (CloudFront WAF blocks datacenter IPs; reCAPTCHA can't be automated).

> 📎 See `references/huggingface-setup.md` for full setup: token acquisition (blockers & workaround), provider config, model IDs, and testing commands.

### Google Gemini quota exhaustion (HTTP 429)

Google Gemini free tier has daily rate limits (~60 req/min, ~1500 req/day). When exceeded, the API returns:

```
HTTP 429: Quota exceeded for metric: ...generate_content_free_tier_requests, limit: 0
```

**Symptoms:**
- Key works (no 401) but every request returns 429
- "limit: 0" means the daily quota is fully consumed

**Solutions:**
1. **Wait until the next day** — free tier quota resets at midnight Pacific (~07:00 UTC)
2. **Try a different model** — `gemini-2.0-flash-lite` has separate quota from `gemini-2.0-flash`
3. **Create a new Google account** — each account has its own free tier quota. Getting multiple keys from the same account does NOT increase quota.
4. **Enable billing** in Google Cloud Console — unlocks paid tier (needs a credit card)
5. **Use an alternative provider** — Ollama (local, free) or OpenRouter with a free model (Qwen2.5-VL, LLaVA)

### The `AUXILIARY_VISION_MODEL` env var

The `vision_analyze` tool (in `tools/vision_tools.py`, line 1110) reads model from `AUXILIARY_VISION_MODEL` env var, NOT from config.yaml:

```python
model = os.getenv("AUXILIARY_VISION_MODEL", "").strip() or None
```

If this env var is NOT set, the tool falls through to `async_call_llm` which reads `auxiliary.vision.model` from config. But the code path differs.

**Always set both** for reliable operation:
```bash
echo 'AUXILIARY_VISION_MODEL=gemini-2.0-flash' >> .env
echo 'AUXILIARY_VISION_PROVIDER=google' >> .env
```

### Config change requires session reset

Changes to `config.yaml` or `.env` take effect on:
1. **New agent sessions** (after `/reset` in chat)
2. **Gateway restart** only affects new sessions, not ongoing conversations
