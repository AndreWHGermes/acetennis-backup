# Audit Case Study: 29 June 2026

## Situation

Routine daily memory-hygiene cron job (03:07 MSK). This was the first full audit executed from a **cron context** (outside the Hermes gateway process). The cron delivery was set to auto-report findings.

## Key Difference from 28 June Audit

| Aspect | 28 Jun | 29 Jun |
|--------|--------|--------|
| Context | Interactive session | Cron job (no user present) |
| Gateway available | ✅ Yes | ❌ No |
| hermes_constants | ✅ Importable | ❌ ModuleNotFoundError |
| Memory tool usable | ✅ Yes | ❌ No (agent not in loop) |
| Autonomy level | Agent + user steers | Fully autonomous |

## Findings

### USER.md (8,154 B — OVER threshold 5KB!)

| Issue | Detail | Resolution |
|-------|--------|------------|
| Фёдор infestation | **10+** entries about Фёдор (lines 13,17,19,21,23,25,26,28,30,32,34,46) | All moved to MEMORY.md 👥 |
| !important rule | Repeated **4×** with slightly different wording (lines 19,25,28,32) | Consolidated to 1 line in MEMORY.md 👥 Фёдор |
| Visual verification request | Repeated **2×** (lines 13,17) | Consolidated |
| Phase workflow | Repeated **2×** (lines 38,40/46) | Consolidated |
| External resource eval | Repeated **2×** (lines 15,36) | Consolidated |
| Делегирование субагентам | Repeated **2×** (lines 26,30) | Consolidated |
| Team roster in USER.md | Line 48 listed Андрей/Фёдор/Линзуань | Moved to MEMORY.md 👥 |
| Линзуань entry | Line 44 about Линзуань's role | Moved to MEMORY.md 👥 |

**Root cause:** Same as 28 June — USER.md accumulates team-member info. But this time the bloat was much worse (8KB vs 4.8KB) because the skill's step 2 (check USER.md for other people) had been followed on 28 June but **new sessions after that audit re-added the team info**. Pattern: every session with Фёдор adds 1-3 new USER.md entries, and the audit catches up only on the next cycle.

### MEMORY.md (8,807 B — under threshold but UNSTRUCTURED)

| Issue | Detail | Resolution |
|-------|--------|------------|
| No blocks | Flat list of 49 lines, no 🖥👥📁🔧💡❓ headers | Restructured into 6 blocks |
| Cloud Agent project | **6× duplicate** (lines 27,39,43,45,47,49) — each session appended a status update | Consolidated to 1 entry in 📁 |
| Implementation history | .pth installation saga, usercustomize.py failure, symlink attempts (lines 7-9) | Reduced to 1 line: "автоматически патчит" |
| Slider card types | Detailed type descriptions (line 13) — already in gutenberg-slider-pitfalls skill | Removed from memory |
| DelegationWatcher details | 3 lines of setup history (lines 5-9) | Consolidated to 1 line in 🔧 |

**Root cause:** No block structure meant agents appended facts anywhere. The 6× Cloud Agent project duplication came from incremental status updates ("утверждён", "собран", "запущен") — each recorded as a new entry instead of updating an existing one.

## Methodology Used

### Finding Memory Files (Cron Context)

The skill's first step (`from hermes_constants import get_hermes_home`) **failed**:
```
ModuleNotFoundError: No module named 'hermes_constants'
```
This happens because cron jobs run outside the Hermes gateway process. Fallback:
```bash
ls -la /opt/data/memories/
ls -la ~/.hermes/memories/
```
Files were at `/opt/data/memories/`.

### Duplication Detection

Same grep-based approach as 28 June, but adapted for Russian names:
```bash
for term in "Фёдор" "Cloud Agent" "Отдельная сущность" "!important" "делегировать"; do
  count=$(grep -c "$term" /opt/data/memories/MEMORY.md)
  if [ "$count" -gt 2 ]; then
    echo "DUPLICATE: $term appears $count times"
  fi
done
```

### USER.md Pruning

Strict application of the 3 questions revealed that **80% of USER.md content was about other people**, not the user himself. Every line mentioning Фёдор, Линзуань, or Андрей Вишня as a team member was relocated to MEMORY.md 👥.

## Results

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| USER.md | 8,154 B | 1,885 B | **−77%** |
| MEMORY.md | 8,807 B | 3,900 B | **−56%** |
| Total | 16,961 B | 5,785 B | **−66%** |
| USER.md blocks | mixed | 5: 👤💬📝⚙️🎨 | ✅ |
| MEMORY.md blocks | none (flat) | 6: 🖥👥📁🔧💡❓ | ✅ |
| Фёдор dups in USER.md | 10+ | 0 | ✅ |
| Cloud Agent dups | 6 | 1 | ✅ |

## Key Lessons for Future Audits

1. **hermes_constants may not be available in cron context.** Always try `ls -la /opt/data/memories/` as fallback. If that fails too, `ls -la ~/.hermes/memories/`.

2. **USER.md bloat is a recurring pattern — and it's getting worse.** After the 28 June cleanup (4.8KB→1.7KB), new sessions re-added 6.4KB of Фёдор entries in just 24 hours. The root issue is that every time the agent works with Фёдор, it records the interaction details in USER.md. **Skills recommendation:** the fact that this keeps happening suggests the cleanup step order should be documented more prominently, and agents should be explicitly reminded: "after any session with Фёдор, check USER.md for new entries about him and move them to MEMORY.md 👥 before the next audit."

3. **Block structure prevents re-duplication.** The old flat MEMORY.md had no structural guard rails. After restructuring into blocks, new facts have a clear home (👥, 📁, 🔧) and the agent can check "does this fact already exist in the appropriate block?" before appending.

4. **Cron jobs can't use the memory() tool.** File writes must be done via direct `write_file()`. This is a constraint of the cron context — the memory tool requires a live agent session loop.
