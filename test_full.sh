#!/bin/bash
# Direct test of admin login + API
rm -f /tmp/cook3.txt /tmp/cook3_out.txt

# Step 1: Login - post password and get session
echo "=== Step 1: Login ==="
curl -s -D /tmp/cook3_headers.txt -c /tmp/cook3.txt \
  -X POST --data-urlencode "password=admin|@ceTenn1s" \
  http://localhost/start/admin.php 2>&1
echo ""

# Step 2: Follow redirect to admin.php (authenticated)
echo "=== Step 2: Authenticated page ==="
curl -s -b /tmp/cook3.txt http://localhost/start/admin.php 2>&1 | grep -o '<title>.*</title>'
echo ""

# Step 3: Access API
echo "=== Step 3: API call ==="
curl -s -b /tmp/cook3.txt http://localhost/start/api/sections.php 2>&1 | head -5
echo ""

# Step 4: Check session
echo "=== Step 4: Cookie ==="
cat /tmp/cook3.txt
