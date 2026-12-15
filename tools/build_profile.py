"""Gera os SVGs animados do perfil yStaruck (direção B · terminal-pro).
Fontes Inter / JetBrains Mono são embutidas como subconjunto woff2 por SVG."""
import base64, io, pathlib, sys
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
                '@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.title)}">'
                f'<title>{esc(self.title)}</title><style>{faces}{base}{"".join(self.css)}</style>'
                f'<defs>{"".join(self.defs)}</defs>{inner}</svg>')

    def mini(self, maxw):
        """Troca .full por .mini quando a imagem é exibida com até maxw px (celular)."""
        self.css.append('.mini{display:none}'
                        f'@media (max-width:{maxw}px){{.full{{display:none}}.mini{{display:inline}}}}')

    def save(self, name, inner):
        (OUT / name).write_text(self.render(inner), encoding='utf-8')
        print(f'{name:28s} {(OUT / name).stat().st_size / 1024:6.1f} KB')

def delay(s, d):
    return f' style="animation-delay:{d:.2f}s"'

def card_bg(svg, w, h, r=14, sweep=0.0, dashed=False):
    """Fundo de cartão + brilho que percorre a borda superior."""
    gid = f'bg{w}x{h}'
    svg.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                    f'<stop offset="0" stop-color="#121212"/><stop offset="1" stop-color="#0B0B0B"/></linearGradient>')
    sid = f'sw{len(svg.defs)}'
    svg.defs.append(f'<linearGradient id="{sid}" gradientUnits="userSpaceOnUse" x1="-220" y1="0" x2="0" y2="0">'
                    f'<stop offset="0" stop-color="{A1}" stop-opacity="0"/>'
                    f'<stop offset=".6" stop-color="{A1}" stop-opacity=".9"/>'
                    f'<stop offset="1" stop-color="{A2}" stop-opacity="0"/>'
                    f'<animateTransform attributeName="gradientTransform" type="translate" from="0 0" '
                    f'to="{w + 220} 0" dur="7s" begin="{sweep:.1f}s" repeatCount="indefinite"/></linearGradient>')
    dash = ' stroke-dasharray="4 4"' if dashed else ''
    return (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="url(#{gid})" stroke="#232323"{dash}/>'
            f'<path d="M{r} .5H{w - r}" stroke="url(#{sid})" stroke-width="1"/>')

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
    'spark': 'M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z',
}

