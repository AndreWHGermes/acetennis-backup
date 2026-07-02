#!/bin/bash
# Check session files
ls -la /tmp/sess_*
echo "====="
cat /tmp/sess_a4a5e373cf78bb31640cb038070c0ee6 2>/dev/null || echo "not found"
echo "====="
php -r 'echo "tmp writable: " . (is_writable("/tmp") ? "yes" : "no") . "\n";'
