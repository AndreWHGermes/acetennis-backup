# Audit Case Study — 2026-07-06

## Before/After

| File | Before | After | Δ |
|------|--------|-------|---|
| USER.md | 11 199 B | 1 257 B | −89% |
| MEMORY.md | 11 738 B | 4 003 B | −66% |

## Findings

### USER.md — 18 §-sections after blocks, non-user people inside

USER.md started with **correct block structure** (lines 1–14: 👤💬📝⚙️🎨), then **18 §-separated sections** (lines 15–55) with raw accumulated entries, followed by an informal "second copy" of the blocks (lines 55–68 with 👤📞📝🎯🎨🔄👥🤖 — a duplicate structure).

**Cross-file contaminations:**
- Фёдор (@fedorkap) — 3 mentions in USER.md §-sections. Should be in MEMORY.md 👥.
- Lingjuan Li — 2 mentions in USER.md §-sections. Should be in MEMORY.md 👥.

**Duplication of Андрей's identity:**
- 12+ separate entries for the same person (lines 2, 16, 18, 22, 28, 30, 32, 40, 47, 48, 51, 55) — different phrasings, same information.

**Fix:** Delete all §-sections and the informal duplicate-block structure. Keep only the canonical 5 blocks. Move all team and project details to MEMORY.md.

### MEMORY.md — 33 §-sections, mass duplication

MEMORY.md had correct block structure (lines 1–24: 🖥👥📁🔧🔄💡❓), then **33 §-sections** (lines 26–87) with task-by-task accumulation over multiple sessions.

**Major duplications detected via grep:**

| Topic | Occurrences | Lines | Fix |
|-------|-------------|-------|-----|
| RobotDog pricing | 4× | 45, 77, 81, 83 | Single entry in 📁 |
| Topic maps (supergroup) | 4× | 61, 63, 65, 67 | Single entry in 💡 |
| Delegation timer plugin | 3× | 47, 71, 73, 75 | Single entry in 🖥 |
| WB API notes | 3× | 37, 53, 55 | Single entry in 🔧 |

**Other §-entries consolidated:**
- Line 27 (LifeOS details) → 📁
- Line 29 (aiogram 3.19 quirks) → 🔧
- Line 31 (placeholder) → deleted
- Line 33 (BormoStats project) → 📁
- Line 35 (Lingjuan Li rule) → 👥
- Line 37 (WB API endpoints) → 🔧
- Line 39 (vault before .env) → 🔧
- Line 41 (Ozon Seller API) → 🔧
- Line 43 (business consulting rule) → 💡
- Line 45 (RobotDog full spec) → 📁
- Line 47 (delegation-watcher plugin) → 🖥
- Line 49 (Hermes Docker) → 🖥
- Line 51 (plan-first workflow) → 💡
- Line 53 (BormoStats creds) → 📁
- Line 55 (WB parser ppvzForPay bug) → 🔧
- Line 57 (subagent verifier) → 💡
- Line 59 (SEO copywriting skill) → 💡
- Lines 61–69 (topic map skills ×4) → 💡 (consolidated)
- Lines 71–75 (delegation timer ×3) → 🔄 (consolidated)
- Lines 77–83 (RobotDog pricing ×3) → 📁 (consolidated with line 45)
- Lines 85–87 (no Caddy, static deploy) → 🖥

## Methodological notes

### Block-aware §-scanning

Previous case studies documented that block structure alone is not sufficient. This audit confirms: **even with blocks present, §-sections proliferate once ❓ fills and observations keep being appended.** The fix is not just to clear ❓, but to prevent §-sections from being appended *after* the last block at all. A grep for `^§` or `^§\n` across the entire file catches these even when the structured blocks look correct.

### Target-size vs structure check

The skill prescribes checking structure AND size. MEMORY.md at 11 738 B was above the 10 KB ideal but the bigger problem was the 33 §-sections mass. Even at 6 KB a file with 20+ §-sections needs cleaning. Structure check wins over byte-count check.

### User-in-USER.md heuristic

The most common USER.md bloat comes from other people entries (Фёдор, Lingjuan). A simple `grep -ciE 'fedorkap|Lingjuan|Михаил|коллег' USER.md` catches this in seconds and flags a cross-file move operation.

## Verification

Ad-hoc verification script (14 checks):
- USER.md: 5 blocks present, 0 §, 0 other people, 1 257 B
- MEMORY.md: 7 blocks present, 0 §, 0 duplicates (RobotDog×1, topic maps×1, delegation timer×1), 4 003 B