# ---------------------------------------------------------------- header
def header():
    W, H = 840, 268
    s = Svg(W, H, 'Germano Staruck — Product Engineer · IA & Automação · Porto Alegre, RS')
    s.defs += [
        f'<clipPath id="cl"><rect width="{W}" height="{H}" rx="16"/></clipPath>',
        '<pattern id="gr" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity=".05"/></pattern>',
        '<linearGradient id="fd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".75" stop-color="#fff" stop-opacity="0"/></linearGradient>',
        f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#fd)"/></mask>',
        f'<radialGradient id="gl" cx=".5" cy="0" r=".6"><stop offset="0" stop-color="{A1}" stop-opacity=".30"/><stop offset=".55" stop-color="{A2}" stop-opacity=".07"/><stop offset="1" stop-color="{A1}" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="rg" gradientUnits="userSpaceOnUse" x1="44" y1="0" x2="560" y2="0"><stop offset="0" stop-color="{A1}"/><stop offset="1" stop-color="{A2}"/></linearGradient>',
    ]
    out = [f'<g clip-path="url(#cl)"><rect width="{W}" height="{H}" fill="{BG}"/>',
           f'<rect width="{W}" height="{H}" fill="url(#gr)" mask="url(#mk)"/>',
           f'<ellipse cx="{W * .62}" cy="-30" rx="520" ry="240" fill="url(#gl)">'
           f'<animate attributeName="opacity" values=".6;1;.6" dur="8s" repeatCount="indefinite"/>'
           f'<animate attributeName="cx" values="{W * .55};{W * .7};{W * .55}" dur="16s" repeatCount="indefinite"/></ellipse></g>',
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#232323"/>']
    # prompt
    p = (s.t(44, 54, '→', 'm4', 13, OK) + s.t(62, 54, '~/germano-staruck', 'm4', 13, MU)
         + s.t(62 + tw('~/germano-staruck ', 'm4', 13), 54, 'git:(main)', 'm4', 13, '#555'))
    out.append(f'<g class="pills"><g class="in">{p}</g></g>')
    out.append(f'<g class="nm"><g class="in"{delay(s, .15)}>' + s.t(41, 116, 'Germano Staruck', 'i7', 54, FG, ls=-2.4) + '</g></g>')
    out.append('<g class="roles">')
    # cargos em ciclo: digitam, seguram e somem para cima
    roles = ['Product Engineer · IA & Automação', 'Desenvolvedor & operador do Columba',
             'Rust · TypeScript · C# · Next.js', 'Agentes de IA, automações e SaaS',
             'Vencedor de hackathons de IA']
    SLOT, TYPE_CH, HOLD_END, FADE_END = 4.0, 0.045, 3.35, 3.85
    T = SLOT * len(roles); x0, y0, fs = 44, 160, 20
    for i, r in enumerate(roles):
        cum = [tw(r[:n], 'm4', fs) for n in range(len(r) + 1)]
        kt = [n * TYPE_CH / T for n in range(len(r) + 1)] + [FADE_END / T]
        vals_w = [f'{c:.1f}' for c in cum] + ['0']
        vals_x = [f'{x0 + c + 3:.1f}' for c in cum] + [f'{x0 + 3}']
        kts = ';'.join(f'{k:.4f}' for k in kt)
        common = f'dur="{T}s" begin="{i * SLOT}s" repeatCount="indefinite"'
        s.defs.append(f'<clipPath id="rc{i}"><rect x="{x0 - 2}" y="{y0 - 24}" width="0" height="34">'
                      f'<animate attributeName="width" values="{";".join(vals_w)}" keyTimes="{kts}" calcMode="discrete" {common}/></rect></clipPath>')
        ok = f'0;{HOLD_END / T:.4f};{FADE_END / T:.4f};1'
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" values="1;1;0;0" keyTimes="{ok}" {common}/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -7;0 -7" keyTimes="{ok}" {common}/>'
            f'<g clip-path="url(#rc{i})">' + s.t(x0, y0, r, 'm4', fs, 'url(#rg)') + '</g>'
            f'<rect x="{x0 + 3}" y="{y0 - 17}" width="10" height="21" rx="1" fill="{A2}" class="blink">'
            f'<animate attributeName="x" values="{";".join(vals_x)}" keyTimes="{kts}" calcMode="discrete" {common}/></rect></g>')
    out.append('</g><g class="pills">')
    # pílulas
    pills = [('dot', 'Disponível para projetos'), ('pin', 'Porto Alegre, RS'),
             ('trophy', 'Hackathons de IA vencidos'), ('spark', 'IA desde 2024')]
    x, y, ph = 44, 200, 30
    for j, (ic, txt) in enumerate(pills):
        w = 34 + tw(txt, 'i5', 12.5) + 14
        g = f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{ph}" rx="15" fill="#111" stroke="#262626"/>'
        if ic == 'dot':
            g += pulse_dot(x + 17, y + 15, OK, 3.2)
        else:
            g += icon(ICONS[ic], x + 10, y + 8, '#CFCFCF', 0.58, 1.0 + j * .15, 1.6)
        g += s.t(x + 30, y + 19.5, txt, 'i5', 12.5, '#D4D4D4')
        out.append(f'<g class="in"{delay(s, .45 + j * .12)}>{g}</g>')
        x += w + 8
    out.append('</g>')
    # celular: some o prompt e as pílulas; nome e cargos crescem
    s.css.append('@media (max-width:560px){.pills{display:none}'
                 '.nm{transform:translate(0,-8px) scale(1.3);transform-origin:41px 116px}'
                 '.roles{transform:translate(0,46px) scale(1.6);transform-origin:44px 160px}}')
    s.save('header.svg', ''.join(out))

