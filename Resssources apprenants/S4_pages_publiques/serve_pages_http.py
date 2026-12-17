#!/usr/bin/env python3
import argparse, zipfile, mimetypes
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZIP = HERE/"match_s4_pages_publiques_html.zip"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/","/index.html"):
            with zipfile.ZipFile(ZIP) as z:
                pages = sorted([n for n in z.namelist() if n.endswith(".html")])
            links = "\n".join(f'<li><a href="/partners/{p}">{p}</a></li>' for p in pages)
            body = f"<!doctype html><html><body><h1>Annuaire public de partenaires</h1><ul>{links}</ul></body></html>".encode("utf-8")
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body); return
        if path.startswith("/partners/"):
            name = path.split("/")[-1]
            try:
                with zipfile.ZipFile(ZIP) as z:
                    body = z.read(name)
                self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body); return
            except KeyError:
                pass
        body=b"Not found"
        self.send_response(404); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)

if __name__ == "__main__":
    p=argparse.ArgumentParser(); p.add_argument("--host",default="127.0.0.1"); p.add_argument("--port",type=int,default=8082)
    a=p.parse_args()
    print(f"HAC MATCH public pages: http://{a.host}:{a.port}")
    ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()
