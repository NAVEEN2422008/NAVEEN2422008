"""The profile as one circuit board: SVG slices that sit edge to edge, with signals running down the traces.
Text is turned into shapes, so nothing has to load."""
import base64, io, math, random
from functools import lru_cache
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image
from chip import DIE, HERE

BG, HATCH, COPPER, GOLD, INK, DIM, BLUE = '#0c0e10', '#121518', '#6d5527', '#e3b04b', '#ece7da', '#a39d8d', '#0000ff'
LEFT, MID, RIGHT = [46, 60, 74], [444 + 16 * i for i in range(8)], [926, 940, 954]        # where traces cross from one slice to the next
MORSE = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', '.- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..'.split()))


@lru_cache(None)
def face(weight):
    f = instantiateVariableFont(TTFont(HERE / 'fonts/SofiaSansCondensed.ttf'), {'wght': weight}); return f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm


def words(s, x, y, size, weight=600, fill=INK, anchor='start'):
    glyphs, cmap, upm = face(weight); pen_x, d = 0, []; k = size / upm
    for ch in s:
        g = glyphs[cmap[ord(ch)]]; p = SVGPathPen(glyphs, lambda v: f'{v:.0f}'); g.draw(p); d.append(f'<path transform="translate({pen_x:.0f})" d="{p.getCommands()}"/>'); pen_x += g.width
    x -= {'start': 0, 'middle': .5, 'end': 1}[anchor] * pen_x * k
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})">{"".join(d)}</g>'


STYLE = '''<style>.p{fill:none;stroke-width:3.4;stroke-linecap:round;stroke-dasharray:46 1600;animation:run 4s linear infinite}@keyframes run{from{stroke-dashoffset:46}to{stroke-dashoffset:-1200}}.q{stroke-width:13;opacity:.22;stroke-dasharray:46 1600}.sweep{animation:sweep 7s cubic-bezier(.4,0,.6,1) infinite}@keyframes sweep{0%,35%{transform:translateX(-420px)}75%,100%{transform:translateX(760px)}}.led{animation:blink 1.3s steps(1) infinite}@keyframes blink{50%{opacity:.18}}@media(prefers-reduced-motion:reduce){*{animation:none!important}.p{opacity:0}}</style>'''
DEFS = f'''<defs><pattern id="h" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V10" stroke="{HATCH}" stroke-width="5"/></pattern><linearGradient id="m" x2="0" y2="1"><stop stop-color="#e6e4de"/><stop offset=".5" stop-color="#9b9a96"/><stop offset="1" stop-color="#5d5d5c"/></linearGradient><linearGradient id="g" x2="0" y2="1"><stop stop-color="#ffe3a1"/><stop offset=".45" stop-color="{GOLD}"/><stop offset="1" stop-color="#8b6420"/></linearGradient><radialGradient id="c"><stop stop-color="#c9c8c4"/><stop offset=".8" stop-color="#8c8b88"/><stop offset="1" stop-color="#444"/></radialGradient></defs>'''


def svg(w, h, body, label, x0=0, top=False, bottom=False, extra=''):
    r, o = 26, 40                                      # o: paint past the edge, so no light shows between slices
    shape = (f'M0 {r}Q0 0 {r} 0H{w - r}Q{w} 0 {w} {r}' if top else f'M0 {-o}H{w}' if bottom else f'M{-o} {-o}H{w + o}') + (f'V{h - r}Q{w} {h} {w - r} {h}H{r}Q0 {h} 0 {h - r}Z' if bottom else f'V{h + o}H{0 if top else -o}Z')
    # a slice often ends partway through a pixel, and each coat of paint covers only part of it, so give it many coats
    solid = f'<path d="M{-o} {r if top else -o}H{w + o}V{h - r if bottom else h + o}H{-o}Z" fill="{BG}"/>' * 12
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="none" role="img" aria-label="{label}">{STYLE}{extra}{DEFS}<path d="{shape}" fill="{BG}"/>{solid}<path d="{shape}" fill="url(#h)"/><g transform="translate({-x0})">{body}</g></svg>'


