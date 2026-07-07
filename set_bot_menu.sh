#!/bin/bash
TOKEN=$(cat /opt/data/lifeos/bot_token.txt | tr -d '\n\r')
echo "Setting menu button..."
curl -s -X POST "https://api.telegram.org/bot${TOKEN}/setChatMenuButton" \
  -H "Content-Type: application/json" \
  -d '{"menu_button":{"type":"web_app","text":"🌿 LifeOS","web_app":{"url":"https://lifeos.91.132.57.16.nip.io/lifeos/"}}}'
echo ""
echo "---"
curl -s "https://api.telegram.org/bot${TOKEN}/getChatMenuButton"
