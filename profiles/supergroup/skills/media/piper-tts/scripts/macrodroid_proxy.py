#!/usr/bin/env python3
"""
MacroDroid Voice Proxy Server

Receives GET requests from MacroDroid on Android (via HTTP action),
forwards the dictated text to Hermes via Telegram Bot API.

Usage:
  uv run python3 macrodroid_proxy.py
  
MacroDroid config:
  - Action: HTTP request (GET)
  - URL: http://<server-ip>:5555/send?text=<dictated>
  
For external access behind Nginx:
  server { listen 8083; location / { proxy_pass http://127.0.0.1:5555; } }
"""

from flask import Flask, request
import requests

# === CONFIGURE THESE ===
BOT_TOKEN="***"    # Telegram bot token (from @BotFather)
MY_CHAT_ID = 0       # Your Telegram chat ID (get from @userinfobot)
PORT = 5555          # Local port to listen on
# =======================

app = Flask(__name__)

@app.route('/send')
def send_message():
    text = request.args.get('text', '')
    if not text:
        return 'no text', 400
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(url, json={
        "chat_id": MY_CHAT_ID,
        "text": f"🎤 {text}"
    })
    return f"ok: {resp.status_code}"

@app.route('/health')
def health():
    return 'ok'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT, debug=False)
