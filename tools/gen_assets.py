"""Generate the animated profile SVGs (banner, project cards, footer) for each palette and theme.

Usage: gen_assets.py [palette ...]   (default: the palette named in PALETTE)
Fonts are subset to the glyphs each SVG uses and embedded, so the art looks the same everywhere.
"""
import base64
import io
import math
import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / 'fonts'
PALETTE = 'catppuccin'

PALETTES = {
    'catppuccin': {
        'dark': dict(bg0='#11111b', bg1='#1e1e2e', surface='#313244', border='#45475a', text='#cdd6f4', sub='#a6adc8',
                     dim='#7f849c', a1='#cba6f7', a2='#89dceb', a3='#f5c2e7', ok='#a6e3a1', warn='#f9e2af', err='#f38ba8'),
        'light': dict(bg0='#dce0e8', bg1='#eff1f5', surface='#e6e9ef', border='#ccd0da', text='#4c4f69', sub='#5c5f77',
                      dim='#8c8fa1', a1='#8839ef', a2='#04a5e5', a3='#ea76cb', ok='#40a02b', warn='#df8e1d', err='#d20f39'),
    },
    'tokyonight': {
        'dark': dict(bg0='#16161e', bg1='#1a1b26', surface='#292e42', border='#3b4261', text='#c0caf5', sub='#a9b1d6',
                     dim='#737aa2', a1='#bb9af7', a2='#7dcfff', a3='#7aa2f7', ok='#9ece6a', warn='#e0af68', err='#f7768e'),
        'light': dict(bg0='#d0d5e3', bg1='#e1e2e7', surface='#d5d6db', border='#c4c8da', text='#3760bf', sub='#6172b0',
                      dim='#848cb5', a1='#9854f1', a2='#007197', a3='#2e7de9', ok='#587539', warn='#8c6c3e', err='#f52a65'),
    },
    'rosepine': {
        'dark': dict(bg0='#191724', bg1='#1f1d2e', surface='#26233a', border='#403d52', text='#e0def4', sub='#c5c3dc',
                     dim='#908caa', a1='#c4a7e7', a2='#9ccfd8', a3='#ebbcba', ok='#a6e3a1', warn='#f6c177', err='#eb6f92'),
        'light': dict(bg0='#f2e9e1', bg1='#faf4ed', surface='#fffaf3', border='#dfdad9', text='#575279', sub='#6e6a86',
                      dim='#9893a5', a1='#907aa9', a2='#56949f', a3='#d7827e', ok='#4d9a5b', warn='#ea9d34', err='#b4637a'),
    },
}

W, H = 1200, 340
LINES = [
    'AI agent infra · Rust / TS / Python',
    'agent memory & harness plugins',
    'offline-first media & AI tools',
    'shipping to OpenDirector · ZeroClaw',
]
CHIPS = ['Rust', 'TypeScript', 'Python', 'AI Agents', 'Media']
LANG = {'Rust': '#dea584', 'Python': '#3572a5', 'TypeScript': '#3178c6', 'JavaScript': '#f1e05a'}
PROJECTS = [
    ('lymem', '麟忆尽智 · OS Agent memory', 'Rust',
     ['Agentic-RAG memory for OS agents: layered memory,', 'conflict resolution with version chains, hybrid', 'retrieval and natural-language forgetting, on-device.'],
     ['agent', 'memory', 'RAG']),
    ('KOS-Mem-dsh', 'DeepSeek Harness memory plugin', 'JavaScript',
     ['Host-side memory plugin for DeepSeek Harness:', 'cross-session persistence, auto-capture, versioned', 'preferences and a conflict-aware knowledge base.'],
     ['harness', 'plugin', 'memory']),
    ('ezA2T', 'Offline real-time subtitles', 'Python',
     ['Speech to subtitles in real time, fully offline.', 'No cloud, no upload: everything runs on your', 'own machine.'],
     ['ASR', 'offline', 'desktop']),
    ('unai', '墨审 · AIGC text detector', 'TypeScript',
     ['Deep-learning detector for AI-generated Chinese', 'text, with chunked analysis and a reader-style', 'web UI.'],
     ['NLP', 'PyTorch', 'React']),
]
CW, CH = 590, 200
MONO = "JBM,ui-monospace,'SF Mono',Menlo,Consolas,monospace"
DISPLAY = "SG,'Segoe UI','Helvetica Neue',Arial,sans-serif"
BODY = "'Segoe UI','PingFang SC','Helvetica Neue',Arial,sans-serif"
CJK = "'PingFang SC','Microsoft YaHei','Noto Sans CJK SC',sans-serif"
REDUCED = '@media (prefers-reduced-motion: reduce){*{animation:none!important}}'