# ---------------------------------------------------------------- rótulo de seção
def label(name, txt, W=840, H=40):
    s = Svg(W, H, txt.replace('// ', ''))
    w = tw(txt, 'm4', 12.5)
    s.defs.append(f'<linearGradient id="ll" x1="0" x2="1"><stop offset="0" stop-color="#2A2A2A"/><stop offset="1" stop-color="#2A2A2A" stop-opacity="0"/></linearGradient>')
    inner = (s.t(2, 25, txt, 'm4', 12.5, MU) +
             f'<rect x="{w + 14:.1f}" y="20.5" width="{W - w - 16:.1f}" height="1" fill="url(#ll)" transform-origin="{w + 14:.1f} 21" class="grow"/>')
    s.css.append('.grow{animation:gw 1.2s cubic-bezier(.2,.7,.2,1) both .2s}@keyframes gw{from{transform:scaleX(0)}to{transform:scaleX(1)}}')
    s.css.append('@media (max-width:560px){.lb{transform:scale(2);transform-origin:2px 25px}}')
    s.save(name, f'<g class="lb"><g class="in">{inner}</g></g>')

# ---------------------------------------------------------------- métricas
def stats():
    W, H, gap = 840, 104, 10
    s = Svg(W, H, 'Impacto: 3 produtos em produção, mais de 1.200 testes automatizados, Lighthouse 99, no mercado de IA desde 2024')
    items = [('3', 'produtos em produção', 'produtos'), ('1.2k+', 'testes automatizados', 'testes'),
             ('99', 'Lighthouse performance', 'Lighthouse'), ('2024', 'no mercado de IA', 'IA desde')]
    tw_ = (W - gap * 3) / 4
    out, mini = [], []
    for i, (n, l, short) in enumerate(items):
        x = i * (tw_ + gap)
        s.defs.append(f'<clipPath id="sc{i}"><rect x="{x + 18}" y="12" width="{tw_ - 30}" height="46"/></clipPath>')
        out.append(f'<g transform="translate({x:.1f} 0)">{card_bg(s, int(tw_), H, 12, sweep=1.5 + i * .4)}</g>')
        full = (f'<g clip-path="url(#sc{i})"><g class="rise" style="animation-delay:{.2 + i * .15:.2f}s">'
                + s.t(x + 18, 50, n, 'i6', 34, FG, ls=-1.2) + '</g></g>'
                + f'<g class="in"{delay(s, .35 + i * .15)}>' + s.t(x + 18, 82, l, 'i4', 14.5, MU) + '</g>')
        out.append(f'<g class="full">{full}</g>')
        mini.append(f'<g class="in"{delay(s, .2 + i * .12)}>' + s.t(x + 16, 54, n, 'i6', 46, FG, ls=-1.5)
                    + s.t(x + 16, 90, short, 'i5', 25, SUB) + '</g>')
    out.append(f'<g class="mini">{"".join(mini)}</g>')
    s.mini(560)
    s.save('stats.svg', ''.join(out))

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
    W, H = 414, 200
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
        f.append(f'<g class="in"{delay(s, .55 + idx * .08 + j * .06)}><rect x="{x:.1f}" y="148" width="{w:.1f}" height="28" rx="7" fill="#111" stroke="#262626"/>'
                 + s.t(x + 8, 166.5, c, 'm4', 12.5, '#BDBDBD') + '</g>')
        x += w + 7
    if linked:
        f.append(f'<g class="in"{delay(s, .8)}>' + s.t(W - 20, 167, linked, 'm4', 12.5, MU, anchor='end') + '</g>')
    out.append(f'<g class="full">{"".join(f)}</g>')
    # layout mini (celular): ícone, título e status grandes
    ts = fit(title, 'i6', 44, W - 40)
    m = [icon(ICONS[ic], 20, 20, '#E6E6E6' if not dashed else MU, 2.0, .2, 1.4),
         f'<g class="in">' + s.t(20, 128, title, 'i6', ts, tcol, ls=-1) + '</g>']
    lab = st_txt or linked.replace(' ↗', '')
    if lab:
        col = st_col if st_txt else MU
        m.append(f'<g class="in"{delay(s, .2)}>' + (pulse_dot(30, 167, col, 7, live) if st_txt else '')
                 + s.t(50 if st_txt else 20, 177, lab, 'm5', 28, col) + '</g>')
    if linked:
        m.append(s.t(W - 22, 66, '↗', 'i5', 34, MU, anchor='end'))
    out.append(f'<g class="mini">{"".join(m)}</g>')
    s.mini(320)
    s.save(name, ''.join(out))

