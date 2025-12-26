#!/usr/bin/env python3
"""Minimal web server using Python stdlib.

Serves the UI at / and static files under /static/. Implements a small JSON
API at POST /summarize that proxies to your existing `fetch_transcript` and
`summarize_text` functions (no external dependencies required).

Run: python simple_server.py
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
import json
import os
import io
import sys

from summarizer import fetch_transcript, summarize_text

ROOT = os.path.dirname(__file__)
TEMPLATE_DIR = os.path.join(ROOT, "templates")
STATIC_DIR = os.path.join(ROOT, "static")

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", 5000))


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/":
            self.serve_file(os.path.join(TEMPLATE_DIR, "index.html"), "text/html")
            return

        if path.startswith("/static/"):
            # Map /static/... to the static directory
            rel = path[len("/static/"):]
            fp = os.path.join(STATIC_DIR, rel)
            if os.path.isfile(fp):
                # Let the parent serve the file with the correct mimetype
                self.serve_file(fp)
                return
            else:
                self.send_error(404, "Not found")
                return

        if path == "/health":
            # Simple health check: attempt to call summarize_text with a tiny input
            try:
                _ = summarize_text("test", summary_type="short")
                self.respond_json({"ok": True, "note": "OpenAI client reachable"})
            except Exception as e:
                self.respond_json({"ok": False, "error": str(e)}, status=500)
            return

        self.send_error(404, "Not found")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/summarize":
            self.handle_summarize()
            return

        self.send_error(404, "Not found")

    def handle_summarize(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length > 2_000_000:  # protect from huge requests
            self.send_error(413, "Payload too large")
            return

        raw = self.rfile.read(content_length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            self.send_error(400, "Invalid JSON")
            return

        url = data.get("url")
        summary_type = data.get("summary_type", "short")
        if not url:
            self.respond_json({"error": "Missing 'url' field"}, status=400)
            return

        if summary_type not in ("short", "detailed"):
            self.respond_json({"error": "summary_type must be 'short' or 'detailed'"}, status=400)
            return

        try:
            transcript = fetch_transcript(url)
        except ValueError as e:
            self.respond_json({"error": f"Invalid URL: {e}"}, status=400)
            return
        except Exception as e:
            self.respond_json({"error": f"Failed to fetch transcript: {e}"}, status=400)
            return

        try:
            summary = summarize_text(transcript, summary_type=summary_type)
        except Exception as e:
            # Return 500 for summarization failures (e.g., OpenAI errors)
            self.respond_json({"error": f"Failed to summarize: {e}"}, status=500)
            return

        self.respond_json({"summary": summary}, status=200)

    def serve_file(self, path, content_type=None):
        try:
            with open(path, "rb") as f:
                content = f.read()
        except FileNotFoundError:
            self.send_error(404, "Not found")
            return

        if content_type is None:
            content_type = self.guess_type(path)

        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def respond_json(self, obj, status=200):
        data = json.dumps(obj, ensure_ascii=False, indent=None).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def run():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Serving on http://{HOST}:{PORT} (no external deps required)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down")
        server.server_close()


if __name__ == "__main__":
    run()