def is_cjk(ch):
    return ord(ch) >= 0x2E80


def font_face(family, file, text, weight):
    font = TTFont(FONTS / file)
    sub = subset.Subsetter(subset.Options())
    sub.populate(text=''.join({c for c in text if not is_cjk(c)} | {' '}))
    sub.subset(font)
    font.flavor = 'woff2'
    buf = io.BytesIO()
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}"


def fonts(mono='', display=''):
    faces = [font_face('JBM', 'jbm-400.woff2', mono, 400)] if mono else []
    if display:
        faces.append(font_face('SG', 'space-grotesk-700.woff2', display, 700))
    return ''.join(faces)


def network(rng):
    pts = []
    while len(pts) < 24:
        x, y = rng.uniform(760, 1170), rng.uniform(28, H - 28)
        if all(math.dist((x, y), p) > 60 for p in pts):
            pts.append((x, y))
    edges = set()
    for i, p in enumerate(pts):
        near = sorted(range(len(pts)), key=lambda j: math.dist(p, pts[j]))[1:3]
        edges.update(tuple(sorted((i, j))) for j in near)
    return pts, sorted(edges)


def banner(t):
    rng = random.Random(7)
    pts, edges = network(rng)
    wx, wy, ww, wh = 40, 34, 680, 272
    fs, cw = 27, 27 * 0.6
    tx, ty = wx + 34, wy + 150
    title, cmd = '~/agents — zsh', 'cat now.txt'
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="AI agent infrastructure, agent memory, offline-first media tools">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg0']}"/><stop offset="1" stop-color="{t['bg1']}"/></linearGradient>
  <radialGradient id="g1" cx="0.12" cy="0.1" r="0.55"><stop offset="0" stop-color="{t['a2']}" stop-opacity="0.22"/><stop offset="1" stop-color="{t['a2']}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx="0.85" cy="0.9" r="0.6"><stop offset="0" stop-color="{t['a1']}" stop-opacity="0.28"/><stop offset="1" stop-color="{t['a1']}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g3" cx="0.6" cy="0" r="0.4"><stop offset="0" stop-color="{t['a3']}" stop-opacity="0.16"/><stop offset="1" stop-color="{t['a3']}" stop-opacity="0"/></radialGradient>
  <linearGradient id="hl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['a2']}"/><stop offset="0.55" stop-color="{t['a1']}"/><stop offset="1" stop-color="{t['a3']}"/></linearGradient>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{t['border']}"/></pattern>
  <filter id="shadow" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#000" flood-opacity="0.35"/></filter>
  <clipPath id="win"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="14"/></clipPath>
