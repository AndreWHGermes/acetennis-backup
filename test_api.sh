#!/bin/bash
rm -f /tmp/cook4.txt

# Login 
curl -s -c /tmp/cook4.txt -X POST --data-urlencode "password=admin|@ceTenn1s" http://localhost/start/admin.php > /dev/null 2>&1

# Access API
echo "=== API sections ==="
curl -s -b /tmp/cook4.txt http://localhost/start/api/sections.php 2>&1 | head -5
echo ""

echo "=== API categories ==="
curl -s -b /tmp/cook4.txt http://localhost/start/api/categories.php 2>&1 | head -5
echo ""

echo "=== API config ==="
curl -s -b /tmp/cook4.txt http://localhost/start/api/config.php 2>&1 | head -5
