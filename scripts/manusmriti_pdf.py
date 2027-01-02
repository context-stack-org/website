"""Render the standard's print edition and verify its body independently of pagination."""
from html import escape
import os
import re
from struct import unpack
import unicodedata

import fitz

from verify_page_dates import PageText

PDF_NAME = "manusmriti-0.9.pdf"
PRINT_CSS = """
@page { size: A4; margin: 16mm 17mm; }
body { color: #12201f; font: 11pt/1.38 Arial, sans-serif; }
h1, h2, h3, h4 { color: #0b5a54; break-after: avoid; line-height: 1.2; }
h1 { font-size: 24pt; } h2 { font-size: 18pt; } h3 { font-size: 14pt; } h4 { font-size: 12pt; }
article + article { break-before: page; }
p, li { orphans: 2; widows: 2; }
table { width: 100%; border-collapse: collapse; font-size: 10pt; overflow-wrap: anywhere; }
thead { display: table-row-group; }
td, th { padding: 4pt 5pt; border: 0.5pt solid #abc7bf; text-align: left; vertical-align: top; }
td:first-child, th:first-child { min-width: 53pt; }
table:has(thead th:nth-child(2):last-child) { table-layout: fixed; }
table:has(thead th:nth-child(2):last-child) th:first-child { width: 21%; }
th { background: #e6f4f1; }
tr { break-inside: avoid; }
pre, code { font: 10pt/1.35 "Courier New", monospace; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; padding: 6pt; background: #f0f6f4; }
img { display: block; max-width: 100%; }
a { color: #0b5a54; }
.contents { break-after: page; }
.contents ul { list-style: none; column-count: 2; padding: 0; }
.contents li { padding: 3pt 8pt 3pt 0; break-inside: avoid; }
"""
SHARE_HTML = """<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:#e6f4f1;color:#12201f;font-family:Arial,sans-serif}
main{height:627px;width:1200px;display:flex;flex-direction:column;justify-content:center;padding:88px}
h1{font-size:81px;line-height:1.03;letter-spacing:-3px;margin:0 0 27px;font-weight:750}
p{font-size:39px;line-height:1.18;margin:0;max-width:940px}
small{display:block;margin-top:42px;font-size:26px;font-weight:700;letter-spacing:.02em;color:#0b5a54}
</style><main><h1>Manusmriti Standard</h1><p>Rules for AI agents that work in an organisation</p><small>Draft 0.9</small></main>"""


def make_artifacts(parts, output, source_hash):
    from base64 import b64encode
    from playwright.sync_api import sync_playwright

    phase_image = "data:image/png;base64," + b64encode((output / "phases.png").read_bytes()).decode()
    contents = "".join(f'<li><a href="#print-{slug}">{escape(toc[0][1])}</a></li>' for slug, _, toc in parts)
    articles = "".join(f'<article id="print-{slug}">{html}</article>' for slug, html, _ in parts)
    articles = articles.replace('src="/manusmriti/phases.png"', f'src="{phase_image}"')
    markup = (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Manusmriti Standard, draft 0.9</title>'
              f'<style>{PRINT_CSS}</style><nav class="contents"><h1>Contents</h1><ul>{contents}</ul></nav>{articles}</html>')
    with sync_playwright() as playwright:
        options = {"executable_path": os.environ["CHROMIUM_EXECUTABLE"]} if "CHROMIUM_EXECUTABLE" in os.environ else {}
        browser = playwright.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 1200, "height": 627})
        page.set_content(markup)
        page.locator("img").evaluate_all("(images) => Promise.all(images.map(image => image.decode()))")
        pdf = page.pdf(prefer_css_page_size=True, print_background=True, outline=True, tagged=True)
        page.set_content(SHARE_HTML)
        page.screenshot(path=str(output / "share.png"), animations="disabled")
        browser.close()
    with fitz.open(stream=pdf, filetype="pdf") as document:
        metadata = document.metadata
        metadata.update({"keywords": "source-sha256:" + source_hash,
                         "creationDate": "", "modDate": ""})
        document.set_metadata(metadata)
        data = document.tobytes(garbage=4, deflate=True, no_new_id=True)
    (output / PDF_NAME).write_bytes(data)


def normalized(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("•", "").replace("\u00ad", "")
    return re.sub(r"\s+", "", text)


class PrintText(PageText):
    def __init__(self, html):
        self.lists = []
        super().__init__(html)

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        if tag in {"ol", "ul"}:
            self.lists.append(int(dict(attrs).get("start", "1")) if tag == "ol" else None)
        elif tag == "li" and self.lists[-1] is not None:
            self.text.append(f"{self.lists[-1]}. ")
            self.lists[-1] += 1

    def handle_endtag(self, tag):
        super().handle_endtag(tag)
        if tag in {"ol", "ul"}:
            self.lists.pop()


def verify_pdf(parts, output, source_hash):
    path = output / PDF_NAME
    with fitz.open(path) as pdf:
        assert pdf.metadata["keywords"] == "source-sha256:" + source_hash, "PDF source hash differs."
        assert {link.get("nameddest") for link in pdf[0].get_links()} == {
            "print-" + slug for slug, _, _ in parts
        }, "Print contents does not link to every section."
        assert pdf[0].get_text().startswith("Contents"), "Print contents is missing."
        assert pdf.get_toc(), "PDF bookmarks are missing."
        source_image = fitz.Pixmap(output / "phases.png")
        embedded = {image[0] for page in pdf for image in page.get_images()}
        assert len(embedded) == 1, "The PDF phase illustration is missing or duplicated."
        pdf_image = fitz.Pixmap(pdf, embedded.pop())
        assert (pdf_image.width, pdf_image.height, pdf_image.samples) == (
            source_image.width, source_image.height, source_image.samples
        ), "The PDF phase illustration differs from the supplied image."
        expected = "".join(normalized("".join(PrintText(html).text)) for _, html, _ in parts)
        actual = "".join(normalized(page.get_text()) for page in pdf if page.number)
        if actual != expected:
            first = next((i for i, (left, right) in enumerate(zip(expected, actual)) if left != right),
                         min(len(expected), len(actual)))
            raise AssertionError(f"PDF body differs at {first}: expected {expected[first:first+65]!r}; "
                                 f"got {actual[first:first+65]!r}. Length {len(expected)} / {len(actual)}.")
        for page in pdf:
            for block in page.get_text("dict")["blocks"]:
                if block["type"] != 0:
                    continue
                for line in block["lines"]:
                    for span in line["spans"]:
                        x0, y0, x1, y1 = span["bbox"]
                        assert span["size"] >= 9.99, (page.number + 1, span["text"], span["size"])
                        assert 0 <= x0 <= x1 <= page.rect.width and 0 <= y0 <= y1 <= page.rect.height, (
                            page.number + 1, span["text"], span["bbox"])
        print(f"PASS PDF rendered words, contents links and print bounds across {len(pdf)} pages.")
    image = (output / "share.png").read_bytes()
    assert image.startswith(b"\x89PNG\r\n\x1a\n") and unpack(">II", image[16:24]) == (1200, 627), "Share image size differs."
