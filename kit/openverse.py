"""Openverse stand-in photos (CC0 / PDM / CC BY / CC BY-SA). Use when Wikimedia Commons rate-limits.

  python3 kit/openverse.py search "<term>"            -> id, size, licence, source, title
  python3 kit/openverse.py sheet <id>...               -> /tmp/ov-sheet.jpg contact sheet (numbered in order)
  python3 kit/openverse.py fetch leads/<slug> <key> <id> [--crop l,t,r,b]   (crop as fractions 0..1)
      -> img/<key>.webp (1600px) + <key>-sm.webp (700px), credits.json + credits.html

Pick photos with no people in them (hands are fine). Prefer images at least 1200px wide.
"""
import html, io, json, os, subprocess, sys, urllib.parse
from PIL import Image

API = 'https://api.openverse.org/v1/images/'
UA = 'luck-outreach/1.0 (+https://luckstudio.au)'


def get(url):
    return subprocess.run(['curl', '-sSL', '-m', '60', '-A', UA, url], check=True, capture_output=True).stdout


CACHE = '/tmp/ov-cache.json'


def meta(i):
    c = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    if i in c:
        return c[i]
    m = json.loads(get(API + i + '/'))
    if 'url' not in m:
        raise SystemExit(f'Openverse: {m}')
    return m


def search(q):
    qs = urllib.parse.urlencode({'q': q, 'license': 'cc0,pdm,by,by-sa', 'page_size': 20, 'mature': 'false'})
    d = json.loads(get(API + '?' + qs))
    if 'results' not in d:
        raise SystemExit(f'Openverse: {d}')
    c = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    c.update({r['id']: r for r in d['results']}); json.dump(c, open(CACHE, 'w'))
    for r in d['results']:
        print(r['id'], f"{r.get('width')}x{r.get('height')}", r['license'], r['source'], (r.get('title') or '')[:50])


def sheet(ids):
    t = Image.new('RGB', (6 * 300, ((len(ids) + 5) // 6) * 230), 'white')
    for n, i in enumerate(ids):
        try:
            im = Image.open(io.BytesIO(get(meta(i).get('thumbnail') or meta(i)['url']))).convert('RGB')
            im.thumbnail((290, 220)); t.paste(im, ((n % 6) * 300, (n // 6) * 230))
        except Exception as e:
            print(n, i, 'thumb failed', e)
    t.save('/tmp/ov-sheet.jpg'); print('/tmp/ov-sheet.jpg')


def fetch(d, key, i, crop=None):
    m = meta(i)
    im = Image.open(io.BytesIO(get(m['url']))).convert('RGB')
    if crop:
        l, t, r, b = [float(x) for x in crop.split(',')]
        im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
    os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    big = im.copy(); big.thumbnail((1600, 1600)); big.save(os.path.join(d, 'img', f'{key}.webp'), quality=82)
    sm = im.copy(); sm.thumbnail((700, 700)); sm.save(os.path.join(d, 'img', f'{key}-sm.webp'), quality=80)
    lic = ('CC0' if m['license'] == 'cc0' else 'Public domain' if m['license'] == 'pdm' else f"CC {m['license'].upper()} {m.get('license_version') or ''}").strip()
    cj = os.path.join(d, 'credits.json')
    credits = json.load(open(cj)) if os.path.exists(cj) else []
    credits = [c for c in credits if c['key'] != key]
    credits.append({'key': key, 'author': m.get('creator') or 'Unknown', 'licence': lic, 'licence_url': m.get('license_url') or '',
                    'page': m.get('foreign_landing_url') or m['url']})
    json.dump(credits, open(cj, 'w'), indent=1)
    items = ''.join(f'<li><a href="{html.escape(c["page"])}">{html.escape(c["author"])}</a>, '
                    + (f'<a href="{html.escape(c["licence_url"])}">{html.escape(c["licence"])}</a>' if c['licence_url'] else html.escape(c['licence'])) + '</li>'
                    for c in credits)
    open(os.path.join(d, 'credits.html'), 'w').write(f'<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><title>Photograph credits</title><style>body{{font:16px/1.6 system-ui;max-width:640px;margin:48px auto;padding:0 24px}}</style></head><body><h1>Photograph credits</h1><ul>{items}</ul><p><a href="index.html">Back to the homepage</a></p></body></html>')
    print(f'{d}/img/{key}.webp {im.size} from {m.get("foreign_landing_url")} ({lic})')


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'search':
        search(sys.argv[2])
    elif c == 'sheet':
        sheet(sys.argv[2:])
    elif c == 'fetch':
        crop = sys.argv[sys.argv.index('--crop') + 1] if '--crop' in sys.argv else None
        fetch(sys.argv[2], sys.argv[3], sys.argv[4], crop)
