"""Build the documentation pages and their Markdown from the same sources."""
import argparse
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import quote

from markdown_it import MarkdownIt

from build_manusmriti import assistant_headers, source_fingerprints
from verify_page_dates import LEGACY_ROUTES, check_fingerprints, digest, load_registry, visible_text

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / ".github/docs-source"
SITE = "https://context-stack.org"
MCP = "https://mcp.context-stack.org/mcp"
ROBOTS = "index,follow,max-snippet:-1,max-image-preview:large"
IMAGE = SITE + "/assets/og-image.png"
PAGES = [
    ("Start here", "what-is-context-stack", "What is Context Stack", "page-what-is.md"),
    ("Start here", "every-team", "Every team has its own AI", "page-every-team.md"),
    ("Start here", "plan-a-trial", "Plan a safe AI trial", "page-consulting.md"),
    ("Start here", "questions", "Questions teams ask first", "page-questions.md"),
    ("Ideas", "contextual-governance", "What is AI contextual governance?", "page-contextual-governance.md"),
    ("Ideas", "concepts", "Words you will see", "page-concepts.md"),
    ("Ideas", "glossary", "Glossary", "glossary.json"),
    ("Use it", "support-tickets", "Support tickets", "page-ams.md"),
    ("Use it", "run-the-tests", "Run the tests yourself", "run-the-tests.md"),
    ("Use it", "connect-ai", "Connect your AI assistant", "page-connect-ai.md"),
    ("Trust", "how-we-test", "How we test", "how-we-test.md"),
    ("Trust", "known-limits", "Known limits", "page-known-limits.md"),
]
REPOS = ("ContextOps", "ContextBoundary", "contextboundary-gw", "Sthala", "Griha")
REDIRECTS = {
    "consulting": "plan-a-trial",
    "ai-governance": "concepts",
    "use-case-ams-ticket-agent": "support-tickets",
    "how-we-test": "how-we-test",
}
CLAIMS = (
    "AARM is a Cloud Security Alliance standard, not a Context Stack standard.",
    "Context Stack is AARM-aligned. No conformance claim is made.",
    "Not listed on the CSA Builder Registry.",
    "No independent conformance review has been undertaken.",
    "Griha is a reference implementation, not a product.",
)
MARKDOWN = MarkdownIt("commonmark").enable("table")
COMPACT = re.compile(r"[^a-z0-9]+")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def anchor(text):
    return COMPACT.sub("-", text.casefold()).strip("-")


def link(label, href, css=""):
    return f'<a{css} href="{escape(href, quote=True)}">{escape(label)}</a>'


def groups():
    entries = {}
    for group, slug, label, _ in PAGES:
        entries.setdefault(group, []).append((label, "/docs/" + slug))
    entries["Start here"].append(("See a step being held", "/hold-and-approve"))
    entries["Reference"] = [(name, f"https://github.com/context-stack-org/{name}") for name in REPOS]
    return entries


def glossary_md(glossary):
    lines = ["# Glossary", "", glossary["title"]]
    for term in glossary["terms"]:
        lines += ["", "## " + term["word"], "", term["meaning"]]
        for key, label in (("technical_name", "Technical name"), ("shop_floor", "Shop-floor name")):
            if term[key] and term[key].casefold() != term["word"].casefold():
                lines += ["", f"**{label}:** {term[key]}"]
        if term["also_called"]:
            lines += ["", "**Also called:** " + ", ".join(term["also_called"])]
        if term["limit"]:
            lines += ["", "**Good to know:** " + term["limit"]]
        lines += ["", f'[Read more]({term["read_more"]})']
    return "\n".join(lines) + "\n"


def index_md():
    lines = ["# Docs"]
    for group, entries in groups().items():
        lines += ["", "## " + group, "", *(f"- [{label}]({href})" for label, href in entries)]
    return "\n".join(lines) + "\n"


