#!/usr/bin/env python3
"""
Gemini Vision Proxy — converts OpenAI-compatible vision requests to Gemini native API.
Run as a local HTTP server, then configure Hermes to use it as vision provider.

Usage:
  python3 gemini-vision-proxy.py

Config:
  GOOGLE_API_KEY — Gemini API key (default: from .env)
  VISION_MODEL — default model (default: gemini-2.5-flash-lite)
  PORT — listen port (default: 8643)
"""
import json, base64, os, sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError
import ssl

GEMINI_API_KEY = os.environ.get("GOOGLE_API_KEY", "AQ.Ab8RN6I_DrpPvBUMj6P0GeZ7p7pMpFZI9RDKluhEQ1UCubpWnA")
GEMINI_MODEL = os.environ.get("VISION_MODEL", "gemini-2.5-flash-lite")
PORT = int(os.environ.get("PORT", "8643"))

# Models to try in order (separate quota pools)
FALLBACK_MODELS = ["gemini-2.5-flash-lite", "gemini-2.5-flash"]


class ProxyHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path not in ("/chat/completions", "/v1/chat/completions", "/openai/chat/completions"):
            self.send_error(404)
            return

        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len)
        req = json.loads(body)

        messages = req.get("messages", [])
        requested_model = req.get("model", GEMINI_MODEL)

        # Convert OpenAI format to Gemini native format
        gemini_contents = []
        for msg in messages:
            role = msg.get("role", "")
            if role == "system":
                role = "user"
            elif role == "assistant":
                role = "model"

            content = msg.get("content", "")
            parts = []

            if isinstance(content, str):
                parts.append({"text": content})
            elif isinstance(content, list):
                for part in content:
                    if part.get("type") == "text":
                        parts.append({"text": part.get("text", "")})
                    elif part.get("type") == "image_url":
                        url = part.get("image_url", {}).get("url", "")
                        if url.startswith("data:"):
                            meta, data_part = url.split(",", 1)
                            mime = meta.split(":")[1].split(";")[0] if ";" in meta else "image/jpeg"
                            parts.append({"inline_data": {"mime_type": mime, "data": data_part}})
                        else:
                            try:
                                ctx = ssl.create_default_context()
                                img_resp = urlopen(url, context=ctx, timeout=10)
                                img_data = img_resp.read()
                                img_b64 = base64.b64encode(img_data).decode()
                                mime = img_resp.headers.get("Content-Type", "image/jpeg")
                                parts.append({"inline_data": {"mime_type": mime, "data": img_b64}})
                            except Exception as e:
                                parts.append({"text": f"[Image download failed: {e}]"})

            if parts:
                gemini_contents.append({"parts": parts, "role": role})

        last_error = None
        models_to_try = [requested_model] + [m for m in FALLBACK_MODELS if m != requested_model]
        ctx = ssl.create_default_context()

        for try_model in models_to_try:
            for retry in range(3):
                try:
                    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{try_model}:generateContent?key={GEMINI_API_KEY}"
                    gemini_payload = {"contents": gemini_contents}
                    data = json.dumps(gemini_payload).encode()

                    req = Request(api_url, data=data, headers={"Content-Type": "application/json"})
                    gresp = urlopen(req, context=ctx, timeout=30)
                    result = json.loads(gresp.read())

                    candidates = result.get("candidates", [])
                    if not candidates:
                        block_reason = result.get("promptFeedback", {}).get("blockReason", "")
                        text = f"[Content blocked: {block_reason}]" if block_reason else ""
                    else:
                        candidate = candidates[0]
                        parts_list = candidate.get("content", {}).get("parts", [])
                        text = "".join(p.get("text", "") for p in parts_list)

                    openai_resp = {
                        "choices": [{
                            "index": 0,
                            "message": {"role": "assistant", "content": text},
                            "finish_reason": "stop"
                        }]
                    }

                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps(openai_resp).encode())
                    return

                except HTTPError as e:
                    err_body = e.read().decode()
                    try:
                        err_msg = json.dumps(json.loads(err_body), ensure_ascii=False)[:200]
                    except:
                        err_msg = err_body[:200]
                    last_error = f"{try_model}: HTTP {e.code} - {err_msg}"
                    sys.stderr.write(f"[VISION PROXY] {try_model}: HTTP {e.code} - {err_msg[:100]}\n")
                    if e.code != 503:
                        break  # non-retryable, try next model
                    if retry < 2:
                        import time
                        time.sleep(2 ** retry)
                    continue
                except Exception as e:
                    last_error = f"{try_model}: {str(e)[:200]}"
                    sys.stderr.write(f"[VISION PROXY] {try_model}: {str(e)[:100]}\n")
                    if retry < 2:
                        import time
                        time.sleep(2 ** retry)
                    continue

        self.send_response(503)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({
            "error": {"message": f"All models failed. Last: {last_error}", "type": "server_error"}
        }).encode())

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", PORT), ProxyHandler)
    print(f"Gemini Vision Proxy on http://127.0.0.1:{PORT}")
    print(f"Default: {GEMINI_MODEL}, Fallbacks: {FALLBACK_MODELS}")
    server.serve_forever()
