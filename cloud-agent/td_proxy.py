#!/usr/bin/env python3
"""Прокси-сервер: Claude Code → TokenDance (claude-opus-4-6) v2

Фильтрует поля, которые TokenDance не принимает (context_management и др.)
"""

import json
import os
import ssl
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

TD_KEY_FILE = "/opt/data/.td_key"
TD_BASE_URL = "https://token.eastai.com/v1"
PROXY_HOST = "127.0.0.1"
PROXY_PORT = 8765

with open(TD_KEY_FILE) as f:
    TD_KEY = f.read().strip()

SSL_CTX = ssl.create_default_context()

# Поля, которые TokenDance не принимает
STRIP_FIELDS = {"context_management", "tool_choice", "thinking", "store", "metadata"}

def clean_request(body_dict):
    """Удаляет поля, несовместимые с TokenDance."""
    cleaned = {k: v for k, v in body_dict.items() if k not in STRIP_FIELDS}
    # Обязательно отключаем streaming для --print режима
    cleaned["stream"] = False
    # Убираем tool_choice если оно auto/any
    return cleaned


class TDProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/v1/models":
            url = f"{TD_BASE_URL}/models"
            req = urllib.request.Request(url, headers={
                "Authorization": f"Bearer {TD_KEY}",
                "anthropic-version": "2023-06-01"
            })
            try:
                resp = urllib.request.urlopen(req, timeout=30, context=SSL_CTX)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(resp.read())
            except Exception as e:
                self._error(502, str(e))
        else:
            self._error(404, "Not found")

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/v1/messages":
            content_len = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_len) if content_len else b""
            
            try:
                req_data = json.loads(body)
            except json.JSONDecodeError:
                req_data = {}
            
            # Фильтруем лишние поля
            cleaned = clean_request(req_data)
            
            # Отправляем на TokenDance
            url = f"{TD_BASE_URL}/messages"
            headers = {
                "Authorization": f"Bearer {TD_KEY}",
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            req = urllib.request.Request(
                url,
                data=json.dumps(cleaned).encode(),
                headers=headers,
                method="POST"
            )
            
            try:
                resp = urllib.request.urlopen(req, timeout=300, context=SSL_CTX)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(resp.read())
            except urllib.error.HTTPError as e:
                err_body = e.read().decode()
                self._error(e.code, err_body)
            except Exception as e:
                self._error(502, str(e))
        else:
            self._error(404, "Not found")

    def _error(self, code, msg):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"error": str(msg)}).encode())

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer((PROXY_HOST, PROXY_PORT), TDProxyHandler)
    print(f"✅ TD Proxy v2 on :{PROXY_PORT} → {TD_BASE_URL}")
    server.serve_forever()
