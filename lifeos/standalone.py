#!/usr/bin/env python3
import http.server, os, json

PORT = 7777
DIR = '/opt/lifeos-static'

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DIR, **kw)
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'ok'}).encode()); return
        super().do_GET()
    def log_message(self, *a): pass

http.server.HTTPServer(('0.0.0.0', PORT), H).serve_forever()
