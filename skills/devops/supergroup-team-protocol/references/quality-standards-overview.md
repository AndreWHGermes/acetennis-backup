# Quality Standards & Governance — Pipeline Integration Guide

## Overview

This document ties together all quality frameworks that govern the multi-agent pipeline. 
After any pipeline run with Critic score ≥ 40/50, the case is recorded in Playbook.

## Quality Gates (by phase)

```
Phase 0: System Report (system-report.py) — EVERY message
Phase 1: Voting (priority-vote.py) → Intent → Weights → Chain → Lead
Phase 2/3: Agent execution (delegate_task)
Phase 4: Final summary + user rating (1-5)
  ↓
Post: Meta-Agent → playbook-engine.py add_case + analyze
```

## Framework Layers

| Layer | Where | What it enforces |
|---|---|---|
| **Design Quality Standards v1.0** | Designer, Scout, Critic SOUL.md | 20 references, Design DNA, Conversion Score, 50-point Critic, One Action, anti-patterns |
| **Hermes Quality Framework 2026** | ALL 13 agents | Top 10% criterion, 5 good/bad result signs, final 5-question checklist |
| **Continuous Excellence 2026** | All agents + Golden Library | Self-assessment 1-5, 3 final questions, Reference Registries, Scout as Center of Competence |
| **Meta-Agent Governance** | Meta-Agent SOUL.md | 10 governance functions, Trust Score, Knowledge Freshness, Learning Tasks, weekly audit |
| **Organizational Playbook** | /opt/data/playbook/ | Cases → Patterns → Rules with Confidence. Influences routing priority |

## Agent-Specific Quality Checks

Scout: 20 references (5+5+5+5). Every finding: description + benefit + cost + risks + ROI
Designer: Design DNA first. Conversion Score. 3-second rule. Anti-patterns. No stock photos
Copywriter: 5-point: проблема/решение/док-во/выгода/CTA. Text AFTER wireframe
Chief: PageSpeed > 90, WebP, mobile-first, <2s hero
Growth: One Action Principle. Evaluate by conversion/revenue/retention
Critic: 50-point scale. Degradation detection. Recommendations required
BA: Gate 1 (plan), Gate 2 (design), Gate 3 (ready). «Зачем проект?»
Synthesizer: Single coherent output, not artifact bundle
RLM: Best/worst/most likely scenario. No conclusions without data
Keeper: Passive storage. Golden Reference Library. Meta-Agent reads/writes
Master Keys: Security > convenience. No secrets in logs
Meta-Agent: 10 governance functions. Playbook management. Trust Score
Architect: YAGNI. Justification + alternatives + risks

## File Locations

```
Standards:      /opt/data/standards/ (*.md)
Playbook DB:    /opt/data/playbook/ (rules.json, cases.json)
Tools:          /opt/data/tools/ (pipeline-report, system-report, reporting-gate, priority-vote, learning-task, weekly-audit, playbook-engine)
Golden Library: /opt/data/golden-library/ (sites, texts, architectures, analytics, ux, cases)
Agent Profiles: /opt/data/profiles/<name>/SOUL.md (13 agents)
```
