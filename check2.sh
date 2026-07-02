#!/bin/bash
cat /tmp/sess_1a0e2de7fba849ac33f11d4ca7675dc5 2>/dev/null || echo "session file not found"
echo ""
echo "=== check htaccess ==="
cat /var/www/html/start/api/.htaccess
echo ""
echo "=== check api headers ==="
curl -s -D - -b /tmp/cook3.txt http://localhost/start/api/sections.php 2>&1 | head -20
