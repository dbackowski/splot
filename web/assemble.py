"""Inline engine.js into page.html -> splot.html (the published page). Run from web/."""
from pathlib import Path
here = Path(__file__).parent
page = (here / 'page.html').read_text(encoding='utf-8')
engine = (here / 'engine.js').read_text(encoding='utf-8')
(here / 'splot.html').write_text(page.replace('/*ENGINE*/', engine), encoding='utf-8')
# local preview with a document skeleton (the artifact host adds one when publishing)
(here / 'index.html').write_text('<!doctype html><html lang="pl"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'
    + page.replace('/*ENGINE*/', engine) + '</body></html>', encoding='utf-8')
print('wrote splot.html and index.html')
