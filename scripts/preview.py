#!/usr/bin/env python3
"""Create navigable file:// review copies when an HTTP server is unavailable."""

import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT.parent / 'tmp/site-preview')
    args = parser.parse_args()
    preview = args.output.resolve()
    if preview == ROOT or ROOT in preview.parents:
        parser.error('Review copies must be outside the production site directory.')
    for path in ROOT.rglob('*.html'):
        if any(part in ('src', 'scripts') for part in path.relative_to(ROOT).parts):
            continue
        target = preview / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)

        def rewrite(match):
            attribute, url = match.groups()
            if not url.startswith('/') or url.startswith('//'):
                return match.group(0)
            resource_path, separator, fragment = url.partition('#')
            resource = ROOT / resource_path.lstrip('/')
            if resource_path.endswith('/'):
                resource = resource / 'index.html'
            if resource.suffix == '.html' and resource.exists():
                resource = preview / resource.relative_to(ROOT)
            return f'{attribute}="{resource.as_uri()}{separator}{fragment}"'

        content = re.sub(r'(href|src)="([^"]*)"', rewrite, path.read_text())
        # Error pages already have this directive; duplicate directives are harmless in review copies.
        content = content.replace('</head>', '<meta name="robots" content="noindex, nofollow"></head>')
        target.write_text(content)
    for lang, path in (('fr', 'index.html'), ('en', 'en/index.html')):
        for width in (320, 390):
            (preview / f'mobile-{lang}-{width}.html').write_text(
                f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
                '<meta name="robots" content="noindex, nofollow"><title>Aperçu mobile — Alain Lebret</title></head>'
                '<body style="margin:0;display:flex;justify-content:center;min-height:100vh;background:#e6ecf1">'
                f'<iframe title="Aperçu mobile {width} px" src="{(preview / path).as_uri()}" '
                f'style="width:{width}px;height:100vh;border:0;background:white;flex:none"></iframe></body></html>')
    print(f'French: {(preview / "index.html").as_uri()}')
    print(f'English: {(preview / "en/index.html").as_uri()}')
    print(f'Mobile (320px): {(preview / "mobile-fr-320.html").as_uri()}')
    print(f'Mobile (390px): {(preview / "mobile-en-390.html").as_uri()}')
    print('Local review copies only. HTTP redirects and hosting must be checked separately.')


if __name__ == '__main__':
    main()
