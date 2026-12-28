"""Draw every picture in the repository: the logo set, the favicon, the social card, the flow figure and the banner.

    PYTHONUTF8=1 uv run --with fonttools --with brotli --with pillow --with playwright python media/build_art.py [logo] [art]

`logo` writes the SVG files, `art` opens them in the installed Chrome and captures the PNG, ICO and GIF files (ffmpeg makes the GIF).
The mark: three workers pull together, one lead (yellow) faces them. The 16 px cut drops the heads and one worker.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE, ASSETS = ROOT / 'site', ROOT / 'assets'
TEAL, WHITE, LEAD, INK = '#0F5C63', '#F4FBFA', '#FFC83D', '#0B2E33'

HULL = 'M5.5 46.5H58.5C56 53.6 50.5 55.5 45 55.5H19C13.5 55.5 8 53.6 5.5 46.5Z'


def figures(worker: str, lead: str) -> str:
    w = ''.join(f'<path d="M{x} 41L{x + 7} 27"/>' for x in (19.5, 31.5, 43.5))
    h = ''.join(f'<circle cx="{x + 9.4}" cy="17" r="4.7"/>' for x in (19.5, 31.5, 43.5))
    return (f'<g stroke="{worker}" stroke-width="6.6" stroke-linecap="round">{w}</g><path d="M10.6 41V27" stroke="{lead}" stroke-width="6.6" '
            f'stroke-linecap="round"/><g fill="{worker}">{h}<path d="{HULL}"/></g><circle cx="10.6" cy="17" r="4.7" fill="{lead}"/>')


TILE = f'<rect width="64" height="64" rx="14" fill="{TEAL}"/>'
SMALL = (f'<rect width="64" height="64" rx="12" fill="{TEAL}"/><g stroke-width="9" stroke-linecap="round"><path d="M12 14V38" stroke="{LEAD}"/>'
         f'<path d="M27 38L35 14M45 38L53 14" stroke="{WHITE}"/></g><path d="M4 48H60C57 57 52 60 44 60H20C12 60 7 57 4 48Z" fill="{WHITE}"/>')
GATE = (f'<path d="M12 5V27M12 37V59" stroke="{TEAL}" stroke-width="7" stroke-linecap="round"/><circle cx="38" cy="32" r="21" fill="{TEAL}"/>'
        f'<path d="M28.5 33l7 7 13-16" fill="none" stroke="{WHITE}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')


def svg(body: str, w: float = 64, h: float = 64, title: str = 'NJ-Crew') -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>\n')


def word(text: str, size: float, x: float, y: float, fill: str) -> tuple[str, float]:
    """Text as outlines from NJ Sans, so the lockup needs no font."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    font = instantiateVariableFont(TTFont(SITE / 'fonts/nj-sans.woff2'), {'wght': 900})
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font['head'].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
    for ch in text:
        name = cmap[ord(ch)]
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += glyphs[name].width * k - size * .012
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', x


def logo() -> None:
    out = SITE / 'logo'
    files = {'mark.svg': svg(TILE + figures(WHITE, LEAD)), 'mark-line-light.svg': svg(figures(TEAL, '#E0A200')),
             'mark-line-dark.svg': svg(figures(WHITE, LEAD)), 'mark-mono.svg': svg(figures('currentColor', 'currentColor')),
             'favicon.svg': svg(SMALL), 'gate.svg': svg(GATE, title='Tested by the checker')}
    for name, ink in (('lockup-light.svg', INK), ('lockup-dark.svg', WHITE)):
        # on the teal page the tile would vanish, so the dark lockup carries the figures without it
        text, end = word('NJ-Crew', 40, 78, 45.5, ink)
        files[name] = svg((TILE + figures(WHITE, LEAD) if ink == INK else figures(WHITE, LEAD)) + text, round(end + 2), 64)
    for name, text in files.items():
        (out / name).write_text(text, encoding='utf-8', newline='\n')
    print('logo:', ', '.join(sorted(files)))


