# Multi-Router Callback Conflict Resolution in aiogram 3.x

## Problem

When your bot has multiple routers (e.g. `common.py` and `survey.py`), both can define handlers for the same `callback_data` value:

```python
# In common.py:
@router.callback_query(F.data == "view_drawing")
async def cb_view_drawing(...):
    ...

# In survey.py:
@router.callback_query(F.data == "view_drawing")
async def cb_view_drawing(...):
    ...
```

Aiogram processes routers **in registration order** (`dp.include_router(common.router)` first). The first handler to match the callback_data FIRES. The second is **silently dead code** — never called, no error, no warning.

## Symptoms

- User presses a button → nothing happens (or wrong thing happens)
- No errors in bot logs
- The "wrong" handler is the one in the earlier-registered router

## Root Cause

Aiogram's `Dispatcher` calls `router.propagate_event()` on each registered router in order. The first router whose handler matches wins. There's no merging or dedup across routers.

## Resolution

### Option A: Keep callback_data unique to one router

Choose ONE router to own each `callback_data` value. Delete the duplicate from the other router.

Example: keep `view_drawing` ONLY in `survey.py` (where the full logic lives), remove it from `common.py`.

### Option B: Use StateFilter

When a handler only applies in a specific FSM state, add that filter:

```python
@router.callback_query(StateFilter(StairStates.waiting_confirm), F.data == "view_drawing")
```

This prevents it from matching when the user is in a different state, allowing the other router's handler to catch it there. But it can still conflict if both handlers have the same StateFilter.

### Option C: Route through a single dispatcher-owner

Put all inline callback handlers in one file and import them, rather than splitting by feature. Not recommended for large bots.

## Best Practice

1. Keep `common.py` for: `/start`, `/help`, `/cancel`, **reply-keyboard buttons** (no callback_data)
2. Keep feature-specific inline callbacks in their feature file
3. Never define the same `callback_data` string in two different routers
4. Test by pressing every button after deployment
