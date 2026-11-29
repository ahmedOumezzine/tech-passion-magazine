#!/usr/bin/env python3
"""Check local HTML links, assets and fragments using only the standard library."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, sys, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
DOCS=(ROOT/'docs').resolve()
BASE=json.loads((ROOT/'editions.json').read_text(encoding='utf-8'))['base_url'].rstrip('/')+'/'
class Scan(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]; self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'): self.ids.add(a['id'])
        if tag in ('a','link','img','script'):
            for name in ('href','src'):
                if a.get(name): self.links.append(a[name])
    handle_startendtag=handle_starttag
pages={}
for file in DOCS.rglob('*.html'):
    scan=Scan();scan.feed(file.read_text(encoding='utf-8'));pages[file]=scan
errors=[];n=0
for file,scan in pages.items():
    for url in scan.links:
        parts=urlsplit(url)
        if url.startswith(BASE): target=(DOCS/unquote(url[len(BASE):].split('#')[0].split('?')[0])).resolve()
        elif parts.scheme or parts.netloc: continue
        else: target=(file.parent/unquote(parts.path)).resolve() if parts.path else file
        if target.is_dir(): target=target/'index.html'
        if not target.is_relative_to(DOCS) or not target.is_file(): errors.append(f'{file.relative_to(DOCS)}: missing {url}');continue
        n+=1
        if parts.fragment and target in pages and unquote(parts.fragment) not in pages[target].ids:
            errors.append(f'{file.relative_to(DOCS)}: missing fragment {url}')
try:
    tree=ET.parse(DOCS/'sitemap.xml'); ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
    for el in tree.findall('.//s:loc',ns):
        if not el.text or not el.text.startswith(BASE): errors.append('Unexpected sitemap URL'); continue
        path=DOCS/el.text[len(BASE):]
        if path.is_dir():path=path/'index.html'
        if not path.is_file():errors.append('Missing sitemap page '+el.text)
except Exception as e: errors.append('Sitemap: '+str(e))
if errors:
    print('\n'.join(errors)); sys.exit(1)
print(f'OK : {len(pages)} pages HTML, {n} références locales, sitemap valide. Les liens externes ne sont pas audités.')
