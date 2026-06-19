# Dual-Gateway Setup Failure — 2026-06-10

## Attempted Configuration

Two gateways on one profile (default):
- Gateway 1: port 8642, @GermesMCP_bot (8751...) — personal DM
- Gateway 2: port 8643, new bot (8769...) — supergroup

Changes made to `profiles/supergroup/config.yaml`:
- `bot_token: 8769375156:AA...IBU` (new bot)
- `port: 8643`

## Failure Symptoms

Gateway 2 starts up, then immediately exits with:
```
ERROR gateway.platforms.base: [Telegram] Telegram bot token already in use (PID 136).
```

PID 136 is the DEFAULT gateway (running with `--no-supervise`, no `-p` flag).

## Root Cause

The supergroup gateway (`hermes -p supergroup gateway run`) loads config from the **supergroup profile** (`/opt/data/profiles/supergroup/config.yaml`), but still detects the default gateway's token on the same machine. The check isn't just for the SAME token — it's a system-wide check for any active Hermes gateway process that Telegram considers "in use."

The error "already in use (PID 136)" shows the DEFAULT gateway process (PID 136) is holding the Telegram connection. When supergroup gateway starts, Hermes detects an active gateway process on the same machine and refuses to start a second one.

**Key insight:** Hermes uses a PID-based guard, not a per-token guard. As long as ANY Hermes gateway process is running on this machine, a second gateway process refuses to start — regardless of whether they use different bots/tokens.

From `gateway.platforms.base` error handler: the platform base checks for existing gateway processes before opening a new Telegram connection. This is a deliberate safety mechanism to prevent double-getUpdates / webhook conflicts.

## Workarounds Considered

1. **Single gateway with `allowed_chats`** — one bot serving both DM and group. The gateway already handles multi-topic via session keys. Only sequential processing (queue), but no message loss. This is the simplest approach.

2. **Dual-gateway via s6 service re-order** — stop default, start supergroup, restart default. But s6 auto-restarts the default gateway immediately, re-creating the conflict.

3. **Dual-gateway on separate machines** — not applicable (single LXC container).

## Resolution

At this point (end of session), dual-gateway was NOT resolved. The user paused the project. The recommended path when returning:

**Option A (simplest):** Keep single gateway. The gateway processes messages sequentially — no loss, just queue. For 4-5 users, this is sufficient. If a user's message wasn't answered, it was likely an `allowed_user_ids` filter issue, not queue order.

**Option B (dual-gateway):** Need to investigate if Hermes explicitly prevents two gateway processes regardless of profile/config, or if the check can be bypassed. Try:
1. Verify both processes use DIFFERENT profile dirs (`-p supergroup` vs default)
2. Check if `HERMES_S6_SUPERVISED_CHILD=1` env var changes the PID guard
3. Try stopping default gateway first, starting supergroup, then starting default on the second port
4. As last resort: modify `gateway.platforms.base` to remove the PID check (risky — may cause Telegram 409 errors)
