"""Make sure every concept PDF that's already live stays live after a deploy.

The Netlify deploy uploads the whole site/ folder, so a PDF missing from site/concepts/
would vanish from luckstudio.au. Before every deploy, pass all Concept PDF URLs from the
lead sheet (column R):

  python3 kit/sync_concepts.py https://luckstudio.au/concepts/a.pdf https://luckstudio.au/concepts/b.pdf ...

Any PDF missing locally is downloaded from the live site into site/concepts/.
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dest = os.path.join(ROOT, 'site', 'concepts')
os.makedirs(dest, exist_ok=True)
missing = failed = 0
for url in sys.argv[1:]:
    if not url.startswith('https://luckstudio.au/concepts/') or not url.endswith('.pdf'):
        continue
    path = os.path.join(dest, url.rsplit('/', 1)[1])
    if os.path.exists(path):
        continue
    missing += 1
    r = subprocess.run(['curl', '-sSfL', '-m', '60', '-o', path, url])
    if r.returncode or open(path, 'rb').read(4) != b'%PDF':
        failed += 1
        print('FAILED', url)
        if os.path.exists(path):
            os.remove(path)
    else:
        print('restored', url)
print(f'{missing} missing, {failed} failed')
sys.exit(1 if failed else 0)