</defs>
<style>{fonts(mono=title + cmd + ''.join(LINES) + ''.join(CHIPS) + '❯')}
  .edge{{stroke:{t['a2']};stroke-width:1.3;stroke-opacity:.45;stroke-dasharray:4 6;animation:flow 3.2s linear infinite}}
  .node{{fill:{t['a2']};animation:pulse 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
  .hub{{fill:{t['a1']}}}
  .ping{{fill:none;stroke:{t['a1']};stroke-width:1.5;animation:ping 3s ease-out infinite;transform-box:fill-box;transform-origin:center}}
  .cursor{{animation:blink 1.1s steps(1) infinite}}
  @keyframes flow{{to{{stroke-dashoffset:-40}}}}
  @keyframes pulse{{0%,100%{{opacity:.6;transform:scale(1)}}50%{{opacity:1;transform:scale(1.35)}}}}
  @keyframes ping{{0%{{opacity:.8;transform:scale(1)}}100%{{opacity:0;transform:scale(3.4)}}}}
  @keyframes blink{{50%{{opacity:0}}}}
  {REDUCED}
</style>
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#grid)" opacity="0.5"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#g1)"/><rect width="{W}" height="{H}" rx="18" fill="url(#g2)"/><rect width="{W}" height="{H}" rx="18" fill="url(#g3)"/>
<g>''']
    for i, j in edges:
        (x1, y1), (x2, y2) = pts[i], pts[j]
        out.append(f'<line class="edge" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" style="animation-delay:-{rng.uniform(0, 3):.2f}s"/>')
    for k, (x, y) in enumerate(pts):
        hub = k % 5 == 0
        r = 4 if hub else rng.choice((2.2, 2.8))
        d = rng.uniform(0, 3)
        out.append(f'<circle class="node{" hub" if hub else ""}" cx="{x:.0f}" cy="{y:.0f}" r="{r}" style="animation-delay:-{d:.2f}s"/>')
        if hub:
            out.append(f'<circle class="ping" cx="{x:.0f}" cy="{y:.0f}" r="{r + 1}" style="animation-delay:-{d:.2f}s"/>')
    out.append('</g>')

    out.append(f'''<g filter="url(#shadow)"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="14" fill="{t['bg1']}" fill-opacity="0.92"/></g>
<g clip-path="url(#win)">
  <rect x="{wx}" y="{wy}" width="{ww}" height="40" fill="{t['surface']}"/>
  <rect x="{wx}" y="{wy + 40}" width="{ww}" height="2" fill="url(#hl)" opacity="0.9"/>
</g>
<rect x="{wx + 0.5}" y="{wy + 0.5}" width="{ww - 1}" height="{wh - 1}" rx="14" fill="none" stroke="{t['border']}"/>
<circle cx="{wx + 24}" cy="{wy + 20}" r="6.5" fill="{t['err']}"/><circle cx="{wx + 46}" cy="{wy + 20}" r="6.5" fill="{t['warn']}"/><circle cx="{wx + 68}" cy="{wy + 20}" r="6.5" fill="{t['ok']}"/>
<text x="{wx + ww / 2}" y="{wy + 25}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{t['dim']}">{title}</text>
<text x="{tx}" y="{wy + 88}" font-family="{MONO}" font-size="18"><tspan fill="{t['ok']}">❯</tspan><tspan fill="{t['sub']}" dx="12">{cmd}</tspan></text>''')

    dur, n = 14, len(LINES)
    for i, line in enumerate(LINES):
        width = len(line) * cw + 2
        if i == 0:
            kt, vals, vis = [0, 0.5, 0.6, n - 0.4, n], [width, width, 0, 0, width], [1, 1, 0, 1, 1]
        else:
            kt, vals, vis = [0, i - 0.4, i, i + 0.5, i + 0.6, n], [0, 0, width, width, 0, 0], [0, 1, 1, 1, 0, 0]
        kt_s = ';'.join(f'{k / n:.4f}' for k in kt)
        out.append(f'''<clipPath id="c{i}"><rect x="{tx}" y="{ty - 30}" height="42" width="{vals[0]:.0f}"><animate attributeName="width" values="{';'.join(f'{v:.0f}' for v in vals)}" keyTimes="{kt_s}" dur="{dur}s" repeatCount="indefinite"/></rect></clipPath>
<text x="{tx}" y="{ty}" font-family="{MONO}" font-size="{fs}" fill="url(#hl)" clip-path="url(#c{i})">{escape(line)}</text>
<rect x="{tx + vals[0] + 4:.0f}" y="{ty - 24}" width="13" height="30" rx="2" fill="{t['ok']}" opacity="{vis[0]}"><animate attributeName="x" values="{';'.join(f'{tx + v + 4:.0f}' for v in vals)}" keyTimes="{kt_s}" dur="{dur}s" repeatCount="indefinite"/><animate attributeName="opacity" values="{';'.join(map(str, vis))}" keyTimes="{kt_s}" dur="{dur}s" repeatCount="indefinite" calcMode="discrete"/></rect>''')

    out.append(f'<text x="{tx}" y="{ty + 50}" font-family="{MONO}" font-size="18" fill="{t["ok"]}">❯</text>'
               f'<rect class="cursor" x="{tx + 22}" y="{ty + 35}" width="10" height="19" rx="1.5" fill="{t["sub"]}"/>')
    x = tx
    for c in CHIPS:
        w = len(c) * 8.4 + 26
        out.append(f'<rect x="{x:.0f}" y="{wy + wh - 50}" width="{w:.0f}" height="28" rx="14" fill="{t["surface"]}" stroke="{t["border"]}"/>'
                   f'<text x="{x + w / 2:.0f}" y="{wy + wh - 31}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{t["text"]}">{c}</text>')
        x += w + 10
    out.append('</svg>')
    return '\n'.join(out)


def card(t, name, sub, lang, desc, tags, i):
    lines = ''.join(f'<text x="28" y="{102 + k * 22}" font-family="{BODY}" font-size="16.5" fill="{t["text"]}">{d}</text>' for k, d in enumerate(desc))
    tag_svg, x = [], 28
    for tag in tags:
        w = len(tag) * 8.2 + 20
        tag_svg.append(f'<rect x="{x:.0f}" y="164" width="{w:.0f}" height="22" rx="11" fill="{t["a1"]}" fill-opacity="0.14" stroke="{t["a1"]}" stroke-opacity="0.45"/>'
                       f'<text x="{x + w / 2:.0f}" y="179" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{t["a1"]}">{tag}</text>')
        x += w + 8
    lw = len(lang) * 8.4
    sub_svg = ''.join(f'<tspan font-family="{CJK}">{ch}</tspan>' if is_cjk(ch) else ch for ch in sub)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" role="img" aria-label="{name}: {sub}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg1']}"/><stop offset="1" stop-color="{t['bg0']}"/></linearGradient>
  <linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['a2']}"/><stop offset="0.55" stop-color="{t['a1']}"/><stop offset="1" stop-color="{t['a3']}"/></linearGradient>
  <radialGradient id="gl" cx="1" cy="0" r="0.9"><stop offset="0" stop-color="{t['a1']}" stop-opacity="0.22"/><stop offset="1" stop-color="{t['a1']}" stop-opacity="0"/></radialGradient>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.08"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="clip"><rect width="{CW}" height="{CH}" rx="16"/></clipPath>
</defs>
<style>{fonts(mono=''.join(tags) + lang + sub, display=name)}
.sh{{animation:s 7s ease-in-out infinite;animation-delay:{i * 1.3:.1f}s}}@keyframes s{{0%{{transform:translateX(-260px)}}60%,100%{{transform:translateX({CW + 60}px)}}}}{REDUCED}</style>
<g clip-path="url(#clip)">
  <rect width="{CW}" height="{CH}" fill="url(#bg)"/>
  <rect width="{CW}" height="{CH}" fill="url(#gl)"/>
  <rect width="{CW}" height="4" fill="url(#acc)"/>
  <rect class="sh" x="0" y="0" width="200" height="{CH}" fill="url(#shine)" transform="skewX(-20)"/>
</g>
<rect x="0.5" y="0.5" width="{CW - 1}" height="{CH - 1}" rx="16" fill="none" stroke="{t['border']}"/>
<text x="28" y="47" font-family="{DISPLAY}" font-size="26" font-weight="700" fill="url(#acc)">{name}</text>
<text x="28" y="71" font-family="{MONO}" font-size="14" fill="{t['dim']}">{sub_svg}</text>
<circle cx="{CW - 40 - lw:.0f}" cy="40" r="6" fill="{LANG[lang]}"/>
<text x="{CW - 28}" y="45" text-anchor="end" font-family="{MONO}" font-size="13.5" fill="{t['sub']}">{lang}</text>
{lines}
{''.join(tag_svg)}
</svg>'''


def footer(t):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="120" viewBox="0 0 {W} 120" role="img" aria-label="">
<defs><linearGradient id="w" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['a2']}"/><stop offset="0.55" stop-color="{t['a1']}"/><stop offset="1" stop-color="{t['a3']}"/></linearGradient></defs>
<style>.a{{animation:m 9s ease-in-out infinite alternate}}.b{{animation:m 13s ease-in-out infinite alternate-reverse}}@keyframes m{{to{{transform:translateX(-200px)}}}}{REDUCED}</style>
<g opacity="0.35" class="b"><path d="M0 70 C200 30 400 110 600 70 S1000 30 1200 70 S1400 110 1600 70 V120 H0Z" fill="url(#w)"/></g>
<g opacity="0.65" class="a"><path d="M0 85 C200 55 400 115 600 85 S1000 55 1200 85 S1400 115 1600 85 V120 H0Z" fill="url(#w)"/></g>
</svg>'''


def build(palette, out):
    out.mkdir(parents=True, exist_ok=True)
    for theme, t in PALETTES[palette].items():
        (out / f'banner-{theme}.svg').write_text(banner(t))
        (out / f'footer-{theme}.svg').write_text(footer(t))
        for i, p in enumerate(PROJECTS):
            (out / f'card-{p[0]}-{theme}.svg').write_text(card(t, *p, i))


if __name__ == '__main__':
    names = sys.argv[1:] or [PALETTE]
    for name in names:
        build(name, ROOT / 'assets' if sys.argv[1:] == [] else ROOT / 'preview' / name)
    print('ok', names)
