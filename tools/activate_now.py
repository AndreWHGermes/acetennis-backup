#!/usr/bin/env python3
"""Activate delegation_watcher from within the gateway process."""
import sys
sys.path.insert(0, "/opt/data/tools")
sys.path.insert(0, "/opt/data")

# Import the module. The retry thread will find the gateway runner 
# and register the cancel handler + patch delegate_task.
from delegation_watcher import DelegationWatcher, get_watcher, handle_cancel_callback, _register_cancel_handler

# Force register the cancel handler (runs retry in background)
w = get_watcher()

print("WATCHER_ACTIVATED")
