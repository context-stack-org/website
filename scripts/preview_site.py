"""Serve the local website with its production-style clean URLs."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REDIRECTS = {
    source: (target, int(code))
    for source, target, code in (line.split() for line in (ROOT / "_redirects").read_text().splitlines() if line)
}


class Preview(SimpleHTTPRequestHandler):
    def send_head(self):
        route = urlsplit(self.path).path
        if route in REDIRECTS:
            target, code = REDIRECTS[route]
            self.send_response(code)
            self.send_header("Location", target)
            self.end_headers()
            return None
        return super().send_head()

    def translate_path(self, path):
        file = Path(super().translate_path(path))
        if not file.exists() and not file.suffix and file.with_suffix(".html").is_file():
            return str(file.with_suffix(".html"))
        return str(file)

    def guess_type(self, path):
        file = Path(path)
        if ROOT / "manusmriti" / "ai" in file.parents and file.suffix in (".md", ".yaml"):
            return "text/plain; charset=utf-8"
        return super().guess_type(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=8000, type=int)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), partial(Preview, directory=str(ROOT))) as server:
        print(f"Preview at http://127.0.0.1:{args.port}/manusmriti/", flush=True)
        server.serve_forever()
