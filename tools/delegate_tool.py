"""
delegate_tool shim — Hermes subagent delegation with live status.

This module shadows the Hermes-core delegate_tool when /opt/data is on
sys.path (which the gateway ensures). It wraps delegate_task so every
subagent spawn gets a live timer in the Telegram chat with a cancel button.

All other symbols from the real delegate_tool are re-exported unchanged.
"""
import importlib
import logging
import sys

_log = logging.getLogger(__name__)

# ── Import the REAL delegate_tool from Hermes core ──
# We use importlib to bypass any namespace package shadowing.
# The real module lives at /opt/hermes/tools/delegate_tool.py
_HERMES_TOOLS = "/opt/hermes/tools"
if _HERMES_TOOLS not in sys.path:
    sys.path.insert(0, _HERMES_TOOLS)

_real_delegate_tool = importlib.import_module("delegate_tool")

# ── Re-export everything from the real module ──
# This makes the shim transparent — all existing code that does
# `from tools.delegate_tool import ...` continues to work.
__all__ = getattr(_real_delegate_tool, "__all__", [])
_globals = globals()
for _attr_name in dir(_real_delegate_tool):
    if _attr_name.startswith("_"):
        continue
    _globals[_attr_name] = getattr(_real_delegate_tool, _attr_name)

# ── Activate the delegation watcher ──
# This registers the cancel callback handler on the Telegram adapter
# and monkey-patches delegate_task for future calls.
try:
    from tools.delegation_watcher import get_watcher
    get_watcher()
    _log.info("Delegation watcher activated via delegate_tool shim")
except Exception:
    pass  # Not inside Hermes gateway — will activate lazily
