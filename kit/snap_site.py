"""Screenshot a business's current website for the PDF's "Your site today" thumbnail,
and list its images, colours and fonts to help build the concept.

usage: python3 kit/snap_site.py leads/<slug> https://their-site.com.au
writes leads/<slug>/today.png (1440x900 first screen) and prints a JSON summary:
  images (src, natural size) largest first, link-hrefs that reveal software (ubereats, doordash,
  opentable, hipages, fresha, cliniko, servicem8, ...), computed font families, and a rough colour count.
"""
import json, os, sys, re
from playwright.sync_api import sync_playwright

SOFT = ['ubereats', 'doordash', 'menulog', 'opentable', 'sevenrooms', 'quandoo', 'resdiary', 'nowbookit', 'mryum', 'meandu',
        'hipages', 'serviceseeking', 'oneflare', 'airtasker', 'fresha', 'timely', 'kitomba', 'square.site', 'squareup',
        'cliniko', 'nookal', 'halaxy', 'servicem8', 'tradify', 'jobber', 'cleancloud', 'mechanicdesk', 'calendly',
        'wix', 'squarespace', 'weebly', 'godaddy', 'wordpress.com']


def main(d, url):
    os.makedirs(d, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        try:
            pg.goto(url, wait_until='networkidle', timeout=45000)
        except Exception as e:
            print(json.dumps({'error': f'could not load: {e}'.splitlines()[0]})); b.close(); return
        pg.wait_for_timeout(2500)
        pg.screenshot(path=os.path.join(d, 'today.png'))
        info = pg.evaluate('''() => {
          const imgs=[...document.images].map(i=>({src:i.currentSrc||i.src,w:i.naturalWidth,h:i.naturalHeight,alt:i.alt||''})).filter(i=>i.w>=300);
          const bgs=[...document.querySelectorAll('*')].map(e=>getComputedStyle(e).backgroundImage).filter(v=>v&&v.startsWith('url(')).map(v=>v.slice(5,-2));
          const links=[...document.querySelectorAll('a[href],iframe[src],script[src]')].map(a=>a.href||a.src);
          const fonts={};[...document.querySelectorAll('h1,h2,h3,p,a,body')].forEach(e=>{const f=getComputedStyle(e).fontFamily;fonts[f]=(fonts[f]||0)+1});
          const cols={};[...document.querySelectorAll('*')].slice(0,3000).forEach(e=>{const s=getComputedStyle(e);[s.backgroundColor,s.color].forEach(c=>{if(c&&c!=='rgba(0, 0, 0, 0)')cols[c]=(cols[c]||0)+1})});
          const mail=[...document.querySelectorAll('a[href^="mailto:"]')].map(a=>a.href.slice(7).split('?')[0]);
          const tel=[...document.querySelectorAll('a[href^="tel:"]')].map(a=>a.href.slice(4));
          return {title:document.title, imgs:imgs.sort((a,b)=>b.w*b.h-a.w*a.h).slice(0,25), bgs:[...new Set(bgs)].slice(0,10), links, fonts, cols, mail:[...new Set(mail)], tel:[...new Set(tel)], text:document.body.innerText.slice(0,4000)};
        }''')
        b.close()
    soft = sorted({s for s in SOFT for l in info['links'] if s in l.lower()})
    info['software_hints'] = soft
    info['links'] = [l for l in info['links'] if any(s in l.lower() for s in SOFT)][:20]
    info['cols'] = sorted(info['cols'].items(), key=lambda x: -x[1])[:12]
    info['fonts'] = sorted(info['fonts'].items(), key=lambda x: -x[1])[:5]
    print(json.dumps(info, indent=1)[:12000])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
