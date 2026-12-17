#!/usr/bin/env python3
import argparse, json
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE/"match_s3_portail_partenaires.json").read_text(encoding="utf-8"))

class Handler(BaseHTTPRequestHandler):
    def send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/health":
            return self.send_json({"status":"ok","service":"HAC MATCH partner portal mock"})
        if u.path == "/api/v1/events":
            try:
                offset = max(0, int(q.get("offset", ["0"])[0]))
                limit = min(200, max(1, int(q.get("limit", ["50"])[0])))
            except ValueError:
                return self.send_json({"error":"invalid pagination"}, 400)
            event_type = q.get("event_type", [None])[0]
            rows = DATA if not event_type else [x for x in DATA if x.get("event_type") == event_type]
            page = rows[offset:offset+limit]
            return self.send_json({
                "offset": offset, "limit": limit, "count": len(page),
                "total": len(rows), "items": page,
                "next_offset": offset + len(page) if offset + len(page) < len(rows) else None
            })
        if u.path.startswith("/api/v1/services/"):
            sid = u.path.rsplit("/",1)[-1]
            for e in reversed(DATA):
                if e.get("service",{}).get("id") == sid:
                    return self.send_json(e["service"])
            return self.send_json({"error":"service not found","service_id":sid},404)
        if u.path.startswith("/api/v1/partners/") and u.path.endswith("/services"):
            pid = u.path.split("/")[4]
            services = []
            seen = set()
            for e in DATA:
                if e.get("partner",{}).get("id") == pid:
                    s = e.get("service",{})
                    if s.get("id") not in seen:
                        seen.add(s.get("id")); services.append(s)
            return self.send_json({"partner_id":pid,"count":len(services),"items":services})
        return self.send_json({
            "error":"not found",
            "available":[
                "GET /health",
                "GET /api/v1/events?offset=0&limit=50",
                "GET /api/v1/events?event_type=service.updated&offset=0&limit=50",
                "GET /api/v1/services/{service_id}",
                "GET /api/v1/partners/{partner_id}/services"
            ]
        },404)

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8092)
    args = p.parse_args()
    print(f"HAC MATCH mock API: http://{args.host}:{args.port}")
    ThreadingHTTPServer((args.host,args.port), Handler).serve_forever()
