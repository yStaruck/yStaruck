"""Gera os SVGs animados do perfil yStaruck (direção B · terminal-pro).
Fontes Inter / JetBrains Mono são embutidas como subconjunto woff2 por SVG."""
import base64, io, json, math, pathlib, sys
from collections import defaultdict
from xml.sax.saxutils import escape as esc
from fontTools.ttLib import TTFont
from fontTools import subset

HERE = pathlib.Path(__file__).resolve().parent
FD = HERE / "fonts"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "assets"
FONTS = {'i4': 'Inter-400.ttf', 'i5': 'Inter-500.ttf', 'i6': 'Inter-600.ttf', 'i7': 'Inter-700.ttf',
         'm4': 'Mono-400.ttf', 'm5': 'Mono-500.ttf'}
FALLBACK = {'i': "Inter,'Segoe UI',system-ui,sans-serif", 'm': "'JetBrains Mono',Consolas,monospace"}

BG, LN, FG, MU, SUB = '#0A0A0A', '#1F1F1F', '#EDEDED', '#8B8B8B', '#A8A8A8'
MW = 320   # o GitHub mostra o perfil com ~308 px num celular de 390: a arte de m/ nasce nessa largura
OK, DEV, OFF = '#3FB950', '#E3B341', '#6E6E6E'
A1, A2 = '#7C9CFF', '#C084FC'   # cor dos cargos: azul elétrico -> violeta

_tt = {}
def tt(k):
    if k not in _tt:
        _tt[k] = TTFont(FD / FONTS[k])
    return _tt[k]

def tw(s, k, size, ls=0.0):
    f = tt(k); cmap = f.getBestCmap(); hm = f['hmtx']; upm = f['head'].unitsPerEm
    w = sum(hm[cmap.get(ord(c), '.notdef')][0] for c in s)
    return w * size / upm + ls * max(len(s) - 1, 0)

def face(k, chars):
    f = TTFont(FD / FONTS[k])
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'liga', 'calt']
    sb = subset.Subsetter(o); sb.populate(text=''.join(sorted(chars)) + ' '); sb.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return "@font-face{font-family:%s;src:url(data:font/woff2;base64,%s) format('woff2')}" % (
        k, base64.b64encode(b.getvalue()).decode())

class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.used = defaultdict(set); self.css = []; self.defs = []

    def t(self, x, y, s, k, size, fill, anchor=None, ls=0, cls='', extra=''):
        self.used[k].update(s)
        a = f' text-anchor="{anchor}"' if anchor else ''
        l = f' letter-spacing="{ls}"' if ls else ''
        c = f' class="{cls}"' if cls else ''
        fam = f"{k},{FALLBACK[k[0]]}"
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" '
                f'fill="{fill}"{a}{l}{c}{extra}>{esc(s)}</text>')

    def render(self, inner):
        faces = ''.join(face(k, ch) for k, ch in self.used.items())
        base = ('.in{animation:up .9s cubic-bezier(.2,.7,.2,1) both}'
                '@keyframes up{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}'
                '.draw{stroke-dasharray:1;animation:dr 1.4s cubic-bezier(.4,0,.2,1) both}@keyframes dr{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
                '.rise{animation:rs .9s cubic-bezier(.2,.7,.2,1) both}@keyframes rs{from{transform:translateY(40px)}to{transform:none}}'
                '.blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}'
                '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
                # letra animada vira bitmap em alguns celulares e perde nitidez: abaixo de 360 px nada anima no texto
                '@media (max-width:360px){.in,.rise,.grow,.draw{animation:none!important}}')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.title)}">'
                f'<title>{esc(self.title)}</title><style>{faces}{base}{"".join(self.css)}</style>'
                f'<defs>{"".join(self.defs)}</defs>{inner}</svg>')

    def save(self, name, inner):
        p = DST / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.render(inner), encoding='utf-8')
        kb = p.stat().st_size / 1024
        print(f'{p.relative_to(OUT).as_posix():32s} {kb:6.1f} KB')
        if kb > 150:
            sys.exit(f'{name}: passou de 150 KB')

DST = OUT   # pasta da passada atual (assets/, assets/en/); celular em m/

def delay(s, d):
    return f' style="animation-delay:{d:.2f}s"'

def orbit(w, h, r=14, begin=0.0, dur=8.0, c1=None, c2=None, n=48):
    """Brilho de 1 px que se dissolve nas pontas e dá a volta na borda: devagar no topo esquerdo, rápido embaixo à direita.
    É um gradiente que anda por baixo do traço (SMIL: continua com menos movimento ligado)."""
    c1, c2, W, H = c1 or A1, c2 or A2, w - 1, h - 1
    def ease(t):            # curva .5,.12 .5,.88: no meio da volta anda umas 7 vezes mais rápido que no início
        a, b = 0.0, 1.0
        for _ in range(30):
            m = (a + b) / 2
            a, b = (m, b) if 1.5 * m * (1 - m) ** 2 + 1.5 * m * m * (1 - m) + m ** 3 < t else (a, m)
        return .36 * a * (1 - a) ** 2 + 2.64 * a * a * (1 - a) + a ** 3
    def ponto(d):           # distância percorrida a partir do topo esquerdo, no sentido horário
        return ((d, 0) if d <= W else (W, d - W) if d <= W + H else (2 * W + H - d, H) if d <= 2 * W + H else (0, max(0, 2 * (W + H) - d)))
    pts = [ponto(ease(k / n) * 2 * (W + H)) for k in range(n + 1)]
    gid = f'o{w:.0f}x{h:.0f}b{begin * 10:.0f}'
    anda = ''.join(f'<animate attributeName="{a}" values="{";".join(f"{q[e]:.0f}" for q in pts)}" dur="{dur}s" begin="{-begin:.1f}s" repeatCount="indefinite"/>'
                   for a, e in (('cx', 0), ('cy', 1)))
    return (f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{min(max(h * .85, 70), 190):.0f}">'
            f'<stop offset="0" stop-color="{c1}" stop-opacity=".8"/><stop offset=".3" stop-color="{c1}" stop-opacity=".48"/>'
            f'<stop offset=".62" stop-color="{c2}" stop-opacity=".16"/><stop offset="1" stop-color="{c2}" stop-opacity="0"/>{anda}</radialGradient>'
            f'<rect x=".5" y=".5" width="{W}" height="{H}" rx="{r}" fill="none" stroke="url(#{gid})"/>')

def card_bg(svg, w, h, r=14, sweep=0.0, dashed=False):
    """Fundo de cartão + luz que percorre a borda."""
    gid = f'bg{w}x{h}'
    svg.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                    f'<stop offset="0" stop-color="#121212"/><stop offset="1" stop-color="#0B0B0B"/></linearGradient>')
    dash = ' stroke-dasharray="4 4"' if dashed else ''
    return (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="url(#{gid})" stroke="#232323"{dash}/>'
            + orbit(w, h, r, sweep))

def pulse_dot(cx, cy, color, r=3.5, live=True):
    ring = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="1.2">'
            f'<animate attributeName="r" values="{r};{r + 6}" dur="2s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".7;0" dur="2s" repeatCount="indefinite"/></circle>') if live else ''
    return ring + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'

def icon(path, x, y, color=FG, scale=0.85, begin=0.3, sw=1.5):
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"><path d="{path}" pathLength="1" class="draw" '
            f'style="animation-delay:{begin:.2f}s"/></g>')

ICONS = {
    'camera': 'M3.5 6.5h11a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-11a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1zM15.5 10.5l6-3.2v9.4l-6-3.2M9 9.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z',
    'chat': 'M4 5h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H10l-5 4v-4H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zM8 11h8',
    'cube': 'M12 2.5l8.5 4.8v9.4L12 21.5l-8.5-4.8V7.3zM3.5 7.3L12 12l8.5-4.7M12 12v9.5',
    'shield': 'M12 2.5l8 3v6c0 5-3.4 8.6-8 10.5-4.6-1.9-8-5.5-8-10.5v-6zM8.5 12l2.5 2.5 4.5-5',
    'wave': 'M3 12h1.5M7 8.5v7M11 4.5v15M15 7v10M19 10v4M21.5 12h-.5',
    'lock': 'M6.5 10.5V8a5.5 5.5 0 0 1 11 0v2.5M4.5 10.5h15v10h-15zM12 14.5v2.5',
    'plus': 'M12 5v14M5 12h14',
    'score': 'M3 6h18M3 12h18M3 18h18M7.5 4.2v3.6M13 10.2v3.6M17.5 16.2v3.6M10 16.2v3.6',
    'candle': 'M6 4v3M6 15v5M4 7h4v8H4zM12 3v4M12 13v3M10 7h4v6h-4zM18 6v3M18 17v4M16 9h4v8h-4z',
    'pin': 'M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11zM12 12.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z',
    'trophy': 'M8 4h8v5a4 4 0 0 1-8 0zM8 6H4.5v1.5A3 3 0 0 0 8 10.5M16 6h3.5v1.5a3 3 0 0 1-3.5 3M12 13v4M8.5 20.5h7M10 17h4',
    'janela': 'M3.5 4.5h17v15h-17zM3.5 9h17M6.5 6.8h.01M9 6.8h.01',
    'rede': 'M12 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM5 17a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM19 17a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM12 7v5M5 17v-2.5a2.5 2.5 0 0 1 2.5-2.5h9a2.5 2.5 0 0 1 2.5 2.5V17',
    'camadas': 'M12 3l9 4.8-9 4.8-9-4.8zM3 12.2l9 4.8 9-4.8M3 16.4l9 4.8 9-4.8',
    'nuvem': 'M7 18.5a4.3 4.3 0 0 1-.6-8.5 5.8 5.8 0 0 1 11.2-.6A4.6 4.6 0 0 1 17.4 18.5z',
    'ciclo': 'M20 11a8 8 0 0 0-14.3-4L3.5 9.5M3.5 4.5v5h5M4 13a8 8 0 0 0 14.3 4l2.2-2.5M20.5 19.5v-5h-5',
    'spark': 'M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z',
}

