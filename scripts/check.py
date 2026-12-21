#!/usr/bin/env python3
"""Check generated routes, local links, metadata and language counterparts."""

from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import posixpath
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://alainlebret.com'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.lang = None
        self.ids = []
        self.urls = []
        self.h1 = 0
        self.canonicals = []
        self.alternates = {}
        self.description = False
        self.noindex = False
        self.title = ''
        self.in_title = False
        self.structured_data = []
        self.in_json = False
        self.feed(path.read_text())

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'html':
            self.lang = attrs.get('lang')
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'h1':
            self.h1 += 1
        if tag in ('a', 'link') and 'href' in attrs:
            self.urls.append(attrs['href'])
        if tag in ('img', 'script') and 'src' in attrs:
            self.urls.append(attrs['src'])
        if tag == 'img' and 'alt' not in attrs:
            raise ValueError(f'Missing image alternative text: {self.path}')
        if tag == 'link':
            if attrs.get('rel') == 'canonical':
                self.canonicals.append(attrs['href'])
            if attrs.get('rel') == 'alternate':
                self.alternates[attrs.get('hreflang')] = attrs['href']
        if tag == 'meta' and attrs.get('name') == 'description':
            self.description = bool(attrs.get('content'))
        if tag == 'meta' and attrs.get('name') == 'robots':
            self.noindex = 'noindex' in attrs.get('content', '')
        if tag == 'title':
            self.in_title = True
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.in_json = True

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        if tag == 'script':
            self.in_json = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_json:
            self.structured_data.append(json.loads(data))


def main():
    errors = []
    pages = {}
    excluded = {'.git', 'src', 'scripts', 'google1db3c865cbee7f37.html'}
    redirects = {'resume.html', 'teaching.html', 'projects.html', 'publications.html'}
    for path in ROOT.rglob('*.html'):
        relative = path.relative_to(ROOT)
        if set(relative.parts) & excluded:
            continue
        pages[relative.as_posix()] = Page(path)

    def fail(message):
        errors.append(message)

    def resolve(current, url):
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            return None, None
        path = unquote(parsed.path)
        if not path:
            target = current
        else:
            target = posixpath.normpath(path.lstrip('/') if path.startswith('/') else posixpath.join(posixpath.dirname(current), path))
            if path.endswith('/'):
                target = (target.rstrip('/') + '/index.html').lstrip('./')
            elif (ROOT / target).is_dir():
                target = target.rstrip('/') + '/index.html'
        return target, unquote(parsed.fragment)

    if (ROOT / 'courses').exists() or any(
        urlsplit(url).path.startswith('/courses/') for page in pages.values() for url in page.urls
    ):
        fail('Archived teaching PDFs must stay outside the published site')

    local_links = 0
    counterpart_links = 0
    for name, page in pages.items():
        if page.lang not in ('fr', 'en'):
            fail(f'{name}: missing or unexpected language')
        if len(page.ids) != len(set(page.ids)):
            fail(f'{name}: duplicate IDs')
        if not page.title or len(page.canonicals) != 1:
            fail(f'{name}: missing title or single canonical')
        if name not in redirects:
            if page.h1 != 1 or not page.description:
                fail(f'{name}: expected one h1 and a description')
            expected = ORIGIN + '/' + name.removesuffix('index.html')
            if page.canonicals != [expected]:
                fail(f'{name}: canonical does not match route')
        for url in page.urls:
            target, fragment = resolve(name, url)
            if target is None:
                continue
            local_links += 1
            if not (ROOT / target).is_file():
                fail(f'{name}: missing link target {url} ({target})')
            elif fragment and target in pages and fragment not in pages[target].ids:
                fail(f'{name}: missing anchor {url}')
        for lang, url in page.alternates.items():
            if not url.startswith(ORIGIN + '/'):
                fail(f'{name}: alternate must be absolute')
                continue
            target, _ = resolve(name, url.removeprefix(ORIGIN))
            other = pages.get(target)
            if not other or other.lang != lang:
                fail(f'{name}: invalid language counterpart {url}')
            elif other.alternates.get(page.lang) != page.canonicals[0]:
                fail(f'{name}: non-reciprocal language counterpart {url}')
            counterpart_links += 1

    titles = Counter(page.title for page in pages.values() if page.path.name not in redirects and page.path.name != '404.html')
    for title, count in titles.items():
        if count > 1:
            fail(f'Duplicate page title: {title}')
    sitemap = ET.parse(ROOT / 'sitemap.xml')
    locations = [node.text for node in sitemap.findall('.//{*}loc')]
    expected = {page.canonicals[0] for name, page in pages.items() if not page.noindex}
    if set(locations) != expected or len(locations) != len(set(locations)):
        fail('Sitemap does not match generated indexable pages')
    books = json.loads((ROOT / 'src/data/books.json').read_text())
    for book in books:
        if book['status'] != 'preparation' or any(channel['url'] for channel in book['channels'].values()):
            fail('Book status differs from the confirmed preparation status')
    if (ROOT / 'CNAME').read_bytes() != b'alainlebret.com':
        fail('CNAME must remain byte-identical to the upstream file')
    for page in pages.values():
        if 'https://alainlebret.github.io/' in ''.join(page.canonicals) + ''.join(page.alternates.values()):
            fail(f'{page.path}: old domain in SEO metadata')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'OK: {len(pages)} HTML pages, {local_links} local links, {counterpart_links} reciprocal language links, {len(locations)} sitemap entries.')
    print('OK: metadata, anchors, JSON-LD, manual statuses and exclusion of archived course PDFs.')


if __name__ == '__main__':
    main()