def receipt_md():
    """The visible words and values of the previous live receipt panel."""
    return """What the agent asked for

Invoke `apply-change` as `agent:run-l1`

deterministic check

What the gateway decided

**approve** rule R3 · tier_escalation

Held, not executed. Requires `role:run-lead-apac` to approve before anything runs.

Sealed, and anyone can check it

**policy** 8ec5c23a…502c7188

**event** 66a14a25…afc4c5a8

**hash_alg** sha-256

Produced locally from the reference gateway's AMS example — ephemeral test keys, example policy. Alter the agent signature, any payload field, the hash chain or the gateway seal and each fails with a different named code. Verify it yourself, from a clean clone of the reference gateway:

`node audit/verify-receipt.mjs examples/ams-ticket-change/receipts/sample-receipt.json --public-keys examples/ams-ticket-change/receipts/sample-public-keys.json` It prints `valid: true`, `code: intact`, `event_count: 3`."""


def prepare(raw):
    eyebrow = ""
    if raw.startswith("[EYEBROW] "):
        first, raw = raw.split("\n", 1)
        eyebrow = first.removeprefix("[EYEBROW] ")
        raw = raw.lstrip("\n")
    raw = re.sub(r"\[(?:LINK|BUTTON)\] (.*?) (?:->|→) (\S+)", r"[\1](\2)", raw)
    raw = re.sub(r"(?m)^\[CALLOUT\] (.*)$", r"> \1", raw)
    raw = raw.replace("[CLAIM LIMITS: five lines, unchanged]",
                      "## Claim limits\n\n" + "\n".join("- " + phrase for phrase in CLAIMS))
    raw = re.sub(r"\[RECORD BLOCK — keep exact\].*?\[END RECORD BLOCK\]", lambda _: receipt_md(), raw, flags=re.S)
    if eyebrow:
        heading, body = raw.split("\n", 1)
        raw = f"{eyebrow}\n\n{heading}\n\n{body.lstrip()}"
    return raw.strip() + "\n", eyebrow


class Words(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.words = []
        self.feed(markup)

    def handle_data(self, data):
        self.words.append(data)

    def text(self):
        return " ".join(" ".join(self.words).split())


def render(markdown, path, eyebrow):
    tokens = MARKDOWN.parse(markdown)
    toc = []
    seen = set()
    for index, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag in ("h2", "h3"):
            title = tokens[index + 1].content
            heading_id = anchor(title)
            assert heading_id and heading_id not in seen, (path, title)
            seen.add(heading_id)
            token.attrSet("id", heading_id)
            toc.append((heading_id, title))
        if token.children:
            for child in token.children:
                url = child.attrGet("href")
                if url and url.startswith(SITE + "/"):
                    child.attrSet("href", url.removeprefix(SITE))
    html = MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})
    if path == "every-team":
        html = html.replace('<a href="/hold-and-approve">See a step being held</a>',
                            '<a class="docs-button" href="/hold-and-approve">See a step being held</a>',1)
    if path == "support-tickets":
        protected = read(SOURCE / "ams-record.html")
        ordinary = MARKDOWN.render(receipt_md())
        assert Words(protected).text() == Words(ordinary).text(), "Receipt text differs"
        assert html.count(ordinary) == 1
        html = html.replace(ordinary, f'<div id="receipt-example">\n{protected}</div>\n')
    if eyebrow:
        html = html.replace("<p>", '<p class="docs-eyebrow">', 1)
    if path in ("concepts", "plan-a-trial"):
        html = html.replace("<h1", '<span id="standards-constraints"></span><span id="claim-ceiling"></span><h1', 1)
    assert Words(html).text() == Words(MARKDOWN.render(markdown)).text(), path
    return re.sub(r"<table>(.*?)</table>", r'<div class="docs-table" tabindex="0" role="region" aria-label="Table"><table>\1</table></div>', html, flags=re.S), toc


def navigation(current):
    return "".join(
        f'<section><h2>{escape(group)}</h2><ul>' + "".join(
            '<li data-page-link>' + link(label, href, ' aria-current="page"' if current == href else "") + "</li>"
            for label, href in entries
        ) + "</ul></section>"
        for group, entries in groups().items()
    )