def trace(pts, light=None, delay=0, dur=4, width=3):
    """A copper trace with 45 degree corners, and sometimes a pulse of light on it."""
    d = 'M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in pts); out = f'<path d="{d}" fill="none" stroke="{COPPER}" stroke-width="{width}" stroke-linejoin="round"/>'
    if light: out += f'<path class="p q" d="{d}" stroke="{light}" style="animation-duration:{dur}s;animation-delay:{delay}s"/><path class="p" d="{d}" stroke="{light}" style="animation-duration:{dur}s;animation-delay:{delay}s"/>'
    return out


def lanes(h, seed, mid=True):
    rnd = random.Random(seed); out = ''
    for x in LEFT + RIGHT + (MID if mid else []):
        out += trace([(x, 0), (x, h)], rnd.choice([GOLD, None, '#fff3d0']) if rnd.random() < .75 else None, -rnd.random() * 5, 3 + rnd.random() * 3)
    return out


def via(x, y): return f'<circle cx="{x}" cy="{y}" r="7" fill="{GOLD}"/><circle cx="{x}" cy="{y}" r="3" fill="{BG}"/>'
def hole(x, y): return f'<circle cx="{x}" cy="{y}" r="20" fill="url(#g)"/><circle cx="{x}" cy="{y}" r="11" fill="#000"/>'
def cap(x, y, r=26): return f'<circle cx="{x + 3}" cy="{y + 5}" r="{r}" fill="#000" opacity=".6"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#c)"/><path d="M{x - r * .62} {y - r * .78}A{r} {r} 0 0 1 {x + r * .62} {y - r * .78}Z" fill="#17191b"/><path d="M{x - r * .5} {y}H{x + r * .5}M{x} {y - r * .5}V{y + r * .5}" stroke="#77756f" stroke-width="2"/>'
def coil(x, y, s=58): return f'<rect x="{x + 3}" y="{y + 5}" width="{s}" height="{s}" rx="7" fill="#000" opacity=".6"/><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="7" fill="#2b2d2f" stroke="#45474a" stroke-width="2"/>' + words('R22', x + s / 2, y + s / 2 + 9, 26, 600, '#8b8880', 'middle')
def smd(x, y, up=False, col='#6b5a44'): w, h = (12, 24) if up else (24, 12); return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#cfccc4"/><rect x="{x + (0 if up else 6)}" y="{y + (6 if up else 0)}" width="{12}" height="{12}" fill="{col}"/>'


def morse(word, x, y):
    """A power light that spells something, over and over."""
    on, t = [], 0
    for ch in word:
        for s in MORSE[ch]: n = 1 if s == '.' else 3; on.append((t, t + n)); t += n + 1
        t += 2
    t += 9; k = ''.join(f'{a / t * 100:.2f}%{{opacity:1}}{b / t * 100:.2f}%{{opacity:.1}}' for a, b in on)
    return f'<style>@keyframes say{{0%{{opacity:.1}}{k}100%{{opacity:.1}}}}.say{{animation:say {t * .22:.2f}s steps(1) infinite}}</style><g class="say"><circle cx="{x}" cy="{y}" r="30" fill="#59ff8a" opacity=".16"/><circle cx="{x}" cy="{y}" r="18" fill="#59ff8a" opacity=".3"/></g><rect x="{x - 9}" y="{y - 14}" width="18" height="28" fill="#cfccc4"/><rect x="{x - 9}" y="{y - 9}" width="18" height="18" fill="#1d5c33"/><rect class="say" x="{x - 9}" y="{y - 9}" width="18" height="18" fill="#a8ffc0"/>'


def picture(im, fmt='WEBP', **kw): b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()