FONT = '@font-face{font-family:NJ;src:url("%s");font-weight:200 900}' % (SITE / 'fonts/nj-sans.woff2').as_uri()
BASE = f'<meta charset="utf-8"><style>{FONT}*{{box-sizing:border-box;margin:0}}body{{font-family:NJ;overflow:hidden}}'


def banner_page() -> str:
    lock = (SITE / 'logo/lockup-dark.svg').as_uri()
    return f'''<!doctype html>{BASE}
body{{width:1280px;height:640px;background:{TEAL};color:{WHITE}}}
img{{position:absolute;left:64px;top:44px;height:62px}}
h1{{position:absolute;left:64px;top:126px;font-weight:900;font-size:64px;line-height:1.05;letter-spacing:-.02em}}
svg{{position:absolute;left:0;bottom:0;width:1280px;height:330px;font-family:NJ}}
.lab{{font-size:21px;font-weight:700;fill:{WHITE}}}.crate{{font-size:17px;font-weight:800}}
</style><img src="{lock}"><h1>Run a crew of AI agents.<br>Check every “done”.</h1><svg id="s"></svg>
<script src="{(SITE / 'scene.js').as_uri()}"></script><script>
const sc=CrewScene(document.getElementById('s'),{{lead:'Lead',workers:'Workers',gate:'Gate',you:'You decide',items:['I-1','I-2']}});sc.layout(1280);
const e=(a,b,t)=>{{t=Math.max(0,Math.min(1,(t-a)/(b-a)));return t*t*(3-2*t)}};
// rows up, is refused (no evidence on I-2), gets the evidence, goes through, then rests so the loop point is calm
window.at=t=>sc.draw({{x:e(0,2.4,t)+e(4.6,7,t),gate:e(4.1,4.6,t),stroke:1.8*e(0,2.4,t)+1.8*e(4.6,7,t),time:t,
  crates:['ok',t<3.9?'empty':'ok'],pass:t<2.4?null:t>=3.9}});
at(8.5);</script>'''


STEPS = [('You', 'say what the job is and what “done” means', 'you', 'brief.md'), ('Lead', 'gives every item one owner', 'lead', 'plan.json'),
         ('Workers', 'do the work side by side', 'crew', 'reports/'), ('Gate', 'refuses a report that is incomplete', 'gate', 'crew_check.py'),
         ('Verifier', 'checks the evidence, never rewrites', 'one', 'verify.json'), ('You', 'approve, edit or reject', 'you', 'decisions/')]
STEPS_AR = [('أنت', 'تحدد المهمة ومتى تُعد منتهية', 'you', 'brief.md'), ('القائد', 'يجعل لكل بند من يتولاه', 'lead', 'plan.json'),
            ('العاملون', 'ينجزون العمل جنباً إلى جنب', 'crew', 'reports/'), ('البوابة', 'ترفض التقرير الناقص', 'gate', 'crew_check.py'),
            ('المدقق', 'يفحص الدليل ولا يعيد الكتابة', 'one', 'verify.json'), ('أنت', 'توافق أو تعدّل أو ترفض', 'you', 'decisions/')]


def person(x: float, c: str, lean: float = 0) -> str:
    return (f'<path d="M{x} 92L{x + lean} 56" stroke="{c}" stroke-width="20" stroke-linecap="round"/>'
            f'<circle cx="{x + lean * 1.5}" cy="24" r="14" fill="{c}"/>')


