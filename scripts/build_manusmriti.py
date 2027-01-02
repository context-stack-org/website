"""Generate and check the published Manusmriti Standard from its frozen source."""
import argparse
from contextlib import redirect_stdout
from hashlib import sha256
from html import escape
from io import StringIO
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from markdown_it import MarkdownIt
from markdown_it.token import Token

from verify_page_dates import ROOT, SITE, load_registry, visible_text

SOURCE = ROOT / ".github/manusmriti-source"
DOCUMENT = SOURCE / "manusmriti.md"
OUTPUT = ROOT / "manusmriti"
SOURCE_HASH = "2d02ac43a931fc268acb1879b7a4772688c49fa2f2163ffb41cb1ec2e2df19db"
MARKDOWN = MarkdownIt("commonmark").enable("table")
TITLE = "Manusmriti Standard: rules for AI agents at work | Context Stack"
DESCRIPTION = ("An open rule book for AI agents in an organisation: who decides, what an agent may do, "
               "how to stop it, and how to show that the work was really done.")
IMAGE = SITE + "/manusmriti/share.png"
PROMPT = ("Read https://context-stack.org/manusmriti/ai/START_FOR_AI.md and follow it. "
          "I want to use an AI agent for this work: [describe the work]. Ask me the questions first. "
          "Do not build anything yet.")
REFERENCE = re.compile(r"(?:\b(?:see|in|process|and|or|to)\s+|(?<=[(,])\s*|^)([1-7]\.\d)(?!\d|\.\d|%)", re.I)
PROCESS = re.compile(r"^([1-7]\.\d) ")
TABLE = re.compile(r"<table>.*?</table>", re.S)


def route(slug):
    return "/manusmriti/" + ("" if slug == "overview" else slug)


def slices():
    assert sha256(DOCUMENT.read_bytes()).hexdigest() == SOURCE_HASH, "The frozen source hash differs."
    checker = runpy.run_path(str(SOURCE / "slice_check.py"))
    with redirect_stdout(StringIO()):
        errors, parts = checker["main"](str(DOCUMENT))
    assert not errors, errors
    assert len(parts) == 24
    assert "".join(body for _, _, body in parts) == DOCUMENT.read_text(encoding="utf-8")
    return parts


def reference_targets(parts):
    targets = {}
    for _, slug, body in parts:
        tokens = MARKDOWN.parse(body)
        for index, token in enumerate(tokens):
            if token.type == "heading_open" and (identifier := PROCESS.match(tokens[index + 1].content)):
                targets[identifier[1]] = route(slug) + "#" + identifier[1].replace(".", "-")
    return targets


def linked_tokens(children, targets):
    result = []
    in_link = False
    for item in children:
        if item.type == "link_open":
            in_link = True
        elif item.type == "link_close":
            in_link = False
        if item.type == "image" and (src := item.attrGet("src")).startswith(SITE + "/"):
            item.attrSet("src", src.removeprefix(SITE))
        if item.type != "text" or in_link:
            result.append(item)
            continue
        start = 0
        for match in REFERENCE.finditer(item.content):
            if href := targets.get(match[1]):
                prefix = Token("text", "", 0, content=item.content[start:match.start(1)])
                link = Token("link_open", "a", 1, attrs={"href": href})
                result.extend((prefix, link, Token("text", "", 0, content=match[1]), Token("link_close", "a", -1)))
                start = match.end(1)
        result.append(Token("text", "", 0, content=item.content[start:]))
    return result


def render(body, targets, for_pdf=False):
    tokens = MARKDOWN.parse(body)
    toc = []
    used = set()
    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            label = tokens[index + 1].content
            process = PROCESS.match(label)
            heading_id = process[1].replace(".", "-") if process else re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
            if heading_id in used:
                raise ValueError(f"Duplicate heading id: {heading_id}")
            used.add(heading_id)
            token.attrSet("id", heading_id)
            if not toc and not for_pdf:
                token.tag = tokens[index + 2].tag = "h1"
            toc.append((heading_id, label))
        if token.type == "inline" and tokens[index - 1].type != "heading_open":
            # NIST clause numbers in the crosswalk refer to its own framework.
            local_targets = {} if for_pdf or "NIST AI RMF" in token.content else targets
            token.children = linked_tokens(token.children, local_targets)
    article = MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})
    assert visible_text("<main>" + article + "</main>") == visible_text("<main>" + MARKDOWN.render(body) + "</main>"), "Rendered words differ"
    if not for_pdf:
        article = TABLE.sub(r'<div class="docs-table" tabindex="0" role="region" aria-label="Scrollable table">\g<0></div>', article)
        article = article.replace("<pre>", '<pre tabindex="0" aria-label="Scrollable code block">')
    return article, toc


