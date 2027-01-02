"""Check that publication dates follow changes to a page's own text."""
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import argparse
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ".github/docs-source/page-dates.json"
SITE = "https://context-stack.org"
LEGACY_ROUTES = {
    "/": "index.html",
    "/ai-governance-framework": "ai-governance-framework.html",
    "/repositories": "repositories.html",
    "/mcp/": "mcp/index.html",
    "/maintainer": "maintainer.html",
    "/hold-and-approve": "hold-and-approve.html",
    "/which-ai-problem": "which-ai-problem.html",
}
BLOCKS = {
    "address", "article", "aside", "blockquote", "br", "dd", "details", "div", "dl", "dt", "fieldset",
    "figcaption", "figure", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "li", "ol", "p", "pre", "section",
    "summary", "table", "tbody", "td", "th", "thead", "tr", "ul",
}


class PageText(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.text = []
        self.skipped = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if self.skipped:
            return
        if tag in {"footer", "style", "script", "svg", "template"}:
            self.skipped = tag
        elif tag in BLOCKS:
            self.text.append(" ")

    def handle_endtag(self, tag):
        if tag == self.skipped:
            self.skipped = None
        elif not self.skipped and tag in BLOCKS:
            self.text.append(" ")

    def handle_data(self, data):
        if not self.skipped:
            self.text.append(data)


def visible_text(html):
    article = re.search(r"<main\b[^>]*>(.*?)</main>", html, re.S | re.I)
    if not article:
        body = re.search(r"<body\b[^>]*>(.*?)</body>", html, re.S | re.I)
        assert body, "Expected an HTML page body"
        text = re.sub(r'<header\b[^>]*class=["\x27]site-header["\x27][^>]*>.*?</header>', "", body[1], flags=re.S)
    else:
        text = article[1]
    return " ".join("".join(PageText(text).text).split())


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def revision_value(value):
    time = datetime.fromisoformat(value)
    return time if time.tzinfo else time.replace(tzinfo=timezone.utc)


def check_transition(before, after):
    for path, new in after.items():
        old = before.get(path) or before.get(path + ".html")
        if old is None:
            continue
        text_changed = old["text_sha256"] != new["text_sha256"]
        date_changed = old["lastmod"] != new["lastmod"]
        if text_changed and not date_changed:
            raise ValueError(f"{path}: page text changed but its lastmod did not")
        if date_changed and not text_changed:
            raise ValueError(f"{path}: lastmod changed without a page text change")
        if date_changed and revision_value(new["lastmod"]) <= revision_value(old["lastmod"]):
            raise ValueError(f"{path}: lastmod must advance when its page text changes")


def load_registry(path=ROOT / REGISTRY):
    data = json.loads(path.read_text(encoding="utf-8"))
    for page, entry in data.items():
        assert revision_value(entry["lastmod"]), page
        assert re.fullmatch(r"[a-f0-9]{64}", entry["text_sha256"]), page
    return data


def check_fingerprints(registry, fingerprints):
    if registry.keys() != fingerprints.keys():
        raise ValueError(f"Date registry routes differ from the sitemap routes: {registry.keys() ^ fingerprints.keys()}")
    for page, value in fingerprints.items():
        if registry[page]["text_sha256"] != digest(value):
            raise ValueError(f"{page}: record the verified text revision and its actual lastmod in {REGISTRY}")


def check_surfaces(registry):
    import xml.etree.ElementTree as ET
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = ET.parse(ROOT / "sitemap.xml").findall("s:url", ns)
    sitemap = {entry.findtext("s:loc", namespaces=ns).removeprefix(SITE): entry.findtext("s:lastmod", namespaces=ns)
               for entry in urls}
    assert len(urls) == len(sitemap)
    assert sitemap == {page: entry["lastmod"] for page, entry in registry.items()}
    for page, entry in registry.items():
        if page in LEGACY_ROUTES:
            path = ROOT / LEGACY_ROUTES[page]
        elif page.startswith("/manusmriti/"):
            path = ROOT / page.lstrip("/")
            path = path / "index.html" if page.endswith("/") else path.with_suffix(".html")
        else:
            path = ROOT / "docs" / (page.rsplit("/", 1)[1] or "index")
            path = path.with_suffix(".html")
        html = path.read_text(encoding="utf-8")
        when = entry["lastmod"]
        data = [json.loads(raw) for raw in re.findall(r'<script type="application/ld\+json"(?:\s[^>]*)?>\s*(.*?)\s*</script>', html, re.S)]
        assert any(item.get("url") == SITE + page and item.get("dateModified") == when for item in data), page
        if page.startswith("/docs/"):
            assert f'<time datetime="{when}">{when[:10]}</time>' in html, page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Git revision to compare with when it contains the date registry")
    args = parser.parse_args()
    registry = load_registry()
    check_surfaces(registry)
    if args.base and not re.fullmatch(r"0+", args.base):
        baseline = subprocess.run(["git", "show", f"{args.base}:{REGISTRY}"], cwd=ROOT,
                                  capture_output=True, text=True, encoding="utf-8")
        if baseline.returncode == 0:
            check_transition(json.loads(baseline.stdout), registry)
        else:
            files = subprocess.check_output(["git", "ls-tree", "--name-only", args.base, REGISTRY],
                                            cwd=ROOT, text=True, encoding="utf-8")
            if files.strip():
                raise ValueError(baseline.stderr)
            print("Initial date registry: the base has no registry to compare.")
    print(f"PASS sitemap and structured dates match for {len(registry)} pages.")


if __name__ == "__main__":
    main()
