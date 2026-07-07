#!/bin/bash
# Run this to update the WB IP token in .env
# Usage: ./update_wb_token.sh "NEW_TOKEN_VALUE"
NEW_TOKEN="$1"
if [ ${#NEW_TOKEN} -lt 200 ]; then
  echo "Error: token too short"
  exit 1
fi
cd /opt/data/bormostats
# Keys to update
for key in WB_TOKEN_STATISTICS WB_STATISTICS_API_KEY WB_API_KEY WB_TOKEN_ANALYTICS WB_ACCOUNT_2_TOKEN; do
  sed -i "s|^${key}=.*|${key}=${NEW_TOKEN}|" .env
done
echo "Done. Tokens updated."
grep "^WB_" .env | head -8