# ---------------------------------------------------------------- header
def typing_roles(s, out, roles, x0, y0, fs):
    """Cargos em ciclo: digitam, seguram e somem para cima. Com reduced-motion fica o primeiro."""
    SLOT, TYPE_CH, HOLD_END, FADE_END = 4.0, 0.045, 3.35, 3.85
    T = SLOT * len(roles); k = fs / 20
    out.append('<g class="anim">')
    for i, r in enumerate(roles):
        cum = [tw(r[:n], 'm4', fs) for n in range(len(r) + 1)]
        kt = [n * TYPE_CH / T for n in range(len(r) + 1)] + [FADE_END / T]
        vals_w = [f'{c:.1f}' for c in cum] + ['0']
        vals_x = [f'{x0 + c + 3:.1f}' for c in cum] + [f'{x0 + 3}']
        kts = ';'.join(f'{q:.4f}' for q in kt)
        common = f'dur="{T}s" begin="{i * SLOT}s" repeatCount="indefinite"'
        s.defs.append(f'<clipPath id="rc{i}"><rect x="{x0 - 2}" y="{y0 - 24 * k:.1f}" width="0" height="{34 * k:.1f}">'
                      f'<animate attributeName="width" values="{";".join(vals_w)}" keyTimes="{kts}" calcMode="discrete" {common}/></rect></clipPath>')
        ok = f'0;{HOLD_END / T:.4f};{FADE_END / T:.4f};1'
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" values="1;1;0;0" keyTimes="{ok}" {common}/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -7;0 -7" keyTimes="{ok}" {common}/>'
            f'<g clip-path="url(#rc{i})">' + s.t(x0, y0, r, 'm4', fs, 'url(#rg)') + '</g>'
            f'<rect x="{x0 + 3}" y="{y0 - 17 * k:.1f}" width="{10 * k:.1f}" height="{21 * k:.1f}" rx="1" fill="{A2}" class="blink">'
            f'<animate attributeName="x" values="{";".join(vals_x)}" keyTimes="{kts}" calcMode="discrete" {common}/></rect></g>')
    # sem animação (reduced-motion): mostra o primeiro cargo inteiro, sem cursor
    out.append('</g>')
    out.append(f'<g class="still">' + s.t(x0, y0, roles[0], 'm4', fs, 'url(#rg)') + '</g>')
    s.css.append('.still{display:none}@media (prefers-reduced-motion:reduce){.still{display:inline}.anim{display:none}}')

def pills_row(s, out, pills, x0, y0, maxw, fs=12.5):
    """Pílulas que quebram linha quando não cabem; devolve o y de baixo."""
    x, y, ph = x0, y0, 30
    for j, (ic, txt) in enumerate(pills):
        w = 34 + tw(txt, 'i5', fs) + 14
        if x > x0 and x + w > x0 + maxw:
            x, y = x0, y + ph + 8
        g = f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{ph}" rx="15" fill="#111" stroke="#262626"/>'
        if ic == 'dot':
            g += pulse_dot(x + 17, y + 15, OK, 3.2)
        else:
            g += icon(ICONS[ic], x + 10, y + 8, '#CFCFCF', 0.58, 1.0 + j * .15, 1.6)
        g += s.t(x + 30, y + 19.5, txt, 'i5', fs, '#D4D4D4')
        out.append(f'<g class="in"{delay(s, .45 + j * .12)}>{g}</g>')
        x += w + 8
    return y + ph

