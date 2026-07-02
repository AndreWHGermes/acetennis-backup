#!/usr/bin/env python3
"""Fixed CMS proxy: serves the fixed admin page, proxies API to Apache (172.17.0.1:8093)"""
import json, os, http.server, urllib.request, urllib.parse

APACHE = "http://172.17.0.1:8093"
ADMIN_FILE = os.path.join(os.path.dirname(__file__), 'public', 'index.html')

class FixedHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == '/' or path == '/index.html':
            # Serve the FIXED admin page
            if os.path.exists(ADMIN_FILE):
                self._serve_file(ADMIN_FILE)
            else:
                self._error("Admin page not found")
        elif path.startswith('/api/') or path.startswith('/output/') or path.startswith('/editor'):
            # Proxy to Apache on the host
            try:
                req = urllib.request.Request(APACHE + self.path)
                resp = urllib.request.urlopen(req, timeout=10)
                data = resp.read()
                self.send_response(resp.status)
                ct = resp.headers.get('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Type', ct)
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                self.end_headers()
                self.wfile.write(data)
            except Exception as e:
                self._error(str(e), 502)
        else:
            self._error("Not found", 404)
    
    def do_POST(self):
        self._proxy_request('POST')
    
    def do_PUT(self):
        self._proxy_request('PUT')
    
    def do_DELETE(self):
        self._proxy_request('DELETE')
    
    def _proxy_request(self, method):
        path = urllib.parse.urlparse(self.path).path
        if not path.startswith('/api/'):
            self._error("Not found", 404)
            return
        try:
            body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
            req = urllib.request.Request(
                APACHE + self.path,
                data=body,
                headers={'Content-Type': 'application/json'},
                method=method
            )
            resp = urllib.request.urlopen(req, timeout=10)
            data = resp.read()
            self.send_response(resp.status)
            ct = resp.headers.get('Content-Type', 'application/json')
            self.send_header('Content-Type', ct)
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            self._error(str(e), 502)
    
    def _serve_file(self, path):
        with open(path, 'rb') as f:
            data = f.read()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.end_headers()
        self.wfile.write(data)
    
    def _error(self, msg, code=500):
        self.send_response(code)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(msg.encode())
    
    def log_message(self, fmt, *args):
        print(f"[FIXED] {args[0]} {args[1]} {args[2]}")

if __name__ == '__main__':
    port = 8096
    server = http.server.ThreadingHTTPServer(('0.0.0.0', port), FixedHandler)
    print(f"Fixed CMS proxy on http://0.0.0.0:{port} -> Apache {APACHE}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
