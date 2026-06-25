# 3-Tier Architecture Reference (June 2026)

## Tree Structure

```
🧠 Hermes (Orchestrator / Gateway)
│
├── 🤖 Meta-Agent — strategy, chain learning, routing, weight optimization
│
├── УРОВЕНЬ 3 — Управление (Strategy & Direction) ─────────────────
│   │
│   ├── 🤵 Business Assistant — PM, ЦА, plan, quality acceptance
│   ├── 📈 Growth Agent — CRO, funnels, offer, ICE Score, Bullseye
│   └── 🏗 Architect Agent — stack, DB, architecture, risks (NO code)
│
├── УРОВЕНЬ 2 — Контроль (Quality Gate) ────────────────────────
│   │
│   ├── 🎯 Critic — 3-layer check: Logic / Business / Technical
│   └── 🧩 Synthesizer — assembly + veto power
│
├── УРОВЕНЬ 1 — Исполнение (Execution) ─────────────────────────
│   │
│   ├── 🎨 Designer — Conversion Design (NN Group, Baymard, CXL)
│   ├── ✍️ Copywriter — Revenue Copywriter (Direct Response)
│   ├── 👨‍💻 Chief Programmer — code only (Architect gives design)
│   ├── 🔍 Scout — Trend Detection + ROI Analysis
│   ├── 🔬 RLM Analyst — CFO system (P&L, Cash Flow, Forecast)
│   ├── 📜 Keeper — Knowledge Manager (Knowledge Graph)
│   └── 🔑 Master Keys — Security Officer (OWASP, Secret Scanning)
```

## Pipeline By Task Type

| User says | Pipeline | Lead |
|---|---|---|
| "build site for sales" | БА → Growth → Scout → Architect → RLM → Designer → Copywriter → Chief → Synth → Critic | 📈 Growth |
| "brand site / showcase" | БА → Scout → Architect → Designer → Copywriter → Chief → Synth → Critic | 🎨 Designer |
| "research market" | БА → Scout → RLM → Synth → Critic | 🔍 Scout |
| "SEO lead gen" | БА → Growth → Scout → RLM → Copywriter → Chief → Keeper | ✍️ Copywriter |
| "sell more / growth" | Growth → Scout → RLM → Designer → Copywriter → Chief → Critic | 📈 Growth |
| "code a feature" | Architect → Chief → Critic | 👨‍💻 Chief |
| "write text" | БА → Copywriter → Critic | ✍️ Copywriter |
| "design mockup" | Architect → Designer → Critic | 🎨 Designer |
| "strategy / optimize team" | Meta-Agent → БА → Scout → RLM → Synth → Critic | 🤖 Meta-Agent |
| "backup / report" | Keeper | 📜 Keeper |
| "security / keys" | Master Keys | 🔑 Master Keys |

## Key Principles

1. **Narrow specialists** — each agent knows one domain at expert level
2. **Content drives design** — BA defines ЦА + content before Designer starts
3. **Architect before code** — always Architect → Chief, never Chief alone for new projects
4. **Growth leads sales** — Growth Agent leads when the goal is revenue (not Designer)
5. **Critic scores every step** — 3-layer check, record to rating-system
6. **Synthesizer can veto** — if assembly has conflicts, returns to agent
7. **Self-referral loop** — low-rated agents call Scout for self-improvement
8. **Feedback closes the loop** — user rates chain → EMA update → weight optimization
