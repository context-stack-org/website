"""Verify docs metadata retention and every listed assistant discovery address."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from build_docs import PAGES

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / ".github/docs-source"
HOST = "context-stack.org"


class Head(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.meta = {}
        self.links = set()
        self.feed(html.split("</head>", 1)[0])

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "meta":
            for key in ("name", "property", "charset"):
                if key in attrs:
                    name = "charset" if key == "charset" else attrs[key]
                    self.meta[f"{key}:{name}"] = attrs.get("content", attrs[key])
        if tag == "link" and "rel" in attrs:
            self.links.add((attrs["rel"], attrs.get("type", ""), attrs.get("sizes", "")))


def check_keys(actual, required, field):
    if isinstance(required, dict):
        for key in required:
            assert key in actual, (field, key)
            check_keys(actual[key], required[key], f"{field}.{key}")
    elif isinstance(required, list):
        assert len(actual) >= len(required), field
        for position, subfield in enumerate(required):
            check_keys(actual[position], subfield, f"{field}[{position}]")


def check_metadata():
    legacy = json.loads((SOURCE / "legacy-metadata.json").read_text(encoding="utf-8"))
    pages = sorted((ROOT / "docs").glob("*.html"), key=Path.as_posix)
    assert {path.stem for path in pages} == {"index", *(slug for _, slug, _, _ in PAGES)}
    for path in pages:
        html = path.read_text(encoding="utf-8")
        head = Head(html)
        prior = legacy.get(path.stem, {})
        assert set(prior.get("requiredMeta", [])) <= head.meta.keys(), path
        assert {tuple(item) for item in prior.get("requiredLinks", [])} <= head.links, path
        assert head.meta["name:robots"] == "index,follow,max-snippet:-1,max-image-preview:large", path
        for key in ("property:og:image", "name:twitter:image"):
            assert head.meta[key] == f"https://{HOST}/assets/og-image.png", path
        for name in ("title", "description"):
            assert head.meta[f"property:og:{name}"] == head.meta[f"name:twitter:{name}"], path
        schema, *additional = [
            json.loads(value) for value in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        ]
        check_keys(schema, prior.get("requiredArticle", {}), path.stem)
        assert additional == prior.get("additionalStructuredData", []), path
        assert schema["inLanguage"] == "en" and schema["author"] and schema["license"], path
        assert "AARM is a Cloud Security Alliance standard, not a Context Stack standard." in schema["disambiguatingDescription"], path
    print(f"PASS metadata for {len(pages)} docs pages, including retained metadata on all four moved pages.")


def check_link(address, preview):
    url = urlsplit(address)
    if url.hostname == HOST:
        path = ROOT / url.path.lstrip("/")
        target = path / "index.html" if url.path.endswith("/") else path
        assert target.is_file() or (not path.suffix and path.with_suffix(".html").is_file()), address
        if not preview:
            return
        address = preview.rstrip("/") + url.path
    request = Request(address, headers={"User-Agent": "Context-Stack docs link check"})
    if url.hostname == "mcp.context-stack.org":
        request.data = json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "docs-link-check", "version": "1.0.0"}},
        }).encode()
        request.add_header("Content-Type", "application/json")
        request.add_header("Accept", "application/json, text/event-stream")
    with urlopen(request, timeout=20) as response:
        assert 200 <= response.status < 300, (address, response.status)
        if request.data:
            assert json.load(response)["result"]["protocolVersion"] == "2025-06-18", address


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", help="Local HTTP preview for same-site links")
    args = parser.parse_args()
    check_metadata()
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    links = sorted(set(re.findall(r"https://[^\s)]+", llms)))
    assert links
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(lambda address: check_link(address, args.preview), links))
    print(f"PASS all {len(links)} addresses in llms.txt.")


if __name__ == "__main__":
    main()
