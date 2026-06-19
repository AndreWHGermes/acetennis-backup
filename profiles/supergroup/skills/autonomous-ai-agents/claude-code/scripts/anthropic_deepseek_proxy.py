#!/usr/bin/env python3
"""
Anthropic → OpenAI/DeepSeek Proxy (Simple, single-threaded)

Converts Anthropic-format POST /v1/messages requests to OpenAI-format
/chat/completions for any backend. Use when the Anthropic endpoint is
unavailable or blocked from the current network.

Usage:
    python3 anthropic_deepseek_proxy.py [PORT]
    # Default port: 8766

    # Then in another terminal:
    export ANTHROPIC_BASE_URL=http://localhost:8766
    claude -p "test"
"""
import json, sys
import urllib.request, urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler

DEEPSEEK_KEY = "sk-49e...01b1"
DEEPSEEK_API = "https://api.deepseek.com/chat/completions"

class ProxyHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_len = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_len)
            anthro_req = json.loads(body)
        except Exception as e:
            self.send_error(400, f"Bad request: {e}")
            return

        # Convert Anthropic format to OpenAI format
        openai_messages = []
        for msg in anthro_req.get("messages", []):
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if isinstance(content, list):
                text = " ".join(c.get("text", "") for c in content if c.get("type") == "text")
            else:
                text = content
            openai_messages.append({"role": role, "content": text})

        data = json.dumps({
            "model": "deepseek-chat",
            "messages": openai_messages,
            "max_tokens": anthro_req.get("max_tokens", 4096),
            "stream": False
        }).encode()

        req = urllib.request.Request(
            DEEPSEEK_API,
            data=data,
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {DEEPSEEK_KEY}"}
        )
        try:
            resp = urllib.request.urlopen(req, timeout=120)
            result = json.loads(resp.read().decode())
        except Exception as e:
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())
            return

        # Convert OpenAI response back to Anthropic format
        choice = result.get("choices", [{}])[0]
        msg = choice.get("message", {})
        anthro_resp = {
            "id": result.get("id", ""),
            "type": "message",
            "role": "assistant",
            "content": [{"type": "text", "text": msg.get("content", "")}],
            "model": "deepseek-chat",
            "stop_reason": "end_turn" if choice.get("finish_reason") == "stop" else choice.get("finish_reason"),
            "usage": {
                "input_tokens": result.get("usage", {}).get("prompt_tokens", 0),
                "output_tokens": result.get("usage", {}).get("completion_tokens", 0)
            }
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(anthro_resp).encode())

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status": "ok"}).encode())

    def log_message(self, fmt, *args):
        print(f"[{self.address_string()}] {fmt % args}")

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
server = HTTPServer(("0.0.0.0", PORT), ProxyHandler)
print(f"Proxy on :{PORT}")
sys.stdout.flush()
server.serve_forever()
