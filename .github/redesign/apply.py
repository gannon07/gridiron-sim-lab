"""Apply the Pigskin Projections redesign to the public page.

    python3 .github/redesign/apply.py index.html

The daily routine publishes index.html built from the original template. This script swaps in the new
page shell (app bar, hero, stat cards, Latest Articles, sticky tabs, league card), adds the redesign
stylesheet and script, and leaves every tool, script, element id and data block untouched.

Safe to run again: on a page that already has the redesign it only refreshes the stylesheet, the
script and the Latest Articles cards. Exits without writing when nothing changed.
"""
import html, re, sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SITE = 'https://pigskinprojections.com'
EMAIL = 'https://pigskin-projections.kit.com/saturday'

KINDS = [('report-card', 'Report Card'), ('start-sit', 'Start/Sit'), ('risers-fallers', 'Risers and Fallers'),
         ('buy-low', 'Buy Low, Sell High'), ('injury-return', 'Injury Watch'), ('how-to', 'How To')]


def icon(paths):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')


ICONS = {
    'rank': icon('<path d="M4 6h16M4 12h11M4 18h6"/>'),
    'compare': icon('<path d="M7 7h13l-3-3M17 17H4l3 3"/>'),
    'dfs': icon('<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/>'
                '<rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>'),
    'props': icon('<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.5"/>'),
    'stats': icon('<path d="M3 17l5-5 4 4 8-8"/><path d="M15 8h5v5"/>'),
    'inj': icon('<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8v8M8 12h8"/>'),
    'acc': icon('<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.2l2.4 2.3 4.6-4.9"/>'),
    'art': icon('<path d="M6 3h9l4 4v14H6z"/><path d="M9 12h7M9 16h5"/>'),
}
TABS = [('rank', 'Rankings'), ('compare', 'Compare'), ('dfs', 'DFS'), ('props', 'Props'),
        ('stats', 'What predicts'), ('inj', 'Injuries'), ('acc', 'Does it work?')]


def latest_articles(n=3):
    """Newest articles from articles/<slug>/index.html (title, description, date shown on the page)."""
    items = []
    for f in (ROOT / 'articles').glob('*/index.html'):
        t = f.read_text(encoding='utf-8')
        title = re.search(r'<title>(.*?)</title>', t, re.S)
        desc = re.search(r'<meta name="description" content="([^"]*)"', t)
        date = re.search(r'<p class="meta">\s*([A-Z][a-z]+ \d{1,2}, \d{4})', t)
        if not (title and date):
            continue
        slug = f.parent.name
        kind = next((label for key, label in KINDS if key in slug), 'Article')
        items.append({
            'slug': slug, 'kind': kind,
            'title': html.unescape(title.group(1)).replace(' | Pigskin Projections', '').strip(),
            'desc': html.unescape(desc.group(1)) if desc else '',
            'date': datetime.strptime(date.group(1), '%B %d, %Y'),
        })
    items.sort(key=lambda a: (a['date'], a['slug']), reverse=True)
    return items[:n]


def latest_block():
    cards = ''.join(
        f'<a class="acard" href="{SITE}/articles/{a["slug"]}/"><span class="akind">{html.escape(a["kind"])}</span>'
        f'<b>{html.escape(a["title"])}</b><span class="asum">{html.escape(a["desc"])}</span>'
        f'<span class="adate">{a["date"].strftime("%B")} {a["date"].day}, {a["date"].year}</span></a>\n'
        for a in latest_articles())
    if not cards:
        return '<!--rd:latest--><!--/rd:latest-->'
    return ('<!--rd:latest--><section class="latest" aria-labelledby="latestH"><div class="lhead">'
            f'<h2 id="latestH">Latest Articles</h2><a href="{SITE}/articles/">See All Articles</a></div>\n'
            f'<div class="lgrid">\n{cards}</div></section><!--/rd:latest-->')


def assets():
    css = (HERE / 'redesign.css').read_text(encoding='utf-8')
    js = (HERE / 'redesign.js').read_text(encoding='utf-8')
    return f'<style id="redesign">\n{css}</style>', f'<script id="redesign-js">\n{js}</script>'


def refresh(h):
    css, js = assets()
    h = re.sub(r'<style id="redesign">.*?</style>', lambda m: css, h, count=1, flags=re.S)
    h = re.sub(r'<script id="redesign-js">.*?</script>', lambda m: js, h, count=1, flags=re.S)
    h = re.sub(r'<!--rd:latest-->.*?<!--/rd:latest-->', lambda m: latest_block(), h, count=1, flags=re.S)
    return h


