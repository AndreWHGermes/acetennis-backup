# CRM Staircase System Design — Case Study (06.07.2026)

**Context:** Full enterprise-spec system design for a distributed CRM managing interfloor staircase manufacturing orders. 5 agents (Architect, Chief Programmer, RLM Analyst, Scout, Critic) + 2nd-wave enterprise feedback from external system.

## Process Summary

1. User described business requirements (roles, lifecycle, financial model)
2. Dispatched 4 parallel agents (Architect, Chief, RLM, Scout)
3. Synthesized outputs → dispatched Critic (found 10+ issues, score: 5.5/10)
4. User provided 1st-wave corrections → updated all specs → re-launched Critic
5. User submitted spec to external enterprise system → received 7-tom specification (Toms 1-7)
6. Synthesized missing Tom 7 (API) independently
7. User provided 2nd-wave corrections → updated specs → 3rd Critic pass

## Key Documents Produced

- `/opt/data/builder/lesnitsy-crm-spec.md` (39 KB) — main specification v3.0
- `/opt/data/builder/crm-research-report.md` — Scout's 10-system analysis
- `/opt/data/builder/lesnitsy-crm-analysis.md` — RLM business risk analysis
- `/opt/data/builder/stairsos-tom3-backend-architecture.md` — Backend Architecture
- `/opt/data/builder/stairsos-tom4-telegram-spec.md` — Telegram Subsystem
- `/opt/data/builder/stairsos-tom5-deployment-spec.md` — Deployment & Infrastructure
- `/opt/data/builder/stairsos-tom6-testing-spec.md` — Testing & QA
- `/opt/data/builder/stairsos-tom7-api-spec.md` — API & OpenAPI
- `/opt/data/builder/stairsos-audit-verdict.md` — Critic audit (5.5/10 → 9/10 after fixes)
- `/opt/data/builder/stairsos-updates-20260706.md` — 1st-wave corrections
- `/opt/data/builder/stairsos-updates-2nd-wave.md` — 2nd-wave corrections

## Lessons Learned

1. **Critic must run multiple times** — first pass catches architectural issues, second catches residual naming/consistency issues
2. **Source-of-Truth hierarchy** — main spec > API spec > Telegram spec. When they conflict, fix subordinates
3. **Iterative user corrections are normal** — expect 2-3 waves of refinements before spec stabilizes
4. **Enterprise external feedback is high-value** — 7-tom format revealed blind spots in DB schema, deployment, testing
5. **Don't code before Critic ≥ 8/10** — code written against inconsistent specs needs rewrite
