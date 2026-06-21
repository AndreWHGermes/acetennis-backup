# TokenDance (EastAI) — Full Reference

**Last updated: 2026-06-21** — New account (hermes_bm), 38 models, registration without email.

## Dashboard
- URL: https://token.eastai.com/
- API endpoint: https://token.eastai.com/v1 (OpenAI-compatible)
- Key format: `sk-` prefix, 57 characters (NOT `tx-` — homepage example is generic)
- 38 models available including Claude Opus 4.8, GPT-5.5, DeepSeek V4 Pro
- China-friendly: "国内网络直连" — works from Russia without VPN
- RMB settlement, competitive pricing

## Active Account (hermes_bm — created 2026-06-21)
- Login: `hermes_bm`
- Password: `H3rmes_BM_2026!`
- API Key: `sk-Kk46...5boC` (ea02 in Vault)
- Balance: $0 (needs funding)
- Status: ❌ API returns "Invalid token" — funding required. Free tier (1M tokens) not auto-activated.
- Models visible in Playground (38), but API blocked without balance.

## Registration Flow (new finding!)
TokenDance registration is SIMPLE — **no email required**:
1. Click "登录" → "Sign up" (or "免费注册")
2. Fill: Username, Password, Confirm Password
3. Click "Create account"
4. Immediately redirected to Sign in
5. Done. No email verification, no phone, no CAPTCHA.

This makes TokenDance one of the EASIEST providers to register with programmatically.

## Pricing Tiers
| Tier | Price | Tokens | Models |
|------|-------|--------|--------|
| Free | ¥0 | 1M | GPT-4o Mini, Claude Haiku (requires activation) |
| Pay-as-you-go | ¥0.5/K token | — | 40+ models |
| Team | ¥99/mo | 50M/mo | All models + priority |
| Enterprise | Custom | Unlimited | All + SLA |

## 38 Models (sampled, June 2026)

### Anthropic Claude
| Model | Input $/1M | Output $/1M |
|-------|-----------|-------------|
| claude-fable-5 | $10 | $50 |
| claude-haiku-4-5 | $1 | $5 |
| claude-opus-4-5 | $5 | $25 |
| claude-opus-4-6 | $6 | $30 |
| claude-opus-4-7 | $7 | $35 |
| claude-opus-4-8 | $8 | $40 |
| claude-sonnet-4-5 | $1.50 | $7.50 |
| claude-sonnet-4-6 | $2 | $10 |

### OpenAI
| Model | Input $/1M | Output $/1M |
|-------|-----------|-------------|
| gpt-5.2 | $0.75 | $3 |
| gpt-5.3-codex | $1.50 | $6 |
| gpt-5.4 | $1.25 | $5 |
| gpt-5.4-mini | $0.15 | $0.60 |
| gpt-5.5 | $3.75 | $15 |
| gpt-image-2 | — | — |

### DeepSeek
| Model | Input $/1M | Output $/1M |
|-------|-----------|-------------|
| DeepSeek-V4-Flash | $0.14 | $0.28 |
| DeepSeek-V4-Pro | $0.44 | $0.87 |

### Google Gemini
| Model | Input $/1M | Output $/1M |
|-------|-----------|-------------|
| gemini-3-flash-preview | $0.10 | $0.40 |
| gemini-3-pro-preview | $0.50 | $2 |
| gemini-3.1-pro-preview | $0.50 | $2 |
| gemini-3.5-flash | $0.15 | $0.60 |

### Others
| Model | Input $/1M | Output $/1M |
|-------|-----------|-------------|
| grok-4-1-fast | $0.80 | $3.20 |
| qwen3.7-plus | $0.40 | $1.60 |
| GLM-5-Turbo | $0.30 | $1.20 |
| kling-v3 (video) | — | — |

## Groups (model routing)
Groups visible in dashboard: default (x1), groupable (x1), seedance (x1.2), sopvideo (x1), yunzhou (x1), yz-cc (x1), yz-google (x1), yz-openai (x1)

API keys are assigned to "User Group" by default. Models are distributed across groups. Key needs group assignment or funds to work.

## Key Insight: "Invalid token" on new accounts
New accounts WITHOUT balance return "Invalid token" even with valid keys. This is NOT the same as a dead key. It means: "account has no funds, API access suspended." Solution: add funds (minimum ¥7 ≈ 70₽ via WeChat) or wait for free tier activation.

## Comparison: TokenDance vs Direct DeepSeek
| Criteria | DeepSeek direct | TokenDance |
|----------|----------------|------------|
| DeepSeek V4 Pro | $0.44/1M in | $0.44/1M in (same!) |
| Claude Opus 4.8 | N/A | $8/1M in |
| GPT-5.5 | N/A | $3.75/1M in |
| China access | Works | Works |
| RMB settlement | Yes | Yes |
| Model count | ~5 | 38 |
| OpenAI-compatible | Yes (chat + anthropic) | Yes (chat) |