def flow_page(steps: list, rtl: bool) -> str:
    art = {'you': person(60, '#8FE0CF'), 'lead': person(60, LEAD), 'one': person(60, WHITE),
           'crew': person(18, WHITE, 11) + person(54, WHITE, 11) + person(90, WHITE, 11),
           'gate': f'<path d="M60 8V104" stroke="#C9E4E0" stroke-width="9" stroke-linecap="round"/><rect x="49" y="86" width="22" height="22" rx="4" fill="#F0563A"/>'
                   f'<circle cx="60" cy="24" r="20" fill="{WHITE}"/><path d="M51 25l6 7 12-14" fill="none" stroke="{TEAL}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>'}
    cells = ''.join(f'<li><svg width="120" height="108" viewBox="0 0 120 108">{art[a]}</svg><b dir="auto">{h}</b><p dir="auto">{p}</p><code>{f}</code></li>'
                    for h, p, a, f in steps)
    return f'''<!doctype html>{BASE}
body{{width:1280px;height:400px;background:{TEAL};color:{WHITE};direction:ltr}}
ol{{list-style:none;padding:44px 28px 0;display:grid;grid-template-columns:repeat(6,1fr)}}
li{{text-align:center;padding:0 10px;position:relative}}
svg{{display:block;margin:0 auto;position:relative;z-index:1}}
li::before{{content:"";position:absolute;top:108px;left:0;right:0;height:10px;background:#0A444B}}
li:first-child::before{{border-radius:5px 0 0 5px}}li:last-child::before{{border-radius:0 5px 5px 0}}
b{{display:block;font-size:26px;font-weight:900;margin-top:26px}}
p{{font-size:19px;line-height:{1.5 if rtl else 1.35};margin-top:4px;min-height:84px;color:#D3E8E5}}
code{{font:600 17px NJ;color:{LEAD};display:block;margin-top:12px}}
</style><ol>{cells}</ol>'''


def art() -> None:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        tmp = Path(tmp)
        browser = pw.chromium.launch(channel='chrome')

        def shot(html: str, w: int, h: int, out: Path, scale: float = 1, clear: bool = False):
            page = browser.new_page(viewport={'width': w, 'height': h}, device_scale_factor=scale)
            f = tmp / 'page.html'
            f.write_text(html, encoding='utf-8')
            page.goto(f.as_uri())
            page.evaluate('document.fonts.ready')
            page.screenshot(path=str(out), omit_background=clear)
            return page

        def mark(name: str, n: int, out: Path, bg: str = 'transparent') -> None:
            shot(f'<style>*{{margin:0}}body{{background:{bg}}}img{{display:block;width:{n}px;height:{n}px}}</style><img src="{(SITE / "logo" / name).as_uri()}">',
                 n, n, out, clear=True).close()

        mark('mark.svg', 512, SITE / 'logo/mark-512.png')
        mark('mark.svg', 180, SITE / 'apple-touch-icon.png', TEAL)
        icons = []
        for n, name in ((16, 'favicon.svg'), (32, 'mark.svg'), (48, 'mark.svg')):
            mark(name, n, tmp / f'{n}.png')
            icons.append(Image.open(tmp / f'{n}.png').convert('RGBA'))
        icons[-1].save(SITE / 'favicon.ico', sizes=[i.size for i in icons], append_images=icons[:-1])
        for steps, name, rtl in ((STEPS, 'flow.png', False), (STEPS_AR, 'flow.ar.png', True)):
            shot(flow_page(steps, rtl), 1280, 400, ASSETS / name, 2).close()

        page = shot(banner_page(), 1280, 640, SITE / 'social-card.png')
        fps = 12
        for i in range(int(8.5 * fps)):
            page.evaluate(f'at({i / fps})')
            page.screenshot(path=str(tmp / f'f{i:03}.png'))
        browser.close()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', str(tmp / 'f%03d.png'), '-vf',
                        'split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none', '-loop', '0', str(ASSETS / 'banner.gif')], check=True)
    for f in (ASSETS / 'banner.gif', ASSETS / 'flow.png', SITE / 'social-card.png', SITE / 'favicon.ico'):
        print(f.relative_to(ROOT).as_posix(), f.stat().st_size)


if __name__ == '__main__':
    todo = sys.argv[1:] or ['logo', 'art']
    if set(todo) - {'logo', 'art'}:
        sys.exit('usage: build_art.py [logo] [art]')
    for name in todo:
        {'logo': logo, 'art': art}[name]()