def source_fingerprints():
    parts = slices()
    targets = reference_targets(parts)
    return {route(slug): visible_text("<main>" + render(body, targets)[0] + "</main>")
            for _, slug, body in parts}


def anchor(label, href, attributes=""):
    return f'<a href="{escape(href, quote=True)}"{attributes}>{escape(label)}</a>'


def menu(parts, current):
    groups = {}
    for group, slug, body in parts:
        label = body.splitlines()[0].lstrip("# ")
        groups.setdefault(group, []).append((slug, label))
    return "".join(
        f"<section><h2>{escape(group)}</h2><ul>" +
        "".join("<li>" + anchor(label, route(slug), ' aria-current="page"' if slug == current else "") + "</li>"
                for slug, label in links) + "</ul></section>" for group, links in groups.items()
    )


def introduction():
    return f'''<section class="standard-intro" aria-labelledby="standard-pitch">
<h1 id="standard-pitch">Rules for AI agents that work in an organisation</h1>
<p>Draft 0.9, open for comments. Free to use, Apache 2.0.</p>
<div class="standard-actions">
<a class="editorial-button primary" href="#give-to-ai" data-open-prompt>Give it to your AI</a>
<a class="editorial-button" href="#standard-text">Read it</a>
<a class="editorial-button" href="/manusmriti/manusmriti-0.9.pdf" download>Download as PDF</a>
</div>
<details id="give-to-ai" class="standard-prompt">
<summary>Prompt for your AI assistant</summary>
<textarea rows="5" readonly aria-label="Prompt to copy">{escape(PROMPT)}</textarea>
<button type="button" data-copy-prompt hidden>Copy</button>
<span role="status" data-copy-status></span>
<p><small>This works only with an assistant that can open web pages.</small></p>
</details>
</section>'''


def page_html(parts, index, targets, header, footer, date):
    _, slug, body = parts[index]
    uri = route(slug)
    url = SITE + uri
    article, toc = render(body, targets)
    heading = toc[0][1]
    title = TITLE if index == 0 else heading + " | Manusmriti Standard"
    links = menu(parts, slug)
    contents = "".join("<li>" + anchor(label, "#" + key) + "</li>" for key, label in toc[1:])
    desktop = '<nav class="docs-toc" aria-label="On this page"><h2>On this page</h2><ul>' + contents + "</ul></nav>" if contents else ""
    small = '<details class="docs-toc-mobile"><summary>On this page</summary><ul>' + contents + "</ul></details>" if contents else ""
    neighbours = []
    for offset, rel, label in [(-1, "prev", "Back"), (1, "next", "Next")]:
        if 0 <= index + offset < len(parts):
            _, other, text = parts[index + offset]
            neighbours.append(anchor(label + " · " + text.splitlines()[0].lstrip("# "), route(other), f' rel="{rel}"'))
    issue = "https://github.com/context-stack-org/website/issues/new?" + urlencode({
        "title": "Manusmriti draft 0.9: " + heading, "body": "Page: " + url + "\n\n"
    })
    schema = json.dumps({"@context": "https://schema.org", "@type": "TechArticle",
                         "url": url, "headline": heading, "dateModified": date,
                         "description": DESCRIPTION, "inLanguage": "en",
                         "license": "https://www.apache.org/licenses/LICENSE-2.0"}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(DESCRIPTION, quote=True)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(DESCRIPTION, quote=True)}">
