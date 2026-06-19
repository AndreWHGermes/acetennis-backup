#!/usr/bin/env python3
"""Quick HTTP server for prototyping. Run from your project directory."""
import http.server
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
DIR = sys.argv[2] if len(sys.argv) > 2 else "."

handler = http.server.SimpleHTTPRequestHandler
handler.extensions_map = {
    '.html': 'text/html;charset=utf-8',
    '.css': 'text/css;charset=utf-8',
    '.js': 'application/javascript;charset=utf-8',
    '': 'application/octet-stream',
}

httpd = http.server.HTTPServer(("127.0.0.1", PORT), handler)
print(f"Serving {DIR} at http://127.0.0.1:{PORT}")
httpd.serve_forever()
