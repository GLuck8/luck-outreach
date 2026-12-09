# luck-outreach

LUCK studio's outreach engine: lead research, concept homepages, two-page concept PDFs and approval-gated cold emails for small Australian businesses.

- `PLAYBOOK.md`: what the scheduled runs do, step by step, and the rules they follow.
- `verticals.md`: which kinds of business to target, the software they pay for, and how to spot it.
- `kit/`: build, PDF, photo and site-snapshot scripts (Python 3 + Playwright + Pillow).
- `leads/<slug>/`: one folder per business.
- `site/`: the live luckstudio.au site (deployed to Netlify).

Quick start:

```
python3 kit/snap_site.py leads/<slug> https://their-site.com.au   # today.png + facts
python3 kit/build.py leads/<slug>                                  # index.html from lead.json
python3 kit/make_pdf.py leads/<slug>                               # concept.pdf + site/concepts/
```