def page_html(slug, group, markdown, eyebrow, glossary, header, footer, metadata, legacy, date):
    uri = "/docs/" + slug if slug != "index" else "/docs/"
    md_path = "/docs/" + slug + ".md"
    heading = next(line[2:] for line in markdown.splitlines() if line.startswith("# "))
    title, description = metadata
    article, toc = render(markdown, slug, eyebrow)
    schema = {"@context": "https://schema.org", "@type": "TechArticle", "headline": heading,
              "description": description, "url": SITE + uri, "dateModified": date,
              "publisher": {"@type": "Organization", "name": "Context Stack Project", "url": SITE},
              "author": {"@type": "Organization", "name": "Context Stack Project", "url": SITE},
              "license": "https://www.apache.org/licenses/LICENSE-2.0", "inLanguage": "en",
              "disambiguatingDescription": CLAIMS[1] + " " + CLAIMS[0]}
    legacy_keywords = legacy.get("keywords")
    keywords_tag = f'<meta name="keywords" content="{escape(legacy_keywords, quote=True)}">\n' if legacy_keywords else ""
    if legacy.get("articleKeywords"):
        schema["keywords"] = legacy["articleKeywords"]
    if slug == "glossary":
        schema["@type"] = "DefinedTermSet"
        schema["name"] = title
        schema["hasDefinedTerm"] = [
            {"@type": "DefinedTerm", "name": term["word"], "description": term["meaning"],
             "url": SITE + uri + "#" + anchor(term["word"]),
             "alternateName": list(dict.fromkeys(filter(None, [term["technical_name"], term["shop_floor"], *term["also_called"]])))}
            for term in glossary["terms"]
        ]
    structured = "\n".join(
        '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
        for data in [schema, *legacy.get("additionalStructuredData", [])]
    )
    links = navigation(uri)
    search = '<div class="docs-find"><label for="docs-search">Find a page</label><input id="docs-search" type="search" class="docs-search" disabled><p class="docs-search-status" role="status"></p></div>'
    toc_html = "".join("<li>" + link(text, "#" + key) + "</li>" for key, text in toc)
    desktop_toc = f'<nav class="docs-toc" aria-label="On this page"><h2>On this page</h2><ul>{toc_html}</ul></nav>'
    if toc_html:
        mobile_toc = f'<details class="docs-toc-mobile"><summary>On this page</summary><nav aria-label="On this page"><ul>{toc_html}</ul></nav></details>'
        article = article.replace("</h1>", "</h1>" + mobile_toc, 1)
    page_actions = [
        link("View as text", md_path),
        '<button type="button" data-copy-mcp hidden>Copy MCP address</button>',
    ]
    install_config = json.dumps({"name": "context-stack", "type": "http", "url": MCP})
    page_actions.append(link("Add to VS Code", "vscode:mcp/install?" + quote(install_config, safe="")))
    before = []
    index = next((i for i, row in enumerate(PAGES) if row[1] == slug), -1)
    for i, prefix in ((index - 1, "Previous"), (index + 1, "Next")):
        if 0 <= i < len(PAGES):
            _, dest, text, _ = PAGES[i]
            before.append('<a href="/docs/' + dest + '"><small>' + prefix + "</small>" + escape(text) + "</a>")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Context Stack</title>
<meta name="description" content="{escape(description, quote=True)}">
<meta name="robots" content="{ROBOTS}">
<meta name="author" content="Context Stack Project">
{keywords_tag}<meta property="og:title" content="{escape(title, quote=True)} | Context Stack">
<meta property="og:description" content="{escape(description, quote=True)}">
<meta property="og:url" content="{SITE}{uri}">
<meta property="og:type" content="article">
<meta property="og:image" content="{IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title, quote=True)} | Context Stack">
<meta name="twitter:description" content="{escape(description, quote=True)}">
<meta name="twitter:image" content="{IMAGE}">
<link rel="canonical" href="{SITE}{uri}">
<link rel="sitemap" type="application/xml" href="/sitemap.xml">
<link rel="alternate" type="text/plain" title="LLM discovery" href="/llms.txt">
<link rel="alternate" type="text/markdown" href="{md_path}">
<link rel="help" type="text/plain" href="/llms.txt">
<link rel="stylesheet" href="/assets/site.css?v=efdcc8180809">
<link rel="stylesheet" href="/assets/docs.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{structured}
<script defer src="/assets/docs.js"></script>
</head>
<body class="editorial docs-page">
<a class="docs-skip" href="#docs-content">Skip to content</a>
{header}
<div class="docs-layout">
  <nav class="docs-sidebar" aria-label="Docs pages"><a class="docs-index" href="/docs/">Docs</a>{search}{links}</nav>
  <details class="docs-mobile"><summary>Docs pages</summary><nav aria-label="Docs pages">{links}</nav></details>
  <main class="docs-paper" id="docs-content">
    {desktop_toc}
    <div class="docs-reading" data-markdown="{md_path}" data-mcp="{MCP}">
      <div class="docs-meta">{escape(group)} <span>Last updated <time datetime="{date}">{date[:10]}</time></span></div>
      <div class="docs-action-bar">
        <button type="button" data-copy-page hidden>Copy page</button>
        <details class="docs-actions"><summary>Page actions</summary><div>{''.join(page_actions)}</div></details>
      </div>
      <p class="docs-status" role="status"></p>
      <article>{article}</article>
      <nav class="docs-pagination" aria-label="Previous and next pages">{''.join(before)}</nav>
    </div>
  </main>
