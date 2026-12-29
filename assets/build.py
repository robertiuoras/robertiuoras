"""Draws the profile banner (light, dark, desktop, phone). Text becomes outlines so it looks the same everywhere.
Run: python build.py FONT_FOLDER assets   (needs fonttools and brotli)"""
import sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
fonts, out = sys.argv[1], sys.argv[2]
F = {k: TTFont(os.path.join(fonts, f)) for k, f in dict(h='archivo-latin-800-normal.woff2', m='jetbrains-mono-latin-500-normal.woff2').items()}

def run(font, text, size, track=0):
    f = F[font]; gs = f.getGlyphSet(); cmap = f.getBestCmap(); k = size / f['head'].unitsPerEm
    kern = {}
    x, d = 0.0, []
    for ch in text:
        g = cmap[ord(ch)]; pen = SVGPathPen(gs, ntos=lambda v: ('%.1f' % v).rstrip('0').rstrip('.'))
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, 0))); d.append(pen.getCommands())
        x += gs[g].width * k + track
    return ''.join(d), x - track
def text(x, y, s, font, size, fill, track=0, anchor='start', cls=''):
    d, w = run(font, s, size, track)
    x -= {'start': 0, 'middle': w / 2, 'end': w}[anchor]
    return f'<path{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} transform="translate({x:.1f} {y:.1f})" fill="{fill}" d="{d}"/>', w

MARK = '<path d="M7 0h159l-32 34H98L66 180H16L48 34H0Z"/><path fill-rule="evenodd" d="M178 0h53c46 0 60 21 50 66l-15 67c-7 32-27 47-64 47h-87l32-146Zm17 34-25 112h24c16 0 26-8 30-24l14-64c4-17-1-24-18-24Z"/>'
THEME = {
    'dark':  dict(bg='#07080a', ink='#f4f6fb', soft='#9aa4b5', line='#2a2e35', blue='#5b7cff', node='#12151b', edge='#2a2e35'),
    'light': dict(bg='#f4f6fb', ink='#07080a', soft='#5b6472', line='#cfd7e6', blue='#1c4bff', node='#ffffff', edge='#dde3ef'),
}
STEPS = ['Bill photo', 'Quote', 'Payment', 'Install photos']

def banner(theme, phone):
    c = THEME[theme]; W, H = (400, 470) if phone else (880, 380)
    m = 28 if phone else 48
    o = []
    def t(*a, **k): s, w = text(*a, **k); o.append(s); return w
    s = 0.115
    o.append(f'<g transform="translate({m} {m}) scale({s})" fill="{c["blue"]}">{MARK}</g>')
    w = t(m + 42, m + 18, 'TaskDriver', 'h', 19, c['ink'], track=-.3)
    t(m + 42 + w, m + 18, '.', 'h', 19, c['blue'])
    if not phone: t(W - m, m + 17, 'Gold Coast, Australia', 'm', 13, c['soft'], anchor='end')
    lines = ['Your business', 'operations,', 'running on', 'autopilot'] if phone else ['Your business operations,', 'running on autopilot']
    size, lead, y = (43, 45, 126) if phone else (54, 58, 148)
    for i, l in enumerate(lines):
        blue = i >= len(lines) // 2
        lw = t(m, y + i * lead, l, 'h', size, c['blue'] if blue else c['ink'], track=-size * .025)
        if i == len(lines) - 1: t(m + lw, y + i * lead, '.', 'h', size, c['ink'])
    # one real job, step by step
    cap = 'A real job: solar quotes on WhatsApp' if phone else 'A real job: solar quotes on WhatsApp, live since March 2026'
    n = len(STEPS); dur = 8
    css = []
    if phone:
        t(m, 312, cap, 'm', 13, c['soft'])
        gw, gh, gap = (W - 2 * m - 12) / 2, 46, 12
        pos = [(m + (i % 2) * (gw + gap), 330 + (i // 2) * (gh + gap)) for i in range(n)]
    else:
        t(m, 262, cap, 'm', 13, c['soft'])
        gap = 28; gw, gh = (W - 2 * m - gap * (n - 1)) / n, 52
        pos = [(m + i * (gw + gap), 282) for i in range(n)]
        for i in range(n - 1):
            x = pos[i][0] + gw; o.append(f'<path d="M{x:.1f} {282 + gh / 2}h{gap}" stroke="{c["line"]}" stroke-width="2"/>')
            o.append(f'<path class="l l{i}" d="M{x:.1f} {282 + gh / 2}h{gap}" stroke="{c["blue"]}" stroke-width="2" stroke-dasharray="{gap}"/>')
    for i, (x, y0) in enumerate(pos):
        o.append(f'<rect x="{x:.1f}" y="{y0}" width="{gw:.1f}" height="{gh}" rx="10" fill="{c["node"]}" stroke="{c["edge"]}"/>')
        o.append(f'<rect class="s s{i}" x="{x:.1f}" y="{y0}" width="{gw:.1f}" height="{gh}" rx="10" fill="none" stroke="{c["blue"]}" stroke-width="2"/>')
        t(x + 14, y0 + gh / 2 + 5, f'{i + 1}', 'm', 13, c['blue'])
        t(x + 32, y0 + gh / 2 + 5, STEPS[i], 'h', 15, c['ink'], track=-.1)
        a = 2 + i * 24   # one step lit at a time
        css.append(f'@keyframes s{i}{{0%,{a}%{{opacity:0}}{a + 4}%,{a + 18}%{{opacity:1}}{a + 24}%,100%{{opacity:0}}}}.s{i}{{opacity:0;animation:s{i} {dur}s linear infinite}}')
        if i < n - 1 and not phone:
            css.append(f'@keyframes l{i}{{0%,{a + 17}%{{stroke-dashoffset:{gap};opacity:1}}{a + 24}%{{stroke-dashoffset:0;opacity:1}}{a + 28}%,100%{{stroke-dashoffset:0;opacity:0}}}}.l{i}{{opacity:0;animation:l{i} {dur}s linear infinite}}')
    css.append('@media (prefers-reduced-motion:reduce){.s,.l{animation:none!important}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="TaskDriver. Your business operations, running on autopilot.">'
            f'<style>{"".join(css)}</style><rect width="{W}" height="{H}" rx="16" fill="{c["bg"]}"/>{"".join(o)}</svg>')

os.makedirs(out, exist_ok=True)
for th in THEME:
    for ph in (False, True):
        p = os.path.join(out, f'banner-{"phone-" if ph else ""}{th}.svg'); open(p, 'w').write(banner(th, ph)); print(p, os.path.getsize(p))
