"""Slices the one source of the standard into web pages and proves that nothing is lost, doubled or reordered.
Usage: python slice_check.py manusmriti_0.9e.md [output folder]
Exit code 1 means: do not publish. Pages are always generated, never edited by hand."""
import hashlib, os, re, sys

# (menu group, page, first headings that belong to it). Order = order in the source.
PAGES = [
 ("Start", "overview", ["Manusmriti Standard", "Scope and terms"]),
 ("Start", "for-ai-assistants", ["When an AI assistant implements this standard"]),
 ("Start", "principles", ["Principles"]),
 ("Start", "roles", ["Roles"]),
 ("Start", "life-of-an-agent", ["Life of a solution"]),
 ("Processes", "1-purpose", ["Domain 1: Purpose and autonomy"]),
 ("Processes", "1-goal-and-guardrails", ["A goal needs stronger guardrails than a task"]),
 ("Processes", "1-autonomy-and-blocks", ["1.2 Set the autonomy level"]),
 ("Processes", "2-people", ["Domain 2: People and accountability"]),
 ("Processes", "3-model-and-data", ["Domain 3: Model and data"]),
 ("Processes", "4-actions-and-limits", ["Domain 4: Actions and limits"]),
 ("Processes", "4-red-button", ["4.5 Define the red button"]),
 ("Processes", "5-working-together", ["Domain 5: Working together"]),
 ("Processes", "6-record-and-audit", ["Domain 6: Record and audit"]),
 ("Processes", "7-change-and-end", ["Domain 7: Change and end"]),
 ("Use it", "tailoring", ["Tailoring: base plate and blocks"]),
 ("Use it", "goal-sheet", ["Templates"]),
 ("Use it", "sheets", ["Solution sheet"]),
 ("Look up", "other-standards", ["Links to other standards"]),
 ("Look up", "examples", ["Annex A: Examples"]),
 ("Look up", "examples-filled-in-sheets", ["Goal sheet, filled in"]),
 ("Look up", "background", ["Annex B: Background"]),
 ("Look up", "from-agile", ["From agile requirement to agent solution"]),
 ("Look up", "gateway-today", ["Annex C: What the Context Stack gateway does today"]),
]

def headings(text):
    """Headings outside code blocks: (position, level, title)."""
    pos, fence, out = 0, False, []
    for line in text.splitlines(True):
        if line.startswith("```"): fence = not fence
        m = None if fence else re.match(r"(#{1,4}) (.+)", line)
        if m: out.append((pos, len(m[1]), m[2].strip()))
        pos += len(line)
    return out

def main(path, out=None):
    text = open(path, encoding="utf-8").read(); errors = []
    heads = headings(text); cuts = []
    for group, page, firsts in PAGES:
        for name in firsts:
            if sum(h[2] == name for h in heads) != 1: errors.append(f"heading missing or not unique: {name}")
        hit = [h[0] for h in heads if h[2] == firsts[0]]
        if hit: cuts.append((hit[0], group, page))
    if errors: return errors, []
    if cuts != sorted(cuts): errors.append("pages are not in the order of the source")
    parts = [(g, p, text[a:(cuts[i+1][0] if i+1 < len(cuts) else len(text))]) for i, (a, g, p) in enumerate(cuts)]
    if text[:cuts[0][0]].strip(): errors.append("text before the first page")
    if text[:cuts[0][0]] + "".join(x[2] for x in parts) != text: errors.append("pages together are not the source")
    # every process number that the text names must exist, so that it can become a link
    home = {}
    for g, p, body in parts:
        for _, _, title in headings(body):
            m = re.match(r"([1-7]\.\d) ", title)
            if m: home[m[1]] = p
    prose = re.sub(r"(?s)```.*?```", "", text)
    links = re.findall(r"(?:\(|see |See |in |process |Process |, )([1-7]\.\d)(?!\d|\.\d|%)", prose)
    for n in sorted(set(links) - set(home)): errors.append(f"reference without a target: {n}")
    groups = {}
    for g, p, _ in parts: groups.setdefault(g, []).append(p)
    version = hashlib.sha256(text.encode()).hexdigest()[:12]
    if out:
        os.makedirs(out, exist_ok=True)
        for g, p, body in parts:
            open(os.path.join(out, p + ".md"), "w", encoding="utf-8").write(f"<!-- generated from {version}, do not edit -->\n{body}")
    words = lambda s: len(re.sub(r"[|*#`-]+", " ", s).split())
    print(f"source {version}, {words(text)} words, {len(parts)} pages, {len(home)} processes, {len(links)} references")
    for g, p, body in parts: print(f"{g:10} {p:24} {words(body):5}")
    return errors, parts

if __name__ == "__main__":
    errors, _ = main(*sys.argv[1:3])
    for e in errors: print("STOP:", e)
    print("OK: nothing lost, nothing doubled" if not errors else "not published"); sys.exit(bool(errors))