def hero(die, exif, word):
    """The processor: my chip, seated in its socket."""
    rnd = random.Random(7); H = 840; x, y, w, h = 190, 196, 620, 400; b = ''
    for i, m in enumerate(MID): b += trace([(m, y + h), (m, H)], [GOLD, '#fff3d0', None][i % 3], -i * .7, 2.6 + i % 3)
    for side, xs in ((-1, LEFT), (1, RIGHT)):
        for i, m in enumerate(xs):                      # out of the sides of the socket, then down the edge of the board
            edge = x if side < 0 else x + w; lane = i if side < 0 else 2 - i; yy = y + 270 + (2 - lane) * 16; b += trace([(edge, yy), (m - side * 22, yy), (m, yy + 22), (m, H)], [GOLD, None, '#fff3d0'][i], -i * 1.3, 4.5)
        for i in range(6):
            edge = x if side < 0 else x + w; yy = y + 40 + i * 16; far = edge + side * (34 + 9 * (i % 3)); b += trace([(edge, yy), (far, yy)], GOLD if i % 2 else None, -i * .5, 2.2) + via(far, yy)
    for i in range(18):
        a = x + 90 + i * 26; top = y - 26 - 7 * (i % 3); b += trace([(a, y), (a, top)], GOLD if i % 5 == 0 else None, -i * .3, 2.5) + via(a, top)
    for i in range(3): b += coil(66, 180 + i * 74 - 10) if i < 2 else ''
    for i in range(2): b += coil(876, 170 + i * 74)
    for p in ((46, 372), (110, 372), (890, 372), (954, 372)): b += cap(*p)
    for i in range(9): b += smd(x + 60 + i * 58, y + h + 44, True, ['#6b5a44', '#22242a'][i % 2]) if not 420 < x + 66 + i * 58 < 580 else ''
    b += f'<rect x="{x - 14}" y="{y - 8}" width="{w + 28}" height="{h + 30}" rx="8" fill="#000" opacity=".6"/><rect x="{x - 14}" y="{y - 14}" width="{w + 28}" height="{h + 28}" rx="8" fill="#1b1d1f" stroke="#3c3e40" stroke-width="2"/>'
    b += f'<image href="{picture(die, quality=84, method=6, exif=exif)}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
    b += f'<clipPath id="d"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#d)"><path class="sweep" d="M{x} {y + h}L{x + 210} {y}H{x + 330}L{x + 120} {y + h}Z" fill="#fff" opacity=".13"/></g>'
    b += hole(44, 44) + hole(956, 44) + words('AI and ML student. Looking for a remote internship.', 500, 74, 44, 700, INK, 'middle') + words('This processor is made of my code.', 500, 120, 34, 500, DIM, 'middle')
    b += words('Click to fly inside', 190, 690, 56, 800, GOLD) + words('162 programs, zoom until you can read them', 190, 736, 33, 500, DIM)
    b = b.replace('<g fill="%s" transform="translate(190.0 690)' % GOLD, f'<rect x="176" y="636" width="408" height="118" fill="{BG}"/><g fill="{GOLD}" transform="translate(190.0 690)')
    b += morse(word, 800, 694) + words('PWR', 836, 704, 28, 600, DIM)
    return svg(1000, H, b, 'A circuit board. The processor in the middle is made of my code and has the name Naveenkumar across it. Click to open it.', top=True)


