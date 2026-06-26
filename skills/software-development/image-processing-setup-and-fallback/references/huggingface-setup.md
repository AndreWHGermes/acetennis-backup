# HuggingFace Provider Setup for Vision & Image Gen

HuggingFace provides LLM inference, vision models, and image generation through their Inference API. The `HF_TOKEN` env var is already the standard provider auth for HuggingFace in Hermes.

## Quick Reference

| Item | Value |
|------|-------|
| Env var | `HF_TOKEN=hf_...` |
| API endpoint | `https://api-inference.huggingface.co` |
| OpenAI-compatible endpoint | `https://api-inference.huggingface.co/v1` |
| Free tier | Yes, shared inference (cold-start delays) |
| Vision models | LLaVA-NeXT, Qwen2-VL, CogVLM, Idefics2 |
| Image gen models | black-forest-labs/FLUX.1-dev, stabilityai/stable-diffusion-3.5 |

## Getting a Token

HuggingFace **does not** support automated token creation:
- Registration requires reCAPTCHA v2 (canvas-based, can't click programmatically)
- CloudFront WAF blocks datacenter IPs
- CLI only accepts pre-generated tokens
- No email/password API endpoint

**Manual only:** User creates token at `https://huggingface.co/settings/tokens` → New token → Read → paste `hf_...` here.

## Configuring as Vision Provider

```yaml
auxiliary:
  vision:
    provider: openai                          # OpenAI-compatible endpoint
    model: meta-llama/Llama-3.2-11B-Vision-Instruct  # or Qwen/Qwen2-VL-7B-Instruct
    base_url: https://api-inference.huggingface.co/v1
    # api_key inherited from HF_TOKEN env var — do NOT add empty api_key line
```

Or via CLI:
```bash
hermes config set auxiliary.vision.provider openai
hermes config set auxiliary.vision.model meta-llama/Llama-3.2-11B-Vision-Instruct
hermes config set auxiliary.vision.base_url https://api-inference.huggingface.co/v1
```

Set `HF_TOKEN` in `.env`:
```bash
echo 'HF_TOKEN=hf_xxx' >> /opt/data/.env
```

## Testing

```bash
# Verify token
curl -s -H "Authorization: Bearer *** \
  https://huggingface.co/api/whoami | python3 -m json.tool

# Test vision (base64 image)
curl -X POST "https://api-inference.huggingface.co/v1/chat/completions" \
  -H "Authorization: Bearer *** \
  -H "Content-Type: application/json" \
  -d '{
    "model": "meta-llama/Llama-3.2-11B-Vision-Instruct",
    "messages": [{"role":"user","content":[{"type":"text","text":"Describe this image"},{"type":"image_url","image_url":{"url":"data:image/png;base64,..."}}]}]
  }'
```

## Pitfalls

- **Cold-start delays:** Free Inference API can take 10-30s on first request (model loads into memory). Subsequent requests are fast.
- **Shared endpoint:** Rate limits are per-model, per-user. If heavily used, consider a dedicated endpoint.
- **Model names:** Must be the exact HuggingFace model ID (e.g. `meta-llama/Llama-3.2-11B-Vision-Instruct` not `llama-vision`).
- **No email/password API:** You cannot login programmatically. Token must be created via browser.
