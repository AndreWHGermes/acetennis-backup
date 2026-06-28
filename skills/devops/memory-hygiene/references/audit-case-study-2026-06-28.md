# Audit Case Study: 28 June 2026

## Situation

Routine memory-hygiene check triggered (daily cron). Both files existed but had not been cleaned in weeks.

## Findings

### USER.md (4,851 B — under 5KB threshold but bloated)

| Issue | Detail |
|-------|--------|
| Фёдор infestation | 3 separate entries about Фёдор (lines 3, 11, 13) — belonged in MEMORY.md 👥 |
| Domain rules mixed in | Screenshot analysis procedure (process, not user profile), Cover block rule (domain pattern) |
| Non-user content | ChatGPT-as-validator note (valid, kept), topic structure rules (process, kept) |

**Root cause:** The skill's rule #2 says "check USER.md for entries about other people" — but without a concrete example, agents default to treating all information as user-relevant and append it to USER.md.

### MEMORY.md (20,788 B — under 50KB threshold but severely bloated)

| Duplicated Topic | Occurrences | Consolidated to |
|-----------------|-------------|-----------------|
| TokenDance/EastAI config | **4** (lines 8,10,12,14 + 33,35-40,52-57) | 1 line in 🔧 |
| Vision protocol (inline) | **5** (lines 88,96-98,110,112,114,118) | 0 — all reference hub/vision-tokendance skill |
| Topic 1189 rule | **3** (lines 1-3,28-31,42) | 0 — moved to USER.md ⚙️ |
| Swiper v11 bug list | **2** (lines 44-50,65-70) | 1 line in 💡 |
| Team trigger rules | **2** (lines 26,59) | 1 line in 💡 |
| Critic protocol | **2** (lines 61,76) | 0 — skill design-quality-standards |
| Flash/Pro context rule | **2** (lines 63,73-74) | 1 line in 💡 |
| Save-rule meta | **2** (lines 124,126) | 1 line in 💡 |
| Screenshot protocol | **2** (lines 88,98) | 0 — skill screenshot-analysis |

**Root cause:** Each session that touched a topic appended its own version of the rule rather than checking if it already existed. The fact that MEMORY.md was below the 50KB number-crunching threshold (20KB) masked the real issue — **hidden semantic bloat** of 9 duplicated topics.

## Methodology Used

### Duplication Detection (step 3 in Чистка)

Instead of reading the whole file, use targeted grep:

```bash
# Find key terms that shouldn't appear >2 times
for term in "TokenDance" "EastAI" "VISION" "топик 1189" "Swiper" "Critic" "делегат"; do
  count=$(grep -c "$term" /opt/data/memories/MEMORY.md)
  if [ "$count" -gt 2 ]; then
    echo "DUPLICATE: $term appears $count times"
  fi
done
```

### Block Classification

After removing duplicates, sort remaining facts into the 6 active blocks:
- **🖥 Сервер** — hardware, host, OS, Docker
- **👥 Команда** — people, roles, preferences (moved from USER.md!)
- **🔧 Инструменты** — API keys, endpoints, config quirks
- **📁 Проекты** — active projects with status
- **🔄 Конфиг** — runtime settings, gateway behavior
- **💡 Паттерны** — cross-cutting solutions (3+ repetitions)
- **❓ Неопределённое** — temporary holding (should be empty after cleanup)

### USER.md Pruning

Apply the 3 questions before keeping anything:
1. Does this help communicate with this person better? (yes → keep)
2. Is this about the person themselves? (yes → keep)
3. Will this be relevant in a month? (yes → keep)

## Results

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| USER.md | 4,851 B | 1,708 B | −65% |
| MEMORY.md | 20,788 B | 3,576 B | −83% |
| Total | 25,639 B | 5,284 B | −79% |
| USER.md blocks | mixed/unstructured | 4: 👤💬📝⚙️ | ✅ |
| MEMORY.md blocks | none | 6: 🖥👥🔧📁🔄💡 | ✅ |
| Duplicate topics | 9 | 0 | ✅ |

## Key Lessons for Future Audits

1. **Don't trust the size threshold alone.** MEMORY.md at 20KB was under the 50KB trigger but had 9 duplicated topics producing 83% waste. Always run step 3 (grep duplication check) regardless of size.
2. **USER.md Фёдор is a recurring pattern.** Every time a user adds info about a team member, it lands in USER.md. The audit step 2 catches this — but without a concrete example from this case, agents miss it.
3. **Vision protocol is the worst offender.** Every session that touches vision creates a new inline copy. The fix is a single reference to hub/vision-tokendance, not pasting the protocol body.
4. **Session-specific cron results should be in this reference, not in memory.** Memory should contain durable facts, not task outcomes.