# ---------------------------------------------------------------- trajetória e stack
def journey():
    W, H = 414, 216
    items = [('hoje', 'Desenvolvedor & operador', 'Columba · automação no WhatsApp', 'Dev & operador'),
             ('2024 →', 'IA aplicada', 'engenharia de prompt · agentes', 'IA aplicada'),
             ('antes', 'CollaborAI', 'BU da SevenTi', 'CollaborAI'),
             ('início', 'NOC · SevenTi', 'redes e infraestrutura', 'NOC · SevenTi')]
    s = Svg(W, H, 'Trajetória: ' + '; '.join(f'{a} — {b}, {c}' for a, b, c, _ in items))
    s.defs.append(f'<linearGradient id="jl" gradientUnits="userSpaceOnUse" x1="0" y1="40" x2="0" y2="180"><stop offset="0" stop-color="{OK}"/><stop offset=".35" stop-color="{A1}"/><stop offset="1" stop-color="#2A2A2A"/></linearGradient>')
    out = [card_bg(s, W, H, 14, sweep=2.0)]
    f, m = [], []
    for mode, (y0, step) in (('full', (42, 44)), ('mini', (40, 46))):
        g = [f'<path d="M30 {y0}V{y0 + step * 3}" stroke="url(#jl)" stroke-width="{1.3 if mode == "full" else 2.4}" pathLength="1" class="draw" style="animation-delay:.2s"/>']
        for i, (d, t, sub, short) in enumerate(items):
            y = y0 + i * step
            col = OK if i == 0 else A1 if i == 1 else '#555'
            r = 4.5 if mode == 'full' else 7
            node = pulse_dot(30, y, col, r, live=True) if i == 0 else (
                f'<circle cx="30" cy="{y}" r="{r}" fill="{BG}" stroke="{col}" stroke-width="1.6"/>')
            if mode == 'full':
                txt = (s.t(50, y + 1, t, 'i5', 15.5, FG) + s.t(50, y + 20, sub, 'i4', 13, MU)
                       + s.t(W - 20, y + 1, d, 'm4', 12.5, MU, anchor='end'))
            else:
                txt = s.t(52, y + 10, short, 'i5', 28, FG if i < 2 else SUB)
            g.append(f'<g class="in"{delay(s, .3 + i * .18)}>{node}{txt}</g>')
        (f if mode == 'full' else m).extend(g)
    out.append(f'<g class="full">{"".join(f)}</g><g class="mini">{"".join(m)}</g>')
    s.mini(320)
    s.save('journey.svg', ''.join(out))

def stack():
    W, H = 414, 216
    rows = [('sistemas', 'Rust · C# / .NET · PowerShell · Tauri', 'Rust · C# · Tauri'),
            ('web', 'TypeScript · Next.js · React · three.js', 'TS · Next · React'),
            ('dados', 'Supabase · PostgreSQL (RLS) · Vercel', 'Supabase · Postgres'),
            ('ia & ops', 'LLMs · agentes · n8n · Docker · AWS', 'LLMs · agentes · n8n'),
            ('infra', 'Redes · monitoramento · Linux · CI', 'Redes · Linux · CI')]
    s = Svg(W, H, 'Stack: ' + '; '.join(f'{a}: {b}' for a, b, _ in rows))
    out = [card_bg(s, W, H, 14, sweep=3.0)]
    f, m = [], []
    for i, (k, v, short) in enumerate(rows):
        y = 42 + i * 34
        sep = f'<rect x="20" y="{y + 13}" width="{W - 40}" height="1" fill="#181818"/>' if i < len(rows) - 1 else ''
        f.append(f'<g class="in"{delay(s, .3 + i * .12)}>' + s.t(20, y + 1, k, 'm4', 12.5, MU)
                 + s.t(100, y + 1, v, 'i4', 14.5, '#D0D0D0') + sep + '</g>')
        ym = 46 + i * 38
        m.append(f'<g class="in"{delay(s, .2 + i * .1)}>' + s.t(20, ym, short, 'i5', fit(short, 'i5', 27, W - 40), '#D8D8D8') + '</g>')
    out.append(f'<g class="full">{"".join(f)}</g><g class="mini">{"".join(m)}</g>')
    s.mini(320)
    s.save('stack.svg', ''.join(out))

