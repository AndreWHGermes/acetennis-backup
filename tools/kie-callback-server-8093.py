#!/opt/hermes/.venv/bin/python3
"""
Kie.ai Callback Server — приём изображений от Kie.ai
Слушает на порту 9000 (внутренний порт контейнера)
Через Caddy reverse-proxy доступен снаружи на порту 8090

Callback URL: http://91.132.57.16:8090/kie-callback
"""

import json, os, time, threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from datetime import datetime

IMAGES_DIR = "/opt/data/images"
HOST = "0.0.0.0"
PORT = 8093
LOG_FILE = "/opt/data/logs/kie-callback.log"

os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)


def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


class CallbackHandler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "since": str(datetime.now())}).encode())
            return
        
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b"""
        <html><body>
        <h1>Kie Callback Server</h1>
        <p>Endpoint: POST /kie-callback</p>
        <p>Health: <a href="/health">/health</a></p>
        </body></html>
        """)
    
    def do_POST(self):
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len)
        
        try:
            data = json.loads(body)
            self.handle_callback(data)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
        except Exception as e:
            log(f"❌ Ошибка обработки callback: {e}")
            self.send_response(200)
            self.end_headers()
    
    def handle_callback(self, data):
        log(f"📩 Получен callback: {json.dumps(data, ensure_ascii=False)[:200]}")
        
        cb_type = data.get("data", {}).get("callbackType", "")
        items = data.get("data", {}).get("data", [])
        
        for item in items:
            model = item.get("model_name", "?")
            prompt = item.get("prompt", "")
            
            # Ищем URL изображения
            img_url = item.get("image_url", "") or item.get("url", "") or item.get("source_image_url", "")
            audio_url = item.get("audio_url", "") or item.get("stream_audio_url", "")
            
            if img_url and not audio_url:
                # Это изображение (без аудио)
                self.download_image(img_url, model, prompt)
            elif img_url and audio_url:
                log(f"  ⏭ Пропущено (с аудио): {model}")
    
    def download_image(self, url, model, prompt=""):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_prompt = "".join(c if c.isalnum() else "_" for c in prompt[:20]) or "image"
        filename = f"kie_{model.replace('/','_')}_{timestamp}.png"
        filepath = f"{IMAGES_DIR}/{filename}"
        
        try:
            req = Request(url, method="GET")
            req.add_header("User-Agent", "Mozilla/5.0")
            
            with urlopen(req, timeout=30) as resp:
                data = resp.read()
                if len(data) > 1000:
                    with open(filepath, "wb") as f:
                        f.write(data)
                    size_kb = len(data) / 1024
                    log(f"✅ СОХРАНЕНО: {filename} ({size_kb:.0f}KB) | model={model}")
                    log(f"   URL: {url}")
                    
                    # Сохраняем информацию о файле
                    meta = {
                        "filename": filename,
                        "model": model,
                        "prompt": prompt[:100],
                        "size_kb": round(size_kb, 1),
                        "url": url,
                        "timestamp": timestamp,
                        "source": f"kie_{model}"
                    }
                    meta_file = f"{IMAGES_DIR}/{filename}.json"
                    with open(meta_file, "w") as f:
                        json.dump(meta, f, indent=2, ensure_ascii=False)
                else:
                    log(f"⚠️ Файл слишком мал ({len(data)} bytes): {url[:60]}")
        except Exception as e:
            log(f"❌ Ошибка скачивания: {e}")


def main():
    server = HTTPServer((HOST, PORT), CallbackHandler)
    log(f"🚀 Kie Callback Server запущен на http://{HOST}:{PORT}")
    log(f"   Callback URL: http://91.132.57.16:8090/kie-callback")
    log(f"   Health check: http://localhost:9000/health")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("👋 Остановка сервера")
        server.shutdown()


if __name__ == "__main__":
    main()
