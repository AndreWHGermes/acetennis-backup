# Provider Compatibility Matrix for Claude Code

## Overview

Claude Code uses **Anthropic Messages API** (with tool use, streaming, thinking). Third-party providers MUST have an Anthropic-compatible endpoint. OpenAI-compatible endpoints do NOT work.

## Compatible Providers

### 1. DeepSeek ✅ (code, reasoning — NO vision)

| Field | Value |
|-------|-------|
| Endpoint | `https://api.deepseek.com/anthropic` |
| Models | `deepseek-v4-pro` (Opus), `deepseek-v4-flash` (Haiku/Sonnet) |
| Vision | ❌ Not supported |
| Thinking | ✅ Supported |
| Tool Use | ✅ Supported |
| Context | 1M tokens |
| Cost | ~$4/month (1000 requests/day) |
| Mapping | `claude-opus-*` → `deepseek-v4-pro`, `claude-sonnet-*` → `deepseek-v4-flash` |

Official integration page exists in DeepSeek docs with setup commands for Linux/Mac/Windows.

### 2. MiniMax ✅ (vision + code)

| Field | Value |
|-------|-------|
| Endpoint | `https://api.minimax.io/anthropic` |
| Models | `MiniMax-M3` (vision + code), `MiniMax-M2.7`, `M2.5`, `M2.1` (text only) |
| Vision | ✅ MiniMax-M3 supports image + video via Anthropic SDK |
| Content types | text, image (JPEG/PNG/GIF/WEBP), video (MP4/AVI/MOV/MKV), tool_use, tool_result, thinking |
| Thinking | ✅ (`thinking: {"type": "adaptive"}`) |
| Tool Use | ✅ Full support |
| Context | 1M tokens |

**Only Chinese provider with BOTH Anthropic endpoint AND vision.**

### 3. OpenRouter ❌

| Field | Value |
|-------|-------|
| Anthropic endpoint | ❌ Not available |
| Compatible | ❌ |
| Note | Traefik-style route, no Anthropic Messages API passthrough |

### 4. Moonshot/Kimi ❌

| Field | Value |
|-------|-------|
| Anthropic endpoint | ❌ (OpenAI only: `https://api.moonshot.cn/v1`) |
| Vision model | ✅ kimi-k2.7-code |
| For Claude Code | ❌ |

### 5. Qwen/Alibaba ❌

| Field | Value |
|-------|-------|
| Anthropic endpoint | ❌ |
| Vision model | ✅ Qwen3-VL-Plus |
| For Claude Code | ❌ |

### 6. Yi/01.AI ❌

| Field | Value |
|-------|-------|
| Anthropic endpoint | ❌ (OpenAI: `https://api.lingyiwanwu.com/v1`) |
| Vision model | ✅ yi-vision-v2 (up to 8 images) |
| For Claude Code | ❌ |

### 7. Zhipu AI / GLM ❌

| Field | Value |
|-------|-------|
| Anthropic endpoint | ❌ |
| Vision model | ✅ GLM-4V |
| For Claude Code | ❌ |

### 8. EastAI / TokenDance (already connected in Hermes)

| Field | Value |
|-------|-------|
| Provider | Claude Haiku 4-5 for auxiliary vision |
| Main use | Vision analysis in Hermes (via vision_analyze auxiliary fallback) |
| For Claude Code | ❌ Not usable — Claude Code needs vision in the MAIN model, not auxiliary |
