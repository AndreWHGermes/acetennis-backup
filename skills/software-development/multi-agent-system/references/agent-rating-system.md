# Agent Rating & Self-Improvement System

Created: 2026-06-24
Scope: All 13 agents in the business-machine multi-agent system

## Data Files

| Path | Content |
|---|---|
| `/opt/data/state/agent_ratings.json` | Per-agent metrics (critic_avg, efficiency, quality_composite, consecutive_low, last_10_scores) |
| `/opt/data/state/feedback_history.json` | All user feedback by chain |
| `/opt/data/state/weight_history.json` | Voting sessions: query, intent, agent weights, selected chain, critic/user scores |
| `/opt/data/tools/rating-system.py` | CLI tool — all rating and weight operations |
| `/opt/data/tools/priority-vote.py` | TF-IDF voting, also records sessions to weight_history.json |

## Schema (agent_ratings.json)

```json
{
  "meta": {
    "version": "1.0",
    "ema_alpha": {"critic": 0.2, "user": 0.1, "quality": 0.15},
    "thresholds": {
      "self_referral_critic": 5.0,
      "self_referral_user": 3.0,
      "self_referral_consecutive": 2,
      "excellent": 8.5, "good": 7.0, "acceptable": 5.0, "poor": 3.0
    }
  },
  "agents": {
    "designer": {
      "name": "Designer",
      "emoji": "🎨",
      "level": 1,
      "metrics": {
        "critic_avg": 7.5,
        "critic_scores": [{"score": 8.5, "context": "...", "timestamp": "..."}],
        "user_contrib_avg": 4.0,
        "efficiency": 7.0,
        "quality_composite": 7.5,
        "total_tasks": 3,
        "consecutive_low": 0,
        "last_10_scores": [8.5, 7.0, ...]
      }
    }
  }
}
```

## EMA Formulas

```python
# Critic score update (faster — individual task feedback)
critic_avg_new = critic_avg_old + 0.2 × (score - critic_avg_old)

# User score update for chains (slower — less data)
chain_rating_new = chain_rating_old + 0.1 × (user_score - chain_rating_old)

# Quality composite (mixed)
quality_composite_new = quality_composite_old + 0.15 × (
    (critic_score × 0.6 + efficiency × 0.4) - quality_composite_old
)
```

## Thresholds

| Field | Value | Effect |
|---|---|---|
| self_referral_critic | 5.0 | If quality_composite < 5.0 → agent must self-refer |
| self_referral_consecutive | 2 | 2+ consecutive low scores → self-referral |
| excellent | 8.5 | Agent performing at peak |
| good | 7.0 | Healthy |
| acceptable | 5.0 | Needs attention |
| poor | 3.0 | Critical — immediate self-referral |

## Self-Referral Protocol

Every agent has this block in their SOUL.md. Steps:

1. Read own rating: `rating-system.py --agent <id> --action get`
2. Check fields: `quality_composite`, `consecutive_low`, `need_self_referral`
3. If triggered → compose a targeted request to Scout (goal + topic)
4. Scout returns: frameworks, examples, checklists for the specific weak area
5. Agent studies and applies in next response

This is NOT failure — it's the core learning loop. Low scores are signal, not blame.

## Weight Learning

Each voting session is recorded in weight_history.json. After N sessions with feedback:

- `analyze_weight_performance()` compares assigned TF-IDF weights vs actual critic scores
- If an agent gets high weight but low critic scores → **overweight** → correction = -0.15
- If an agent gets low weight but high critic scores → **underweight** → correction = +0.15
- `get_adjusted_weights()` applies these corrections to raw TF-IDF weights
- Meta-Agent reviews the analysis and may adjust keywords or default pipelines

## CLI Reference

```bash
# Agent reads own rating
rating-system --agent designer --action get

# Critic records score for a specific execution
rating-system --agent copywriter --action critic_score --score 8.5 --context "текст лендинга"

# User rates a completed chain
rating-system --chain generic_website --action user_score --score 4

# Check if self-referral is needed
rating-system --agent designer --action check_self_referral

# Record a voting session (called by priority-vote.py)
rating-system --action record_voting --query "..." --intent-type website --intent-goal sales \
  --weights '{"growth-agent": 100, "designer": 82.6}' --chain generic_website --lead growth-agent

# Add critic or user score to a voting session
rating-system --action add_critic_vote --vote-id vote_0001 --agent designer --score 8.5
rating-system --action add_user_vote --vote-id vote_0001 --score 4

# Analyze weight performance for a task type
rating-system --action analyze_weights --intent-type website --json

# Full weight report
rating-system --action weight_report --json
```
