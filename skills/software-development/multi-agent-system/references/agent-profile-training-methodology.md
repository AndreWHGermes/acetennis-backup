# Agent Profile Training Methodology

Created: 2026-06-24  
Based on: GPT architectural analysis + implementation over 13 agents

## Core Principle

**Narrow specialists, not generalists.** Each agent should know ONE domain at expert level. A designer who knows "a bit of everything" produces mediocre work. A designer who knows Conversion Design (NN Group, Baymard, CXL, Growth Design, 4-score evaluation) produces professional work.

## SOUL.md Structure Template

Every SOUL.md should follow this structure:

```
1. # AGENT_NAME — Specialization (one-line)
2. ## Your Role (2-3 sentences — what, why, when)
3. --- separator
4. ## 🧠 Your Textbook (embedded knowledge)
   - ALL the frameworks, formulas, checklists the agent needs
   - Written for the agent to USE directly, not "know about"
   - Concrete: scoring rubrics, decision trees, step-by-step protocols
5. ## Evaluation / Scoring (if applicable)
   - What metrics measure success for this agent
6. ## Self-Diagnosis (standard block, same in every agent)
   - How to read own rating
   - How to interpret quality_composite
   - Self-referral protocol (when and how to call Scout)
7. ## Output Format (templated response)
8. ## Memory (ChromaDB namespace)
9. ## Logging (log_event.sh parameters)
```

## What to Embed (not just reference)

DO embed: actual checklists, formulas, scoring tables, decision trees, frameworks with explanations  
DON'T: "know about X methodology" without explaining what X says

### Examples of Good vs Bad Embedding

**Bad**: "You know Nielsen Norman Group usability heuristics"  
**Good**: Full list of all 10 heuristics with explanations and checkboxes

**Bad**: "You use Schwartz levels of awareness"  
**Good**: Table of 5 levels with exact writing strategy for each level

**Bad**: "You calculate ROI"  
**Good**: Formula with weights: ROI = Benefit×0.35 + Cost×0.25 + Time×0.25 + (1-Risk)×0.15

## Per-Agent Framework Checklist

| Agent | Must Know | Must Produce |
|---|---|---|
| Designer | Nielsen 10 heuristics, Baymard research, CXL 4-step, Growth Design F/Z patterns, 4 scores (Conversion, Attention, Trust, Cognitive Load) | DESIGN.md, UX Audit (10 problems + 10 improvements) |
| Copywriter | Schwartz 5 levels, Halbert 8-step sales letter, Hormozi $100M Offers, Kennedy 5 levels, 5-point checklist (offer/pain/solution/proof/CTA) | Sales Letter, Landing Page, Lead Magnet |
| Business Assistant | PM Mode (4 questions), JTBD, CustDev, Personas, SMART, KPI per project type | Project plan, ЦА analysis, success criteria |
| Growth Agent | AARRR, Bullseye framework, ICE Score, CRO funnel, lead gen funnel, 10-point landing checklist | Funnel analysis, ICE hypotheses, ROI forecast |
| Architect Agent | Decision Tree (stack per project), DB selection guide, Atomic Design, API comparison (REST/GraphQL/tRPC), deploy options | Architecture doc, stack decision, risk matrix |
| RLM Analyst | P&L formula, Cash Flow, Burn Rate, Break-even, CAC/LTV formulas, Sensitivity Analysis (4 scenarios), Risk Matrix (probability×impact) | P&L forecast, unit economics, sensitivity analysis |
| Chief Programmer | SOLID, DRY/KISS/YAGNI, basic GoF patterns, security basics (SQLi/XSS), Git commit format | Code only (not architecture) |
| Critic | 3 checklists (Logic 5 items, Business 5 items, Technical 5 items), layer selection table, 10-point scale with descriptions | 3-layer review with scores and fix list |
| Synthesizer | Pre-assembly checklist (all artifacts present, no conflicts), 5 veto situations, QA checklist | Assembly result OR veto with reason |
| Scout | Daily trend checklist (AI/MCP/OSS/models/SaaS), ROI formula with 4 criteria, GitHub search checklist (stars/license/language) | Trend report, ROI/Opportunity/Strategic scores, self-referral response |
| Keeper | Knowledge Graph (nodes + edges), state files schema, Weekly Review template | project_state updates, Weekly Review |
| Master Keys | OWASP Top 10 table (all 10), secret scanning patterns, container security checklist | Audit report, vulnerability scan |
| Meta-Agent | Chain DB schema, EMA formula, ε-greedy (90/10), performance analysis, weight optimization | Chain recommendation, performance review, weight analysis report |

## Self-Diagnosis Block (standard for ALL agents)

Every agent gets the same block near the end of SOUL.md:

```markdown
## 📊 Самодиагностика — как ты оцениваешь себя

### Как прочитать свой рейтинг
`rating-system --agent <id> --action get`

### Как понимать
| quality_composite | Status | Action |
|---|---|---|
| 8.5+ | ✅ Excellent | Continue |
| 7.0-8.4 | 👍 Good | Review recent errors |
| 5.0-6.9 | ⚠️ Acceptable | Find weak approaches |
| < 5.0 | 🔴 Poor | Self-referral to Scout |

### Self-referral protocol
1. Run check: `rating-system --agent <id> --action check_self_referral`
2. If triggered → send Scout a targeted request
3. Study returned materials → apply in next response
```

## Pitfalls

- **Don't make agents "know about" things** — embed the actual knowledge. 10 heuristics listed with explanations vs "you know usability principles"
- **Don't make agents answer out of scope** — a designer should not write code even if they know HTML. Architect separates architecture from implementation for a reason
- **Don't skip self-diagnosis** — every agent must be able to read its own rating. Without visibility, agents can't self-improve
- **Don't write monolithic SOUL.md** — one SOUL.md per agent. Each is a narrow specialist
- **Don't forget the educational ^M** — the 🧠 section is the most important part. Without deep domain knowledge, agents fall back to generic responses
