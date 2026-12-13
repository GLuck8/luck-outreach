"""Screenshot a lead's concept page and render its two-page pitch PDF.

usage (from the repo root):  python3 kit/make_pdf.py leads/<slug> [leads/<slug> ...]

Reads leads/<slug>/lead.json, needs leads/<slug>/index.html (python3 kit/build.py first).
Writes leads/<slug>/pdf-desk.jpg, pdf-mob.jpg, concept.pdf and copies the PDF to
site/concepts/<pdf_name>.pdf (pdf_name = the slug part of lead.json pdf.link).
"""
import json, os, sys, shutil, threading, functools, http.server, socketserver, html
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, 'kit')
PORT = int(os.environ.get("PDF_PORT", "5399"))  # set PDF_PORT to run several builds at once


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    handler.log_message = lambda *a, **k: None
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def shoot(p, rel, d):
    url = f'http://127.0.0.1:{PORT}/{rel}/index.html'
    pg = p.new_page(viewport={'width': 1440, 'height': 900}, device_scale_factor=1.5, reduced_motion='reduce')
    pg.goto(url, wait_until='networkidle')
    h = pg.evaluate('document.body.scrollHeight')
    for y in range(0, h, 600):
        pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(100)
    pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(d, 'shot-desk.png'), full_page=True); pg.close()
    pg = p.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg.goto(url, wait_until='networkidle'); pg.wait_for_timeout(2000)
    pg.screenshot(path=os.path.join(d, 'shot-mob.png')); pg.close()
    Image.open(os.path.join(d, 'shot-desk.png')).crop((0, 0, 2160, 2080)).convert('RGB').save(os.path.join(d, 'pdf-desk.jpg'), quality=82, optimize=True)
    Image.open(os.path.join(d, 'shot-mob.png')).convert('RGB').save(os.path.join(d, 'pdf-mob.jpg'), quality=82, optimize=True)


def fill(L, d):
    P = L['pdf']
    t = open(os.path.join(KIT, 'pdf_template.html')).read()
    today_png = os.path.join(d, 'today.png')
    thumb = ''
    if os.path.exists(today_png):
        Image.open(today_png).convert('RGB').save(os.path.join(d, 'pdf-today.jpg'), quality=82, optimize=True)
        thumb = '<div class="thumb"><img src="pdf-today.jpg"></div>'
    sav = ''
    if P.get('savings'):
        s = P['savings']
        sav = f'<div class="save"><div class="k">{s["title"]}</div><p>{s["text"]}</p><small>{html.escape(s.get("source", ""))}</small></div>'
    rep = {
        '{{NAME}}': html.escape(L['name']), '{{SUB}}': P['sub'], '{{DOMAIN}}': html.escape(P['domain']),
        '{{TODAY_TITLE}}': P.get('today_title', 'Your site today'),
        '{{TODAY_LI}}': ''.join(f'<li>{x}</li>' for x in P['today']), '{{TODAY_THUMB}}': thumb,
        '{{NEW_LI}}': ''.join(f'<li>{x}</li>' for x in P['new']), '{{SAVINGS}}': sav,
        '{{PRICE}}': P['price'], '{{PRICE_NOTE}}': P['price_note'],
        '{{INCLUDES}}': ''.join(f'<li>{x}</li>' for x in P['includes']), '{{LINK}}': P['link'],
    }
    for k, v in rep.items():
        t = t.replace(k, v)
    if sav:
        t = t.replace('<section class="page">\n  <div class="head">', '<section class="page">\n  <div class="head">', 1)
        t = t.replace('<div class="cols">', '<div class="cols has-save">')
    open(os.path.join(d, 'pdf.html'), 'w').write(t)


def main(dirs):
    httpd = serve()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for rel in dirs:
            rel = rel.rstrip('/')
            d = os.path.join(ROOT, rel)
            L = json.load(open(os.path.join(d, 'lead.json')))
            shoot(b, rel, d)
            fill(L, d)
            pg = b.new_page()
            pg.goto(f'http://127.0.0.1:{PORT}/{rel}/pdf.html', wait_until='networkidle'); pg.wait_for_timeout(800)
            n_pages = pg.evaluate("document.querySelectorAll('section.page').length")
            out = os.path.join(d, 'concept.pdf')
            pg.pdf(path=out, format='A4', print_background=True, margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'})
            # overflow check: each section is one A4 page; content taller than a page spills
            over = pg.evaluate("[...document.querySelectorAll('section.page')].map(s=>{const f=s.querySelector('.foot');return f.getBoundingClientRect().bottom>s.getBoundingClientRect().bottom-30})")
            pg.close()
            name = L['pdf']['link'].rstrip('/').split('/')[-1]
            os.makedirs(os.path.join(ROOT, 'site', 'concepts'), exist_ok=True)
            shutil.copy(out, os.path.join(ROOT, 'site', 'concepts', f'{name}.pdf'))
            print(f'{rel}: concept.pdf' if not any(over) else f'{rel}: WARNING page overflow, shorten the copy:', f' ({os.path.getsize(out)//1024} KB, {n_pages} pages, overflow={over}) -> site/concepts/{name}.pdf')
        b.close()
    httpd.shutdown()


if __name__ == '__main__':
    main(sys.argv[1:])
