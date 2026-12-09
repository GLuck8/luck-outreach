import json, html, os

KIT = os.path.dirname(os.path.abspath(__file__))
ICONS = json.load(open(os.path.join(KIT, 'icons.json')))
ARROW = '<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/><path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>'
CHEV = '<svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
e = html.escape


def icon(name, size=56):
    return f'<svg class="step-icon" viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def img(k, alt, extra=''):
    return f'<img src="img/{k}.webp" srcset="img/{k}-sm.webp 700w, img/{k}.webp 1600w" sizes="(max-width: 1023px) 100vw, 60vw" alt="{e(alt)}" {extra} decoding="async">'


def field(f):
    fid, label, kind, err = f['id'], f['label'], f.get('type', 'text'), f.get('err', '')
    full = ' field--full' if kind in ('textarea', 'file') else ''
    req = '' if kind == 'file' else ' required'
    desc = '' if kind == 'file' else f' aria-describedby="f-{fid}-err"'
    if kind == 'textarea':
        ctl = f'<textarea id="f-{fid}" name="{fid}" rows="3"{req}{desc}></textarea>'
    elif kind == 'select':
        opts = ''.join(f'<option>{e(o)}</option>' for o in f['options'])
        ctl = f'<select id="f-{fid}" name="{fid}"{req}{desc}><option value="">Choose one</option>{opts}</select>'
    elif kind == 'file':
        ctl = f'<input id="f-{fid}" name="{fid}" type="file" accept="image/*" multiple>'
    else:
        ac = {'tel': ' autocomplete="tel" inputmode="tel"', 'email': ' autocomplete="email" inputmode="email"'}.get(kind, '')
        if fid == 'name': ac = ' autocomplete="name"'
        if fid == 'suburb': ac = ' autocomplete="address-level2"'
        ctl = f'<input id="f-{fid}" name="{fid}" type="{kind}"{ac}{req}{desc}>'
    errp = '' if kind == 'file' else f'\n            <p class="field__error" id="f-{fid}-err" hidden>{e(err)}</p>'
    return f'<div class="field{full}"><label for="f-{fid}">{e(label)}</label>\n            {ctl}{errp}</div>'


