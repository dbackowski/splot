"""Inline engine.js into page.html -> splot.html (the published page). Run from web/."""
import json
from pathlib import Path
here = Path(__file__).parent
page = (here / 'page.html').read_text(encoding='utf-8')
engine = (here / 'engine.js').read_text(encoding='utf-8')
# dictionary size in the intro and loading texts, counted from the data so it never goes stale ("43 tys.")
data = json.loads((here / 'splot-data.json').read_text(encoding='utf-8'))
k = lambda n: f'{round(n / 1000)} tys.'
page = (page.replace('{{WORDS}}', k(len(data['words'].split('\n'))))
            .replace('{{PAIRS}}', k(sum(len(v) // 2 for v in data['rel'].values()))))
(here / 'splot.html').write_text(page.replace('/*ENGINE*/', engine), encoding='utf-8')
# local preview with a document skeleton (the artifact host adds one when publishing)
(here / 'index.html').write_text('<!doctype html><html lang="pl"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'
    + page.replace('/*ENGINE*/', engine) + '</body></html>', encoding='utf-8')
print('wrote splot.html and index.html')