<meta property="og:image" content="{IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta property="og:image:alt" content="Manusmriti Standard. Rules for AI agents that work in an organisation. Draft 0.9.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title, quote=True)}">
<meta name="twitter:description" content="{escape(DESCRIPTION, quote=True)}">
<meta name="twitter:image" content="{IMAGE}">
<link rel="canonical" href="{url}">
<link rel="sitemap" type="application/xml" href="/sitemap.xml">
<link rel="help" type="text/plain" href="/llms.txt">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/docs.css">
<link rel="stylesheet" href="/assets/manusmriti.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<script type="application/ld+json">{schema}</script>
<script src="/assets/manusmriti.js" defer></script>
</head>
<body class="editorial docs-page standard-page">
<a class="docs-skip" href="#standard-content">Skip to content</a>
{header}
<div class="docs-layout">
<nav class="docs-sidebar" aria-label="Standard pages"><a class="docs-index" href="/manusmriti/">Manusmriti Standard</a>{links}</nav>
<details class="docs-mobile"><summary>Standard pages</summary><nav aria-label="Standard pages">{links}</nav></details>
<main class="docs-paper" id="standard-content">
<div class="docs-reading">
{introduction() if index == 0 else ""}
{small}
<article id="standard-text">
{article}</article>
<p class="standard-comment">{anchor("Comment on this draft", issue)}</p>
<nav class="docs-pagination" aria-label="Reading order">{"".join(neighbours)}</nav>
</div>
{desktop}
</main>
</div>
{footer}
</body>
</html>
'''


def assistant_headers():
    rows = []
    for path in sorted((OUTPUT / "ai").rglob("*")):
        if path.is_file():
            mime = "application/json" if path.suffix == ".json" else "text/plain; charset=utf-8"
            rows.extend(["/" + path.relative_to(ROOT).as_posix(), "  Content-Type: " + mime, ""])
    return rows


def verify_ai(check):
    with TemporaryDirectory() as temporary:
        path = Path(temporary)
        subprocess.run([sys.executable, str(SOURCE / "build_ai.py"), str(DOCUMENT), str(path)], check=True)
        expected = {item.relative_to(path): item.read_bytes() for item in path.rglob("*") if item.is_file()}
    directory = OUTPUT / "ai"
    actual = {item.relative_to(directory): item.read_bytes() for item in directory.rglob("*") if item.is_file()}
    assert actual == expected, "The published AI folder differs from the source generator."
    start = actual[Path("START_FOR_AI.md")].decode()
    for name in re.findall(r"`([w./-]+\.(?:md|json|yaml))`", start):
        assert Path(name) in actual, name
    listing = OUTPUT / "ai-files.txt"
    content = ("Manusmriti Standard: files for AI assistants\n\n"
               "Start with https://context-stack.org/manusmriti/ai/START_FOR_AI.md\n\n" +
               "\n".join(SITE + "/manusmriti/ai/" + path.as_posix() for path in sorted(expected)) + "\n").encode()
    if check:
        assert listing.read_bytes() == content, "The AI file listing differs."
    else:
        listing.write_bytes(content)
    print(f"PASS {len(actual)} byte-identical AI files and all named start-page files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    parts = slices()
    targets = reference_targets(parts)
    assert len(targets) == 25
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    header = re.search(r'<header class="site-header">.*?</header>', home, re.S)[0]
    footer = re.search(r'<footer class="site-footer">.*?</footer>', home, re.S)[0]
    dates = load_registry()
    expected = set()
    for index, (_, slug, _) in enumerate(parts):
        path = OUTPUT / (("index" if index == 0 else slug) + ".html")
        expected.add(path)
        content = page_html(parts, index, targets, header, footer, dates[route(slug)]["lastmod"]).encode()
        if args.check:
            assert path.is_file() and path.read_bytes() == content, f"Rebuild {path.name}."
        else:
            path.write_bytes(content)
    assert set(OUTPUT.glob("*.html")) == expected, "Unexpected HTML in the standard."
    verify_ai(args.check)
    from manusmriti_pdf import make_artifacts, verify_pdf
    pdf_parts = [(slug, *render(body, targets, for_pdf=True)) for _, slug, body in parts]
    if not args.check:
        make_artifacts(pdf_parts, OUTPUT, SOURCE_HASH)
    verify_pdf(pdf_parts, OUTPUT, SOURCE_HASH)
    print(f"PASS {len(parts)} pages preserve the source in reading order and link {len(targets)} processes.")


if __name__ == "__main__":
    main()