def first_apply(h):
    css, js = assets()

    # Fonts: Geist replaces Barlow Condensed + IBM Plex Sans.
    h, n = re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Barlow[^"]*">',
                   '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=swap">', h, count=1)
    assert n == 1, 'font link not found'
    i = h.index('</style>') + len('</style>')
    h = h[:i] + '\n' + css + h[i:]

    # Page shell: everything from the old header to the rankings pane.
    start = h.index('<div class="wrap">\n<header class="top">')
    end = h.index('<section class="pane" id="pane-rank">')
    old = h[start:end]
    logo = re.search(r'<span class="logo" aria-hidden="true">(<svg.*?</svg>)</span>', old).group(1)
    ig = re.search(r'<a class="iglink" href="https://www\.instagram\.com[^"]*"[^>]*>(<svg.*?</svg>)', old).group(1)
    xi = re.search(r'<a class="iglink" href="https://x\.com[^"]*"[^>]*>(<svg.*?</svg>)', old).group(1)
    league = re.search(r'<div class="leaguebar" id="leaguebar">\n(.*?)</div>\n\n<nav', old, re.S).group(1)
    band = re.search(r'<a class="nlband".*?</a>', old, re.S).group(0)
    for must in ('id="simsN"', 'id="meta"', 'id="lgSel"', 'id="lgName"', 'id="fmt"', 'id="ptd"', 'id="sf"', 'id="rosterCount"',
                 *(f'data-tab="{k}"' for k, _ in TABS)):
        assert must in old, f'{must} missing from the old shell'
    tabs = '\n'.join(f'  <button role="tab" aria-selected="{"true" if k == "rank" else "false"}" data-tab="{k}" '
                     f'id="tab-{k}">{ICONS[k]}{label}</button>' for k, label in TABS)

    shell = f'''<div class="appbar"><div class="in">
  <a class="mark" href="{SITE}/" aria-label="Pigskin Projections home">{logo}<span>Pigskin Projections</span></a>
  <div class="alinks">
    <a class="t art" href="{SITE}/articles/">{ICONS['art']}Articles</a>
    <a class="t" href="https://ko-fi.com/pigskinprojections" target="_blank" rel="noopener">Tip Jar</a>
    <a class="t" href="https://tally.so/r/pex4v8" target="_blank" rel="noopener">Send a Suggestion</a>
    <a class="ic" href="https://www.instagram.com/pigskin_projections/" target="_blank" rel="noopener" aria-label="Instagram @pigskin_projections">{ig}</a>
    <a class="ic" href="https://x.com/PigskinProj" target="_blank" rel="noopener" aria-label="X @PigskinProj">{xi}</a>
  </div>
  <a class="btn pri" href="{EMAIL}" target="_blank" rel="noopener"><span class="free">FREE</span><span class="long">Saturday </span>Email</a>
</div></div>

<section class="hero"><div class="in">
  <div>
    <h1>Free Fantasy Football Projections, <b>Updated Every Day</b></h1>
    <p class="lead">Every player's games are simulated <b id="simsN">10,000</b> times, using the stats that actually repeat: how often a player gets the ball, how good his offense is, and whether he's healthy.</p>
    <div class="ctas">
      <a class="btn pri" href="#tabs" id="goRank">See This Week's Rankings</a>
      <a class="btn sec" href="{EMAIL}" target="_blank" rel="noopener">Get the Free Saturday Email</a>
    </div>
  </div>
  <div class="viz" aria-hidden="true"><canvas id="ballviz"></canvas></div>
</div></section>
<div class="stats"><div class="meta" id="meta"></div>
{latest_block()}
</div>

<div class="tabsbar" id="tabs"><div class="in">
<nav class="tabs" role="tablist" aria-label="Sections">
{tabs}
  <span class="sep"></span>
  <a class="navlink artnav" href="{SITE}/articles/">{ICONS['art']}Articles</a>
</nav>
</div></div>

<div class="wrap">
<div class="leaguebar" id="leaguebar">
  <div class="lghead"><b>Your League</b><span>Saved on this device</span></div>
{league}</div>
{band}

'''
    h = h[:start] + shell + h[end:]

    foot = '<footer class="foot" id="footer"></footer>'
    assert foot in h, 'footer not found'
    h = h.replace(foot, f'<div class="foot"><div class="footbrand">{logo}Pigskin Projections</div><footer id="footer"></footer></div>', 1)

    h = h.replace('</body>', js + '\n</body>', 1) if '</body>' in h else h + '\n' + js + '\n'
    return h


def main(path):
    p = Path(path)
    before = p.read_text(encoding='utf-8')
    after = refresh(before) if '<style id="redesign">' in before else first_apply(before)
    if after == before:
        print('redesign: no change')
        return
    p.write_text(after, encoding='utf-8')
    print('redesign: applied')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'index.html'))
