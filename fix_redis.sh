#!/bin/bash
cd /opt/bormostats
FULL_PW=$(grep -oP '(?<=redis://:)[^@]+(?=@redis)' .env)
echo "Extracted: [$FULL_PW]"
# Replace line 21
sed -i "21s/^REDIS_PASSWORD=.*$/REDIS_PASSWORD=$FULL_PW/" .env
grep '^REDIS_PASSWORD' .env
