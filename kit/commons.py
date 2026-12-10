"""Licensed stand-in photos from Wikimedia Commons (no people unless the business's own).

search:  python3 kit/commons.py search "garden path" [--min 1400]
         -> prints candidates: id, size, licence, author, title. Look at the thumbnails
            (download a few with `preview`) before choosing: reject people, logos, text, watermarks.
preview: python3 kit/commons.py preview <pageid> [<pageid> ...]  -> /tmp/commons-<id>.jpg (500px) to view with Read
fetch:   python3 kit/commons.py fetch leads/<slug> <key> <pageid>
         -> leads/<slug>/img/<key>.webp (1600px) + <key>-sm.webp (700px), and records the credit in
            leads/<slug>/credits.json and leads/<slug>/credits.html (the page footer links to it).
Only CC0, public domain, CC BY and CC BY-SA files are accepted.
"""
import json, os, re, subprocess, sys, time, urllib.parse, html
from PIL import Image

UA = 'taste-skill-photos/1.0 (+https://github.com/Leonxlnx/taste-skill)'
API = 'https://commons.wikimedia.org/w/api.php?'
OK = re.compile(r'^(cc0|public domain|pd|cc by(-sa)? [0-9.]+|cc by(-sa)?)', re.I)


def get(url, out=None):
    args = ['curl', '-sSL', '-m', '60', '-A', UA]
    if out:
        subprocess.run(args + ['-o', out, url], check=True); return None
    return subprocess.run(args + [url], check=True, capture_output=True).stdout


def info(pageids):
    q = API + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'formatversion': '2', 'pageids': '|'.join(map(str, pageids)),
                                      'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': '1920',
                                      'iiextmetadatafilter': 'LicenseShortName|LicenseUrl|Artist'})
    return json.loads(get(q))['query']['pages']


def strip(s):
    return re.sub(r'<[^>]+>', '', s or '').strip()


def search(term, minw=1400):
    q = API + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'formatversion': '2', 'generator': 'search', 'gsrnamespace': '6',
                                      'gsrlimit': '40', 'gsrsearch': f'{term} filetype:bitmap', 'prop': 'imageinfo',
                                      'iiprop': 'url|size|mime|extmetadata', 'iiextmetadatafilter': 'LicenseShortName|LicenseUrl|Artist'})
    pages = json.loads(get(q)).get('query', {}).get('pages', [])
    for p in pages:
        ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata', {})
        lic = md.get('LicenseShortName', {}).get('value', '')
        if ii.get('width', 0) < minw or ii.get('mime') not in ('image/jpeg', 'image/png') or not OK.match(lic):
            continue
        print(f"{p['pageid']}\t{ii['width']}x{ii['height']}\t{lic}\t{strip(md.get('Artist', {}).get('value'))[:40]}\t{p['title'][5:90]}")


def preview(ids):
    for p in info(ids):
        ii = p['imageinfo'][0]
        thumb = ii['thumburl'].replace('1920px-', '500px-')
        out = f'/tmp/commons-{p["pageid"]}.jpg'
        get(thumb, out); time.sleep(1); print(out)


def fetch(d, key, pid):
    p = info([pid])[0]; ii = p['imageinfo'][0]; md = ii.get('extmetadata', {})
    lic = md.get('LicenseShortName', {}).get('value', '')
    assert OK.match(lic), f'licence not allowed: {lic}'
    tmp = f'/tmp/commons-{pid}-full'
    get(ii.get('thumburl') or ii['url'], tmp)
    im = Image.open(tmp).convert('RGB')
    os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    b = im.copy(); b.thumbnail((1600, 1600)); b.save(os.path.join(d, 'img', f'{key}.webp'), quality=80)
    s = im.copy(); s.thumbnail((700, 700)); s.save(os.path.join(d, 'img', f'{key}-sm.webp'), quality=80)
    cj = os.path.join(d, 'credits.json')
    credits = json.load(open(cj)) if os.path.exists(cj) else []
    credits = [c for c in credits if c['key'] != key]
    credits.append({'key': key, 'author': strip(md.get('Artist', {}).get('value')) or 'Unknown', 'licence': lic,
                    'licence_url': md.get('LicenseUrl', {}).get('value', ''), 'page': ii['descriptionurl']})
    json.dump(credits, open(cj, 'w'), indent=1)
    items = ''.join(f'<li><a href="{html.escape(c["page"])}">{html.escape(c["author"])}</a>, '
                    + (f'<a href="{html.escape(c["licence_url"])}">{html.escape(c["licence"])}</a>' if c['licence_url'] else html.escape(c['licence'])) + '</li>'
                    for c in credits)
    open(os.path.join(d, 'credits.html'), 'w').write(f'<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><title>Photograph credits</title><style>body{{font:16px/1.6 system-ui;max-width:640px;margin:48px auto;padding:0 24px}}</style></head><body><h1>Photograph credits</h1><ul>{items}</ul><p><a href="index.html">Back to the homepage</a></p></body></html>')
    print(f'{d}/img/{key}.webp from {ii["descriptionurl"]} ({lic})')


def rsearch(term, n=12):
    """Search via api.wikimedia.org (separate rate limit from commons.wikimedia.org) and make /tmp/commons-sheet.jpg."""
    url = 'https://api.wikimedia.org/core/v1/commons/search/page?' + urllib.parse.urlencode({'q': term + ' filetype:bitmap', 'limit': n})
    pages = json.loads(get(url)).get('pages', [])
    sheet = Image.new('RGB', (6 * 300, ((len(pages) + 5) // 6) * 230), 'white')
    for k, pg in enumerate(pages):
        print(k, pg['id'], pg['title'][5:90])
        th = (pg.get('thumbnail') or {}).get('url')
        if th:
            th = re.sub(r'/(\d+)px-', '/330px-', th.split('?')[0])
            try:
                get(th, '/tmp/rs.jpg'); im = Image.open('/tmp/rs.jpg').convert('RGB'); im.thumbnail((290, 220))
                sheet.paste(im, ((k % 6) * 300, (k // 6) * 230))
            except Exception as e:
                print('  thumb failed', e)
    sheet.save('/tmp/commons-sheet.jpg'); print('/tmp/commons-sheet.jpg')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'rsearch':
        rsearch(sys.argv[2]); sys.exit()
    if cmd == 'search':
        minw = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 1400
        search(sys.argv[2], minw)
    elif cmd == 'preview':
        preview(sys.argv[2:])
    elif cmd == 'fetch':
        fetch(sys.argv[2], sys.argv[3], sys.argv[4])