def port(i, name):
    """One connector on the edge of the board, 250 wide."""
    x0 = i * 250; cx = x0 + 125; b = lanes(300, 20 + i); r = f'<rect x="{x0 + 30}" y="44" width="190" height="216" rx="10" fill="#000" opacity=".6"/><rect x="{x0 + 30}" y="38" width="190" height="216" rx="10" fill="#17191b" stroke="#3c3e40" stroke-width="2"/>'; sx, sy = x0 + 55, 62
    shell = lambda w, h, rx: f'<rect x="{cx - w / 2}" y="{120 - h / 2}" width="{w}" height="{h}" rx="{rx}" fill="url(#m)"/><rect x="{cx - w / 2 + 7}" y="{120 - h / 2 + 7}" width="{w - 14}" height="{h - 14}" rx="{max(2, rx - 6)}" fill="#050505"/>'
    if i == 0: art = shell(140, 56, 28) + f'<rect x="{cx - 42}" y="115" width="84" height="10" rx="3" fill="#2f3133"/>' + ''.join(f'<rect x="{cx - 38 + k * 10}" y="112" width="5" height="16" fill="{GOLD}"/>' for k in range(8))
    elif i == 1: art = f'<path d="M{cx - 76} 86H{cx + 76}V130L{cx + 58} 154H{cx - 58}L{cx - 76} 130Z" fill="url(#m)"/><path d="M{cx - 68} 94H{cx + 68}V127L{cx + 54} 146H{cx - 54}L{cx - 68} 127Z" fill="#050505"/><rect x="{cx - 48}" y="112" width="96" height="12" fill="#2f3133"/>' + ''.join(f'<rect x="{cx - 44 + k * 11}" y="109" width="5" height="18" fill="{GOLD}"/>' for k in range(9))
    elif i == 2: art = shell(130, 104, 8) + ''.join(f'<rect x="{cx - 44 + k * 12}" y="80" width="5" height="34" fill="{GOLD}"/>' for k in range(8)) + f'<rect x="{cx - 30}" y="148" width="60" height="16" fill="#2f3133"/><rect class="led" x="{cx - 58}" y="74" width="13" height="10" fill="#59ff8a"/><rect class="led" style="animation-delay:-.4s;animation-duration:.7s" x="{cx + 45}" y="74" width="13" height="10" fill="{GOLD}"/>'
    else: art = f'<circle cx="{cx}" cy="120" r="50" fill="url(#g)"/><circle cx="{cx}" cy="120" r="38" fill="#17191b"/><circle cx="{cx}" cy="120" r="27" fill="url(#m)"/><circle cx="{cx}" cy="120" r="19" fill="#000"/>'
    return svg(250, 300, b + r + art + words(name, cx, 232, 46, 700, INK, 'middle'), f'{name}', x0)


def screen():
    """A display that plays my first program by itself."""
    H = 700; x, y, w, h = 130, 84, 740, 414; b = lanes(H, 40); k = w / 1000
    pts = [(894, 150), (500, 480), (106, 330), (500, 60), (894, 250), (500, 500), (106, 210), (500, 40)]; n = len(pts); T = 9.6
    frames = lambda f: ''.join(f'{i / n * 100:.2f}%{{transform:translate({f(*pts[i % n])})}}' for i in range(n + 1)); Y = lambda v: max(0, min(440, v - 60)); right = [Y(p[1]) if p[0] > 800 else None for p in pts]; left = [Y(p[1]) if p[0] < 200 else None for p in pts]
    keys = lambda seq: ''.join(f'{i / n * 100:.2f}%{{transform:translate(0,{v}px)}}' for i in range(n + 1) if (v := seq[i % n]) is not None)
    first = next(v for v in left if v is not None); last = [v for v in left if v is not None][-1]; m = (first + last) / 2
    css = f'<style>.b{{animation:b {T}s linear infinite}}.r{{animation:r {T}s ease-in-out infinite}}.l{{animation:l {T}s ease-in-out infinite}}@keyframes b{{{frames(lambda a, c: f"{a}px,{c}px")}}}@keyframes r{{{keys(right)}}}@keyframes l{{0%{{transform:translate(0,{m}px)}}{keys(left)}100%{{transform:translate(0,{m}px)}}}}@media(prefers-reduced-motion:reduce){{.b{{transform:translate(500px,300px)}}.l,.r{{transform:translate(0,200px)}}}}</style>'
    b += f'<rect x="{x - 34}" y="{y - 26}" width="{w + 68}" height="{h + 74}" rx="14" fill="#000" opacity=".6"/><rect x="{x - 34}" y="{y - 34}" width="{w + 68}" height="{h + 74}" rx="14" fill="#1b1d1f" stroke="#3c3e40" stroke-width="2"/>' + ''.join(f'<circle cx="{a}" cy="{c}" r="8" fill="url(#c)"/><path d="M{a - 5} {c - 5}L{a + 5} {c + 5}" stroke="#333" stroke-width="2.5"/>' for a in (x - 17, x + w + 17) for c in (y - 17, y + h + 22))
    b += f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 1000 560"><rect width="1000" height="560" fill="{BLUE}"/>{words("hi", 375, 46, 38, 500, "#000")}<g fill="#f00" stroke="#000" stroke-width="2"><rect class="l" x="22" width="30" height="120"/><rect class="r" x="948" width="30" height="120"/><circle class="b" r="24"/></g></svg>'
    b += f'<rect x="196" y="560" width="608" height="114" fill="{BG}"/>' + words('Play my first program', 500, 612, 56, 800, GOLD, 'middle') + words('The background should be white. Fix it.', 500, 657, 34, 500, DIM, 'middle')
    return svg(1000, H, b, 'A small screen on the board, playing Pong on a bright blue background. Click to play.', extra=css)


