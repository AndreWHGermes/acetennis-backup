#!/usr/bin/env python3
"""Test that delegation_watcher can import inside Hermes gateway."""
import sys
sys.path.insert(0, "/opt/data/tools")
sys.path.insert(0, "/opt/data")

# Import watcher - this should register cancel handler and patch delegate_task
from delegation_watcher import get_watcher
w = get_watcher()

# Try to verify gateway runner access
try:
    from gateway.run import _gateway_runner_ref
    runner = _gateway_runner_ref()
    if runner:
        from gateway.config import Platform
        adapter = runner.adapters.get(Platform.TELEGRAM)
        if adapter:
            app = getattr(adapter, "_app", None)
            if app:
                print("CANCEL_HANDLER_READY")
            else:
                print("NO_APP")
        else:
            print("NO_ADAPTER")
    else:
        print("NO_RUNNER")
except ImportError as e:
    # Running outside gateway process
    print(f"IMPORT_FAIL:{e}")
except Exception as e:
    print(f"OTHER_ERR:{e}")

print("WATCHER_OK")