def header_m(L):
    """Cabeçalho do celular: desenhado na largura MW, cargos fixos em letra cheia, sem recorte nem animação."""
    W = MW
    ns = round(fit('Germano Staruck', 'i7', 46, W - 36), 1)
    s = Svg(W, 0, L['header_title'])
    out = []
    p = (s.t(20, 36, '→', 'm5', 13, OK) + s.t(37, 36, '~/germano-staruck', 'm5', 13, SUB)
         + s.t(37 + tw('~/germano-staruck ', 'm5', 13), 36, 'git:(main)', 'm5', 13, '#777'))
    out.append(p + s.t(19, 86, 'Germano Staruck', 'i7', ns, FG, ls=-1.2))
    for i, (txt, col) in enumerate(zip(L['roles_m'], ('#A9BEFF', '#D3A6FF'))):
        out.append(s.t(20, 122 + i * 28, txt, 'i6', 21, col, ls=-.2))
    out.append(s.t(20, 177, L['sub_m'], 'i5', round(fit(L['sub_m'], 'i5', 14.5, W - 40), 1), '#C8C8C8'))
    bottom = pills_row(s, out, L.get('pills_m', L['pills']), 20, 197, W - 40, 13)
    H = bottom + 20
    s.h = H
    s.defs += [
        f'<clipPath id="cl"><rect width="{W}" height="{H}" rx="16"/></clipPath>',
        '<pattern id="gr" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" stroke="#fff" stroke-opacity=".05"/></pattern>',
        '<linearGradient id="fd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".7" stop-color="#fff" stop-opacity="0"/></linearGradient>',
        f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#fd)"/></mask>',
        f'<radialGradient id="gl" cx=".5" cy="0" r=".6"><stop offset="0" stop-color="{A1}" stop-opacity=".30"/><stop offset=".55" stop-color="{A2}" stop-opacity=".07"/><stop offset="1" stop-color="{A1}" stop-opacity="0"/></radialGradient>',
    ]
    bg = (f'<g clip-path="url(#cl)"><rect width="{W}" height="{H}" fill="{BG}"/>'
          f'<rect width="{W}" height="{H}" fill="url(#gr)" mask="url(#mk)"/>'
          f'<ellipse cx="{W * .66}" cy="-20" rx="300" ry="170" fill="url(#gl)" opacity=".85"/></g>'
          f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#232323"/>' + orbit(W, H, 16, 0, 12))
    s.save('m/header.svg', bg + ''.join(out))

def header(L):
    W, H = 840, 268
    s = Svg(W, H, L['header_title'])
    s.defs += [
        f'<clipPath id="cl"><rect width="{W}" height="{H}" rx="16"/></clipPath>',
        '<pattern id="gr" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity=".05"/></pattern>',
        '<linearGradient id="fd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".75" stop-color="#fff" stop-opacity="0"/></linearGradient>',
        f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#fd)"/></mask>',
        f'<radialGradient id="gl" cx=".5" cy="0" r=".6"><stop offset="0" stop-color="{A1}" stop-opacity=".30"/><stop offset=".55" stop-color="{A2}" stop-opacity=".07"/><stop offset="1" stop-color="{A1}" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="rg" gradientUnits="userSpaceOnUse" x1="44" y1="0" x2="760" y2="0"><stop offset="0" stop-color="{A1}"/><stop offset="1" stop-color="{A2}"/></linearGradient>',
    ]
    out = [f'<g clip-path="url(#cl)"><rect width="{W}" height="{H}" fill="{BG}"/>',
           f'<rect width="{W}" height="{H}" fill="url(#gr)" mask="url(#mk)"/>',
           f'<ellipse cx="{W * .62}" cy="-30" rx="520" ry="240" fill="url(#gl)">'
           f'<animate attributeName="opacity" values=".6;1;.6" dur="8s" repeatCount="indefinite"/>'
           f'<animate attributeName="cx" values="{W * .55};{W * .7};{W * .55}" dur="16s" repeatCount="indefinite"/></ellipse></g>',
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#232323"/>' + orbit(W, H, 16, 0, 12)]
    # prompt
    p = (s.t(44, 54, '→', 'm4', 13, OK) + s.t(62, 54, '~/germano-staruck', 'm4', 13, MU)
         + s.t(62 + tw('~/germano-staruck ', 'm4', 13), 54, 'git:(main)', 'm4', 13, '#555'))
    out.append(f'<g class="in">{p}</g>')
    out.append(f'<g class="in"{delay(s, .15)}>' + s.t(41, 116, 'Germano Staruck', 'i7', 54, FG, ls=-2.4) + '</g>')
    typing_roles(s, out, L['roles'], 44, 160, 20)
    pills_row(s, out, L['pills'], 44, 200, W - 88)
    # o celular usa m/header.svg (via <picture> no README), sem escala dentro do SVG
    s.save('header.svg', ''.join(out))

# ---------------------------------------------------------------- rótulo de seção
def label(name, txt, mobile=False):
    """Rótulo de seção. No celular (m/) é desenhado na largura MW, sem escala."""
    W, H, fs = (MW, 40, 13.5) if mobile else (840, 40, 12.5)
    fs = round(fit(txt, 'm4', fs, W - 40), 1)
    s = Svg(W, H, txt.replace('// ', ''))
    w = tw(txt, 'm4', fs)
    s.defs.append(f'<linearGradient id="ll" x1="0" x2="1"><stop offset="0" stop-color="#2A2A2A"/><stop offset="1" stop-color="#2A2A2A" stop-opacity="0"/></linearGradient>')
    inner = (s.t(2, 25, txt, 'm4', fs, MU) +
             f'<rect x="{w + 14:.1f}" y="20.5" width="{W - w - 16:.1f}" height="1" fill="url(#ll)" transform-origin="{w + 14:.1f} 21" class="grow"/>')
    s.css.append('.grow{animation:gw 1.2s cubic-bezier(.2,.7,.2,1) both .2s}@keyframes gw{from{transform:scaleX(0)}to{transform:scaleX(1)}}')
    s.save(('m/' if mobile else '') + name, f'<g class="in">{inner}</g>')

# ---------------------------------------------------------------- métricas
def stats(L, mobile=False):
    gap = 10
    if mobile:   # 2×2
        W, cols, ch = MW, 2, 92
    else:
        W, cols, ch = 840, 4, 104
    rows = -(-len(L['stats']) // cols)
    H = rows * ch + (rows - 1) * gap
    s = Svg(W, H, L['stats_title'])
    px = 14 if mobile else 18
    cw = (W - gap * (cols - 1)) / cols
    out = []
    for i, (n, l, _short) in enumerate(L['stats']):
        x, y = (i % cols) * (cw + gap), (i // cols) * (ch + gap)
        ny, ly, ns = (y + 46, y + 74, 32) if mobile else (y + 50, y + 82, 34)
        lsz = round(fit(l, 'i4', 14 if mobile else 14.5, cw - 28), 1)
        s.defs.append(f'<clipPath id="sc{i}"><rect x="{x + 16}" y="{y + 10}" width="{cw - 28}" height="{ns + 12}"/></clipPath>')
        out.append(f'<g transform="translate({x:.1f} {y})">{card_bg(s, int(cw), ch, 12, sweep=1.5 + i * .4)}</g>')
        out.append(f'<g clip-path="url(#sc{i})"><g class="rise" style="animation-delay:{.2 + i * .15:.2f}s">'
                   + s.t(x + px, ny, n, 'i6', ns, FG, ls=-1.2) + '</g></g>'
                   + f'<g class="in"{delay(s, .35 + i * .15)}>' + s.t(x + px, ly, l, 'i4', lsz, MU) + '</g>')
    s.save(('m/' if mobile else '') + 'stats.svg', ''.join(out))

# ---------------------------------------------------------------- cartões de projeto
def wrap(txt, k, size, maxw):
    lines, cur = [], ''
    for word in txt.split():
        t = (cur + ' ' + word).strip()
        if tw(t, k, size) <= maxw: cur = t
        else: lines.append(cur); cur = word
    return lines + [cur]

def fit(txt, k, size, maxw):
    """Maior tamanho até `size` em que o texto cabe em maxw."""
    return min(size, size * maxw / max(tw(txt, k, size), 1))

def card(name, title, ic, status, desc, chips, linked, idx, dashed=False):
    W, H = (784, 160) if dashed else (390, 196)
    st_txt, st_col, live = status
    s = Svg(W, H, f'{title} — {st_txt}: {desc} Stack: {", ".join(chips)}')
    tcol = FG if not dashed else '#BDBDBD'
    out = [card_bg(s, W, H, 14, sweep=idx * 1.1, dashed=dashed)]
    # layout completo (desktop)
    f = [f'<rect x="20" y="20" width="36" height="36" rx="9" fill="#151515" stroke="#2A2A2A"/>',
         icon(ICONS[ic], 26, 26, '#E6E6E6' if not dashed else MU, 1.0, .3 + idx * .12),
         f'<g class="in"{delay(s, .1 + idx * .08)}>' + s.t(68, 45, title, 'i6', 20, tcol, ls=-.4) + '</g>']
    if st_txt:
        sw = tw(st_txt, 'm5', 12)
        f.append(f'<g class="in"{delay(s, .3 + idx * .08)}>' + pulse_dot(W - 20 - sw - 11, 40, st_col, 3.2, live)
                 + s.t(W - 20, 44, st_txt, 'm5', 12, st_col, anchor='end') + '</g>')
    lines = wrap(desc, 'i4', 15.5, W - 40)
    if len(lines) > 2:
        sys.exit(f'{name}: a descrição passa de 2 linhas; encurte o texto')
    for j, line in enumerate(lines):
        f.append(f'<g class="in"{delay(s, .35 + idx * .08 + j * .08)}>' + s.t(20, 94 + j * 24, line, 'i4', 15.5, SUB) + '</g>')
    x = 20
    for j, c in enumerate(chips):
        w = tw(c, 'm4', 12.5) + 16
        f.append(f'<g class="in"{delay(s, .55 + idx * .08 + j * .06)}><rect x="{x:.1f}" y="{H - 48}" width="{w:.1f}" height="28" rx="7" fill="#111" stroke="#262626"/>'
                 + s.t(x + 8, H - 29.5, c, 'm4', 12.5, '#BDBDBD') + '</g>')
        x += w + 7
    if linked:
        f.append(f'<g class="in"{delay(s, .8)}>' + s.t(W - 20, H - 29, linked, 'm4', 12.5, MU, anchor='end') + '</g>')
    s.save(name, ''.join(out + f))

def card_m(name, title, ic, status, desc, chips, linked, idx, dashed=False):
    """Cartão do celular: mesma informação do computador, com o texto no tamanho real."""
    st_txt, st_col, live = status
    s = Svg(MW, 0, f'{title} — {st_txt}: {desc} Stack: {", ".join(chips)}')
    d = (f'<rect x="18" y="18" width="36" height="36" rx="9" fill="#151515" stroke="#2A2A2A"/>' + icon(ICONS[ic], 24, 24, '#E6E6E6', 1.0, .2)
         + s.t(66, 42.5, title, 'i6', 19, FG if not dashed else '#CFCFCF', ls=-.3))
    if st_txt:
        sw = tw(st_txt, 'm5', 13)
        d += pulse_dot(MW - 18 - sw - 11, 38, st_col, 3.4, live) + s.t(MW - 18, 42.5, st_txt, 'm5', 13, st_col, anchor='end')
    g, y = para(s, 18, 83, desc, 'i4', 15, MW - 36, '#C0C0C0'); d += g
    y -= 7; x = 18
    lw = tw(linked, 'm5', 13)
    for c in chips:
        w = tw(c, 'm5', 12.5) + 14
        if x + w > MW - 18: x, y = 18, y + 34
        d += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="27" rx="7" fill="#111" stroke="#2A2A2A"/>' + s.t(x + 7, y + 18, c, 'm5', 12.5, '#C6C6C6'))
        x += w + 6
    if x + lw > MW - 18: y += 34
    d += s.t(MW - 18, y + 18, linked, 'm5', 13, SUB, anchor='end')
    s.h = round(y + 27 + 17)
    s.save('m/' + name, card_bg(s, MW, s.h, 14, sweep=idx * 1.1, dashed=dashed) + d)

# ---------------------------------------------------------------- trajetória e stack
FASE = {'i': '#4FC3E8', 'a': '#B48CFF', 'p': '#F2B84B', 'h': OK}   # infraestrutura, IA, produtos, hoje

def estrada(s, d, pts, largura, dur):
    """Asfalto, borda colorida que se desenha, faixa que corre e um farol que percorre a estrada (SMIL: vale em <img>)."""
    x0, y0, x1, y1 = pts
    s.defs.append(f'<linearGradient id="est" gradientUnits="userSpaceOnUse" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}">'
                  + ''.join(f'<stop offset="{o}" stop-color="{FASE[f]}"/>' for o, f in ((0, "i"), (.12, "i"), (.3, "a"), (.5, "a"), (.62, "i"), (.75, "i"), (.88, "p"), (1, "h"))) + '</linearGradient>'
                  '<radialGradient id="farol"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".3" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
    return (f'<path d="{d}" fill="none" stroke="url(#est)" stroke-width="{largura + 3}" stroke-linecap="round" opacity=".9" pathLength="1" class="draw" style="animation-duration:2.6s"/>'
            f'<path d="{d}" fill="none" stroke="#141414" stroke-width="{largura}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#5A5A5A" stroke-width="1.3" stroke-dasharray="7 9"><animate attributeName="stroke-dashoffset" values="16;0" dur="1.6s" repeatCount="indefinite"/></path>'
            f'<circle r="{largura * 1.5:.0f}" fill="url(#farol)" opacity="0"><set attributeName="opacity" to="1" begin="0s"/><animateMotion path="{d}" dur="{dur}s" repeatCount="indefinite" calcMode="linear"/></circle>'
            f'<circle r="3.4" fill="#fff" opacity="0"><set attributeName="opacity" to="1" begin="0s"/><animateMotion path="{d}" dur="{dur}s" repeatCount="indefinite" calcMode="linear"/></circle>')

def parada(s, x, y, cor, viva, i):
    pulso = (f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{cor}" stroke-width="1.4"><animate attributeName="r" values="9;19" dur="2.2s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values=".8;0" dur="2.2s" repeatCount="indefinite"/></circle>') if viva else ''
    return pulso + f'<circle cx="{x}" cy="{y}" r="9" fill="{BG}" stroke="{cor}" stroke-width="2.2"/><circle cx="{x}" cy="{y}" r="3.6" fill="{cor}"/>'

def journey(L):
    items = L['journey']; n = len(items)
    title = L['journey_title'] + '; '.join(f'{q}: {t}, {b}' for _f, q, t, b in items)
    # computador: serpentina de três faixas, três paradas por faixa
    W, passo, topo, m = 840, 128, 92, 96
    lin = -(-n // 3); H = topo + passo * (lin - 1) + 84
    s = Svg(W, H, title)
    xs = [172, 420, 668]; r = passo / 2
    ys = [topo + passo * k for k in range(lin)]
    d = f'M{m} {ys[0]}'
    for k in range(lin):
        fim = W - m if k % 2 == 0 else m
        d += f'H{fim}'
        if k < lin - 1: d += f'a{r} {r} 0 0 {1 if k % 2 == 0 else 0} 0 {passo}'
    f = [estrada(s, d, (0, ys[0], 0, ys[-1]), 15, 18)]
    x = 24
    for fase, nome in L['journey_fases']:
        f.append(f'<circle cx="{x + 4}" cy="26" r="4" fill="{FASE[fase]}"/>' + s.t(x + 15, 30.5, nome, 'm5', 12.5, '#C6C6C6')); x += 15 + tw(nome, 'm5', 12.5) + 24
    for i, (fase, q, t, b) in enumerate(items):
        k, c = divmod(i, 3); x, y = xs[c if k % 2 == 0 else 2 - c], ys[k]; cor = FASE[fase]
        f.append(parada(s, x, y, cor, i == n - 1, i) + f'<g class="in"{delay(s, .3 + i * .14)}>'
                 + s.t(x, y - 21, q, 'm5', 12.5, cor, anchor='middle')
                 + s.t(x, y + 32, t, 'i6', round(fit(t, 'i6', 16.5, 212), 1), FG, anchor='middle', ls=-.2)
                 + s.t(x, y + 51, b, 'i4', round(fit(b, 'i4', 13.5, 212), 1), SUB, anchor='middle') + '</g>')
    s.save('journey.svg', card_bg(s, W, H, 14, sweep=2.0) + ''.join(f))
    # celular: a estrada desce em curvas à esquerda
    passo, topo = 74, 112; H = topo + passo * (n - 1) + 50
    s = Svg(MW, H, title)
    xs = [30 if i % 2 == 0 else 58 for i in range(n)]; ys = [topo + passo * i for i in range(n)]
    d = f'M{xs[0]} {ys[0]}' + ''.join(f'C{xs[i]} {ys[i] + 38} {xs[i + 1]} {ys[i + 1] - 38} {xs[i + 1]} {ys[i + 1]}' for i in range(n - 1))
    f = [estrada(s, d, (0, ys[0], 0, ys[-1]), 13, 16)]
    for j, (fase, nome) in enumerate(L['journey_fases']):
        x, y = 18 + 150 * (j % 2), 28 + 24 * (j // 2)
        f.append(f'<circle cx="{x + 4}" cy="{y}" r="4" fill="{FASE[fase]}"/>' + s.t(x + 15, y + 4.5, nome, 'm5', 13, '#C6C6C6'))
    for i, (fase, q, t, b) in enumerate(items):
        y, cor = ys[i], FASE[fase]
        f.append(parada(s, xs[i], y, cor, i == n - 1, i) + s.t(86, y - 15, q, 'm5', 13, cor)
                 + s.t(86, y + 5, t, 'i6', round(fit(t, 'i6', 16.5, MW - 102), 1), FG, ls=-.2)
                 + s.t(86, y + 24, b, 'i4', round(fit(b, 'i4', 14, MW - 102), 1), '#B8B8B8'))
    s.save('m/journey.svg', card_bg(s, MW, H, 14, sweep=2.0) + ''.join(f))

def stack(L):
    rows = L['stack']; cores = [FASE['i'], A1, FASE['h'], FASE['a'], FASE['p'], '#F47C7C']
    title = L['stack_title'] + '; '.join(f'{a}: {", ".join(b)}' for a, b in rows)
    for mobile in (False, True):
        W, cols = (MW, 1) if mobile else (840, 3)
        pad, cw, ch = (18, MW, 0) if mobile else (24, 280, 0)
        s = Svg(W, 0, title); cel = []
        for i, (k, itens) in enumerate(rows):
            cor = cores[i % len(cores)]
            d = f'<rect x="{pad}" y="22" width="3" height="15" rx="1.5" fill="{cor}"/>' + s.t(pad + 12, 34.5, k, 'm5', 13.5, cor)
            x, y = pad, 50
            for c in itens:
                w = tw(c, 'i5', 13.5) + 18
                if x + w > cw - pad + 6: x, y = pad, y + 35
                d += f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="7" fill="#111" stroke="#2A2A2A"/>' + s.t(x + 9, y + 18.8, c, 'i5', 13.5, '#DADADA')
                x += w + 7
            cel.append((d, y + 28 + 16))
        y, out = 0, []
        for li in range(-(-len(cel) // cols)):
            row = cel[li * cols:(li + 1) * cols]; h = max(c[1] for c in row)
            if li: out.append(f'<rect x="{pad}" y="{y}" width="{W - 2 * pad}" height="1" fill="#1E1E1E"/>')
            for c, (d, _h) in enumerate(row):
                if c: out.append(f'<rect x="{c * cw}" y="{y + 20}" width="1" height="{h - 38}" fill="#1E1E1E"/>')
                out.append(f'<g transform="translate({c * cw} {y})"><g class="in"{delay(s, .2 + li * .15 + c * .08)}>{d}</g></g>')
            y += h
        s.h = y + 4
        s.save(('m/' if mobile else '') + 'stack.svg', card_bg(s, W, s.h, 14, sweep=3.0) + ''.join(out))

# ---------------------------------------------------------------- painéis de texto
def para(s, x, y, txt, k, size, maxw, fill, lh=1.5):
    """Parágrafo quebrado na largura; devolve o desenho e o y da linha seguinte."""
    lh = round(size * lh, 1)
    ls = wrap(txt, k, size, maxw)
    return ''.join(s.t(x, y + i * lh, l, k, size, fill) for i, l in enumerate(ls)), y + len(ls) * lh

def painel(name, title, items, mobile=False, sweep=0.0):
    """Um painel só, dividido por fios: cada célula tem ícone, título, texto (ou lista) e onde foi aplicado."""
    W, cols = (MW, 1) if mobile else (840, 2)
    cw, pad = W / cols, 18 if mobile else 24
    hs, bs, ts = (17, 15, 13) if mobile else (16, 14.5, 12.5)
    s = Svg(W, 0, title)
    cel = []
    for ic, head, body, tag in items:
        d = icon(ICONS[ic], pad, 21, A1, .85, .2) + s.t(pad + 32, 37, head, 'i6', hs, FG, ls=-.2)
        y = 37 + hs + 13
        for item in ([body] if isinstance(body, str) else body):
            if isinstance(body, str):
                g, y = para(s, pad, y, item, 'i4', bs, cw - 2 * pad, '#B8B8B8')
            else:
                g, y2 = para(s, pad + 15, y, item, 'i4', bs, cw - 2 * pad - 15, '#B8B8B8', 1.4)
                g += f'<circle cx="{pad + 4}" cy="{y - bs * .34:.1f}" r="2" fill="{A2}"/>'
                y = y2 + 5
            d += g
        if tag:
            d += s.t(pad, y + 5, tag, 'm5', ts, '#8FA6E8'); y += 5 + ts
        cel.append((d, y + 8))
    y, out = 0, []
    n = -(-len(cel) // cols)
    for li in range(n):
        row = cel[li * cols:(li + 1) * cols]
        h = round(max(c[1] for c in row))
        if li:
            out.append(f'<rect x="{pad}" y="{y}" width="{W - 2 * pad}" height="1" fill="#1E1E1E"/>')
        if len(row) > 1:
            out.append(f'<rect x="{cw:.0f}" y="{y + 20}" width="1" height="{h - 40}" fill="#1E1E1E"/>')
        for c, (d, _h) in enumerate(row):
            out.append(f'<g transform="translate({c * cw:.0f} {y})"><g class="in"{delay(s, .1 + li * .1 + c * .05)}>{d}</g></g>')
        y += h
    s.h = y
    s.save(('m/' if mobile else '') + name, card_bg(s, W, y, 14, sweep=sweep) + ''.join(out))

def por_dentro(name, title, ic, heads, prob, dec, idx, mobile=False):
    """Projeto por dentro: três colunas no computador, empilhado no celular."""
    W = MW if mobile else 840
    s = Svg(W, 0, f'{title}. {heads[0]}: {prob}. {heads[1]}: {dec}.')
    bs, ls = (15, 13) if mobile else (14.5, 12)
    if mobile:
        d = (icon(ICONS[ic], 20, 21, '#E6E6E6', .95, .2) + s.t(54, 39, title, 'i6', 19, FG, ls=-.3)
             + s.t(W - 20, 39, '↗', 'i5', 17, SUB, anchor='end'))
        d += s.t(20, 76, heads[0], 'm5', ls, '#A9BEFF')
        g, y = para(s, 20, 99, prob, 'i4', bs, W - 40, '#D4D4D4'); d += g
        d += f'<rect x="20" y="{y - 8:.0f}" width="{W - 40}" height="1" fill="#1E1E1E"/>' + s.t(20, y + 18, heads[1], 'm5', ls, '#D3A6FF')
        g, y = para(s, 20, y + 41, dec, 'i4', bs, W - 40, '#B8B8B8'); d += g
        H = round(y + 2)
    else:
        x1, x2 = 214, 474
        g1, y1 = para(s, x1, 58, prob, 'i4', bs, x2 - x1 - 40, '#D4D4D4')
        g2, y2 = para(s, x2, 58, dec, 'i4', bs, W - x2 - 28, '#B8B8B8')
        H = max(round(max(y1, y2) + 4), 108)
        c = H / 2
        d = (f'<rect x="22" y="{c - 18:.0f}" width="36" height="36" rx="9" fill="#151515" stroke="#2A2A2A"/>' + icon(ICONS[ic], 28, round(c - 12), '#E6E6E6', 1.0, .2)
             + s.t(70, c + 6, title, 'i6', 17, FG, ls=-.3)
             + s.t(x1, 34, heads[0], 'm5', ls, '#A9BEFF') + s.t(x2, 34, heads[1], 'm5', ls, '#D3A6FF') + g1 + g2
             + ''.join(f'<rect x="{x - 20}" y="22" width="1" height="{H - 44}" fill="#1E1E1E"/>' for x in (x1, x2))
             + s.t(W - 18, 34, '↗', 'i5', 14, MU, anchor='end'))
    s.h = H
    s.save(('m/' if mobile else '') + name, card_bg(s, W, H, 14, sweep=idx * 1.1) + f'<g class="in">{d}</g>')

# ---------------------------------------------------------------- atividade no GitHub
VERDES = ('#3FB950', '#7EE787', '#2A9D5C', '#B4F1C4')

def numero(n, lang):
    return f'{n:,}'.replace(',', '.') if lang == 'pt' else f'{n:,}'

def fatias(A):
    """Parte de cada tipo no total, em %. Abaixo de 1% aparece como <1%, nunca arredondado para zero."""
    ns = [A['commits'], A['prs'], A['issues'], A['reviews']]
    t = max(sum(ns), 1)
    return [(n, n / t, '<1%' if 0 < n / t < .01 else f'{n / t * 100:.0f}%') for n in ns]

def aneis(s, cx, cy, r0, larg, passo, partes, ciclo):
    """Um anel por tipo. O arco se desenha na carga e cada anel engrossa na sua vez."""
    out = []
    for i, (n, f, _p) in enumerate(partes):
        r = r0 - i * passo
        c = 2 * math.pi * r
        arco = max(f * c, .1 if n else 0)
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{VERDES[i]}" stroke-opacity=".13" stroke-width="{larg}"/>')
        if n:
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{VERDES[i]}" stroke-width="{larg}" stroke-linecap="round" '
                       f'stroke-dasharray="{arco:.1f} {c:.1f}" transform="rotate(-90 {cx} {cy})">'
                       f'<animate attributeName="stroke-dasharray" values="0 {c:.1f};{arco:.1f} {c:.1f}" keyTimes="0;1" calcMode="spline" keySplines=".2 .7 .2 1" dur="{1.3 + i * .2}s"/>'
                       + pulso('stroke-width', larg, larg + 4, i, ciclo) + '</circle>')
    return ''.join(out)

def pulso(attr, a, b, i, ciclo, n=4):
    """Valor sobe de a para b só na vez do item i, em laço."""
    ini, fim = i / n, (i + 1) / n
    k = [0, max(ini, .0001), ini + .03, fim - .03, min(fim, .9999), 1]
    return (f'<animate attributeName="{attr}" values="{a};{a};{b};{b};{a};{a}" keyTimes="{";".join(f"{q:.4f}" for q in k)}" '
            f'dur="{ciclo}s" begin="1.8s" repeatCount="indefinite"/>')

def atividade(A, X, lang, mobile=False):
    W, H = (MW, 604) if mobile else (840, 348)
    s = Svg(W, H, atividade_alt(A, X, lang))
    partes, ciclo = fatias(A), 10
    cx, cy, r0, larg, passo = (MW / 2, 132, 102, 11, 16) if mobile else (160, 156, 118, 13, 19)
    d = aneis(s, cx, cy, r0, larg, passo, partes, ciclo)
    tot = numero(A['total'], lang)
    d += (s.t(cx, cy + 4, tot, 'i7', 25 if mobile else 30, FG, ls=-.8, anchor='middle')
          + s.t(cx, cy + 20 if mobile else cy + 23, X['ativ_ano'], 'i5', 11.5 if mobile else 12, SUB, anchor='middle'))
    # legenda
    x0, x1, y0, dy = (18, MW - 18, 278, 38) if mobile else (322, W - 28, 48, 42)
    for i, ((n, f, pc), nome) in enumerate(zip(partes, X['ativ_tipos'])):
        y = y0 + i * dy
        d += (f'<rect x="{x0 - 8}" y="{y - 20}" width="{x1 - x0 + 16}" height="{dy - 3}" rx="8" fill="{VERDES[0]}" opacity="0">{pulso("opacity", 0, .1, i, ciclo)}</rect>'
              f'<circle cx="{x0 + 5}" cy="{y - 5}" r="4.5" fill="{VERDES[i]}"/>'
              + s.t(x0 + 19, y, nome, 'i5', 15, '#E2E2E2')
              + s.t(x1 - 52, y, numero(n, lang), 'm5', 13.5, SUB, anchor='end') + s.t(x1, y, pc, 'i6', 15, FG, anchor='end'))
        w = x1 - x0
        d += (f'<rect x="{x0}" y="{y + 8}" width="{w}" height="3" rx="1.5" fill="{VERDES[i]}" opacity=".13"/>'
              f'<rect x="{x0}" y="{y + 8}" width="{max(f * w, 3 if n else 0):.1f}" height="3" rx="1.5" fill="{VERDES[i]}">'
              f'<animate attributeName="width" values="0;{max(f * w, 3 if n else 0):.1f}" dur="1.4s" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect>')
    # pontos adicionais
    extras = list(zip((A['estrelas'], A['mesclados'], A['ativos'], A['repos']), X['ativ_extras']))
    cols = 2 if mobile else 4
    ex, ey, ew = (18, 440, (MW - 36) / 2) if mobile else (322, 228, (x1 - 322) / 4)
    d += f'<rect x="{x0}" y="{ey - 18}" width="{x1 - x0}" height="1" fill="#1E1E1E"/>'
    for i, (n, txt) in enumerate(extras):
        x, y = ex + (i % cols) * ew, ey + (i // cols) * 54
        d += s.t(x, y + 22, numero(n, lang), 'i6', 25, FG, ls=-.6)
        if i == 0:
            nx = x + tw(numero(n, lang), 'i6', 25) + 6
            d += f'<path d="M12 3.2l2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 17l-5.4 2.9 1.1-6.1L3.200 9.600l6.1-.8z" transform="translate({nx:.0f} {y + 3}) scale(.85)" fill="{VERDES[0]}"/>'
        d += s.t(x, y + 40, txt, 'i4', round(fit(txt, 'i4', 13.5, ew - 10), 1), SUB)
    nota = X['ativ_nota'].format(data_curta(A['ate'], lang))
    if mobile:   # em duas linhas, para não encolher
        meio = nota.index('. ') + 1
        d += s.t(18, H - 34, nota[:meio], 'i4', 12.5, SUB) + s.t(18, H - 17, nota[meio + 1:], 'i4', 12.5, SUB)
    else:
        d += s.t(28, H - 18, nota, 'i4', 12.5, MU)
    s.save(('m/' if mobile else '') + 'atividade.svg', card_bg(s, W, H, 14, sweep=1.5) + d)

def data_curta(iso, lang):
    a, m, d = iso.split('-')
    return f'{d}/{m}/{a}' if lang == 'pt' else f'{("Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec")[int(m) - 1]} {int(d)}, {a}'

def atividade_alt(A, X, lang):
    p = ', '.join(f'{n} {numero(q, lang)} ({pc})' for n, (q, _f, pc) in zip(X['ativ_tipos'], fatias(A)))
    e = ', '.join(f'{numero(n, lang)} {t}' for n, t in zip((A['estrelas'], A['mesclados'], A['ativos'], A['repos']), X['ativ_extras']))
    return f'{X["ativ"]}: {numero(A["total"], lang)} {X["ativ_ano"]}. {p}. {e}. ' + X['ativ_nota'].format(data_curta(A['ate'], lang))

def dias30(A, X, lang, mobile=False):
    """Contribuições dia a dia. A escala é de raiz quadrada, para um dia forte não esconder os outros."""
    W, H = (MW, 214) if mobile else (840, 220)
    s = Svg(W, H, X['ativ_dias'] + ': ' + ', '.join(f'{data_curta(d, lang)} {n}' for d, n in A['dias'] if n))
    pad, base, alt = (18, 160, 100) if mobile else (28, 164, 104)
    mx = max(max(n for _d, n in A['dias']), 1)
    passo = (W - 2 * pad) / len(A['dias']); bw = passo * .62
    pico = max(range(len(A['dias'])), key=lambda i: A['dias'][i][1])
    d = s.t(pad, 32, X['ativ_dias'], 'i6', 15, FG)
    for i, (dia, n) in enumerate(A['dias']):
        h = max(math.sqrt(n / mx) * alt, 2)
        x = pad + i * passo + (passo - bw) / 2
        d += (f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="{min(2.5, h / 2):.1f}" fill="{VERDES[1] if i == pico else VERDES[0] if n else "#262626"}">'
              + (f'<animate attributeName="height" values="0;0;{h:.1f}" keyTimes="0;{i / 60 + .01:.3f};1" dur="1.6s"/><animate attributeName="y" values="{base};{base};{base - h:.1f}" keyTimes="0;{i / 60 + .01:.3f};1" dur="1.6s"/>' if n else '') + '</rect>')
        if not mobile and n and passo > 20:
            d += s.t(x + bw / 2, base - h - 6, str(n), 'm5', 10.5, SUB, anchor='middle')
        elif mobile and i == pico:
            d += s.t(x + bw / 2, base - h - 6, str(n), 'm5', 12, FG, anchor='middle')
    a, b = A['dias'][0][0], A['dias'][-1][0]
    d += (f'<rect x="{pad}" y="{base + 4}" width="{W - 2 * pad}" height="1" fill="#242424"/>'
          + s.t(pad, base + 24, data_curta(a, lang), 'i4', 12.5, SUB) + s.t(W - pad, base + 24, data_curta(b, lang), 'i4', 12.5, SUB, anchor='end')
          + s.t(pad, base + 42, X['ativ_escala'], 'i4', round(fit(X['ativ_escala'], 'i4', 12, W - 2 * pad), 1), MU))
    s.save(('m/' if mobile else '') + 'dias.svg', card_bg(s, W, H, 14, sweep=3.5) + d)

# ---------------------------------------------------------------- botões de contato
def button(name, txt, sub, primary, idx, linked=True):
    W, H = 410, 52
    s = Svg(W, H, f'{txt} {sub}'.strip())
    fill, stroke, col = ('#EDEDED', '#EDEDED', '#0A0A0A') if primary else ('#111', '#2A2A2A', FG)
    sc = '#555' if primary else MU
    bg = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="11" fill="{fill}" stroke="{stroke}"/>'
    arrow = '↗' if linked else ''
    # completo: nome + identificador + seta
    tws = tw(txt, 'i6', 15)
    sub_sz = min(13.0, 13.0 * (W - 52 - tws - 10) / max(tw(sub, 'm4', 13), 1))
    f = s.t(18, 31, txt, 'i6', 15, col) + s.t(18 + tws + 10, 31, sub, 'm4', round(sub_sz, 1), sc)
    if arrow:
        f += s.t(W - 16, 31, arrow, 'i5', 15, col, anchor='end')
    s.save(name, f'<g class="in"{delay(s, .1 + idx * .1)}>{bg}{f}</g>')
    # celular (m/, botões dois por linha): só o nome, centrado, no tamanho real
    Wm, Hm = 156, 44
    sm = Svg(Wm, Hm, f'{txt} {sub}'.strip())
    bgm = f'<rect x=".5" y=".5" width="{Wm - 1}" height="{Hm - 1}" rx="10" fill="{fill}" stroke="{stroke}"/>'
    ms = round(fit(txt, 'i6', 15, Wm - 22), 1)
    sm.save('m/' + name, f'<g class="in"{delay(sm, .1 + idx * .1)}>{bgm}'
            + sm.t(Wm / 2, Hm / 2 + ms * .36, txt, 'i6', ms, col, anchor='middle') + '</g>')

# ---------------------------------------------------------------- textos (pt / en)
LI = 'https://www.linkedin.com/in/germano-staruck-0274a4333/'
IG = 'https://www.instagram.com/_staruck/'
MAIL = 'staruckgermano@gmail.com'
P, E, B = ('produção', OK, True), ('em dev', DEV, True), ('em breve', OFF, False)

# cada cartão: arquivo, título, ícone, cor/pulso, link (url ou ''), chips, e por língua: status, descrição, rótulo do link, alt
CARDS = [
    ('card-columba.svg', 'Columba', 'chat', (OK, True), 'https://columba.com.br', ['node.js', 'supabase', 'llm', 'whatsapp']),
    ('card-archibuilder.svg', 'Archibuilder', 'cube', (OK, True), 'https://archibuilder.vercel.app', ['next.js', 'three.js', 'supabase', 'rls']),
    ('card-kitsura-guard.svg', 'Kitsura Guard', 'shield', (OK, True), 'https://github.com/yStaruck/kitsura-guard', ['c#', '.net', 'powershell']),
    ('card-kitsura-veil.svg', 'Kitsura Veil', 'lock', (OK, True), 'https://github.com/yStaruck/kitsura-veil', ['rust', 'wireguard', 'windows']),
    ('card-cam-men.svg', 'Cam-men', 'camera', (OK, True), 'https://github.com/yStaruck/cam-men', ['rust', 'tauri', 'webgl', 'mediapipe']),
    ('card-vozen.svg', 'Vozen', 'wave', (OK, True), 'https://github.com/yStaruck/vozen', ['rust', 'dsp', 'wasapi', 'tauri']),
    ('card-cylatis.svg', 'Cylatis', 'candle', (DEV, True), 'https://github.com/yStaruck/cylatis', ['rust', 'node', 'sqlite', '*agents']),
    ('card-orkazen.svg', 'Orkazen', 'score', (OK, True), 'https://github.com/yStaruck/orkazen', ['rust', 'tauri', 'react', 'git']),
    ('card-sob-medida.svg', '*custom', 'plus', (MU, False), LI, ['desktop', 'saas', '*ai']),
]

T = {
'pt': dict(
    header_title='Germano Staruck — Product Engineer · Forward Deployed Engineer · IA & Automação · Porto Alegre, RS',
    header_alt='Germano Staruck — Product Engineer · Forward Deployed Engineer · IA & Automação · Desenvolvedor e operador do Columba · Porto Alegre, RS · Disponível para projetos',
    roles=['Product Engineer · Forward Deployed Engineer · IA & Automação', 'Desenvolvedor & operador do Columba',
           'Rust · TypeScript · C# · Next.js', 'Agentes de IA, automações e SaaS', 'Vencedor de hackathons de IA'],
    roles_m=['Product Engineer', 'Forward Deployed Engineer'], sub_m='IA & Automação · dev e operador do Columba',
    pills=[('dot', 'Disponível para projetos'), ('pin', 'Porto Alegre, RS'),
           ('trophy', 'Hackathons de IA vencidos'), ('spark', 'IA desde 2024')],
    pills_m=[('dot', 'Disponível'), ('pin', 'Porto Alegre, RS'), ('trophy', 'Hackathons'), ('spark', 'IA desde 2024')],
    labels=[('label-impacto.svg', '// impacto', '// impacto', 'Impacto'),
            ('label-projetos.svg', '// projetos', '// projetos', 'Projetos'),
            ('label-trajetoria.svg', '// trajetória & stack', '// trajetória & stack', 'Trajetória e stack'),
            ('label-engenharia.svg', '// engenharia na prática', '// engenharia', 'Engenharia na prática'),
            ('label-contato.svg', '// contato · aberto a vagas, parcerias e investimento', '// contato', 'Contato: aberto a vagas, parcerias e investimento')],
    stats_title='Impacto: 7 produtos no ar (2 em produção e 5 em beta), mais de 2.000 testes automatizados, Lighthouse 97, no mercado de IA desde 2024',
    stats_alt='7 produtos no ar, sendo 2 em produção e 5 em beta · 2.000+ testes automatizados · Lighthouse 97 · no mercado de IA desde 2024',
    stats=[('7', 'produtos no ar', ''), ('2k+', 'testes automatizados', ''),
           ('97', 'Lighthouse performance', ''), ('2024', 'no mercado de IA', '')],
    words={'*agents': 'agentes', '*ai': 'ia', '*custom': 'Projetos sob medida'},
    cards=[
        ('produção', 'Atendimento no WhatsApp com IA e fluxos visuais, já em produção.', 'site ↗',
         'Columba — em produção: automação de atendimento no WhatsApp com fluxos visuais e IA. Desenvolvo e opero a plataforma. Abrir o site.'),
        ('no ar', 'Marcenaria, casa e terreno em 3D: o cliente vê, e o orçamento e o corte saem prontos.', 'site ↗',
         'Archibuilder — no ar: marcenarias, arquitetos e construtoras modelam em 3D no navegador e entregam proposta, orçamento e plano de corte com a própria marca. Abrir o site.'),
        ('beta', 'Segurança, limpeza e otimização do Windows. Você revisa antes e pode desfazer.', 'repo ↗',
         'Kitsura Guard — beta: segurança, limpeza e otimização do Windows, com revisão antes e restauração depois. Gratuito. Abrir o repositório.'),
        ('beta', 'Mostra quem fala com o seu PC, o que está exposto, e protege a conexão com VPN.', 'repo ↗',
         'Kitsura Veil — beta: mostra quem fala com o seu PC, o que está exposto e protege a conexão com VPN WireGuard. Gratuito. Abrir o repositório.'),
        ('beta', 'Estúdio de webcam: luz, filtros e troca de fundo, sem a imagem sair do seu PC.', 'repo ↗',
         'Cam-men — beta: estúdio de webcam para Windows, com ajuste de imagem, filtros, troca de fundo com ou sem tela verde e câmera virtual. Abrir o repositório.'),
        ('beta', 'Estúdio de voz para jogos e reuniões: menos ruído e a sua voz em primeiro plano.', 'repo ↗',
         'Vozen — beta: estúdio de voz ao vivo para jogos e reuniões, em Rust, com redução de ruído, foco na sua voz e efeitos. Abrir o repositório.'),
        ('em dev', 'Mesa de cripto com agentes e preços reais. Hoje com dinheiro fictício, resultado como é.', 'repo ↗',
         'Cylatis — em desenvolvimento: mesa de operações com agentes que acompanha cerca de 390 criptomoedas ao vivo, hoje com dinheiro fictício, e compara o resultado com segurar Bitcoin. Abrir a página do projeto.'),
        ('beta', 'Um time de agentes de IA numa conversa: constrói, confere e vigia. Até sem assinatura.', 'repo ↗',
         'Orkazen — beta: time de agentes de IA numa conversa só. Eles constroem, conferem um ao outro, vigiam o que importa e propõem o conserto, com Claude, Codex ou modelos gratuitos do PC. Rust, Tauri e React. Abrir a página do projeto.'),
        ('', 'Apps desktop, SaaS, automações e agentes de IA, do protótipo à produção.', 'conversar ↗',
         'Projetos sob medida: apps desktop, SaaS, automações e agentes de IA. Conversar no LinkedIn.'),
    ],
    journey_title='Trajetória: ',
    journey_fases=[('i', 'infra e operação'), ('a', 'ia aplicada'), ('p', 'produtos'), ('h', 'hoje')],
    journey=[('i', 'início', 'NOC da SevenTi', 'redes, infraestrutura e monitoramento'),
             ('a', '1º hackathon', 'Hackathon da SevenTi', 'vencedor'),
             ('a', 'depois', 'CollaborAI', 'beta e dev-tester, unidade da SevenTi'),
             ('a', 'em paralelo', 'Estudos', 'dados, computação, IA e muita AWS'),
             ('a', '2º hackathon', 'Hackathon Langflow', 'vencido em equipe'),
             ('i', 'início de 2026', 'Operação em posto', 'ERP, hardware, impressoras e estoque'),
             ('i', 'no caminho', 'Prospecção de empresas', 'estratégia comercial e outbound'),
             ('p', 'desde jul 2026', 'Columba', 'suporte, desenvolvimento e direção'),
             ('h', 'hoje', 'Produtos próprios', 'Archibuilder, Kitsura, Orkazen e mais')],
    journey_alt='Trajetória em forma de estrada: início no NOC da SevenTi; vencedor do hackathon da SevenTi; beta e dev-tester do CollaborAI, unidade da SevenTi; estudos em paralelo de dados, computação, IA e AWS; hackathon Langflow vencido em equipe; operação em posto no início de 2026; prospecção de empresas; Columba desde julho de 2026; hoje, produtos próprios.',
    fases=[('Infraestrutura: onde comecei', 'Comecei no NOC da SevenTi, com redes, infraestrutura e monitoramento. Essa base aparece hoje na VPN do Kitsura Veil e nos instaladores que sabem desfazer o que fizeram.'),
           ('IA aplicada: desde 2024', 'Venci o hackathon da SevenTi, fui beta e dev-tester do CollaborAI e, mais tarde, venci o hackathon Langflow em equipe. Trabalho com engenharia de prompt e agentes. Nos meus projetos, o modelo ajuda e o teste decide.'),
           ('Produtos: do protótipo ao uso', 'Hoje desenvolvo e opero o [Columba](https://columba.com.br) e construo o [Archibuilder](https://archibuilder.vercel.app), o [Kitsura Guard](https://github.com/yStaruck/kitsura-guard), o [Kitsura Veil](https://github.com/yStaruck/kitsura-veil), o [Orkazen](https://github.com/yStaruck/orkazen), o [Cylatis](https://github.com/yStaruck/cylatis), o [Vozen](https://github.com/yStaruck/vozen) e o [Cam-men](https://github.com/yStaruck/cam-men).')],
    stack_title='Stack: ',
    stack=[('sistemas', ['Rust', 'C# / .NET', 'PowerShell', 'Tauri', 'API do Windows']),
           ('web', ['TypeScript', 'Next.js', 'React', 'three.js', 'Tailwind']),
           ('dados e nuvem', ['PostgreSQL', 'Supabase', 'SQLite', 'Vercel', 'AWS']),
           ('ia', ['LLMs', 'agentes', 'modelos locais', 'Ollama', 'n8n']),
           ('áudio e vídeo', ['WASAPI', 'DSP', 'câmera virtual', 'Blender']),
           ('infra e segurança', ['redes', 'WireGuard', 'Linux', 'Docker', 'CI'])],
    stack_alt='Stack: sistemas com Rust, C#/.NET, PowerShell e Tauri; web com TypeScript, Next.js, React e three.js; dados e nuvem com PostgreSQL, Supabase, SQLite, Vercel e AWS; IA com LLMs, agentes, modelos locais e n8n; áudio e vídeo com WASAPI, DSP e câmera virtual; infraestrutura com redes, WireGuard, Linux, Docker e CI.',
),
'en': dict(
    header_title='Germano Staruck — Product Engineer · Forward Deployed Engineer · AI & Automation · Porto Alegre, Brazil',
    header_alt='Germano Staruck — Product Engineer · Forward Deployed Engineer · AI & Automation · Developer and operator of Columba · Porto Alegre, Brazil · Open to projects',
    roles=['Product Engineer · Forward Deployed Engineer · AI & Automation', 'Developer & operator of Columba',
           'Rust · TypeScript · C# · Next.js', 'AI agents, automations and SaaS', 'AI hackathon winner'],
    roles_m=['Product Engineer', 'Forward Deployed Engineer'], sub_m='AI & Automation · dev and operator of Columba',
    pills=[('dot', 'Open to projects'), ('pin', 'Porto Alegre, Brazil'),
           ('trophy', 'AI hackathons won'), ('spark', 'In AI since 2024')],
    pills_m=[('dot', 'Available'), ('pin', 'Porto Alegre'), ('trophy', 'Hackathons'), ('spark', 'AI since 2024')],
    labels=[('label-impacto.svg', '// impact', '// impact', 'Impact'),
            ('label-projetos.svg', '// projects', '// projects', 'Projects'),
            ('label-trajetoria.svg', '// journey & stack', '// journey & stack', 'Journey and stack'),
            ('label-engenharia.svg', '// engineering in practice', '// engineering', 'Engineering in practice'),
            ('label-contato.svg', '// contact · open to roles, partnerships and investment', '// contact', 'Contact: open to roles, partnerships and investment')],
    stats_title='Impact: 7 live products (2 in production, 5 in beta), 2,000+ automated tests, Lighthouse 97, in the AI market since 2024',
    stats_alt='7 live products, 2 in production and 5 in beta · 2,000+ automated tests · Lighthouse 97 · in the AI market since 2024',
    stats=[('7', 'live products', ''), ('2k+', 'automated tests', ''),
           ('97', 'Lighthouse performance', ''), ('2024', 'in the AI market', '')],
    words={'*agents': 'agents', '*ai': 'ai', '*custom': 'Custom projects'},
    cards=[
        ('production', 'WhatsApp customer service with AI and visual flows, live in production.', 'site ↗',
         'Columba — in production: WhatsApp customer-service automation with visual flows and AI. I build and run the platform. Open the site.'),
        ('live', 'Furniture, houses and land in 3D: the client sees it, quote and cut list come ready.', 'site ↗',
         'Archibuilder — live: woodworkers, architects and builders model in 3D in the browser and deliver a proposal, quote and cut plan under their own brand. Open the site.'),
        ('beta', 'Windows security, cleanup and optimization. You review first and can undo.', 'repo ↗',
         'Kitsura Guard — beta: Windows security, cleanup and optimization, reviewed first and restorable later. Free. Open the repository.'),
        ('beta', 'Shows who talks to your PC and what is exposed, and protects it with a VPN.', 'repo ↗',
         'Kitsura Veil — beta: shows who talks to your PC and what is exposed, and protects your connection with a WireGuard VPN. Free. Open the repository.'),
        ('beta', 'Webcam studio: light, filters and background swap. Your image never leaves the PC.', 'repo ↗',
         'Cam-men — beta: webcam studio for Windows, with image controls, filters, background replacement with or without a green screen, and a virtual camera. Open the repository.'),
        ('beta', 'Voice studio for games and meetings: less noise, and your voice up front.', 'repo ↗',
         'Vozen — beta: live voice studio for games and meetings, in Rust, with noise reduction, focus on your voice and effects. Open the repository.'),
        ('in dev', 'Crypto desk run by agents with real prices. Fictitious money for now, honest results.', 'repo ↗',
         'Cylatis — in development: a trading desk run by agents that tracks about 390 cryptocurrencies live, with fictitious money for now, and compares the result with holding Bitcoin. Open the project page.'),
        ('beta', 'A team of AI agents in one chat: it builds, checks and keeps watch. No plan required.', 'repo ↗',
         'Orkazen — beta: a team of AI agents in a single conversation. They build, check each other, keep watch and propose the fix, with Claude, Codex or free models on your PC. Rust, Tauri and React. Open the project page.'),
        ('', 'Desktop apps, SaaS, automations and AI agents, from prototype to production.', 'let’s talk ↗',
         'Custom projects: desktop apps, SaaS, automations and AI agents. Talk on LinkedIn.'),
    ],
    journey_title='Journey: ',
    journey_fases=[('i', 'infra and ops'), ('a', 'applied ai'), ('p', 'products'), ('h', 'today')],
    journey=[('i', 'start', 'NOC at SevenTi', 'networks, infrastructure, monitoring'),
             ('a', '1st hackathon', 'SevenTi hackathon', 'winner'),
             ('a', 'then', 'CollaborAI', 'beta and dev tester, a SevenTi unit'),
             ('a', 'in parallel', 'Studies', 'data, computing, AI and a lot of AWS'),
             ('a', '2nd hackathon', 'Langflow hackathon', 'won with a team'),
             ('i', 'early 2026', 'Gas station operations', 'ERP, hardware, printers and stock'),
             ('i', 'on the way', 'Business prospecting', 'sales strategy and outbound'),
             ('p', 'since Jul 2026', 'Columba', 'support, development and direction'),
             ('h', 'today', 'My own products', 'Archibuilder, Kitsura, Orkazen, more')],
    journey_alt='Journey drawn as a road: start at the SevenTi NOC; winner of the SevenTi hackathon; beta and dev tester at CollaborAI, a SevenTi unit; parallel studies in data, computing, AI and AWS; Langflow hackathon won with a team; gas station operations in early 2026; business prospecting; Columba since July 2026; today, my own products.',
    fases=[('Infrastructure: where I started', 'I started at the SevenTi NOC, with networks, infrastructure and monitoring. That base shows today in Kitsura Veil’s VPN and in installers that can undo what they did.'),
           ('Applied AI: since 2024', 'I won the SevenTi hackathon, was a beta and dev tester at CollaborAI and later won the Langflow hackathon with a team. I work with prompt engineering and agents. In my projects, the model helps and the test decides.'),
           ('Products: from prototype to daily use', 'Today I build and run [Columba](https://columba.com.br) and build [Archibuilder](https://archibuilder.vercel.app), [Kitsura Guard](https://github.com/yStaruck/kitsura-guard), [Kitsura Veil](https://github.com/yStaruck/kitsura-veil), [Orkazen](https://github.com/yStaruck/orkazen), [Cylatis](https://github.com/yStaruck/cylatis), [Vozen](https://github.com/yStaruck/vozen) and [Cam-men](https://github.com/yStaruck/cam-men).')],
    stack_title='Stack: ',
    stack=[('systems', ['Rust', 'C# / .NET', 'PowerShell', 'Tauri', 'Windows API']),
           ('web', ['TypeScript', 'Next.js', 'React', 'three.js', 'Tailwind']),
           ('data and cloud', ['PostgreSQL', 'Supabase', 'SQLite', 'Vercel', 'AWS']),
           ('ai', ['LLMs', 'agents', 'local models', 'Ollama', 'n8n']),
           ('audio and video', ['WASAPI', 'DSP', 'virtual camera', 'Blender']),
           ('infra and security', ['networks', 'WireGuard', 'Linux', 'Docker', 'CI'])],
    stack_alt='Stack: systems with Rust, C#/.NET, PowerShell and Tauri; web with TypeScript, Next.js, React and three.js; data and cloud with PostgreSQL, Supabase, SQLite, Vercel and AWS; AI with LLMs, agents, local models and n8n; audio and video with WASAPI, DSP and virtual camera; infrastructure with networks, WireGuard, Linux, Docker and CI.',
),
}
BUTTONS = [('btn-email.svg', 'E-mail', MAIL, True, 'mailto:' + MAIL, 'E-mail: ' + MAIL),
           ('btn-linkedin.svg', 'LinkedIn', 'Germano Staruck', True, LI, 'LinkedIn: Germano Staruck'),
           ('btn-instagram.svg', 'Instagram', '@_staruck', False, IG, 'Instagram: @_staruck'),
           ('btn-discord.svg', 'Discord', 'strxciess', False, '', 'Discord: strxciess')]

# cada competência aponta para o projeto em que foi usada
PRATICA = {
'pt': [
    ('janela', 'Sistemas e Windows', 'Rust, C#/.NET e PowerShell. API do Windows, serviços elevados com o mínimo de privilégio e instaladores que desfazem tudo se algo falha.', 'Kitsura Guard · Kitsura Veil'),
    ('rede', 'Redes e segurança', 'WireGuard, DNS criptografado, filtros de firewall (WFP), portas expostas e segredos cifrados com a proteção do Windows.', 'Kitsura Veil'),
    ('camadas', 'SaaS multi-cliente', 'Next.js, React, Supabase e PostgreSQL com isolamento por linha (RLS), testado para que um cliente nunca veja o outro.', 'Archibuilder'),
    ('cube', '3D na web', 'three.js, WebGL e Blender por script. Geometria em metros, orçamento de desempenho e alternativa acessível.', 'Archibuilder · Kitsura'),
    ('spark', 'IA aplicada', 'Agentes em paralelo, modelos locais, avaliação com tarefas medidas, custo por tarefa e revisão humana antes de mesclar.', 'Orkazen · Columba'),
    ('candle', 'Dados e experimentos', 'Hipótese registrada antes do teste, período final lacrado, comparação com o acaso, taxas e ativos que saíram do mercado.', 'Cylatis'),
    ('wave', 'Áudio em tempo real', 'Processamento de sinal em Rust, limitador de pico, filtros e um caminho de áudio que não aloca memória enquanto toca.', 'Vozen'),
    ('ciclo', 'Automação e operação', 'Node.js, n8n, WhatsApp, Docker, monitoramento e suporte a quem usa.', 'Columba'),
],
'en': [
    ('janela', 'Systems and Windows', 'Rust, C#/.NET and PowerShell. Windows API, least-privilege elevated helpers and installers that roll back on failure.', 'Kitsura Guard · Kitsura Veil'),
    ('rede', 'Networks and security', 'WireGuard, encrypted DNS, firewall filters (WFP), exposed ports and secrets encrypted with Windows data protection.', 'Kitsura Veil'),
    ('camadas', 'Multi-tenant SaaS', 'Next.js, React, Supabase and PostgreSQL with row-level security, tested so one tenant never sees another.', 'Archibuilder'),
    ('cube', '3D on the web', 'three.js, WebGL and scripted Blender. Geometry in meters, performance budgets and an accessible fallback.', 'Archibuilder · Kitsura'),
    ('spark', 'Applied AI', 'Parallel agents, local models, measured evaluations, cost per task and human review before merging.', 'Orkazen · Columba'),
    ('candle', 'Data and experiments', 'Hypotheses registered before testing, a sealed final period, comparison with chance, fees and delisted assets.', 'Cylatis'),
    ('wave', 'Real-time audio', 'Signal processing in Rust, a peak limiter, filters and an audio path that allocates no memory while running.', 'Vozen'),
    ('ciclo', 'Automation and operations', 'Node.js, n8n, WhatsApp, Docker, monitoring and user support.', 'Columba'),
]}
# cursos preparatórios são cursos, nunca certificações
CURSOS = {
'pt': [
    ('nuvem', 'Nuvem', ['Computação em Nuvem Amazon AWS para Iniciantes', 'Preparatório AWS Cloud Practitioner (CLF-C02)', 'Preparatório AWS Solutions Architect Associate, com Stephane Maarek'], ''),
    ('spark', 'IA', ['Preparatório AWS AI Practitioner (AIF-C01)', 'Machine Learning A-Z: ML, DL e IA com AWS, Python e R', 'Dify', 'Aplicações de IA com Langflow e LangChain'], ''),
    ('rede', 'Redes', ['Arquitetura de Redes, com Gabriel Torres'], ''),
    ('shield', 'Suporte e segurança', ['Preparatório CompTIA A+ Core 1 (220-1201)', 'Preparatório CompTIA Security+ (SY0-801)'], ''),
],
'en': [
    ('nuvem', 'Cloud', ['Amazon AWS Cloud Computing for Beginners', 'AWS Cloud Practitioner exam prep (CLF-C02)', 'AWS Solutions Architect Associate exam prep, by Stephane Maarek'], ''),
    ('spark', 'AI', ['AWS AI Practitioner exam prep (AIF-C01)', 'Machine Learning A-Z: ML, DL and AI with AWS, Python and R', 'Dify', 'AI applications with Langflow and LangChain'], ''),
    ('rede', 'Networks', ['Network Architecture, by Gabriel Torres'], ''),
    ('shield', 'Support and security', ['CompTIA A+ Core 1 exam prep (220-1201)', 'CompTIA Security+ exam prep (SY0-801)'], ''),
]}
METODO = {
'pt': [
    ('score', 'Entender antes de codar', 'Critério de pronto escrito antes, uma frente por vez, decisões registradas com motivo e caminho de volta.', ''),
    ('trophy', 'Provar, não prometer', 'Testes, análise estática, medição de desempenho e uso real antes de dizer que está pronto.', ''),
    ('lock', 'Segurança desde o início', 'Menor privilégio, segredos fora do código e nada destrutivo sem confirmação.', ''),
    ('chat', 'Comunicação clara', 'Traduzo o técnico para quem decide e levo o que ouço do cliente de volta para o produto.', ''),
],
'en': [
    ('score', 'Understand before coding', '“Done” is defined first, one front at a time, with decisions recorded along with their reason and a way back.', ''),
    ('trophy', 'Prove, don’t promise', 'Tests, static analysis, performance measurements and real use before calling it ready.', ''),
    ('lock', 'Security from day one', 'Least privilege, secrets out of the code and nothing destructive without confirmation.', ''),
    ('chat', 'Clear communication', 'I explain technical trade-offs in plain language and bring what I hear from customers back to the product.', ''),
]}
# arquivo do cartão -> problema e decisão técnica
DENTRO = {
'pt': [
    ('card-columba.svg', 'Atendimento no WhatsApp que não escala', 'Fluxos visuais com IA, em produção, com quem desenvolve também operando'),
    ('card-archibuilder.svg', 'Quem vende projeto precisa mostrar o resultado antes de fechar', 'O domínio 3D é TypeScript puro, sem React nem three.js: quantitativos e plano de corte saem da mesma geometria que aparece na tela'),
    ('card-kitsura-guard.svg', 'Limpadores apagam primeiro e explicam depois', 'Toda ação tem duas fases: analisar e revisar, depois aplicar. Arquivos vão para a Lixeira e ameaças para a quarentena'),
    ('card-kitsura-veil.svg', 'Pouca gente sabe quem fala com o próprio PC', 'Se a VPN cai, a internet fecha em vez de expor a conexão. O aplicativo roda sem administrador; só uma ponte pequena é elevada'),
    ('card-cam-men.svg', 'Câmera boa em reunião depende de vários programas e de enviar a sua imagem', 'O recorte do fundo roda no próprio PC, com um modelo local. Nada da câmera sai pela internet'),
    ('card-vozen.svg', 'Voz ruim em jogos e reuniões', 'Motor de áudio em Rust, leve, feito para rodar ao vivo ao lado do jogo'),
    ('card-cylatis.svg', 'Quase todo robô de trading mostra só o resultado bom', 'Cada estratégia enfrenta taxas, dados que nunca viu e o acaso. Nenhuma passou em todos, e o dinheiro real segue bloqueado'),
    ('card-orkazen.svg', 'Um agente sozinho erra com confiança, e a cota acaba', 'Um propõe, outro confere e a pessoa aprova. Vigiar e buscar rodam no PC, sem gastar cota'),
],
'en': [
    ('card-columba.svg', 'WhatsApp customer service that doesn’t scale', 'Visual flows with AI, in production, run by the person who builds them'),
    ('card-archibuilder.svg', 'People who sell projects need to show the result before closing', 'The 3D domain is pure TypeScript, with no React or three.js: quantities and cut plans come from the same geometry shown on screen'),
    ('card-kitsura-guard.svg', 'Cleaners delete first and explain later', 'Every action has two phases: analyze and review, then apply. Files go to the Recycle Bin and threats to quarantine'),
    ('card-kitsura-veil.svg', 'Few people know who talks to their own PC', 'If the VPN drops, the internet closes instead of exposing the connection. The app runs without admin rights; only a small bridge is elevated'),
    ('card-cam-men.svg', 'Looking good in meetings takes several apps and sending your image away', 'Background removal runs on the PC itself, with a local model. Nothing from the camera leaves over the internet'),
    ('card-vozen.svg', 'Poor voice quality in games and meetings', 'A lightweight Rust audio engine, built to run live next to the game'),
    ('card-cylatis.svg', 'Almost every trading bot shows only the good results', 'Each strategy faces fees, data it has never seen and pure chance. None has passed every check, so real money stays blocked'),
    ('card-orkazen.svg', 'A single agent is wrong with confidence, and quota runs out', 'One proposes, another checks and a person approves. Watching and searching run on the PC, using no quota'),
]}
TX = {
'pt': dict(heads=('problema', 'decisão técnica'), cursos='// cursos concluídos · Udemy', cursos_alt='Cursos concluídos na Udemy', dentro='Cada projeto por dentro', metodo='Como eu trabalho', pratica='Engenharia na prática',
           ativ='Atividade no GitHub', ativ_label='// atividade no github', ativ_ano='contribuições', ativ_tipos=('Commits', 'Pull requests', 'Issues', 'Revisões de código'),
           ativ_extras=('estrelas', 'PRs mesclados', 'dias ativos', 'repositórios'), ativ_nota='Contribuições em 12 meses, até {}. Inclui privados.',
           ativ_dias='Últimos 30 dias', ativ_escala='Altura em escala de raiz quadrada.', ativ_abrir='Ver dia a dia'),
'en': dict(heads=('problem', 'technical decision'), cursos='// completed courses · Udemy', cursos_alt='Completed courses on Udemy', dentro='Inside each project', metodo='How I work', pratica='Engineering in practice',
           ativ='GitHub activity', ativ_label='// github activity', ativ_ano='contributions', ativ_tipos=('Commits', 'Pull requests', 'Issues', 'Code reviews'),
           ativ_extras=('stars', 'merged PRs', 'active days', 'repositories'), ativ_nota='Contributions in 12 months, to {}. Includes private.',
           ativ_dias='Last 30 days', ativ_escala='Bar height uses a square-root scale.', ativ_abrir='See day by day'),
}
ATIV = json.loads((HERE / 'atividade.json').read_text(encoding='utf-8'))   # gerado por atividade.py

def resumo(titulo, items):
    return titulo + ': ' + ' '.join(f'{h}: {b if isinstance(b, str) else "; ".join(b)}{"" if str(b).endswith(".") else "."}' for _i, h, b, _t in items)

EN_PROSE = """**Germano Staruck**: product engineer and forward deployed engineer focused on AI and automation, based in Porto Alegre, Brazil. I build products end to end, from native desktop apps in **Rust** and **C#** to cloud SaaS with **Next.js** and **Supabase**. My background is infrastructure: I started at the SevenTi NOC and later joined CollaborAI, one of the company's business units. I've worked in applied AI since 2024 and I've won AI hackathons. Reach me by [e-mail](mailto:""" + MAIL + ") or on [LinkedIn](" + LI + ")."

def build(lang):
    global DST
    L = T[lang]; DST = OUT if lang == 'pt' else OUT / lang
    header(L); header_m(L)
    for name, txt, short, _alt in L['labels']:
        label(name, txt); label(name, short, mobile=True)
    stats(L); stats(L, mobile=True)
    w = L['words']
    for i, ((name, title, ic, (col, live), _url, chips), (st, desc, linked, _alt)) in enumerate(zip(CARDS, L['cards'])):
        for f in (card, card_m):
            f(name, w.get(title, title), ic, (st, col, live), desc, [w.get(c, c) for c in chips], linked, i,
              dashed=title == '*custom')
    journey(L); stack(L)
    X = TX[lang]
    label('label-cursos.svg', X['cursos']); label('label-cursos.svg', X['cursos'], mobile=True)
    base = {c[0]: (w.get(c[1], c[1]), c[2]) for c in CARDS}
    label('label-atividade.svg', X['ativ_label']); label('label-atividade.svg', X['ativ_label'], mobile=True)
    for m in (False, True):
        atividade(ATIV, X, lang, m); dias30(ATIV, X, lang, m)
        painel('pratica.svg', resumo(X['pratica'], PRATICA[lang]), PRATICA[lang], m, 1.0)
        painel('cursos.svg', resumo(X['cursos_alt'], CURSOS[lang]), CURSOS[lang], m, 4.0)
        painel('metodo.svg', resumo(X['metodo'], METODO[lang]), METODO[lang], m, 2.5)
        for i, (arq, prob, dec) in enumerate(DENTRO[lang]):
            por_dentro(arq.replace('card-', 'dentro-'), *base[arq], X['heads'], prob, dec, i, m)
    for i, (name, txt, sub, primary, url, _alt) in enumerate(BUTTONS):
        button(name, txt, sub, primary, i, linked=bool(url))

def readme_block(lang):
    """Blocos de imagem do README; no celular todas trocam para m/."""
    L = T[lang]; X = TX[lang]; base = 'assets/' if lang == 'pt' else f'assets/{lang}/'
    def pic(f, alt, width='100%'):
        return (f'<picture><source media="(max-width: 600px)" srcset="{base}m/{f}">'
                f'<img src="{base}{f}"' + (f' width="{width}"' if width else '') + f' alt="{alt}"/></picture>')
    def a(url, inner):
        return f'<a href="{url}">{inner}</a>' if url else inner
    lab = {n: alt for n, _t, _s, alt in L['labels']}
    out = [pic('header.svg', L['header_alt']), '',
           pic('label-impacto.svg', lab['label-impacto.svg']), pic('stats.svg', L['stats_alt']), '',
           pic('label-projetos.svg', lab['label-projetos.svg']), '']
    for (name, _t, _i, _c, url, _ch), (_s, _d, _l, alt) in zip(CARDS, L['cards']):
        out.append(a(url, pic(name, alt, '')))
    out += ['', pic('label-trajetoria.svg', lab['label-trajetoria.svg']), '',
            pic('journey.svg', L['journey_alt']), '', '</div>', '',
            *[x for t, c in L['fases'] for x in ('<details>', f'<summary><b>{t}</b></summary>', '', c, '', '</details>', '')],
            '<div align="center">', '', pic('stack.svg', L['stack_alt']), '',
            pic('label-engenharia.svg', lab['label-engenharia.svg']), '',
            pic('pratica.svg', resumo(X['pratica'], PRATICA[lang])), '',
            pic('label-cursos.svg', X['cursos_alt']), pic('cursos.svg', resumo(X['cursos_alt'], CURSOS[lang])), '',
            '</div>', '', '<details>', f'<summary><b>{X["dentro"]}</b></summary>', '', '<br>', '']
    nome = {c[0]: (c[1], c[4]) for c in CARDS}
    for arq, prob, dec in DENTRO[lang]:
        out.append(a(nome[arq][1], pic(arq.replace('card-', 'dentro-'), f'{nome[arq][0]}. {X["heads"][0].capitalize()}: {prob}. {X["heads"][1].capitalize()}: {dec}.')))
    out += ['', '</details>', '', '<details>', f'<summary><b>{X["metodo"]}</b></summary>', '', '<br>', '',
            pic('metodo.svg', resumo(X['metodo'], METODO[lang])), '', '</details>', '', '<div align="center">', '',
            pic('label-atividade.svg', X['ativ']), pic('atividade.svg', atividade_alt(ATIV, X, lang)), '', '</div>', '',
            '<details>', f'<summary><b>{X["ativ_abrir"]}</b></summary>', '', '<br>', '', pic('dias.svg', X['ativ_dias']), '', '</details>', '', '<div align="center">', '',
            pic('label-contato.svg', lab['label-contato.svg']), '']
    for name, _t, _s, _p, url, alt in BUTTONS:
        out.append(a(url, pic(name, alt, '49%')))
    return '\n'.join(out)

def readme():
    md = ('<div align="center">\n\n' + readme_block('pt') + '\n\n</div>\n\n'
          '<details>\n<summary><b>English</b></summary>\n\n<div align="center">\n\n' + readme_block('en')
          + '\n\n</div>\n\n' + EN_PROSE + '\n\n</details>\n')
    (OUT.parent / 'README.md').write_text(md, encoding='utf-8')
    print('README.md gerado')

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    build('pt'); build('en')
    if len(sys.argv) == 1:
        readme()