# ---------------------------------------------------------------- botões de contato
def button(name, txt, sub, primary, idx, linked=True):
    W, H = 260, 52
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
    # mini (celular, botões lado a lado): só o nome, grande e centrado
    ms = fit(txt, 'i6', 30, W - 40)
    m = s.t(W / 2, 37, txt, 'i6', ms, col, anchor='middle')
    s.mini(200)
    s.save(name, f'<g class="in"{delay(s, .1 + idx * .1)}>{bg}<g class="full">{f}</g><g class="mini">{m}</g></g>')

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    header()
    label('label-impacto.svg', '// impacto')
    label('label-projetos.svg', '// projetos')
    label('label-trajetoria.svg', '// trajetória & stack')
    label('label-contato.svg', '// contato · aberto a vagas, parcerias e investimento')
    stats()
    G = ('● produção', OK, True)
    card('card-columba.svg', 'Columba', 'chat', ('produção', OK, True),
         'Atendimento no WhatsApp com fluxos visuais e IA. Desenvolvo e opero a plataforma.',
         ['node.js', 'supabase', 'llm', 'whatsapp'], '', 0)
    card('card-archibuilder.svg', 'Archibuilder', 'cube', ('no ar', OK, True),
         'Micro-SaaS 3D white-label: modelagem no navegador e proposta com a marca do cliente.',
         ['next.js', 'three.js', 'supabase', 'rls'], 'site ↗', 1)
    card('card-kitsura-guard.svg', 'Kitsura Guard', 'shield', ('lançado', OK, True),
         'Segurança, limpeza e otimização do Windows. Mostra tudo antes de agir e é gratuito.',
         ['c#', '.net', 'powershell'], 'repo ↗', 2)
    card('card-vozen.svg', 'Vozen', 'wave', ('em dev', DEV, True),
         'Áudio de estúdio para o microfone: supressão de ruído, EQ, monitor ao vivo e soundpad.',
         ['rust', 'dsp', 'wasapi', 'tauri'], 'repo ↗', 3)
    card('card-orquestra.svg', 'Orquestra', 'score', ('em dev', DEV, True),
         'Orquestrador de agentes de código: tarefas em paralelo, cada uma em seu worktree Git.',
         ['rust', 'tauri', 'react', 'git'], '', 4)
    card('card-crypto.svg', 'Crypto', 'candle', ('em dev', DEV, True),
         'Laboratório local de pesquisa e paper trading, com uma equipe de agentes em Rust.',
         ['rust', 'node', 'sqlite', 'agentes'], '', 5)
    card('card-kitsura-veil.svg', 'Kitsura Veil', 'lock', ('em breve', OFF, False),
         'Cliente VPN leve para Windows, construído sobre WireGuard. Da família Kitsura.',
         ['rust', 'wireguard', 'windows'], '', 6)
    card('card-sob-medida.svg', 'Projetos sob medida', 'plus', ('', MU, False),
         'Apps desktop, SaaS, automações e agentes de IA, do protótipo à produção.',
         ['desktop', 'saas', 'ia'], 'conversar ↗', 7, dashed=True)
    journey(); stack()
    button('btn-linkedin.svg', 'LinkedIn', 'Germano Staruck', True, 0)
    button('btn-instagram.svg', 'Instagram', '@_staruck', False, 1)
    button('btn-discord.svg', 'Discord', 'strxciess', False, 2, linked=False)
