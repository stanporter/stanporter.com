#!/usr/bin/env python3
"""Local static server with clean URLs such as /privacy."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import os

ROOT = Path(__file__).resolve().parent.parent
CLEAN = {
    "/books": "/books.html",
    "/newsletter": "/newsletter.html",
    "/arc": "/arc.html",
    "/about": "/about.html",
    "/privacy": "/privacy.html",
    "/contact": "/contact.html",
}


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        raw = path.split("?", 1)[0].split("#", 1)[0]
        if raw in CLEAN:
            path = CLEAN[raw]
        elif raw.endswith("/") and raw[:-1] in CLEAN:
            path = CLEAN[raw[:-1]]
        return super().translate_path(path)

    def send_head(self):
        raw = self.path.split("?", 1)[0].split("#", 1)[0]
        translated = Path(self.translate_path(self.path))
        if not translated.exists() and raw not in CLEAN and raw != "/":
            body = (ROOT / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return None
        return super().send_head()

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=4173)
    parser.add_argument("--bind", default="127.0.0.1")
    args = parser.parse_args()
    os.chdir(ROOT)
    server = ThreadingHTTPServer((args.bind, args.port), Handler)
    print("Serving %s on http://%s:%s" % (ROOT, args.bind, args.port), flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