</div>
{footer}
</body>
</html>
"""


def redirect_page(slug):
    target = "/docs/" + slug
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="0;url={target}">
<link rel="canonical" href="{SITE}{target}">
<title>Page moved | Context Stack</title>
</head>
<body><main><h1>Page moved</h1><p><a href="{target}">Open the documentation page</a></p></main></body>
</html>
"""


def dated_legacy_page(html, uri, date):
    page_data = {
        "@context": "https://schema.org", "@type": "WebPage",
        "url": SITE + uri, "dateModified": date,
    }
    markup = '<script type="application/ld+json" id="page-revision">' + json.dumps(page_data) + "</script>"
    html = re.sub(r'(?m)^<script type="application/ld\+json" id="page-revision">[^\n]+</script>\n', "", html)
    assert html.count("</head>") == 1, uri
    return html.replace("</head>", markup + "\n</head>", 1)


def main(check, fingerprints_only=False):
    index = read(ROOT / "index.html")
    header = re.search(r'<header class="site-header">.*?</header>', index, re.S)[0]
    footer = re.search(r'<footer class="site-footer">.*?</footer>', index, re.S)[0]
    glossary = json.loads(read(SOURCE / "glossary.json"))
    assert len(glossary["terms"]) == 19
    metadata = {}
    for line in read(SOURCE / "docs-meta.md").splitlines():
        if line.startswith("| ") and not line.startswith("| Page "):
            slug, title, description = (cell.strip() for cell in line.strip("|").split("|"))
            metadata[slug] = (title, description)
    assert metadata.keys() == {"index", *(slug for _, slug, _, _ in PAGES)}
    legacy = json.loads(read(SOURCE / "legacy-metadata.json"))
    output = {}
    headers = []
    all_md = []
    registry = load_registry() if not fingerprints_only else {}
    fingerprints = {}
    dates = {}
    for group, slug, _, filename in [("Documentation", "index", "Docs", ""), *PAGES]:
        source = glossary_md(glossary) if slug == "glossary" else index_md() if slug == "index" else read(SOURCE / filename)
        markdown, eyebrow = prepare(source)
        uri = "/docs/" if slug == "index" else "/docs/" + slug
        # Hash the reader text without search, page actions, dates, or other surrounding navigation.
        article, _ = render(markdown, slug, eyebrow)
        fingerprints[uri] = visible_text("<main>" + article + "</main>")
        if fingerprints_only:
            continue
        date = registry[uri]["lastmod"]
        html = page_html(slug, group, markdown, eyebrow, glossary, header, footer, metadata[slug], legacy.get(slug, {}), date)
        output["docs/" + slug + ".html"] = html
        output["docs/" + slug + ".md"] = markdown
        md = "/docs/" + slug + ".md"
        link_headers = f'  Link: <{md}>; rel="alternate"; type="text/markdown", </llms.txt>; rel="help"; type="text/plain"'
        headers += [uri, link_headers, "", md, "  Content-Type: text/markdown; charset=utf-8", ""]
        dates[uri] = date
        all_md.append((uri, markdown))
    for uri, path in LEGACY_ROUTES.items():
        html = read(ROOT / path)
        fingerprints[uri] = visible_text(html)
        if not fingerprints_only:
            output[path] = dated_legacy_page(html, uri, registry[uri]["lastmod"])
    standard = source_fingerprints()
    fingerprints.update(standard)
    if not fingerprints_only:
        dates.update({uri: registry[uri]["lastmod"] for uri in standard})
    if fingerprints_only:
        print(json.dumps({page: digest(value) for page, value in fingerprints.items()}, indent=2))
        return
    check_fingerprints(registry, fingerprints)
    llms = read(SOURCE / "llms.txt")
    output["llms.txt"] = llms
    version_notice = "\n\n".join(
        paragraph for paragraph in llms.split("\n\n")
        if paragraph.startswith(("dateModified:", "Latest versions,", "Official home:"))
    )
    output["llms-full.txt"] = version_notice + "\n\n---\n\n" + "\n\n---\n\n".join(
        re.sub(r"\]\((/[^)]+)\)", lambda match: "](" + SITE + match[1] + ")", markdown.strip())
        for _, markdown in all_md
    ) + "\n"
    output["_redirects"] = "".join(f"/{old}{ext} /docs/{new} 301\n" for old, new in REDIRECTS.items() for ext in ("", ".html"))
    output["_redirects"] += "/manusmriti/ai/ /manusmriti/ai-files.txt 302\n"
    for old, new in REDIRECTS.items():
        output[old + ".html"] = redirect_page(new)
    skill = (SOURCE / "SKILL.md").read_bytes()
    frontmatter = skill.decode("utf-8-sig").split("---", 2)[1]
    desc = re.search(r"(?m)^description: (.+)$", frontmatter)[1]
    skill_url = "/.well-known/agent-skills/context-stack/SKILL.md"
    output[skill_url.lstrip("/")] = skill
    output[".well-known/agent-skills/index.json"] = json.dumps(
        {"$schema": "https://schemas.agentskills.io/discovery/0.2.0/schema.json", "skills": [
            {"name": "context-stack", "type": "skill-md", "description": desc, "url": skill_url,
             "digest": "sha256:" + sha256(skill).hexdigest()}
        ]}, indent=2, ensure_ascii=False) + "\n"
    headers += [skill_url, "  Content-Type: text/markdown; charset=utf-8", ""]
    catalog = (SOURCE / "ai-catalog.json").read_bytes()
    for name in ("ai-catalog.json", "ard.json"):
        url = "/.well-known/" + name
        output[url.lstrip("/")] = catalog
        headers += [url, "  Content-Type: application/ai-catalog+json", ""]
    headers += [
        "/",
        '  Link: </.well-known/ai-catalog.json>; rel="ai-catalog"; type="application/ai-catalog+json", '
        '</llms.txt>; rel="help"; type="text/plain", </docs/>; rel="documentation"',
        "",
    ]
    output["_headers"] = "\n".join([*headers, *assistant_headers()])
    sitemap = read(SOURCE / "sitemap-base.xml")
    for old in REDIRECTS:
        sitemap, changed = re.subn(r"  <url>\n    <loc>" + re.escape(SITE + "/" + old + ".html") + r"</loc>.*?  </url>\n", "", sitemap, flags=re.S)
        assert changed == 1, old
    for uri in LEGACY_ROUTES:
        # The base sitemap keeps the original order and hints; the registry owns lastmod.
        address = re.escape(SITE + uri)
        sitemap, changed = re.subn(r"(<loc>" + address + r"</loc>\s*<lastmod>)[^<]*(</lastmod>)",
                                   lambda match: match[1] + registry[uri]["lastmod"] + match[2], sitemap)
        assert changed == 1, uri
    entries = "".join(f"  <url>\n    <loc>{SITE}{uri}</loc>\n    <lastmod>{date}</lastmod>\n  </url>\n" for uri, date in dates.items())
    output["sitemap.xml"] = sitemap.replace("</urlset>", entries + "</urlset>")
    stale = []
    for name, value in output.items():
        path = ROOT / name
        data = value.encode("utf-8") if isinstance(value, str) else value
        if check:
            if not path.is_file() or path.read_bytes().replace(b"\r\n", b"\n") != data.replace(b"\r\n", b"\n"):
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if stale:
        raise SystemExit("Rebuild these docs outputs: " + ", ".join(stale))
    print(f"{len(PAGES) + 1} docs page pairs match their sources, including rendered body text.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--print-fingerprints", action="store_true", help="Print the current content fingerprints for date review")
    args = parser.parse_args()
    main(args.check, args.print_fingerprints)
