#!/bin/bash
# Test admin login + API access
rm -f /tmp/cookies2.txt

# Login
curl -s -L -D - -c /tmp/cookies2.txt -b /tmp/cookies2.txt \
  -X POST --data-urlencode "password=admin|@ceTenn1s" \
  http://localhost/start/admin.php 2>&1 | head -5

echo "====="

# Access API
curl -s -b /tmp/cookies2.txt http://localhost/start/api/sections.php 2>&1 | head -20

echo "====="
cat /tmp/cookies2.txt