def build(L):
    c = L['colors']
    tel = L['phone'].replace(' ', '').replace('(', '').replace(')', '')
    nav_links = ''.join(f'<div class="nav__item"><a class="nav__link" href="#{h}">{e(w)}</a></div>' for w, h in L['nav'][1:])
    menu_rows = ''.join(f'<a href="#svc-{i}">{e(r[0])}<span>{e(r[2])}</span></a>' for i, r in enumerate(L['services']))
    rows = ''.join(f'<li id="svc-{i}"><span class="rows__name">{e(r[0])}<small>{e(r[1])}</small></span></li>' for i, r in enumerate(L['services']))
    steps = ''
    for n, (ic, h3, p) in enumerate(L['steps'], 1):
        steps += f'''
        <article class="card card--row span-4">
          <div class="step-top"><span class="step-num">{n}</span>{icon(ic)}</div>
          <h3>{e(h3)}</h3>
          <p>{e(p)}</p>
        </article>'''
    quotes = ''
    if L.get('quotes'):
        q = ''.join(f'''
        <figure class="quote span-4">
          <blockquote>“{e(t)}”</blockquote>
          <div class="person"><img src="{L['quote_mark']}" alt="" width="40" height="40"><span><span class="person__name">{e(n)}</span><span class="person__role">{e(w)}</span></span></div>
        </figure>''' for t, n, w in L['quotes'])
        quotes = f'<div class="reviews grid">{q}\n      </div>'
    ba = ''
    if L.get('beforeafter'):
        b = L['beforeafter']
        ba = f'''
  <section class="section" id="work" aria-labelledby="work-h">
    <div class="wrap">
      <div class="section-head"><h2 id="work-h">{b['h2']}</h2><p>{e(b['p'])}</p></div>
      <div class="grid ba">
        <figure class="ba__frame span-6"><span class="ba__tag">Before</span>{img('before', b['before_alt'], 'loading="lazy"')}</figure>
        <figure class="ba__frame span-6"><span class="ba__tag">After</span>{img('after', b['after_alt'], 'loading="lazy"')}</figure>
      </div>
    </div>
  </section>'''
    smsphoto = f'<img class="sms__photo" src="img/sms-sm.webp" alt="" width="88" height="88" loading="lazy">' if L.get('sms_photo') else ''
    info_rows = ''.join(f'<li><span class="rows__name">{e(a)}</span><span class="rows__value">{b}</span></li>' for a, b in L['info'])
    fields = '\n          '.join(field(f) for f in L['fields'])
    credits = f'<a class="credits" href="credits.html">{e(L["credits"])}</a>' if L.get('credits') else ''
    action = L['action']
    logo = L['logo_html']
    cols = ''.join(f'<div class="span-2 footer__col"><h3>{e(h)}</h3><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul></div>' for h, items in L['footer'])
    LINES = '<span class="po-lines {cls}" aria-hidden="true"></span>'
    lines = lambda cls: LINES.format(cls=cls) if L.get('lines') else ''
    if L.get('hero_style') == 'photo':
        hero = f'''  <section class="hero hero--full" data-enter aria-labelledby="hero-h">
    <div class="hero-full__media"><img src="img/hero.webp" srcset="img/hero-sm.webp 700w, img/hero.webp 1600w" sizes="100vw" alt="{e(L['hero_alt'])}" style="object-position: {L.get('hero_pos', '50% 50%')}" fetchpriority="high" decoding="async"></div>
    {lines('po-lines--hero')}
    <div class="wrap hero-full__wrap">
      <div class="hero-full__text">
        <p class="hero__kicker"><span class="dot" aria-hidden="true"></span>{e(L['kicker'])}</p>
        <h1 id="hero-h">{L['h1']}</h1>
        <p class="hero__lead">{e(L['lead'])}</p>
        <div class="btn-row"><a class="btn btn--primary" href="#{L['form_id']}">{e(action)}{ARROW}</a><a class="btn btn--secondary" href="tel:{tel}">Call {e(L['phone'])}</a></div>
      </div>
      <div class="ly-float hero-full__float">
        <div class="ly-float__row"><span>{e(L['float'][0])}</span><span>{e(L['float'][1])}</span></div>
        <div class="ly-float__title">{e(L['float'][2])}</div>
      </div>
    </div>
  </section>'''
    else:
        hero = f'''  <section class="hero hero--split ground-band" data-enter aria-labelledby="hero-h">
    <div class="wrap"><div class="hero-text grid hero__grid">
      <div class="hero__text span-5">
        <p class="hero__kicker"><span class="dot" aria-hidden="true"></span>{e(L['kicker'])}</p>
        <h1 id="hero-h">{L['h1']}</h1>
        <p class="hero__lead">{e(L['lead'])}</p>
        <div class="btn-row"><a class="btn btn--primary" href="#{L['form_id']}">{e(action)}{ARROW}</a><a class="btn btn--secondary" href="tel:{tel}">Call {e(L['phone'])}</a></div>
      </div>
      <div class="hero__media span-6 start-7">
        <img src="img/hero.webp" srcset="img/hero-sm.webp 700w, img/hero.webp 1600w" sizes="(max-width: 1023px) 100vw, 60vw" alt="{e(L['hero_alt'])}" style="--ly-pos: {L.get('hero_pos', '50% 50%')}" fetchpriority="high" decoding="async">
        <div class="ly-float">
          <div class="ly-float__row"><span>{e(L['float'][0])}</span><span>{e(L['float'][1])}</span></div>
          <div class="ly-float__title">{e(L['float'][2])}</div>
        </div>
      </div>
    </div></div>
  </section>'''
    return f'''<!doctype html>
<html lang="en-AU" data-type="service" data-radius="soft" data-buttons="arrow" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(L['title'])}</title>
<meta name="description" content="{e(L['desc'])}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(L['title'])}">
<meta property="og:description" content="{e(L['desc'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{L['favicon']}">
<meta name="theme-color" content="{c['bg']}">
<meta name="site-kind" content="other">
<meta name="page-type" content="service">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{L['fonts_query']}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/system.css">
<link rel="stylesheet" href="assets/ui/cards.css">
<link rel="stylesheet" href="assets/motion/motion.css">
<link rel="stylesheet" href="assets/backgrounds/backgrounds.css">
<link rel="stylesheet" href="assets/layout/layout.css">
<style>
:root {{
  --p-bg: {c['bg']}; --p-surface: {c['surface']}; --p-ink: {c['ink']}; --p-muted: {c['muted']}; --band: {c['band']}; --band-muted: {c['band_muted']};
  --p-accent: {c['accent']}; --p-accent-ink: {c['action_ink']}; --p-action: {c['action']}; --p-action-ink: {c['action_ink']};
  --p-inv-bg: {c['ink']}; --p-inv-surface: {c['ink']}; --p-inv-ink: {c['bg']}; --p-inv-muted: #a3a8ad;
  --p-inv-accent: {c['accent']}; --p-inv-accent-ink: {c['action_ink']}; --p-inv-action: {c['action']}; --p-inv-action-ink: {c['action_ink']};
  --font-display: {L['font_display']};
  --font-text: {L['font_text']};
  --display-weight: {L.get('display_weight', 400)};
  --display-tracking: -0.018em;
  --display-tracking-xl: -0.024em;
  --ly-scale: 1;
}}
</style>
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<script src="assets/backgrounds/backgrounds.js"></script>
<script>document.documentElement.classList.add('mo-js');setTimeout(()=>document.documentElement.classList.add('mo-safe'),2500)</script>
<link rel="modulepreload" href="assets/moments/moments.js">
<link rel="modulepreload" href="assets/moments/lib.js">
<link rel="modulepreload" href="assets/moments/word-highlight/moment.js">
<style>
  .nav__logo img {{ display: block; height: {L.get('logo_h', 32)}px; width: auto; }}
  .nav__logo .wm {{ font-family: var(--font-display); font-size: 22px; letter-spacing: -0.01em; }}
  .nav__logo {{ display: flex; align-items: center; gap: 10px; }}
  .rows .rows__name small {{ display: block; font-weight: 400; color: var(--muted); font-size: var(--t-body); margin-top: var(--s-1); }}
  .svc__photo {{ position: relative; overflow: hidden; border-radius: var(--r-lg); height: min(600px, var(--ly-fit)); }}
  .svc__photo img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: {L.get('svc_pos', '50% 50%')}; }}
  .ground-band {{ --bg: var(--band); --surface: var(--p-bg); --card: var(--p-bg); --ink: var(--p-ink); --muted: var(--band-muted); --line: color-mix(in oklab, var(--ink) 11%, transparent); --line-strong: color-mix(in oklab, var(--ink) 20%, transparent); background: var(--bg); color: var(--ink); }}
  .ground-band .ly-float {{ background: var(--p-bg); }}
  .steps .card {{ min-height: 420px; display: flex; flex-direction: column; }}
  .steps .step-top {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: auto; }}
  .steps .step-icon {{ color: var(--p-accent); }}
  .steps .card h3 {{ font-family: var(--font-display); font-weight: var(--display-weight); font-size: clamp(24px, 1.9vw, 28px); line-height: 1.12; margin-top: var(--s-6); }}
  .steps .card p {{ font-size: clamp(18px, 1.4vw, 20px); line-height: 1.5; color: var(--p-ink); }}
  .steps .step-num {{ background: var(--band); color: var(--p-ink); width: 40px; height: 40px; font-weight: 600; }}
  .reviews {{ margin-top: var(--s-9); }}
  .reviews .quote blockquote {{ font-size: var(--t-card); }}
  .reviews .person img {{ border-radius: 50%; object-fit: contain; background: var(--p-surface); }}
  .ba__frame {{ position: relative; margin: 0; border-radius: var(--r-lg); overflow: hidden; height: min(560px, var(--ly-fit)); }}
  .ba__frame img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
  .ba__tag {{ position: absolute; z-index: 1; left: var(--s-4); top: var(--s-4); background: var(--p-bg); color: var(--p-ink); font-size: var(--t-label); font-weight: 600; padding: 6px 12px; border-radius: 999px; }}
  #{L['form_id']} .form {{ background: var(--surface); padding: var(--s-7); border-radius: var(--r-lg); }}
  .sms {{ --p-h: 260px; display: grid; place-items: center; padding: var(--s-6); margin-block: var(--s-7) var(--s-6); }}
  .panel.sms:not([data-fx]) {{ background: var(--p-ink); }}
  .panel.sms::before {{ display: none; }}
  .sms__card {{ position: relative; z-index: 1; width: min(400px, 100%); background: var(--p-bg); color: var(--p-ink); border-radius: var(--r-md); padding: var(--s-4); display: grid; gap: var(--s-3); }}
  .sms__head {{ display: flex; align-items: center; gap: var(--s-2); font-size: var(--t-label); font-weight: 500; }}
  .sms__head img {{ border-radius: 50%; object-fit: contain; background: #fff; }}
  .sms__time {{ margin-left: auto; color: var(--p-muted); font-weight: 400; }}
  .sms__msg {{ display: grid; grid-template-columns: 1fr {'88px' if L.get('sms_photo') else '0'}; gap: var(--s-4); align-items: start; }}
  .sms__title {{ margin: 0; font-weight: 600; font-size: var(--t-body); }}
  .sms__body {{ margin: var(--s-1) 0 0; font-size: var(--t-small); line-height: 1.45; }}
  .sms__photo {{ width: 88px; height: 88px; object-fit: cover; border-radius: var(--r-sm); }}
  main > .hero.hero--full {{ position: relative; height: 100svh; padding: calc(var(--nav) + var(--s-8)) 0 var(--s-9); overflow: hidden; color: #fff; background: var(--p-ink); }}
  .hero-full__media {{ position: absolute; inset: 0; z-index: 0; }}
  .hero-full__media img {{ width: 100%; height: 100%; object-fit: cover; filter: saturate(.9) contrast(1.05) brightness(.97); }}
  .hero-full__media::after {{ content: ""; position: absolute; inset: 0; background: linear-gradient(to top, rgb(28 30 24 / .74) 0%, rgb(28 30 24 / .42) 34%, rgb(28 30 24 / .06) 68%, rgb(28 30 24 / .12) 100%), rgb(129 141 110 / .14); }}
  main > .hero--full > .wrap.hero-full__wrap {{ position: relative; z-index: 2; height: 100%; display: flex; flex-direction: row; justify-content: space-between; align-items: flex-end; gap: var(--s-7); }}
  .hero-full__text {{ max-width: 820px; }}
  .hero--full h1 {{ color: #fff; font-size: clamp(42px, 5vw, 76px); line-height: 1.02; margin: var(--s-4) 0 var(--s-5); }}
  .hero--full .hero__lead {{ color: rgb(255 255 255 / .9); max-width: 46ch; font-size: var(--t-lead); }}
  .hero--full .hero__kicker {{ color: rgb(255 255 255 / .86); }}
  .hero--full .btn-row {{ margin-top: var(--s-6); }}
  .hero--full .btn--secondary {{ color: #fff; }}
  .hero-full__float {{ position: static; flex: none; }}
  .po-lines {{ position: absolute; pointer-events: none; background: currentColor; -webkit-mask: url(img/lines.png) center / contain no-repeat; mask: url(img/lines.png) center / contain no-repeat; aspect-ratio: 656 / 832; }}
  .po-lines--hero {{ z-index: 1; right: 4%; top: calc(var(--nav) + 6%); width: min(30vw, 380px); color: rgb(255 255 255 / .55); }}
  .po-lines--reviews {{ right: -40px; top: 50%; transform: translateY(-50%) rotate(-8deg); width: min(34vw, 460px); color: #fff; }}
  .po-lines--close {{ right: 6%; top: 50%; transform: translateY(-50%) rotate(90deg); width: 150px; color: rgb(255 255 255 / .8); }}
  #reviews {{ position: relative; overflow: hidden; }}
  #reviews .wrap {{ position: relative; z-index: 1; }}
  {L.get('extra_css', '')}
  @media (max-width: 1023px) {{ .svc__photo {{ height: auto; aspect-ratio: 4 / 3; margin-top: var(--s-7); }} .ba__frame {{ height: auto; aspect-ratio: 4 / 3; }} }}
  @media (max-width: 639px) {{ main > .hero.hero--full {{ height: 100svh; display: block; padding-bottom: var(--s-8); }} main > .hero--full > .wrap.hero-full__wrap {{ flex-direction: column; justify-content: flex-end; align-items: stretch; }} .hero-full__float {{ display: none; }} .po-lines--hero {{ width: 46vw; right: -6vw; }} .po-lines--reviews {{ width: 70vw; opacity: .6; }} .steps .card {{ min-height: 0; }} .steps .step-icon {{ width: 44px; height: 44px; }} .reviews {{ margin-top: var(--s-8); }} #{L['form_id']} .form {{ padding: var(--s-5); }} .sms {{ --p-h: 200px; padding: var(--s-4); margin-block: var(--s-6) var(--s-4); }} }}
</style>
</head>
<body>
<header class="nav">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#top">Skip to content</a>
    <a class="nav__logo" href="#top" aria-label="{e(L['name'])}, home">{logo}</a>
    <nav class="nav__links" aria-label="Main">
      <div class="nav__item">
        <a class="nav__link" href="#services">{e(L['nav'][0][0])} {CHEV}</a>
        <div class="nav__menu">
          <div class="wrap grid">
            <div class="menu-col span-6">
              <p class="t-label">{e(L['menu_label'])}</p>
              {menu_rows}
            </div>
            <a class="menu-card span-3 start-10" href="#{L['steps_id']}">
              <div class="panel"><img class="frame__img" src="img/nav-sm.webp" alt="{e(L['nav_alt'])}"></div>
              <span class="t-card">{e(L['menu_card'][0])}</span>
              <span class="t-small muted">{e(L['menu_card'][1])}</span>
            </a>
          </div>
        </div>
      </div>
      {nav_links}
    </nav>
    <div class="nav__actions">
      <a class="nav__link" href="tel:{tel}">{e(L['phone'])}</a>
      <a class="btn btn--primary" href="#{L['form_id']}">{e(action)}{ARROW}</a>
    </div>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menu">
      <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
</header>

<main id="top">
{hero}

  <section class="section" id="services" aria-labelledby="services-h">
    <div class="wrap grid">
      <div class="span-5">
        <div class="section-head">
          <h2 id="services-h">{e(L['svc_h2'])}</h2>
          <p>{e(L['svc_p'])}</p>
        </div>
        <ul class="rows">{rows}</ul>
      </div>
      <div class="span-6 start-7">
        <div class="svc__photo">{img('svc', L['svc_alt'], 'loading="lazy"')}</div>
      </div>
    </div>
  </section>
{ba}
  <section class="section steps" id="{L['steps_id']}" aria-labelledby="steps-h">
    <div class="wrap">
      <div class="section-head"><h2 id="steps-h">{L['steps_h2']}</h2></div>
      <div class="grid">{steps}
      </div>
    </div>
  </section>

  <section class="section statement{' ground-band' if L.get('reviews_band') else ''}" id="reviews" data-moment="word-highlight" aria-labelledby="reviews-h">
    <div class="wrap">
      <h2 class="t-label" id="reviews-h">{e(L['reviews_label'])}</h2>
      <p class="mo-wh__text">{L['statement']}</p>
      {quotes}
    </div>
    {lines('po-lines--reviews')}
  </section>

  <section class="section" id="{L['form_id']}" aria-labelledby="form-h">
    <div class="wrap grid">
      <div class="span-5">
        <div class="section-head">
          <h2 id="form-h">{e(L['form_h2'])}</h2>
          <p>{e(L['form_p'])}</p>
        </div>
        <div class="panel sms" role="img" aria-label="{e(L['sms_aria'])}">
          <div class="sms__card">
            <div class="sms__head"><img src="{L['favicon']}" alt="" width="20" height="20"><span>{e(L['sms'][0])}</span><span class="sms__time">now</span></div>
            <div class="sms__msg">
              <div><p class="sms__title">{e(L['sms'][1])}</p><p class="sms__body">{e(L['sms'][2])}</p></div>
              {smsphoto}
            </div>
          </div>
        </div>
        <ul class="rows">{info_rows}</ul>
      </div>
      <div class="span-6 start-7">
        <form class="form" action="mailto:hello@{L['slug']}.example" method="post" enctype="multipart/form-data" data-endpoint="" novalidate>
          {fields}
          <div class="btn-row"><button class="btn btn--primary" type="submit">{e(action)}{ARROW}</button></div>
          <p class="form__status" role="status" data-form-status></p>
          <p class="t-small muted">{e(L['form_note'])}</p>
        </form>
      </div>
    </div>
  </section>
</main>

<footer class="footer closing" id="contact" aria-labelledby="close-h">
  <div class="wrap">
    <div class="closing__cta close--photo">
      <div class="section-head--split">
        <div><h2 id="close-h">{e(L['close_h2'])}</h2><p class="t-lead">{e(L['close_p'])}</p></div>
        <a class="btn btn--primary" href="#{L['form_id']}">{e(action)}{ARROW}</a>
      </div>
      <div class="close__media"><img src="img/close.webp" srcset="img/close-sm.webp 700w, img/close.webp 1600w" sizes="(max-width: 639px) 180vw, 100vw" alt="{e(L['close_alt'])}" style="--pos: {L.get('close_pos', '50% 50%')}" loading="lazy" decoding="async">{lines('po-lines--close')}</div>
    </div>
    <div class="closing__links">
      <div class="grid">
        <div class="span-4 stack-4">
          <a class="nav__logo" href="#top" aria-label="{e(L['name'])}, back to top">{logo}</a>
          <p class="footer__lede">{e(L['footer_lede'])}</p>
        </div>
        {cols}
      </div>
      <div class="footer__legal">
        <span>&copy; 2026 {e(L['legal'])}</span>
        <div class="socials"></div>
        {credits}
      </div>
    </div>
  </div>
</footer>

<nav class="actionbar" aria-label="Quick actions">
  <a class="btn btn--primary" href="#{L['form_id']}">{e(action)}</a>
</nav>

<script type="module" src="assets/system.js"></script>
<script type="module" src="assets/motion/motion.js"></script>
<script type="module" src="assets/layout/layout.js"></script>
</body>
</html>
'''


if __name__ == '__main__':
    import sys
    # usage: python3 kit/build.py leads/<slug> [leads/<slug> ...]
    for d in sys.argv[1:]:
        L = json.load(open(os.path.join(d, 'lead.json')))
        open(os.path.join(d, 'index.html'), 'w').write(build(L))
        link = os.path.join(d, 'assets')
        if not os.path.exists(link):
            os.symlink(os.path.relpath(os.path.join(KIT, 'assets'), d), link)
        print('built', d)
