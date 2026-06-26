---
name: constraint-scheduling-optimization
description: |-
  Design and implement constraint-based scheduling systems for
  resource allocation with multiple interacting constraints.
  Covers: data modeling of entities/resources/constraints, algorithm
  approach (CSP/solver), integration with existing CRM/booking
  systems, and practical implementation for sports schools (tennis,
  football, swimming), shift planning, classroom scheduling, and
  similar multi-constraint allocation problems.
  Includes: weather integration, surface/court preference matching,
  player/student compatibility, dynamic substitution on absence.
tags: [scheduling, optimization, constraint-satisfaction, resource-allocation, csp, sports-school, tennis, grouping, algorithm]
related_skills: [supergroup-team-protocol]
---

# Constraint-Based Scheduling Optimization

## When to use this skill

The user describes a scenario where:
- Multiple **entities** (students, staff, customers) need to be **grouped** or **scheduled**
- Multiple **resources** (rooms, courts, time slots) are limited
- Multiple **constraints** interact (level, weather, preference, compatibility)
- Human decision-making is **slow, tiring, or suboptimal** due to combinatorial complexity
- The goal is to **optimize** (find best arrangement) not just schedule (find any arrangement)

**Examples that trigger this skill:**
- Tennis/football/sports school: "100 students, 4 levels, 18 courts, weather, surface preference, who plays well together"
- Classroom scheduling: "20 groups, 10 rooms, 8 time slots, teacher preferences, subject requirements"
- Shift planning: "15 staff, 3 shifts, availability, skills, legal rest requirements"
- Event/resource allocation: "multiple venues, attendee groups, equipment needs, logistics"

## Core concept: Constraint Satisfaction Problem (CSP)

The problem decomposes into:

### 1. Entities (what we're scheduling)
- Students / staff / customers
- Each has **attributes**: level, preferences, constraints
- Each has **relationships**: compatibility with others

### 2. Resources (what we're scheduling onto)
- Courts / rooms / time slots / equipment
- Each has **capabilities**: surface type, capacity, indoor/outdoor
- Each has **availability**: when free, when booked

### 3. Constraints (rules that must be satisfied)
- **Hard constraints** (must be met, or solution invalid):
  - Same-level students in same group
  - No double-booking of resources
  - Minimum/maximum group size
  
- **Soft constraints** (optimize for best result):
  - Player compatibility (prefer well-matched partners)
  - Weather preference (indoor for sun-sensitive)
  - Surface preference (hard/clay/grass)
  - Proximity of related resources (close courts for shared coaching)

### 4. Optimization function (what "best" means)

Weighted scoring:
```
score = w₁·level_match + w₂·compatibility + w₃·weather_fit + w₄·surface_preference - w₅·walking_distance
```

The solver tries to **maximize total score** across all groups/slots.

## Implementation approach

Rather than brute-force search (which explodes combinatorially), use:

### Option A: Constraint propagation + backtracking (recommended for <100 entities)

```python
# Pseudocode
entities = load_students_with_attributes()
resources = load_courts_with_properties()
constraints = load_rules()

def solve(assigned, remaining):
    if not remaining:
        return score(assigned)  # base case
    
    # Pick most constrained entity first
    entity = select_most_constrained(remaining, resources)
    
    for resource in sorted_resources(entity, resources):
        if all_hard_constraints_satisfied(entity, resource):
            new_assignment = assign(entity, resource)
            result = solve(new_assignment, remaining - {entity})
            if result:
                return result
    
    return None  # backtrack
```

### Option B: Linear programming / OR-Tools (for 500+ entities)

Google OR-Tools, OptaPlanner, or custom MILP formulation. Handles large-scale problems. Integrates with Python.

### Option C: Score-based greedy with random restarts (pragmatic)

```python
best_score = 0
best_solution = None
for _ in range(100):  # random restarts
    solution = greedy_assign(shuffle(entities))
    solution = local_improve(solution)  # swap entities to improve
    if score(solution) > best_score:
        best_score, best_solution = score(solution), solution
```

## Data model (tennis school example)

### Students
```yaml
id: 101
name: "Иван П."
level: 2  # 1-4
compatible_with: [103, 107, 112]  # student IDs who pair well
surface_preference: "hard"  # hard/clay/grass/any
weather_sensitive: true  # needs shade/indoor in sun
played_with_recently: [105]  # avoid repeat same partners
```

### Courts
```yaml
id: A3
name: "Корт А3"
surface: "hard"  # hard/clay/grass
indoor: true
position: {x: 15, y: 30}  # coordinates on club map
max_capacity: 4  # max students per court
```

### Time slots
```yaml
day: "Wednesday"
time: "16:00"
duration: 60  # minutes
courts_available: [A1, A3, B2, C1]
weather: "sunny, 28°C"  # from API or manual input
```

### Schedule output
```yaml
slot_1:
  court: A3  # indoor hard court
  time: "16:00-17:00"
  students: [101, 103, 112]  # level 2, compatible
  note: "Indoor recommended — sunny, 28°C"
```

## Integration with existing systems

### Scenario A: CRM has API
- Read: students, levels, bookings from CRM (e.g. AppEvent, Yonote, custom)
- AI optimizes grouping
- Write: proposed schedule back to CRM
- Coach: approves with one click

### Scenario B: No API (booking system screenshots)
- Export schedule as table/screenshot
- AI reads via vision_analyze
- AI returns optimized grouping as text/table
- Coach manually applies

### Scenario C: Custom system
- Built as Python backend + SQLite/PostgreSQL
- Telegram bot interface for coach
- AI agent runs optimization daily

## Typical pitfalls

### 1. Over-engineering the solver
Start with greedy + random restarts (Option C). Only move to OR-Tools if greedy fails (test with 10+ random seeds first).

### 2. Ignoring cold-start data
If compatibility matrix is empty, start with "same level = compatible". Override pairs manually. Learn from coach corrections.

### 3. Forgetting to handle absences
The scheduler should:
- Detect absences (from booking system or manual input)
- Re-run optimization for affected groups only (not whole schedule)
- Suggest substitutes of same level

### 4. Weather integration limits
Weather API data is only available 1-2 days ahead. For longer-term scheduling, use seasonal defaults (summer = check weather, winter = assume indoor).

### 5. Coach override priority
Always allow manual override. The AI outputs **suggestions**, not mandates. Store override feedback to improve future suggestions.

## Verification checklist

- [ ] All entities have required attributes (level, preferences)
- [ ] All resources have capability metadata (surface, indoor/outdoor)
- [ ] Hard constraints are validated before optimization
- [ ] Soft constraints have explicit weights (sum = 1.0)
- [ ] Solver handles empty/partial data gracefully
- [ ] Schedule output is human-readable (not just algorithm format)
- [ ] Substitution works for last-minute absences
- [ ] Coach can override any AI suggestion and feedback is stored
- [ ] Performance: < 10 seconds for < 100 entities

## See also

- `references/tennis-school-case-study.md` — полный разбор задачи Михаила: 100 учеников, 18 кортов, 4 уровня, совместимость, погода, система бронирования
- `supergroup-team-protocol` -> `references/business-analysis-pipeline.md` — анализ перед началом разработки (Scout → RLM → решение)
