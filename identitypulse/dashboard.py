"""Read-only loopback dashboard for the local live assessment report."""
import argparse
import json
import time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = Path(__file__).with_name("dashboard.html")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report", default="private-output/report.json")
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    report = Path(args.report).resolve()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Host") not in (f"127.0.0.1:{args.port}", f"localhost:{args.port}"):
                self.send_error(403)
                return
            if self.path == "/":
                body = PAGE.read_bytes()
                mime = "text/html; charset=utf-8"
            elif self.path == "/api/report":
                try:
                    with report.open("rb") as f:
                        import os
                        modified = os.fstat(f.fileno()).st_mtime
                        data = json.load(f)
                    if data.get("mode") != "live-lab" or data.get("health") != "ok":
                        raise ValueError("Live report unavailable")
                    body = json.dumps({"report": data, "modified": modified, "age": max(0,time.time()-modified)}).encode()
                except (OSError, ValueError, AttributeError):
                    body = b'{"error":"Live report unavailable; start watch mode and check connectivity."}'
                mime = "application/json"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *args):
            pass
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"IdentityPulse dashboard: http://127.0.0.1:{args.port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    main()