def shelf(): return svg(1000, 116, lanes(116, 50) + f'<rect x="260" y="26" width="480" height="76" fill="{BG}"/>' + words('Six projects, in memory', 500, 82, 52, 800, INK, 'middle'), 'Six projects, in memory')


def stick(i, face_im, title):
    H = 196; b = lanes(H, 60 + i, False); y = 14
    b += f'<rect x="92" y="{y + 142}" width="816" height="34" rx="5" fill="#060708" stroke="#2c2e30" stroke-width="2"/>' + ''.join(f'<rect x="{a}" y="{y + 134}" width="24" height="46" rx="4" fill="#cdc9be"/>' for a in (82, 894))
    b += ''.join(f'<rect x="{118 + k * 12.8:.1f}" y="{y + 130}" width="8" height="24" fill="url(#g)"/>' for k in range(60) if k not in (33, 34))
    b += f'<rect x="104" y="{y}" width="792" height="136" rx="6" fill="#15181a" stroke="#4a4438" stroke-width="2"/><image href="{picture(face_im, quality=84, method=6)}" x="110" y="{y + 3}" width="780" height="130"/>'
    b += f'<rect class="led" style="animation-duration:{[.5, 1.1, .8, 1.7, .6, 1.3][i]}s" x="862" y="{y + 12}" width="16" height="10" fill="#59ff8a"/>'
    return svg(1000, H, b, title)


def edge():
    b = lanes(60, 90) + f'<path d="M0 60H1000V200H0Z" fill="{BG}"/>' + ''.join(via(v, 60) for v in LEFT + MID + RIGHT) + ''.join(f'<rect x="{150 + k * 20}" y="104" width="13" height="66" rx="2" fill="url(#g)"/>' for k in range(35) if k != 11) + hole(60, 130) + hole(940, 130)
    return svg(1000, 170, b, 'The gold edge of the board', bottom=True)


def build(out, im, strips, exif, word):
    out.mkdir(parents=True, exist_ok=True); x0, y0, x1, y1 = DIE; die = Image.fromarray(im[y0:y1, x0:x1]).resize((1240, 800), Image.LANCZOS).point(lambda v: min(255, int(v * 1.7)))
    files = {'hero': hero(die, exif, word), 'screen': screen(), 'shelf': shelf(), 'edge': edge()} | {f'port-{i}': port(i, n) for i, n in enumerate(('Portfolio', 'Resume', 'LinkedIn', 'Email'))} | {f'stick-{i}': stick(i, f, t) for i, (f, t) in enumerate(strips)}
    for n, s in files.items(): (out / f'{n}.svg').write_text(s, 'utf8', newline='\n')
    print('board:', {n: len(s) // 1024 for n, s in files.items()}, 'KB')
