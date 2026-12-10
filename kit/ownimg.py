"""Fetch a business's own photo into a lead folder.

  python3 kit/ownimg.py leads/<slug> <key> <url>       -> img/<key>.webp (1600px) + <key>-sm.webp (700px)
  python3 kit/ownimg.py leads/<slug> logo <url> --png  -> img/logo.png (trimmed, as-is)
  python3 kit/ownimg.py --peek <url>...                -> /tmp/peek-<n>.jpg previews and sizes

Uses Playwright's request context (goes through the same proxy as the browser).
"""
import io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright


def fetch(urls):
    out = []
    with sync_playwright() as p:
        req = p.request.new_context(extra_http_headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126 Safari/537.36'})
        for u in urls:
            r = req.get(u, timeout=45000)
            if not r.ok:
                raise SystemExit(f'{r.status} for {u}')
            out.append(r.body())
        req.dispose()
    return out


def main():
    a = sys.argv[1:]
    if a[0] == '--peek':
        for i, b in enumerate(fetch(a[1:])):
            im = Image.open(io.BytesIO(b)).convert('RGB')
            print(i, im.size, a[1 + i][:120])
            im.thumbnail((900, 900)); im.save(f'/tmp/peek-{i}.jpg', quality=75)
        return
    d, key, url = a[0], a[1], a[2]
    os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    b = fetch([url])[0]
    im = Image.open(io.BytesIO(b))
    if '--png' in a:
        im = im.convert('RGBA')
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        im.save(os.path.join(d, 'img', f'{key}.png'))
        print(key, im.size)
        return
    im = im.convert('RGB')
    big = im.copy(); big.thumbnail((1600, 1600)); big.save(os.path.join(d, 'img', f'{key}.webp'), quality=82)
    sm = im.copy(); sm.thumbnail((700, 700)); sm.save(os.path.join(d, 'img', f'{key}-sm.webp'), quality=80)
    print(key, im.size)


if __name__ == '__main__':
    main()
