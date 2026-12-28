"""Refresh the static story cards and fallbacks. No build step is needed to serve them."""

import argparse
from html import escape
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'scripts' / 'ai-problem-stories.json'


def problem_cards(data, home):
    result = []
    heading = 'h3' if home else 'h2'
    for group, description in data['groups'].items():
        result.append(f'<div class="problem-group"><{heading}>{escape(group)}</{heading}>')
        if not home:
            result.append(f'<p class="soft">{escape(description)}</p>')
        for story in data['stories']:
            if story['v'] != group:
                continue
            key, title = escape(story['k']), escape(story['card'])
            href = ('/which-ai-problem.html' if home else '') + '#' + key
            picture = story['pic']
            result.append(
                f'<a class="problem-card" href="{href}">{picture}<span>{title}</span></a>'
            )
        result.append('</div>')
    return '\n'.join(result)


def fallbacks(data):
    result = []
    for story in data['stories']:
        result.append(
            f'<article id="{escape(story["k"])}" class="fallback-story">\n'
            f'  <h2>{escape(story["card"])}</h2>\n'
            f'  <p>{escape(story["prob"])}</p>\n'
            f'  <p><strong>{escape(story["fix"][0])}.</strong> {escape(story["fix"][1])}</p>\n'
            f'  <p>{escape(story["rule"])}</p>\n'
            f'  <p><a href="/ai-governance-framework.html#{escape(story["fw"].lower())}">{escape(story["fw"])}</a></p>\n'
            f'  <a href="{escape(story["secu"])}">{escape(story["fw"])}'
            f' · {escape(story["sec"])}</a>\n'
            '</article>'
        )
    return '\n'.join(result)


def replace_region(text, region, content):
    start, end = f'<!-- {region}:start -->', f'<!-- {region}:end -->'
    pattern = rf'({re.escape(start)}\n).*?(\n[ \t]*{re.escape(end)})'
    value, count = re.subn(pattern, lambda item: item[1] + content + item[2], text, flags=re.S)
    if count != 1:
        raise ValueError(f'Expected exactly one region for {region}')
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check the generated pages without writing.')
    check = parser.parse_args().check
    data = json.loads(DATA.read_text(encoding='utf-8'))
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    pages = {
        'index.html': {'problem cards': problem_cards(data, home=True)},
        'which-ai-problem.html': {
            'problem cards': problem_cards(data, home=False),
            'story fallbacks': fallbacks(data),
            'story data': f'<script type="application/json" id="problem-data">{payload}</script>',
        },
    }
    stale = []
    for name, regions in pages.items():
        path = ROOT / name
        original = path.read_text(encoding='utf-8')
        updated = original
        for region, content in regions.items():
            updated = replace_region(updated, region, content)
        if updated != original:
            if check:
                stale.append(name)
            else:
                path.write_text(updated, encoding='utf-8', newline='\n')
    if stale:
        raise SystemExit('Story markup needs regeneration: ' + ', '.join(stale))


if __name__ == '__main__':
    main()
