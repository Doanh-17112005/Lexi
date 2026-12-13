"""Static Flutter Web server for local testing with strict no-cache headers."""

from __future__ import annotations

import functools
import http.server
import mimetypes
import pathlib
import socketserver
import sys

ROOT_DIR = pathlib.Path(r"D:\LexiLingo\LexiLingo\flutter-app\build\web")
HOST = "127.0.0.1"
PORT = 5174

mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("application/json", ".json")
mimetypes.add_type("audio/wav", ".wav")


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static files with strict no-cache headers so updates load immediately."""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format: str, *args: object) -> None:
        return


class ReusableThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    if not ROOT_DIR.exists():
        print(f"ERROR: build directory does not exist: {ROOT_DIR}", file=sys.stderr)
        sys.exit(1)
    handler = functools.partial(NoCacheHandler, directory=str(ROOT_DIR))
    with ReusableThreadingHTTPServer((HOST, PORT), handler) as httpd:
        print(f"Serving {ROOT_DIR} at http://{HOST}:{PORT} with no-cache headers", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
